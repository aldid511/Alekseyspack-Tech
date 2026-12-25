// temporary: prints every key binding as name | key | modifier | default | default modifier
ClientEvents.loggedIn(event => {
  Client.options.keyMappings.forEach(k => console.log(`KEYDUMP ${k.getName()} | ${k.saveString()} | ${k.getKeyModifier()} | ${k.getDefaultKey().getName()} | ${k.getDefaultKeyModifier()}`))
})
