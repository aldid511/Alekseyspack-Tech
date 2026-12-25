// Temporary probe: lists bucket recipes and porcelain bucket facts. Never merged.
ServerEvents.recipes(function (event) {
  event.forEachRecipe({}, function (r) {
    var j = String(r.json.toString())
    if (/(water|lava|milk)_bucket|buckets\/|"minecraft:bucket"/.test(j)) console.info('PROBE recipe ' + r.getId() + ' ' + j)
  })
})
ServerEvents.loaded(function () {
  var ids = ['exdeorum:porcelain_bucket', 'exdeorum:porcelain_water_bucket', 'exdeorum:porcelain_lava_bucket', 'exdeorum:porcelain_milk_bucket', 'exdeorum:porcelain_witch_water_bucket', 'minecraft:water_bucket', 'minecraft:lava_bucket', 'minecraft:milk_bucket']
  ids.forEach(function (id) {
    var s = Item.of(id)
    console.info('PROBE item ' + id + ' empty=' + s.isEmpty() + ' remainder=' + (s.isEmpty() ? '' : s.getCraftingRemainingItem()))
  })
  ;['c:buckets', 'c:buckets/water', 'c:buckets/lava', 'c:buckets/milk', 'c:buckets/empty'].forEach(function (t) {
    console.info('PROBE tag ' + t + ' ' + Ingredient.of('#' + t).itemIds)
  })
})
