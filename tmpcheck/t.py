import json,zipfile,glob,re,collections
T="""ae2:logic_processor_press ae2:calculation_processor_press ae2:engineering_processor_press ae2:silicon_press ae2:name_press ae2:certus_quartz_crystal ae2:charged_certus_quartz_crystal ae2:certus_quartz_dust ae2:sky_stone_block ae2:sky_dust ae2:silicon ae2:fluix_crystal
mekanism:ingot_osmium mekanism:raw_osmium exdeorum:osmium_ore_chunk create:zinc_ingot create:raw_zinc exdeorum:zinc_ore_chunk mekanism:ingot_tin exdeorum:tin_ore_chunk mekanism:ingot_lead exdeorum:lead_ore_chunk mekanism:ingot_uranium exdeorum:uranium_ore_chunk immersiveengineering:ingot_nickel exdeorum:nickel_ore_chunk immersiveengineering:ingot_silver exdeorum:silver_ore_chunk immersiveengineering:ingot_aluminum exdeorum:aluminum_ore_chunk immersiveengineering:raw_silver immersiveengineering:raw_nickel
minecraft:coal minecraft:lapis_lazuli minecraft:redstone minecraft:diamond minecraft:emerald minecraft:quartz minecraft:glowstone_dust minecraft:blaze_rod minecraft:blaze_powder minecraft:ender_pearl minecraft:obsidian minecraft:netherite_scrap minecraft:ancient_debris minecraft:wither_skeleton_skull minecraft:nether_star minecraft:ghast_tear minecraft:slime_ball
mekanism:fluorite_gem draconicevolution:draconium_dust draconicevolution:draconium_ingot powah:uraninite powah:uraninite_raw minecraft:amethyst_shard minecraft:prismarine_crystals""".split()
S=set(T); out=collections.defaultdict(set); uses=[]
def res(o,key=''):
    if isinstance(o,dict):
        for k,v in o.items():
            r= key or (k if re.search('result|output|drops|item_stack',k) else '')
            if r and k in('id','item') and isinstance(v,str): yield v
            elif r and isinstance(v,str): yield v
            yield from res(v,r)
    elif isinstance(o,list):
        for v in o:
            if isinstance(v,str) and key: yield v
            yield from res(v,key)
def scan(n,raw,jar):
    try:o=json.loads(raw)
    except Exception:return
    outs=set(res(o))
    for r in outs:
        if r in S: out[r].add(o.get('type','loot').split(':')[-1]+' '+n)
    if '/recipe/' in n and not any(x.startswith('mysticalag') for x in outs) and not n.startswith('data/mysticalag'):
        t=json.dumps({k:v for k,v in o.items() if 'condition' not in k})
        if 'mysticalag' in t: uses.append(n)
def walk(z,jar,d=0):
    for n in z.namelist():
        if n.endswith('.jar') and d<2:
            import io; walk(zipfile.ZipFile(io.BytesIO(z.read(n))),jar,d+1)
        elif n.endswith('.json') and n.startswith('data/') and re.search('/(recipe|loot_table|productivebees)/',n): scan(n,z.read(n),jar)
for j in glob.glob('/tmp/j/*.jar'):
    try: walk(zipfile.ZipFile(j),j)
    except Exception as e: print('ERR',j,e)
for t in T:
    v=[x.replace('data/','').replace('.json','').replace('recipe/','') for x in sorted(out[t])]
    print(t,len(v),'|',' ; '.join(v[:14]))
print('NONMA RECIPES USING MA',len(uses)); print('\n'.join(uses[:60]))
