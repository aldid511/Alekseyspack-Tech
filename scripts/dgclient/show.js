// Throwaway, never merged.
PlayerEvents.loggedIn(event => {
  const { player, server } = event
  const run = c => server.runCommandSilent(c)
  let t = 400
  const at = (wait, f) => { t += wait; server.scheduleInTicks(t, () => { try { f() } catch (e) { server.tell('dg error ' + e) } }) }
  const shot = name => at(60, () => server.tell('dgshot ' + name))
  const X = 2000, Y = 200, Z = 2000
  at(0, () => { server.tell('dgkey F1'); run('gamemode creative @a'); run('gamerule doDaylightCycle false'); run('gamerule doMobSpawning false'); run('time set 6000'); run(`tp @a ${X} ${Y} ${Z + 9} 180 8`) })
  at(100, () => {
    run(`fill ${X - 14} ${Y - 1} ${Z - 6} ${X + 14} ${Y - 1} ${Z + 12} minecraft:polished_blackstone_bricks`)
    run(`tp @a ${X} ${Y} ${Z + 9} 180 8`)
    ;[1, 2, 3, 4, 5, 6, 7, 8, 9].forEach(i => run(`setblock ${X + (i - 5) * 3} ${Y} ${Z} alekseysprestige:dungeon_worldgate_${i}[facing=south]`))
  })
  at(100, () => {}); shot('gates-day')
  at(40, () => { run('time set 18000'); run(`tp @a ${X - 6} ${Y} ${Z + 4} 160 12`) }); at(60, () => {}); shot('gates-night')
  at(20, () => { run(`tp @a ${X - 12} ${Y} ${Z + 2.6} 180 25`) }); at(40, () => {}); shot('gate-close')
  at(20, () => { run('give @a alekseysprestige:hub_recall'); player.runCommandSilent('ftbquests open_book 1FD4041F4511584D') }); at(60, () => {}); shot('quests')
  at(20, () => server.tell('dgkey Escape'))
  const visit = i => {
    at(60, () => run(`execute in minecraft:overworld run tp @a ${X + (i - 5) * 3 + 0.5} ${Y + 0.4} ${Z + 0.5} 180 0`))
    at(260, () => server.tell(`dg tier ${i} at ${player.level.dimension} ${Math.round(player.x)} ${Math.round(player.y)} ${Math.round(player.z)}`))
    shot('dungeon-' + i)
  }
  ;[1, 2, 3, 4, 5, 6, 7, 8, 9].forEach(visit)
  at(40, () => { run('time set 18000'); run(`execute in minecraft:overworld run tp @a ${X} ${Y} ${Z + 7} 180 8`); server.tell('dgkey F5') })
  at(80, () => { run('item replace entity @a weapon.mainhand with alekseysprestige:hub_recall'); server.tell('dgkey F5') })
  at(40, () => player.mainHandItem.use(player.level, player, 'main_hand'))
  at(12, () => server.tell('dgshot recall-1')); at(24, () => server.tell('dgshot recall-2')); at(25, () => server.tell('dgshot recall-3'))
  at(80, () => server.tell('dgshot recall-hub'))
  at(60, () => server.tell('dg end'))
})
