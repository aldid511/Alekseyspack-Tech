#!/usr/bin/env python3
"""The pack's own sieve drops. Run after editing DROPS.

Writes a normal and a compressed sieve recipe for every row, the way Ex Deorum
does its own: same mesh, same chance, seven rolls for a compressed block.
"""
import json
import pathlib
import shutil

OUT = pathlib.Path(__file__).resolve().parent.parent / "kubejs/data/alekseyspack/recipe"
ED = "exdeorum"
COMPRESSED_ROLLS = 7

# (input block, result, file suffix, {mesh: chance})
DROPS = [
    ("minecraft:dirt", "mysticalagriculture:inferium_essence", "inferium",
     {"string": .02, "flint": .03, "iron": .04, "golden": .05, "diamond": .06, "netherite": .08}),
    ("minecraft:gravel", "mysticalagriculture:prosperity_shard", "prosperity",
     {"iron": .04, "golden": .06, "diamond": .08, "netherite": .10}),
    (f"{ED}:crushed_netherrack", "rftoolsbase:dimensionalshard", "dimensional_shard",
     {"diamond": .03, "netherite": .04}),
    (f"{ED}:crushed_end_stone", "rftoolsbase:dimensionalshard", "dimensional_shard",
     {"diamond": .06, "netherite": .08}),
]

for folder in ("sieve", "compressed_sieve"):
    shutil.rmtree(OUT / folder, ignore_errors=True)
    (OUT / folder).mkdir(parents=True)
    compressed = folder == "compressed_sieve"
    for block, result, suffix, meshes in DROPS:
        name = block.split(":")[1]
        for mesh, chance in meshes.items():
            recipe = {
                "type": f"{ED}:{folder}",
                "ingredient": {"tag": f"{ED}:compressed/{name}"} if compressed else {"item": block},
                "mesh": {"item": f"{ED}:{mesh}_mesh"},
                "result": {"count": 1, "id": result},
                "result_amount": {"type": "minecraft:binomial",
                                  "n": float(COMPRESSED_ROLLS if compressed else 1), "p": chance},
            }
            path = OUT / folder / f"{name}_{mesh}_{suffix}.json"
            path.write_text(json.dumps(recipe, indent=2) + "\n")
