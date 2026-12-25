// Ex Deorum's porcelain buckets of water, lava and milk count as buckets of those in recipes.
// The recipes are switched to these tags in zz_any_variant.js and cobblegen.js.
// A porcelain water or milk bucket comes back empty. A porcelain lava bucket is used up (Ex Deorum).
ServerEvents.tags('item', function (event) {
  event.add('c:buckets/water', 'exdeorum:porcelain_water_bucket')
  event.add('c:buckets/lava', 'exdeorum:porcelain_lava_bucket')
  event.add('c:buckets/milk', 'exdeorum:porcelain_milk_bucket')
})
