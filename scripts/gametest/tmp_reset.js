// temporary: what the Controls screen's Reset button does (Controlling calls KeyMapping.setToDefault)
ClientEvents.loggedIn(event => {
  Client.options.keyMappings.forEach(k => {
    if (!`${k.getName()}`.includes('craftingtweaks')) return
    let before = `${k.saveString()} ${k.getKeyModifier()}`
    k.setToDefault()
    console.log(`RESET ${k.getName()} | before ${before} | after ${k.saveString()} ${k.getKeyModifier()}`)
  })
  Client.options.save()
})
