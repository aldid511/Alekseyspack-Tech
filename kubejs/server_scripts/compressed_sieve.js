// A compressed block is 9 blocks, so it gets 9 sifts. Ex Deorum ships 7, and the pack's
// own recipes (scripts/gen-sieve.py) copy that. Delete this file to go back to 7.
// Plain ES5 style on purpose (see progression.js).

ServerEvents.recipes(function (event) {
  var type = 'exdeorum:compressed_sieve'
  var changed = []

  event.forEachRecipe({ type: type }, function (recipe) {
    var json = JSON.parse(String(recipe.json))
    var amount = json.result_amount
    if (!amount || !amount.n || amount.n % 7 !== 0) return
    amount.n = amount.n / 7 * 9
    changed.push({ id: String(recipe.getOrCreateId()), json: json })
  })

  changed.forEach(function (r) {
    event.remove({ id: r.id })
    event.custom(r.json).id(r.id)
  })
  console.info('Compressed sieve recipes moved to 9 sifts: ' + changed.length)
})
