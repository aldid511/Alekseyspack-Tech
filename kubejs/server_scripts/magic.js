// Theurgy (alchemy) gates and yields. Guide: docs/MAGIC.md. Plain ES5 style on purpose (KubeJS's Rhino engine).

ServerEvents.recipes(function (event) {
  function gate(output, pattern, key) {
    event.remove({ output: output })
    event.shaped(Item.of(output), pattern, key).id('alekseyspack:gate/' + output.replace(':', '/'))
  }

  // ---- Theurgy starts with Create, like the Transmutation Table ----
  gate('theurgy:calcination_oven', [' A ', 'ACA', ' A '], {
    A: 'create:andesite_alloy', C: '#c:storage_blocks/copper'
  })
  gate('theurgy:liquefaction_cauldron', ['AAA', 'ABA', 'SSS'], {
    A: 'create:andesite_alloy', B: 'minecraft:cauldron', S: '#c:stones'
  })

  // ---- Ore is doubled, not tripled or more, so Mekanism still matters ----
  event.forEachRecipe({ type: 'theurgy:liquefaction' }, function (recipe) {
    if (!String(recipe.getId()).match(/_from_(ores|raw_materials)_/)) return
    recipe.json.getAsJsonObject('result').addProperty('count', 2)
    recipe.save()
  })

  // ---- Things that have to be earned can't be rebuilt out of other things ----
  var earned = /\/(alchemical_sulfur_)?(nether_star|netherite|wither_skeleton_skull|dragon_egg|elytra)(_from_.*)?$/
  ;['theurgy:liquefaction', 'theurgy:reformation', 'theurgy:incubation'].forEach(function (type) {
    event.remove({ type: type, id: earned })
  })
})
