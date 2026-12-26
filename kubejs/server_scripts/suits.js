// The MekaSuit and the Wyvern and Draconic chestpieces cost more, because all of them can take on the Chaos Guardian.
// Materials only, no Worldsalt: one of them is needed on the way to the finale. See docs/BOSSES.md.
// Plain ES5 style on purpose (KubeJS's Rhino engine).
ServerEvents.recipes(function (event) {
  // MekaSuit: refined obsidian blocks instead of two HDPE sheets, and an elite induction cell instead of a basic one.
  var pieces = { helmet: 'helmet', bodyarmor: 'chestplate', pants: 'leggings', boots: 'boots' }
  Object.keys(pieces).forEach(function (piece) {
    event.remove({ output: 'mekanism:mekasuit_' + piece })
    event.shaped('mekanism:mekasuit_' + piece, ['OCO', 'P#P', 'AEA'], {
      O: 'mekanism:block_refined_obsidian', C: '#c:circuits/ultimate', P: 'mekanism:hdpe_sheet',
      '#': 'minecraft:netherite_' + pieces[piece], A: '#c:pellets/polonium', E: 'mekanism:elite_induction_cell'
    }).id('alekseyspack:suits/mekasuit_' + piece)
  })

  function fusion(output, level, energy, catalyst, ingredients) {
    event.remove({ output: output })
    event.custom({
      type: 'draconicevolution:fusion_crafting', techLevel: level, totalEnergy: energy, catalyst: { item: catalyst },
      ingredients: ingredients.map(function (i) {
        return { consume: true, ingredient: i.charAt(0) === '#' ? { tag: i.substring(1) } : { item: i } }
      }),
      result: { count: 1, id: output }
    }).id('alekseyspack:suits/' + output.split(':')[1])
  }

  // Wyvern: a Wyvern Core and draconium blocks, on a netherite chestplate instead of a diamond one.
  fusion('draconicevolution:wyvern_chestpiece', 'wyvern', 8000000, 'minecraft:netherite_chestplate', [
    'draconicevolution:wyvern_core', 'draconicevolution:draconium_block', 'draconicevolution:draconium_block',
    'draconicevolution:basic_relay_crystal', 'draconicevolution:wyvern_energy_core', 'draconicevolution:basic_relay_crystal'
  ])
  // Draconic: a Draconic Core and blocks of awakened draconium.
  fusion('draconicevolution:draconic_chestpiece', 'draconic', 32000000, 'draconicevolution:wyvern_chestpiece', [
    '#c:ingots/netherite', 'draconicevolution:awakened_core', '#c:ingots/netherite',
    'draconicevolution:awakened_draconium_block', 'draconicevolution:awakened_draconium_block',
    '#c:ingots/netherite', 'draconicevolution:draconic_energy_core', '#c:ingots/netherite'
  ])
})
