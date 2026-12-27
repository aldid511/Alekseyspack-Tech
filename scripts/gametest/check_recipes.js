// Game tests only: server.sh copies this into the server under test. It is not part of the pack.
// Checks on the loaded recipes: the wooden cobblestone generator takes both porcelain buckets.
ServerEvents.loaded(event => {
  const ResourceLocation = Java.loadClass('net.minecraft.resources.ResourceLocation')
  const found = event.server.getRecipeManager().byKey(ResourceLocation.parse('havencobblegens:craft/wooden_cobble_gen'))
  const takes = item => found.isPresent() && found.get().value().getIngredients().toArray().some(i => i.test(Item.of(item)))
  console.info('gametest porcelain: ' + (takes('exdeorum:porcelain_water_bucket') && takes('exdeorum:porcelain_lava_bucket')))
  // The Iron Chests quest item exists and can be crafted from iron around a chest
  const chest = event.server.getRecipeManager().getRecipes().toArray().filter(r =>
    r.value().getResultItem(event.server.registryAccess()).id == 'ironchest:iron_chest')
  const craftable = chest.some(r => {
    const inputs = r.value().getIngredients().toArray()
    return inputs.some(i => i.test(Item.of('minecraft:iron_ingot'))) && inputs.some(i => i.test(Item.of('minecraft:chest')))
  })
  if (!craftable) console.error('gametest ironchest: no iron chest recipe from iron ingots and a chest')
})
