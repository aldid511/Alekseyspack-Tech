// Haven Cobble Generators: the faster tiers also need a part from the pack's ladder (see progression.js).
// Wooden, stone and iron (one cobblestone every 5, 4 and 3 seconds) keep the mod's recipes.
// Plain ES5 style on purpose (see progression.js).

ServerEvents.recipes(function (event) {
  var W = 'minecraft:water_bucket'
  var L = 'minecraft:lava_bucket'

  // Each generator has an upgrade item that turns the tier below into it in place, so both need the same part.
  function gate(tier, below, upgrade, material, part) {
    var block = 'havencobblegens:' + tier + '_cobble_gen'
    var item = 'havencobblegens:cobble_gen_upgrade_' + upgrade
    event.remove({ id: 'havencobblegens:craft/' + tier + '_cobble_gen' })
    event.shaped(block, ['IPI', 'WCL', 'III'], {
      I: material, P: part, C: 'havencobblegens:' + below + '_cobble_gen', W: W, L: L
    }).id('alekseyspack:gate/havencobblegens/' + tier + '_cobble_gen')
    event.remove({ id: 'havencobblegens:craft/cobble_gen_upgrade_' + upgrade })
    event.shaped(item, ['IPI', 'WCL', 'III'], {
      I: material, P: part, C: 'minecraft:glass', W: W, L: L
    }).id('alekseyspack:gate/havencobblegens/cobble_gen_upgrade_' + upgrade)
  }

  gate('gold', 'iron', 'iron', 'minecraft:gold_ingot', 'create:andesite_alloy') // 1 per 2 s, Create
  gate('diamond', 'gold', 'gold', 'minecraft:diamond', 'immersiveengineering:plate_steel') // 1 per s, IE
  gate('emerald', 'diamond', 'diamond', 'minecraft:emerald', 'mekanism:basic_control_circuit') // 2 per s, Mekanism
  gate('netherite', 'emerald', 'emerald', 'minecraft:netherite_ingot', 'ae2:engineering_processor') // 4 per s, AE2

  // The creative tier makes 40 a second, and its upgrade leads to it.
  event.remove({ id: 'havencobblegens:craft/creative_cobble_gen' })
  event.remove({ id: 'havencobblegens:craft/cobble_gen_upgrade_netherite' })
})

// The mod adds a villager job that buys 16 stone for an emerald, which would turn cobblestone into EMC.
// Without its job site no villager can take it up.
ServerEvents.tags('point_of_interest_type', function (event) {
  event.remove('minecraft:acquirable_job_site', 'havencobblegens:cobblemaster_poi')
})
