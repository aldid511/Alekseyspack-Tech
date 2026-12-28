#!/usr/bin/env python3
"""Generates the FTB Quests book for the tech pack from scripts/quests/book.py, arranged by scripts/quests/structure.py.

Usage: python3 scripts/gen-quests.py [--ids path/to/index.json]
Writes config/ftbquests/quests/ (old files there are replaced), and checks the Transmutation Lab's lab.json against the book.

Quest ids are derived from home chapter + quest key, so they stay stable when you edit text or move quests in structure.py.
Never rename a quest key after players have started, or their progress on it is lost.
--ids takes a JSON map of known item ids ("ns:path": name) and fails on unknown ones.
"""
import hashlib, json, pathlib, shutil, sys

from PIL import Image, ImageDraw, ImageEnhance, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "quests"))
import book  # noqa: E402
import structure  # noqa: E402
import tribute  # noqa: E402
import layout as hand_layout  # noqa: E402
import pixelart  # noqa: E402

OUT = ROOT / "config/ftbquests/quests"
ART = ROOT / "kubejs/assets/alekseyspack/textures/quests"
ART_NS = "alekseyspack:textures/quests"
ART_SRC = ROOT / "scripts/quests/art"  # painted chapter scenes, made with tools/theme/gemini_art.py
BACKDROP_BRIGHTNESS = 0.6
# Items registered at runtime (no lang key to check against).
DYNAMIC_PREFIXES = ("minecraft:", "mysticalagriculture:", "alekseyspack:")


def qid(*parts):
    # FTB Quests parses ids with Long.parseLong(hex, 16), which rejects anything
    # above 7FFFFFFFFFFFFFFF and then silently gives the object a random id (so its
    # lang entries never match). Keep the top bit clear.
    n = int(hashlib.sha1("/".join(parts).encode()).hexdigest()[:16], 16) & 0x7FFFFFFFFFFFFFFF
    return f"{n:016X}"


def s(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def dump(value, indent=0):
    """Minimal SNBT writer for dicts, lists, strings, ints, floats and bools."""
    pad = "\t" * indent
    if isinstance(value, dict):
        if not value:
            return "{ }"
        lines = ["{"]
        for k in sorted(value):
            key = s(k) if ":" in k else k  # SNBT needs ids quoted when used as keys
            lines.append(f"{pad}\t{key}: {dump(value[k], indent + 1)}")
        lines.append(pad + "}")
        return "\n".join(lines)
    if isinstance(value, list):
        if not value:
            return "[ ]"
        lines = ["["]
        for v in value:
            lines.append(f"{pad}\t{dump(v, indent + 1)}")
        lines.append(pad + "]")
        return "\n".join(lines)
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, Long):
        return f"{int(value)}L"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return f"{value}d"
    return s(str(value))


class Long(int):
    pass


def item_stack(id, components=None):
    stack = {"count": 1, "id": id}
    if components:
        stack["components"] = components
    return stack


def layout(quests):
    """Column = dependency depth inside the chapter, rows stacked and centred."""
    keys = {q.key for q in quests}
    depth = {}

    def d(q):
        if q.key not in depth:
            local = [p for p in q.deps if p in keys]
            depth[q.key] = 0 if not local else 1 + max(d(by_key[p]) for p in local)
        return depth[q.key]

    by_key = {q.key: q for q in quests}
    cols = {}
    for q in quests:
        cols.setdefault(d(q), []).append(q)
    pos = {}
    for col, qs in cols.items():
        n = len(qs)
        for i, q in enumerate(qs):
            pos[q.key] = (col * 2.0, (i - (n - 1) / 2) * 1.75)
    return pos


# FTB Quests places a node at position * (button + spacing) but draws an image at size * button, so a picture
# has to be asked for bigger than the area it should cover.
IMAGE_SCALE = 7 / 6


def label_width(text):
    """How wide a section label is, in quest-book units."""
    img = pixelart.label(text)
    return 0.75 * img.width / img.height


def cluster(home, line):
    """A side cluster's name, its rows of quest keys and half its width."""
    element = hand_layout.CLUSTERS[home][0]
    seal = [q.key for q in line if q.key.startswith("key_")]
    steps = [q.key for q in line if q.key not in seal]
    name = f"{hand_layout.NAMES['keyed' if seal else 'open']} of {element}"
    return name, ([seal] if seal else []) + [steps[:-1], steps[-1:]], max(label_width(name) / 2, (len(steps) - 2) * 0.75 + 0.7)


