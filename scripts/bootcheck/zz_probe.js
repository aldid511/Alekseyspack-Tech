// Test runs only: writes the recipes the server really loaded to kubejs/probe/recipes.json.
ServerEvents.loaded(function (event) {
  var server = event.server
  var R = Java.loadClass('net.minecraft.world.item.crafting.Recipe')
  var ops = server.registryAccess().createSerializationContext(Java.loadClass('com.mojang.serialization.JsonOps').INSTANCE)
  var out = {}; var it = server.getRecipeManager().getRecipes().iterator()
  while (it.hasNext()) {
    var h = it.next()
    try { out[String(h.id())] = String(R.CODEC.encodeStart(ops, h.value()).result().orElse('unencodable')) }
    catch (e) { out[String(h.id())] = 'error ' + e }
  }
  JsonIO.write('kubejs/probe/recipes.json', out)
  console.info('PROBE recipes written')
})
