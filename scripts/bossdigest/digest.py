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


def raw(cls):
    return subprocess.run(["javap", "-c", "-p", "-constants", "-cp", f"/tmp/{classes[cls]}.jar", cls], capture_output=True, text=True).stdout
def show(pattern, methods):
    for cls in sorted(classes):
        if re.search(pattern, cls):
            lines = digest(cls, methods)
            if lines: print("==", cls); print("\n".join(lines))
show(r"goals\.(WizardAttackGoal|AlchemistAttackGoal|WarlockAttackGoal)$", r"(<init>|setDrinksPotions|setSpellQuality|drinkPotion|tick|finishDrinking\w*|doDrink\w*|handleAttackLogic|canDrink\w*)\(")
show(r"mobs\.(wizards\.\w+\.\w+Entity|goals\.DrinkPotionGoal|goals\.\w*Potion\w*)$", r"(tick|aiStep|startDrinkingPotion|finishDrinkingPotion|finishUsingItem|heal\w*|drink\w*)\(")
show(r"(PotionSwarm|AbstractSpellCastingMob)$", r"(startDrinkingPotion|finishDrinkingPotion|aiStep|customServerAiStep)\(")
show(r"ironsspellbooks\.registries\.ItemRegistry$|item\.armor\.(Plagued|Pyromancer|Archevoker)ArmorItem$|armor\.ArmorMaterial|registries\.ArmorMaterialRegistry$", r"(lambda\$\w*(PLAGUED|PYROMANCER|ARCHEVOKER)\w*|<init>|<clinit>)\(")
for cls in sorted(classes):
    if re.search(r"(The_Harbinger_Entity|Maledictus_Entity|Scylla_Entity)$", cls):
        for block in re.split(r"\n\n", raw(cls)):
            if "AttributeSupplier$Builder" in block.split("\n")[0]:
                print("== attributes", cls); print(" ".join(re.findall(r"(?:ldc\w*\s+#\d+\s*//\s*|[sb]ipush\s+|Attributes\.|[fdi]const_)(\S+(?: \d\S*)?)", block)))
    if re.search(r"config\.CMCommonConfig\$(Harbinger|Maledictus|Scylla)$", cls):
        print("== config", cls); print("\n".join(digest(cls, r"(<init>|<clinit>)\(")))
for key, z in jars.items():
    for n in z.namelist():
        if re.search(r"data/minecraft/tags/damage_type/(bypasses_armor|bypasses_shield|bypasses_cooldown|bypasses_enchantments|bypasses_resistance)\.json$", n):
            print("== tag", key, n.split("/")[-1], re.sub(r"\s+", "", z.read(n).decode()))
        if re.search(r"data/\w+/(damage_type/(\w*magic|harbinger|maledictus|scylla|\w*laser)\w*)\.json$", n) or re.search(r"data/irons_spellbooks/(entity|spawn|trial_spawner)\w*/.*(keeper|catacombs_zombie|necromancer).*json$", n):
            print("== data", n, re.sub(r"\s+", "", z.read(n).decode())[:600])
