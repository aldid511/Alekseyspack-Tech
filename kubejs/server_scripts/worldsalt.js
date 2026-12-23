// Worldsalt: one for every 5 minutes a player spends in a created world (RFTools Dimensions).
// ES5 style on purpose (KubeJS's Rhino engine).
PlayerEvents.tick(function (event) {
  var player = event.player
  if (player.level.isClientSide() || player.tickCount % 100 !== 0) return
  if (player.isSpectator() || !String(player.level.dimension).startsWith('rftoolsdim:')) return

  var SECONDS_PER_SALT = 300
  var seconds = player.persistentData.getInt('worldsalt_seconds') + 5
  if (seconds >= SECONDS_PER_SALT) {
    seconds -= SECONDS_PER_SALT
    player.give('alekseyspack:worldsalt')
    player.setStatusMessage('Worldsalt has settled on you.')
  }
  player.persistentData.putInt('worldsalt_seconds', seconds)
})
