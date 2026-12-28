// Game tests only: server.sh copies this into the server under test. It is not part of the pack.
// Plays the story path through for a made-up team: every part must open in order and stay shut until its Proof is done.
// Each Proof is really handed in, by a fake player and with power pushed into a Task Screen.
// quest_path.json is written by scripts/gen-quests.py.
ServerEvents.loaded(event => {
  const server = event.server
  server.scheduleInTicks(100, () => {
    const path = JsonIO.read('kubejs/quest_path.json')
    const File = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')
    const UUID = Java.loadClass('java.util.UUID')
    const FakePlayers = Java.loadClass('net.neoforged.neoforge.common.util.FakePlayerFactory')
    const Capabilities = Java.loadClass('net.neoforged.neoforge.capabilities.Capabilities$EnergyStorage')
    const BlockPos = Java.loadClass('net.minecraft.core.BlockPos')
    const Summary = Java.loadClass('dev.ftb.mods.ftbquests.util.PlayerInventorySummary')
    const Direction = Java.loadClass('net.minecraft.core.Direction')

    const file = File.INSTANCE
    const quests = {}
    let count = 0
    file.getAllChapters().forEach(chapter => chapter.getQuests().forEach(quest => {
      quests[String(quest.getCodeString())] = quest
      count++
    }))
    let problems = 0
    const expect = (ok, text) => {
      if (ok) return
      problems++
      console.info('gametest quests: PROBLEM ' + text)
    }
    const id = UUID.randomUUID()
    const team = file.getOrCreateTeamData(id)
    const name = quest => String(quest.getRawTitle ? quest.getRawTitle() : quest.getCodeString())
    const force = quest => quest.getTasks().forEach(task => team.setProgress(task, task.getMaxProgress()))
    const find = code => {
      const quest = quests[String(code)]
      expect(quest, 'missing quest ' + code)
      return quest
    }
    expect(count === Number(path.quests), 'the book has ' + count + ' quests, not ' + path.quests)

    const level = server.overworld()
    const player = FakePlayers.getMinecraft(level)
    const have = {
      proof_resources_1: ['128x minecraft:iron_ingot', '64x minecraft:copper_ingot', '64x minecraft:redstone'],
      proof_machines: ['8x create:precision_mechanism', '64x create:brass_ingot'],
      proof_storage: ['toms_storage:storage_terminal'],
      proof_resources_2: ['1024x minecraft:iron_ingot', '256x minecraft:gold_ingot', '256x ae2:certus_quartz_crystal', '64x minecraft:diamond'],
      proof_gear: ['mekanism:mekasuit_bodyarmor']
    }
    // KubeJS can't declare a const twice inside an if or a loop, so these are functions of their own.
    const power = (key, quest) => {
      const pos = new BlockPos(0, 250, 0)
      level.getChunk(pos)
      level.getBlock(0, 250, 0).set('ftbquests:screen_1')
      const screen = level.getBlockEntity(pos)
      const task = quest.getTasksAsList().get(0)
      screen.setTeamId(id)
      screen.setTask(task)
      const input = level.getCapability(Capabilities.BLOCK, pos, Direction.NORTH) || level.getCapability(Capabilities.BLOCK, pos, null)
      expect(input, key + ': the Task Screen takes no power')
      if (!input) return
      const half = Number(task.getMaxProgress()) / 2
      input.receiveEnergy(half, false)
      expect(!team.isCompleted(quest), key + ' is done with half the power')
      input.receiveEnergy(half, false)
      level.getBlock(0, 250, 0).set('minecraft:air')
    }
    const handIn = (key, quest) => {
      const inventory = player.getInventory()
      inventory.clearContent()
      const goods = have[key]
      if (!goods) return power(key, quest)
      goods.forEach(text => {
        const stack = Item.of(text)
        const one = stack.copyWithCount(1)
        const size = one.getMaxStackSize()
        for (let left = stack.getCount(); left > 0; left -= size) inventory.add(one.copyWithCount(Math.min(left, size)))
      })
      // Tasks that only look read a summary of the inventory, which FTB Quests builds when a real player's inventory changes.
      Summary.build(player)
      quest.getTasksAsList().forEach(task => task.submitTask(team, player))
      if (key !== 'proof_storage' && key !== 'proof_gear') expect(inventory.isEmpty(), key + ' did not take what was handed in')
      else expect(!inventory.isEmpty(), key + ' took an item it should only look at')
    }
    // Everything a task asks for has to exist, or nobody can finish it.
    const Registries = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
    const Id = Java.loadClass('net.minecraft.resources.ResourceLocation')
    path.items.forEach(item => expect(Registries.ITEM.containsKey(Id.parse(item)), 'no such item: ' + item))
    path.advancements.forEach(advancement =>
      expect(server.getAdvancements().get(Id.parse(advancement)) !== null, 'no such advancement: ' + advancement))
    server.getAdvancements().getAllAdvancements().forEach(a => {
      if (String(a.id()).startsWith('immersiveengineering:') && String(a.id()).indexOf('recipes/') < 0) console.info('gametest quests: TEMP ' + a.id())
    })
    Registries.ITEM.keySet().forEach(key => {
      if (String(key).startsWith('immersiveengineering:') && /engineering|redstone|_rs|rs_/.test(String(key))) console.info('gametest quests: TEMP item ' + key)
    })
    // Tasks that take any of several items must know each of them.
    path.any_of.forEach(entry => {
      const task = find(entry.quest).getTasksAsList().get(entry.task)
      entry.items.forEach(item => expect(task.test(Item.of(item)), entry.key + ' does not take ' + item))
    })

    const parts = []
    path.parts.forEach(part => parts.push(part))
    parts.forEach((part, n) => {
      const codes = []
      part.quests.forEach(code => codes.push(String(code)))
      const list = codes.map(find)
      const first = parts[n + 1] ? find(parts[n + 1].quests[0]) : null
      // Quests are listed in play order. Exile branches, so a later one may be open before an earlier one is done.
      // KubeJS can't declare a const inside a while loop, so each step is a function.
      let waiting = list.slice()
      const step = () => {
        const open = waiting.filter(quest => team.canStartTasks(quest))
        if (open.length === 0) {
          expect(false, part.title + ' gets stuck at ' + waiting.map(name).join(', '))
          return false
        }
        if (first) expect(!team.canStartTasks(first), name(first) + ' opens before ' + part.title + ' is done')
        force(open[0])
        waiting = waiting.filter(quest => !team.isCompleted(quest))
        return waiting.length > 0
      }
      while (step()) {}
      if (String(part.proof) === '') return
      const proof = find(part.proof)
      const key = String(part.key)
      if (part.either.length > 0) {
        expect(!team.canStartTasks(proof), key + ' is open without a finished chain')
        force(find(part.either[part.either.length - 1]))
      }
      expect(team.canStartTasks(proof), key + ' is not open after ' + part.title)
      expect(!team.canStartTasks(first), name(first) + ' opens without ' + key)
      handIn(key, proof)
      if (!team.isCompleted(proof)) {
        expect(false, key + ' is not done after handing everything in')
        force(proof)
      }
      expect(team.canStartTasks(first), name(first) + ' stays shut after ' + key)
    })
    const pardon = find(path.choices[0])
    const replace = find(path.choices[1])
    expect(team.canStartTasks(pardon) && team.canStartTasks(replace), 'the two endings are not both open at the end')
    force(pardon)
    expect(team.isCompleted(pardon), 'the pardon can not be finished')
    expect(team.isExcludedByOtherQuestline(replace), 'the second ending stays open after the pardon')
    console.info('gametest quests: done, ' + problems + ' problems')
  })
})
