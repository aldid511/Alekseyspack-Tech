// Game tests only: server.sh copies this into the server under test. It is not part of the pack.
// Checks on the loaded recipes: the wooden cobblestone generator takes both porcelain buckets.
ServerEvents.loaded(event => {
  const ResourceLocation = Java.loadClass('net.minecraft.resources.ResourceLocation')
  const found = event.server.getRecipeManager().byKey(ResourceLocation.parse('havencobblegens:craft/wooden_cobble_gen'))
  const takes = item => found.isPresent() && found.get().value().getIngredients().toArray().some(i => i.test(Item.of(item)))
  console.info('gametest porcelain: ' + (takes('exdeorum:porcelain_water_bucket') && takes('exdeorum:porcelain_lava_bucket')))
})
