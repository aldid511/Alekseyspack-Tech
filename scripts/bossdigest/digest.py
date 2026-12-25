"""Temporary: pulls the numbers behind the dungeon fights out of the pinned mod jars. Never merged."""
import collections, gzip, io, re, struct, subprocess, sys, urllib.parse, urllib.request, zipfile, glob, tomllib

jars = {}
for name in ("irons-spells-n-spellbooks", "l_enders-cataclysm"):
    url = tomllib.load(open(f"mods/{name}.pw.toml", "rb"))["download"]["url"]
    urllib.request.urlretrieve(url, f"/tmp/{name}.jar")
    jars[name] = zipfile.ZipFile(f"/tmp/{name}.jar")
classes = {n[:-6].replace("/", "."): k for k, z in jars.items() for n in z.namelist() if n.endswith(".class")}

GUARDIANS = r"(Apothecarist|Pyromancer|Archevoker|IceSpider|DeadKing|DeadKingBoss|FireBoss|The_Harbinger|Maledictus|Scylla)(_?Entity)?$"
METHODS = r"(createAttributes|prepareAttributes|registerGoals|finalizeSpawn|hurt|doHurtTarget|populateDefaultEquipment\w*|DamageCap\w*|\w*Heal\w*|<clinit>|<init>|getSpellPower|getDamage\w*)\("
KEEP = re.compile(r"(?:ldc\w*|bipush|sipush)\s+(?:#\d+\s*//\s*)?(.*)|[fdil]const_(\w+)|(?:getstatic|invoke\w+)\s+#\d+,?\s*\d*\s*//\s*(?:Field|Method|InterfaceMethod)\s+(.*)")

def digest(cls, methods=METHODS):
    out = subprocess.run(["javap", "-c", "-p", "-constants", "-cp", f"/tmp/{classes[cls]}.jar", cls], capture_output=True, text=True).stdout
    method, seen, lines = None, [], []
    def flush():
        if method and seen:
            lines.append(f"  {method}: " + " ".join(seen)[:1800])
    for line in out.splitlines():
        if re.match(r"  \S", line):
            flush(); seen = []
            found = re.search(methods, line.replace(cls, "<init>"))
            method = found.group(1) if found else None
        elif method:
            m = KEEP.search(line)
            if not m: continue
            const, small, ref = m.groups()
            token = const if const is not None else small if small is not None else ref.split(":")[0].split("/")[-1]
            if not re.search(r"builder|Builder\.build|valueOf|^String |\"<init>\"", token): seen.append(token.replace("float ", "").replace("double ", ""))
    flush()
    return lines

spells = set()
for cls in sorted(classes):
    if re.search(GUARDIANS, cls.split(".")[-1]) and "entity" in cls and "$" not in cls:
        lines = digest(cls)
        if lines:
            print("==", cls); print("\n".join(lines))
            spells |= set(re.findall(r"SpellRegistry\.(\w+)", " ".join(lines)))
for field in sorted(spells):
    want = "".join(p.title() for p in field.split("_"))
    for cls in classes:
        if cls.split(".")[-1] == want:
            print("== spell", want); print("\n".join(digest(cls, r"(<init>|getDamage\w*|getSpellPower|getAoeDamage|getRadius|getSummonCount|getHealing)\(")))
for cls in sorted(classes):
    if re.search(r"(Summoned\w+|IronGolem|Vex|Keeper\w*|Citadel\w*|Cryo\w*|Necromancer\w*|Cultist|Magehunter\w*)(Entity)?$", cls.split(".")[-1]) and "entity.mobs" in cls:
        print("== mob", cls); print("\n".join(digest(cls, r"(createAttributes|prepareAttributes)\(")))

# Cataclysm's own defaults for health, damage caps and healing.
for cls in sorted(classes):
    if re.search(r"(CMConfig|CMCommonConfig|ServerConfig|CommonConfig|CMConfig\$Common)$", cls) and classes[cls] == "l_enders-cataclysm":
        out = subprocess.run(["javap", "-c", "-p", "-constants", "-cp", f"/tmp/{classes[cls]}.jar", cls], capture_output=True, text=True).stdout
        print("== config", cls)
        for m in re.finditer(r'String ([^\n]*(?i:harbinger|maledictus|scylla)[^\n]*)\n((?:.*\n){1,6})', out):
            values = re.findall(r"(?:ldc\w*\s+#\d+\s*//\s*(?:float|double|int) |[sb]ipush\s+|[fdi]const_)(\S+)", m.group(2))
            print(" ", m.group(1), values[:3])

# Who else is in each dungeon: spawners and placed entities in the structure files.
def nbt(data):
    f = io.BytesIO(data)
    def u(fmt): return struct.unpack(">" + fmt, f.read(struct.calcsize(fmt)))[0]
    def s(): return f.read(u("H")).decode("utf-8", "replace")
    def v(t):
        if t in (1,2,3,4,5,6): return u(" bhiqfd"[t])
        if t == 7: return f.read(u("i"))
        if t == 8: return s()
        if t == 9:
            et = u("b"); return [v(et) for _ in range(u("i"))]
        if t == 10:
            d = {}
            while (tt := u("b")):
                k = s(); d[k] = v(tt)
            return d
        return [u("i" if t == 11 else "q") for _ in range(u("i"))]
    t = u("b"); s(); return v(t)

def ids(node, out):
    if isinstance(node, dict):
        for k, x in node.items():
            if k in ("id", "type") and isinstance(x, str) and re.match(r"(irons_spellbooks|cataclysm|minecraft):", x): out.append(x)
            else: ids(x, out)
    elif isinstance(node, list):
        for x in node: ids(x, out)

living = re.compile(r"spawner|zombie|skeleton|spider|witch|vex|evoker|vindicator|pillager|cultist|necromancer|pyromancer|apothecarist|keeper|knight|golem|wizard|priest|cryomancer|archevoker|boss|harbinger|maledictus|scylla|draugr|revenant|prowler|clawdian|watcher|construct|stray|hunter|hermit|croco|koboleton|deepling|guardian|ravager|blaze")
for key, z in jars.items():
    for dungeon in ("mangrove_hut","pyromancer_tower","evoker_fort","ice_spider_den","catacombs","ancient_factory","frosted_prison","acropolis","citadel"):
        found = collections.Counter(); n = 0
        for name in z.namelist():
            if name.endswith(".nbt") and "structure" in name and dungeon in name:
                n += 1; node = nbt(gzip.decompress(z.read(name)))
                for e in node.get("entities", []):
                    found["entity " + e["nbt"].get("id", "?")] += 1
                for b in node.get("blocks", []):
                    if "nbt" in b:
                        got = []; ids(b["nbt"], got)
                        if any("spawner" in g for g in got) or "SpawnData" in b["nbt"] or "spawn_data" in b["nbt"]:
                            found["spawner " + " ".join(sorted(set(got)))] += 1
        if n: print(f"== structure {dungeon} ({n} files)", dict((k, c) for k, c in found.items() if living.search(k.split(':',1)[-1])))