def place_clusters(quests, pos, labels):
    """Sets a chapter's side clusters, adding to pos and labels: one goes into its corner, several in a row below."""
    homes = {}
    for q in quests:
        if q.line == 2:
            homes.setdefault(structure.HOME[q.key], []).append(q)
    if not homes:
        return
    main = [pos[q.key] for q in quests if q.line == 1]
    xs = [p[0] for p in main] + [l[1] for l in labels]
    ys = [p[1] for p in main] + [l[2] for l in labels]
    built = [(home, *cluster(home, line)) for home, line in homes.items()]
    if len(built) == 1:
        home, name, rows, half = built[0]
        _, side, end = hand_layout.CLUSTERS[home]
        cx = (max(xs) if side > 0 else min(xs)) + side * (half + 1.2)
        spots = [(name, rows, cx, min(ys) if end < 0 else max(ys) - (len(rows) - 1) * 1.5 - 1.2)]
    else:
        left = (min(xs) + max(xs)) / 2 - sum(half + 1 for _, _, _, half in built) + 1
        spots = []
        for _, name, rows, half in built:
            spots.append((name, rows, left + half, max(ys) + 2.2))
            left += 2 * half + 2
    for name, rows, cx, top in spots:
        for r, row in enumerate(rows):
            for i, key in enumerate(row):
                pos[key] = (round(cx + (i - (len(row) - 1) / 2) * 1.5, 2), round(top + 1.2 + r * 1.5, 2))
        labels.append((name, round(cx, 2), round(top, 2)))


def background(filename, source, xs, ys, flip=False):
    """The chapter's painted scene, dimmed so icons read, sized to cover every node and the banner."""
    img = Image.open(source).convert("RGB")
    if flip:
        img = ImageOps.mirror(img)
    img = ImageEnhance.Brightness(img).enhance(BACKDROP_BRIGHTNESS)
    img.save(ART / f"{filename}_bg.png")
    ratio = img.width / img.height
    w = max(max(xs) - min(xs) + 4, (max(ys) - min(ys) + 3) * ratio) * IMAGE_SCALE
    return {"image": f"{ART_NS}/{filename}_bg.png", "x": (min(xs) + max(xs)) / 2, "y": round((min(ys) + max(ys)) / 2, 2),
            "width": round(w, 2), "height": round(w / ratio, 2), "rotation": 0.0, "order": 0}


def chapter_art(filename, title, spec, pos, main_keys):
    """Renders the banner and section labels for a chapter and returns FTB Quests image entries."""
    name = title.split(". ", 1)[-1]
    images = []
    xs = [p[0] for p in pos.values()] + [l[1] + d * label_width(l[0]) / 2 for l in spec.get("labels", []) for d in (-1, 1)]
    ys = [p[1] for p in pos.values()]
    label_ys = [l[2] for l in spec.get("labels", [])]
    top = min(ys + label_ys)
    mid = [pos[k][0] for k in main_keys]
    mid = (min(mid) + max(mid)) / 2

    banner = pixelart.banner(name, spec.get("subtitle", ""))
    half = 1.2 * banner.width / banner.height
    xs += [mid - half, mid + half]
    backdrop = ART_SRC / f"{spec.get('art', filename)}.jpg"
    if backdrop.exists():
        images.append(background(filename, backdrop, xs, ys + label_ys + [top - 3.5], spec.get("flip", False)))

    img = banner
    img.save(ART / f"{filename}_banner.png")
    h = 2.4
    w = h * img.width / img.height
    images.append({"image": f"{ART_NS}/{filename}_banner.png", "x": round(mid, 2), "y": round(top - 2.3, 2),
                   "width": round(w, 2), "height": h, "rotation": 0.0, "order": 1})
    for n, (text, x, y) in enumerate(spec.get("labels", [])):
        img = pixelart.label(text)
        img.save(ART / f"{filename}_label{n}.png")
        h = 0.75
        images.append({"image": f"{ART_NS}/{filename}_label{n}.png", "x": float(x), "y": float(y),
                       "width": round(h * img.width / img.height, 2), "height": h, "rotation": 0.0, "order": 1})
    return images


