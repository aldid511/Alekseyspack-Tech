// temporary: try both keys on every item there is, and log each one that changes
let CtMsg = Java.loadClass('net.blay09.mods.craftingtweaks.network.CompressMessage')
let CtType = Java.loadClass('net.blay09.mods.craftingtweaks.CompressType')
let CtItems = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries').ITEM
PlayerEvents.loggedIn(event => {
  const { player, server } = event
  server.scheduleInTicks(450, () => {
    try {
      let ids = []
      CtItems.keySet().forEach(k => ids.push(`${k}`))
      let items = () => {
        let out = []
        for (let i = 0; i < 36; i++) { let s = player.inventory.getItem(i); if (!s.isEmpty()) out.push(`${s.count}x${s.id}`) }
        return out.join(' ')
      }
      let changed = [0, 0]
      let failed = 0
      for (let id of ids) {
        for (let test of [[0, 'COMPRESS_STACK', 9], [1, 'DECOMPRESS_STACK', 1]]) {
          try {
            player.inventory.clearContent()
            player.inventory.setItem(9, Item.of(id, test[2]))
            let before = items()
            CtMsg.handle(player, new CtMsg(9, CtType[test[1]]))
            let after = items()
            if (before != after) { changed[test[0]]++; console.log(`CT ${test[1]} ${before} -> ${after}`) }
          } catch (e) { if (failed++ < 10) console.log(`CT error ${id} ${e}`) }
        }
      }
      player.inventory.clearContent()
      console.log(`CT done ${ids.length} items, compressed ${changed[0]}, decompressed ${changed[1]}, failed ${failed}`)
    } catch (e) { console.log(`CT error ${e}`) }
  })
})
