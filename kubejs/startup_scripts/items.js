// Pack items. ES5 style on purpose (KubeJS's Rhino engine).
StartupEvents.registry('item', function (event) {
  // The key to endless mode: crafted from the finale's Creative Energy Cell (kubejs/server_scripts/emc.js).
  event.create('alekseyspack:athanor_sigil')
    .displayName('Athanor Sigil')
    .maxStackSize(1)
    .texture('alekseyspack:item/athanor_sigil')
})