# Task titles that would otherwise show a raw stage or dimension id.
STAGE_TITLES = {
    "prestige_quintessence": f"Reach {structure.REPLACE_QUINTESSENCE:,} Quintessence",
    "prestige_key_": f"Buy this {hand_layout.NAMES['keyed']}'s key from the Triumvirate",
    "prestige_island_": "Click to start your run here",
    "prestige_ending_": "Hear the envoy's verdict",
    "prestige_endless": "Finish the Great Work",
}
DIMENSION_TITLES = {"minecraft:the_nether": "Enter the Nether", "minecraft:the_end": "Enter the End"}
LAB = json.loads((ROOT / "kubejs/data/alekseysprestige/lab.json").read_text())
LAB_QUESTS = ROOT / "kubejs/data/alekseysprestige/lab_quests.json"  # written here: id, name and chapter of the quests lab.json uses


def lab_quests():
    """Every quest the lab goes by, each to the bundles it makes available."""
    out = {}
    for b in LAB["bundles"]:
        for key in b.get("opens_with", []):
            out.setdefault(key, []).append(b["name"])
        if "works_from" in b:
            out.setdefault(b["works_from"], [])
    return out


def source(id):
    """What a Bale or Sealed item is made of; anything else is itself."""
    return tribute.USED[id][0] if id in tribute.USED else id


def tribute_texture(kind, colour):
    """16x16: a tied bundle for a Bale, a parcel with a wax seal for a Sealed item."""
    img = Image.new("RGBA", (16, 16))
    d = ImageDraw.Draw(img)
    light = tuple(min(255, int(c * 1.3) + 12) for c in colour)
    dark = tuple(int(c * 0.6) for c in colour)
    cord, edge = (232, 224, 204), (34, 24, 44)
    d.rounded_rectangle((1, 2, 14, 14), radius=3 if kind == "bale" else 1, fill=colour, outline=edge)
    d.line((3, 3, 12, 3), fill=light)
    d.line((3, 13, 12, 13), fill=dark)
    d.line((13, 4, 13, 12), fill=dark)
    d.line((2, 8, 13, 8), fill=cord)
    if kind == "bale":
        for x in (5, 10):
            d.line((x, 3, x, 13), fill=cord)
    else:
        d.line((7, 3, 7, 13), fill=cord)
        d.ellipse((5, 6, 10, 11), fill=(150, 60, 190), outline=edge)
        d.point((7, 8), fill=(236, 200, 255))
    return img


def write_tributes():
    """The KubeJS items, recipes and textures for the turn-in goods, and their EMC of 0."""
    note = "// Written by scripts/gen-quests.py from scripts/quests/tribute.py. Do not edit.\n"
    goods = sorted(tribute.USED.items())
    items, recipes = [], []
    art = ROOT / "kubejs/assets/alekseyspack/textures/item/tribute"
    if art.exists():
        shutil.rmtree(art)
    art.mkdir(parents=True)
    for id, (src, per, name) in goods:
        path = id.split(":")[1]
        tribute_texture(path.split("_")[0], tribute.GOODS[src][1]).save(art / f"{path}.png")
        items.append(f"  event.create('{id}').displayName('{name}').texture('alekseyspack:item/tribute/{path}')")
        take = "#" + tribute.ANY_TREE[src] if src in tribute.ANY_TREE else src
        recipes.append(f"  event.shaped('{id}', ['XXX', 'XSX', 'XXX'], {{ X: '{take}', S: 'minecraft:string' }})" if per > 1
                       else f"  event.shapeless('{id}', ['{take}', 'minecraft:string'])")
    (ROOT / "kubejs/startup_scripts/tribute_items.js").write_text(
        note + "StartupEvents.registry('item', function (event) {\n" + "\n".join(items) + "\n})\n")
    (ROOT / "kubejs/server_scripts/tribute_recipes.js").write_text(
        note + "ServerEvents.recipes(function (event) {\n" + "\n".join(recipes) + "\n})\n")
    path = ROOT / "config/ProjectE/custom_emc.json"
    data = json.loads(path.read_text())
    entries = [e for e in data["entries"] if not e["id"].startswith(("alekseyspack:bale_", "alekseyspack:sealed_"))]
    buckets = [bucket for _, bucket in tribute.FLUIDS.values()]
    entries = [e for e in entries if e["id"] not in buckets]
    entries += [{"id": id, "emc": 0} for id in [id for id, _ in goods] + buckets]
    path.write_text('{\n  "comment": %s,\n  "entries": [\n%s\n  ]\n}\n'
                    % (json.dumps(data["comment"]), ",\n".join("    " + json.dumps(e) for e in entries)))


