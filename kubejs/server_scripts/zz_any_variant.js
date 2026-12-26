// Crafting recipes that ask for one exact log, plank or stone take any type.
// Only crafting table recipes, and only where the ingredient is that single item. A recipe whose
// result belongs to the same family (oak stairs, stone slabs, compressed cobblestone) is left alone.
// The file name starts with zz so it runs after the recipe gates.
ServerEvents.recipes(event => {
  const swaps = {
    'minecraft:oak_log': { tag: 'minecraft:logs', family: 'oak' },
    'minecraft:oak_planks': { tag: 'minecraft:planks', family: 'oak' },
    'minecraft:oak_slab': { tag: 'minecraft:wooden_slabs', family: 'oak' },
    'minecraft:cobblestone': { tag: 'c:cobblestones', family: 'cobblestone' },
    'minecraft:stone': { tag: 'c:stones', family: 'stone' }
  }
  // Filled buckets: porcelain ones work too (see buckets.js). These also apply to the machine
  // recipes below. Recipes that hand back a fixed iron bucket are of other types, so none is free.
  const buckets = {
    'minecraft:water_bucket': 'c:buckets/water',
    'minecraft:lava_bucket': 'c:buckets/lava',
    'minecraft:milk_bucket': 'c:buckets/milk'
  }
  const changed = []

  // Not a for loop: KubeJS's Rhino refuses a const in a loop body on the second pass.
  const types = ['minecraft:crafting_shaped', 'minecraft:crafting_shapeless', 'mcjtylib:copy_components', 'mysticalagriculture:infusion']
  types.forEach(type => {
    const crafting = type.startsWith('minecraft:')
    event.forEachRecipe({ type: type }, recipe => {
      const id = String(recipe.getId())
      if (id.startsWith('alekseyspack:')) return
      const json = JSON.parse(recipe.json.toString())
      if (!json.result && crafting) return
      const result = String((json.result && (json.result.id || json.result.item)) || '').split(':').pop()
      let touched = false
      const swap = ingredient => {
        // Lists of choices and tags are left as they are.
        if (ingredient && buckets[ingredient.item]) {
          touched = true
          return { tag: buckets[ingredient.item] }
        }
        const found = crafting && ingredient && ingredient.item && swaps[ingredient.item]
        if (!found || new RegExp('(^|_)' + found.family + '(_|$)').test(result)) return ingredient
        touched = true
        return { tag: found.tag }
      }
      if (json.key) Object.keys(json.key).forEach(k => { json.key[k] = swap(json.key[k]) })
      if (json.ingredients) json.ingredients = json.ingredients.map(swap)
      if (json.input) json.input = swap(json.input)
      if (touched) changed.push({ id: id, json: json })
    })
  })

  changed.forEach(r => {
    event.remove({ id: r.id })
    event.custom(r.json).id(r.id)
  })
  console.info('Any variant: ' + changed.length + ' recipes now take any log, plank, stone or bucket')
})
