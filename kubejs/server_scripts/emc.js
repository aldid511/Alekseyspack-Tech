// ProjectE (EMC) gates. Which items have no EMC value lives in config/ProjectE/custom_emc.json.
// Full list and reasons: docs/EMC.md. ES5 style on purpose (KubeJS's Rhino engine).

ServerEvents.recipes(function (event) {
  function replace(output, pattern, key, id) {
    return event.shaped(Item.of(output), pattern, key).id('alekseyspack:emc/' + id)
  }

  // ---- EMC arrives with Create: the Table needs this stone ----
  event.remove({ id: 'projecte:philosophers_stone' })
  event.remove({ id: 'projecte:philosophers_stone_alt' })
  replace('projecte:philosophers_stone', ['ARA', 'GDG', 'ARA'], {
    A: 'create:andesite_alloy', R: '#c:dusts/redstone', G: '#c:dusts/glowstone', D: '#c:gems/diamond'
  }, 'philosophers_stone')

  // ---- Dark Matter (and all the matter gear made from it) waits until after AE2 ----
  // By id, so Dark Matter Blocks can still be unpacked.
  event.remove({ id: 'projecte:dark_matter' })
  replace('projecte:dark_matter', ['FPF', 'FBF', 'FCF'], {
    F: 'projecte:aeternalis_fuel', B: '#c:storage_blocks/diamond',
    P: 'ae2:engineering_processor', C: 'draconicevolution:draconium_core'
  }, 'dark_matter')

  // ---- Red Matter, the strongest matter tier, takes a created world ----
  event.remove({ id: 'projecte:red_matter' })
  event.remove({ id: 'projecte:red_matter_alt' })
  replace('projecte:red_matter', ['AWA', 'DDD', 'AAA'], {
    A: 'projecte:aeternalis_fuel', D: 'projecte:dark_matter', W: 'alekseyspack:worldsalt'
  }, 'red_matter')

  // ---- Alchemical Bags would carry items through a prestige ----
  event.remove({ output: /^projecte:[a-z_]+_alchemical_bag$/ })

  // ---- Endless mode: opens after the finale ----
  event.shapeless('alekseyspack:athanor_sigil', ['powah:energy_cell_creative', 'minecraft:nether_star'])
    .keepIngredient('powah:energy_cell_creative')
    .id('alekseyspack:emc/athanor_sigil')

  // Energy Collectors are the only source of free EMC. MK2 and MK3 are built from MK1.
  event.remove({ output: 'projecte:collector_mk1' })
  replace('projecte:collector_mk1', ['GTG', 'GSG', 'GFG'], {
    G: 'minecraft:glowstone', T: '#c:glass_blocks', S: 'alekseyspack:athanor_sigil', F: 'minecraft:furnace'
  }, 'collector_mk1').keepIngredient('alekseyspack:athanor_sigil')

  // The Tome of Knowledge teaches every item at once, past every gate.
  event.remove({ output: 'projecte:tome' })
  replace('projecte:tome', ['HSL', 'KBK', 'LMH'], {
    H: 'projecte:high_covalence_dust', M: 'projecte:medium_covalence_dust', L: 'projecte:low_covalence_dust',
    K: 'projecte:klein_star_omega', B: 'minecraft:book', S: 'alekseyspack:athanor_sigil'
  }, 'tome').keepIngredient('alekseyspack:athanor_sigil')
})
