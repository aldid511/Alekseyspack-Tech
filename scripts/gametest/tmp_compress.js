// temporary: what the compress keys send to the server, with the player's inventory, a chest and a crafting table
let CtMsg = Java.loadClass('net.blay09.mods.craftingtweaks.network.CompressMessage')
let CtType = Java.loadClass('net.blay09.mods.craftingtweaks.CompressType')
PlayerEvents.loggedIn(event => {
  const { player, server } = event
  server.scheduleInTicks(450, () => {
    try {
      let name = player.username
      let close = () => { try { player.closeMenu() } catch (e) { console.log(`CT note close ${e}`) } }
      let cmd = c => server.runCommandSilent(c)
      let items = () => {
        let out = []
        for (let i = 0; i < 36; i++) { let s = player.inventory.getItem(i); if (!s.isEmpty()) out.push(`${s.count}x${s.id}${s.componentsPatch.isEmpty() ? '' : '(marked)'}`) }
        return out.join(' ')
      }
      let slotOf = id => { let m = player.containerMenu; for (let i = 0; i < m.slots.size(); i++) { let s = m.getSlot(i); if (s.container == player.inventory && s.getItem().id == id) return i } return -1 }
      let send = (type, id) => { let i = slotOf(id); if (i >= 0) CtMsg.handle(player, new CtMsg(i, type)) }
      for (let where of ['inventory', 'chest', 'crafting_table']) {
        close()
        if (where != 'inventory') {
          cmd(`execute at ${name} run setblock ~ ~2 ~ minecraft:${where}`)
          let pos = player.blockPosition().above(2)
          player.openMenu(player.level.getBlockState(pos).getMenuProvider(player.level, pos))
        }
        for (let key of ['COMPRESS_ONE', 'COMPRESS_STACK', 'COMPRESS_ALL']) {
          for (let id of ['minecraft:iron_ingot', 'minecraft:gold_nugget', 'minecraft:oak_planks', 'minecraft:string', 'create:zinc_ingot', 'mekanism:ingot_steel', 'marked', 'exdeorum:stone_pebble', 'exdeorum:iron_ore_chunk']) {
            try {
            cmd(`clear ${name}`)
            let item = id == 'marked' ? 'minecraft:copper_ingot[alekseysprestige:made_in_lab={}]' : id
            let real = id == 'marked' ? 'minecraft:copper_ingot' : id
            cmd(`item replace entity ${name} inventory.0 with ${item} 18`)
            let before = items()
            send(CtType[key], real)
            console.log(`CT ${where} ${key} ${id} | ${player.containerMenu.getClass().getSimpleName()} | ${before} -> ${items()}`)
            } catch (e) { console.log(`CT error ${where} ${key} ${id} ${e}`) }
          }
        }
        cmd(`clear ${name}`)
        cmd(`item replace entity ${name} inventory.0 with minecraft:iron_block 2`)
        send(CtType.DECOMPRESS_STACK, 'minecraft:iron_block')
        console.log(`CT ${where} DECOMPRESS_STACK iron_block | ${items()}`)
      }
      close()
    } catch (e) { console.log(`CT error ${e}`) }
  })
})