def check_lab():
    """The rules for lab.json: real quests, a window that fits, no finale goods, nothing a paying quest wants too early."""
    quests = {q.key: (order, c[1], q) for order, c in enumerate(book.CHAPTERS) for q in c[3]}
    # By progress, not by place in the book: the Tithes span the whole run, so they count after the story.
    main = {f: n for n, f in enumerate([f for f in book.MAIN if f != "sacrifice"] + ["sacrifice"] + book.SIDE)}
    problems = [f"unknown quest {k}" for k in lab_quests() if k not in quests]
    never = {e["id"] for e in json.loads((ROOT / "config/ProjectE/custom_emc.json").read_text())["entries"]}
    never |= {t["id"] for q in ("creative", "ultimate") for t in quests[q][2].tasks if t["type"] == "item"}
    never |= {t["id"] for f, _, _, qs in book.CHAPTERS if f == "magnum_opus" for q in qs for t in q.tasks if t["type"] == "item"}

    # What the paying quests ask for: their own tasks, and those of the steps before them in the same side line or chapter.
    asked = {}
    for f, _, _, qs in book.CHAPTERS:
        mine = {q.key: q for q in qs}
        for q in qs:
            if q.key not in book.POINTS and q.key not in book.REPEAT_POINTS:
                continue
            steps = [q] + [mine[d] for d in q.deps if d in mine and (q.line == 2 or f == "sacrifice" or f.startswith("island_"))]
            for t in (t for step in steps for t in step.tasks if t["type"] == "item"):
                asked.setdefault(source(t["id"]), set()).add(f)
    # The chapter an item belongs to is the first one that asks for it at all. Island chapters have no place in that order.
    home = {}
    for f, _, _, qs in book.CHAPTERS:
        if f == "proofs":  # they take plain materials anyone may buy or make
            continue
        for t in (t for q in qs for t in q.tasks if t["type"] == "item"):
            i = source(t["id"])
            home[i] = min(home.get(i, 99), 0 if f.startswith("island_") else main[f])
    chapter_of = {q.key: main.get(f, 99) for f, _, _, qs in book.CHAPTERS for q in qs}

    tabs = [t["id"] for t in LAB["tabs"]]
    seen = set()
    for b in LAB["bundles"]:
        name = b["id"]
        if name in seen:
            problems.append(f"two bundles called {name}")
        seen.add(name)
        if b["tab"] not in tabs:
            problems.append(f"{name}: unknown tab {b['tab']}")
        if len(b["items"]) > 27:
            problems.append(f"{name}: more than 27 items don't fit the window")
        for g in b["items"]:
            i = g["item"]
            if i in never:
                problems.append(f"{name}: {i} is a finale ingredient or has no EMC on purpose, so it is never sold")
            elif i in asked and i not in LAB["open_on_purpose"]:
                if "works_from" not in b or chapter_of.get(b["works_from"], -1) < home[i]:
                    problems.append(f"{name}: {i} is asked for by a quest that pays points ({', '.join(sorted(asked[i]))}), so works_from must be in that chapter or later")
    for t in tabs:
        if not 1 <= sum(b["tab"] == t for b in LAB["bundles"]) <= 4:
            problems.append(f"tab {t}: needs 1 to 4 bundles")
    if problems:
        raise SystemExit("lab.json:\n  " + "\n  ".join(problems))
    shown = {q.key: title for _, title, _, qs in structure.SHOWN for q in qs}
    found = {k: {"id": qid(structure.HOME[k], k), "title": quests[k][2].title, "chapter": shown[k]}
             for k in sorted(lab_quests())}
    LAB_QUESTS.write_text(json.dumps(found, indent=2, ensure_ascii=False) + "\n")


