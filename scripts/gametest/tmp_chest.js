// temporary: compress and decompress with a chest open, the way the key press reaches the server
PlayerEvents.loggedIn(event => {
  const { player, server } = event
  server.scheduleInTicks(450, () => {
    try {
      const Msg = Java.loadClass('net.blay09.mods.craftingtweaks.network.CompressMessage')
      const Type = Java.loadClass('net.blay09.mods.craftingtweaks.CompressType')
      const name = player.username
      server.runCommandSilent(`execute at ${name} run setblock ~ ~2 ~ minecraft:chest{Items:[{Slot:0b,id:"minecraft:gold_ingot",count:9}]}`)
      server.runCommandSilent(`clear ${name}`)
      server.runCommandSilent(`item replace entity ${name} inventory.0 with minecraft:iron_ingot 18`)
      const pos = player.blockPosition().above(2)
      const level = player.level
      player.openMenu(level.getBlockState(pos).getMenuProvider(level, pos))
      const menu = player.containerMenu
      const find = id => { for (let i = 0; i < menu.slots.size(); i++) if (menu.getSlot(i).getItem().id == id) return i; return -1 }
      const dump = what => {
        let out = []
        for (let i = 0; i < menu.slots.size(); i++) { let s = menu.getSlot(i).getItem(); if (!s.isEmpty()) out.push(`${i}:${s.count}x${s.id}`) }
        console.log(`CHEST ${what} | ${menu.getClass().getSimpleName()} | ${out.join(' ')}`)
      }
      dump('start')
      Msg.handle(player, new Msg(find('minecraft:iron_ingot'), Type.COMPRESS_STACK)); dump('compress iron in inventory')
      Msg.handle(player, new Msg(find('minecraft:iron_block'), Type.DECOMPRESS_STACK)); dump('decompress iron in inventory')
      Msg.handle(player, new Msg(find('minecraft:gold_ingot'), Type.COMPRESS_STACK)); dump('compress gold in chest')
      player.closeContainer()
    } catch (e) { console.log(`CHEST error ${e}`) }
  })
})
