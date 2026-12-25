// Game tests only: client.sh copies this into the game under test. It is not part of the pack.
// It sends the player to the hub, then says in chat where they are and, later, that the game still runs.
PlayerEvents.loggedIn(event => {
  const { player, server } = event
  // After the debug world's own setup, and time to draw on a machine without a graphics card.
  server.scheduleInTicks(600, () => {
    // The debug world may leave the player in a dungeon, where /hub is refused, so they step out first.
    server.runCommandSilent(`gamemode creative ${player.username}`)
    server.runCommandSilent(`execute in minecraft:overworld run tp ${player.username} 0 200 0`)
    server.scheduleInTicks(40, () => player.runCommandSilent('hub'))
    server.scheduleInTicks(440, () => {
      // The hub is around 0 131 -19933.
      const there = Math.abs(player.x) < 150 && Math.abs(player.z + 19933) < 150
      server.tell(`gametest hub: ${there} at ${Math.round(player.x)} ${Math.round(player.y)} ${Math.round(player.z)}`)
      server.scheduleInTicks(400, () => server.tell('gametest end'))
    })
  })
})