def reward_title(r):
    """A name for a reward whose tooltip would otherwise show a raw command or category id."""
    words = r["command"].split()
    if words[:2] == ["/prestige", "essence"]:
        return f"{int(words[2]):,} {LAB['currency']}"
    if words[:2] == ["/prestige", "reach"]:
        names = lab_quests()[words[2]]
        return f"The Transmutation Lab can teach: {', '.join(names)}" if names else "Lab recipes from this chapter work"
    if words[:2] == ["/prestige", "award"]:
        return f"Prestige points: {words[2]}"
    if words[:2] == ["/prestige", "finale"]:
        return "The Concordance takes you back" if words[2] == "returned" else "You replace the Concordance"
    if words[0] == "/tag" and words[-1] == "end_access":
        return "Travel to the End with /end"
    raise SystemExit(f"no reward title for {r['command']}")


def n_quests():
    return sum(len(c[3]) for c in structure.SHOWN)


def build(known_ids):
    write_tributes()
    check_lab()
    shop = json.loads((ROOT / "kubejs/data/alekseysprestige/prestige_shop.json").read_text())
    if shop["replace_quintessence"] != structure.REPLACE_QUINTESSENCE:
        raise SystemExit("replace_quintessence in prestige_shop.json and structure.REPLACE_QUINTESSENCE differ")
    lab = lab_quests()
    unknown = set()
    all_keys = {}
    for filename, _, _, quests in book.CHAPTERS:
        for q in quests:
            assert q.key not in all_keys, f"duplicate quest key {q.key}"
            all_keys[q.key] = filename

    def check_id(id):
        if known_ids is not None and not id.startswith(DYNAMIC_PREFIXES) and id not in known_ids:
            unknown.add(id)
        return id

    for d in (OUT, ART):
        if d.exists():
            shutil.rmtree(d)
    ART.mkdir(parents=True)
    (OUT / "chapters").mkdir(parents=True)
    (OUT / "lang").mkdir(parents=True)
    all_lang = {}

    chapter_lang = {}
    home_order = {c[0]: n for n, c in enumerate(book.CHAPTERS)}
    for filename, title, icon, quests in structure.SHOWN:
        cid = qid("chapter", filename)
        group, place = "", None
        for key, _, members in structure.GROUPS:
            if filename in members:
                group, place = qid("group", key), members.index(filename)
        assert place is not None, f"{filename}: not listed in structure.GROUPS"
        chapter_lang[f"chapter.{cid}.title"] = title
        pos = layout(quests)
        spec = hand_layout.CHAPTERS.get(filename, {})
        keys = {q.key for q in quests}
        link = structure.LINKS.get(filename)
        for k in spec.get("pos", {}):
            assert k in keys or k == link, f"{filename}: layout names unknown quest {k}"
        assert not link or link in spec["pos"], f"{filename}: no place for the link to {link}"
        missing = {q.key for q in quests if q.line == 1} - set(spec.get("pos", {}))
        if spec and missing:
            print(f"warning: {filename}: no hand position for {sorted(missing)}, using auto layout for them")
        pos.update({k: (float(x), float(y)) for k, (x, y) in spec.get("pos", {}).items()})
        labels = list(spec.get("labels", []))
        place_clusters(quests, pos, labels)
        spec = dict(spec, labels=labels)
        images = chapter_art(filename, title, spec, pos, [q.key for q in quests if q.line == 1]) if len(spec) > 1 else []
        lang = {}
        out_quests = []
        for q in quests:
            home = structure.HOME[q.key]  # ids and once-per-run names come from here, wherever the quest is shown
            id = qid(home, q.key)
            deps = [qid(all_keys[p], p) for p in q.deps]
            tasks = []
            for n, t in enumerate(q.tasks):
                task = {"id": qid(home, q.key, "task", str(n)), "type": t["type"]}
                if t["type"] == "item":
                    task["item"] = item_stack(check_id(t["id"]), t.get("components"))
                    if t.get("filter"):
                        for i in t["ids"]:
                            check_id(i)
                        task["item"] = item_stack("ftbfiltersystem:smart_filter", {"ftbfiltersystem:filter": t["filter"]})
                        lang[f"task.{task['id']}.title"] = t["label"]
                    if t.get("components"):
                        task["match_components"] = "fuzzy"
                    if t["count"] > 1:
                        task["count"] = Long(t["count"])
                    if t.get("consume"):
                        task["consume_items"] = True
                elif t["type"] == "fluid":
                    task["fluid"] = t["id"]
                    task["amount"] = Long(t["amount"])
                elif t["type"] == "forge_energy":
                    task["value"] = Long(t["value"])
                    task["max_input"] = Long(2**31 - 1)  # per push; the default of 1,000 would cap how fast power goes in
                    lang[f"task.{task['id']}.title"] = f"Deliver {t['value']:,} FE"
                elif t["type"] == "kill":
                    task["entity"] = t["entity"]
                    task["value"] = Long(t["count"])
                elif t["type"] == "gamestage":
                    task["stage"] = t["stage"]
                    task["team_stage"] = True
                    lang[f"task.{task['id']}.title"] = next(v for k, v in STAGE_TITLES.items() if t["stage"].startswith(k))
                    task["icon"] = {"id": "alekseysprestige:island_tick" if t["stage"].startswith("prestige_island_")
                                    else "minecraft:tripwire_hook"}
                elif t["type"] == "advancement":
                    task["advancement"] = t["advancement"]
                    task["criterion"] = ""
                    lang[f"task.{task['id']}.title"] = "Form the multiblock"
                elif t["type"] == "dimension":
                    task["dimension"] = t["dimension"]
                    lang[f"task.{task['id']}.title"] = DIMENSION_TITLES[t["dimension"]]
                tasks.append(task)
            rewards = []
            auto = book.essence_reward(home_order[home], q)
            points = book.POINTS.get(q.key)
            extra = ([{"type": "essence", "amount": auto}] if auto else []) + (
                [{"type": "command", "command": "/prestige award %d %s.%s" % (points, home, q.key), "shared": True}] if points else []) + (
                [{"type": "command", "command": "/prestige award %d" % book.REPEAT_POINTS[q.key], "shared": True}] if q.key in book.REPEAT_POINTS else []) + (
                [{"type": "command", "command": "/prestige reach %s" % q.key, "shared": True, "icon": "minecraft:enchanted_book"}] if q.key in lab else [])
            numbered = [("reward", n, r) for n, r in enumerate(q.rewards + extra)] + [("sendoff", n, r) for n, r in enumerate(q.sendoff)]
            for kind, n, r in numbered:
                if r["type"] == "essence":  # each player's own, once per run
                    r = {"type": "command", "command": "/prestige essence %d %s.%s" % (r["amount"], home, q.key), "icon": "minecraft:experience_bottle"}
                rew = {"id": qid(home, q.key, kind, str(n)), "type": r["type"]}
                if r["type"] == "item":
                    rew["item"] = item_stack(check_id(r["id"]))
                    if r["count"] > 1:
                        rew["count"] = r["count"]
                elif r["type"] == "xp_levels":
                    rew["xp_levels"] = r["levels"]
                elif r["type"] == "command":
                    rew["command"] = r["command"]
                    rew["permission_level"] = 2
                    rew["silent"] = True
                    if r.get("shared"):  # once per team
                        rew["team_reward"] = True
                    rew["auto"] = "enabled"  # claimed at once so a prestige can't lose it
                    rew["icon"] = {"id": r.get("icon", "minecraft:amethyst_shard")}
                    lang[f"reward.{rew['id']}.title"] = reward_title(r)
                if q.key.startswith("isle_"):  # a gift left unclaimed is lost at the next prestige
                    rew.setdefault("auto", "enabled")
                rewards.append(rew)
            x, y = pos[q.key]
            quest = {"id": id, "tasks": tasks, "x": float(x), "y": float(y)}
            if deps:
                quest["dependencies"] = deps
            if rewards:
                quest["rewards"] = rewards
            if q.shape:
                quest["shape"] = q.shape
            if q.size:
                quest["size"] = float(q.size)
            if q.optional:
                quest["optional"] = True
            if q.repeat:
                quest["can_repeat"] = True
            if q.shadow:
                quest["hide_details_until_startable"] = True
            if q.secret:
                quest["hide_until_deps_complete"] = True
            if q.hide_lines:
                quest["hide_dependency_lines"] = True
            if q.max_dependents:
                quest["max_completable_dependents"] = q.max_dependents
            if q.any_dep:
                quest["dependency_requirement"] = "one_completed"
            if q.icon:
                quest["icon"] = {"id": check_id(q.icon)}
            out_quests.append(quest)
            lang[f"quest.{id}.title"] = q.title
            if q.subtitle:
                lang[f"quest.{id}.quest_subtitle"] = q.subtitle
            desc = q.desc
            if q.key in book.NEXT:  # point the reader on to the next chapter
                desc = "\n\n".join(filter(None, (desc, f"&6Next: {book.NEXT[q.key]}.&r")))
            if desc:
                lang[f"quest.{id}.quest_desc"] = desc.split("\n")
        chapter = {
            "default_hide_dependency_lines": False,
            "default_quest_shape": "",
            "filename": filename,
            "group": group,
            "icon": {"id": check_id(icon)},
            "id": cid,
            "order_index": place,
            "quest_links": [{"id": qid("link", filename, link), "linked_quest": qid(structure.HOME[link], link),
                             "x": pos[link][0], "y": pos[link][1], "shape": "gear", "size": 2.0}] if link else [],
            "quests": out_quests,
        }
        if images:
            chapter["images"] = images
        (OUT / f"chapters/{filename}.snbt").write_text(dump(chapter) + "\n")
        all_lang.update(lang)

    data = {
        "default_autoclaim_rewards": "disabled",
        "default_consume_items": False,
        "default_quest_shape": "circle",
        "detection_delay": 20,
        "icon": {"id": "exdeorum:crook"},
        "lock_message": "",
        "progression_mode": "linear",
        "show_lock_icons": True,
        "version": 13,
    }
    (OUT / "data.snbt").write_text(dump(data) + "\n")
    (OUT / "chapter_groups.snbt").write_text(dump({"chapter_groups": [{"id": qid("group", k)} for k, _, _ in structure.GROUPS]}) + "\n")
    for key, title, _ in structure.GROUPS:
        all_lang[f"chapter_group.{qid('group', key)}.title"] = title
    # FTB Quests 2101.1.x reads one file per language: lang/<locale>.snbt (not a lang/<locale>/ folder).
    all_lang.update(chapter_lang)
    all_lang["file.0000000000000001.title"] = "Alekseyspack: Skyblock"
    (OUT / "lang/en_us.snbt").write_text(dump(all_lang) + "\n")

    # For the server game test, which plays the story path through, tries every Proof and looks up what tasks ask for.
    code = lambda key: qid(structure.HOME[key], key)
    shown = {f: [q for q in qs if q.line == 1 and not q.optional] for f, _, _, qs in structure.SHOWN}
    parts = []
    for f in structure.STORY_PATH:
        title = next(t for g, t, _, _ in structure.SHOWN if g == f)
        proof = structure.LINKS.get(f)
        either = structure.QUESTS[proof].deps if proof and structure.QUESTS[proof].any_dep else []
        parts.append({"title": title, "quests": [code(q.key) for q in shown[f] if not q.key.startswith("choose_")],
                      "key": proof or "", "proof": code(proof) if proof else "", "either": [code(k) for k in either]})
    any_of = [{"key": q.key, "quest": code(q.key), "task": n, "items": t["ids"]}
              for _, _, _, qs in structure.SHOWN for q in qs for n, t in enumerate(q.tasks) if t.get("filter")]
    tasks = [t for _, _, _, qs in structure.SHOWN for q in qs for t in q.tasks]
    (ROOT / "scripts/gametest/quest_path.json").write_text(json.dumps({
        "quests": n_quests(), "parts": parts, "any_of": any_of, "choices": [code("choose_pardon"), code("choose_replace")],
        "items": sorted({t["id"] for t in tasks if t["type"] == "item"}),
        "advancements": sorted({t["advancement"] for t in tasks if t["type"] == "advancement"})}, indent=1) + "\n")

    if unknown:
        print("Unknown item ids:\n  " + "\n  ".join(sorted(unknown)))
        sys.exit(1)
    print(f"wrote {len(structure.SHOWN)} chapters, {n_quests()} quests to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    ids = None
    if "--ids" in sys.argv:
        ids = set(json.load(open(sys.argv[sys.argv.index("--ids") + 1])))
    build(ids)
