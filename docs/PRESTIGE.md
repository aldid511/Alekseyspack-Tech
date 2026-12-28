# Prestige

Quests pay prestige points into one pool per FTB team. A prestige ends the run and opens the key shop once; then the team picks its next island at the hub's gates. The rules are in `PrestigeActions.java`.

## What a prestige does

1. The team's leader or an officer presses Prestige (P, `/prestige`, or the tribunal seal). The team must have earned at least one point in this run.
2. Every member online sees the fade and the Triumvirate's verdict, which depends on the points earned in this run (`Judgement.java`; the lines are in `en_us.json`).
3. Items, ender chest, Curios, XP, stored EMC, learned EMC items and all quest progress are wiped. Members who are offline are wiped when they next log in. Points, keys, unlocked islands, Quintessence and lab recipes ([LAB.md](LAB.md)) stay.
4. The team stands in the tribunal and the key shop opens for the leader and the officers. It survives a crash or a disconnect. Once one of them closes it, it stays closed until the next prestige.
5. One of them picks an island at a gate; each gate asks about its own island. The gate of a sold island opens once any team has bought it, and then anyone can pick that island (`isOpen` in `PrestigeActions.java` is the place to change that to gates per team). After that every gate leads the whole team there.

Dying takes a player to their bed, or to the island's starting spot without one, or to the hub between runs. Skyblock Builder would send them to an island of its own; `respawn` in `PrestigeActions.java` undoes that.

The old island is not deleted. It is thousands of blocks away.

To let everyone decide, make every member an officer in FTB Teams.

## For quests

| Need | Use |
|---|---|
| Pay points once per run | Command reward `/prestige award <points> <quest_id>`, permission level 2, silent, team reward |
| Pay points every time (repeatable turn-in) | The same without the quest id. |
| Pay hub EMC, once per player per run | Command reward `/prestige essence <amount> <quest_id>`, permission level 2, silent |
| Tell the lab a quest is done | `/prestige reach <quest key>`, team reward. `gen-quests.py` adds it for every quest in `lab.json` |
| Lock a line behind a key | A `gamestage` task with stage `prestige_key_<key id>` and `team_stage: true` |
| Know if the team has started on an island, in this run or an earlier one | The same with stage `prestige_island_<island id>` |

Quest ids are one word: letters, digits, `_`, `.`, `-`, `+`. `/prestige addxp` is left over from the old XP bar and does nothing.

## The endings

The team chooses. Both quests sit at the end of Magnum Opus and open when its last quest is done:

- **The Pardon** runs `/prestige finale returned`: the Concordance takes the team back.
- **????** runs `/prestige finale replaced`: the team replaces the Concordance. It waits for the stage `prestige_quintessence`, which the team has while one member alone holds `replace_quintessence` (`prestige_shop.json`, now 2,000,000). It is checked, not taken. Members' balances are not added together, because each member is paid the same for a quest.

The first one finished locks the other for this run. A team that is short leaves both open and prestiges: Quintessence stays, but the Magnum Opus has to be finished again. A later run can still have the other ending.

Ticking either quest asks first, saying that it counts for the whole team and locks the other ending; Cancel ticks nothing. The box on "????" can't be ticked before the Quintessence is there.

Everyone online sees the scene and wakes in the tribunal. Nothing is wiped. `/prestige epilogue` plays the scene again, for whoever missed it. The text is under `ending.alekseysprestige.*` in `en_us.json`. Later judgements open with a different line.

Either ending opens endless mode for good:

- The team gets the stages `prestige_endless` and `prestige_ending_returned` or `prestige_ending_replaced`, for `gamestage` tasks.
- Each member gets an Athanor Sigil (`alekseyspack:athanor_sigil`) once per run, also after a prestige. The recipes that make free EMC need it.

## What the shop sells

`kubejs/data/alekseysprestige/prestige_shop.json`. An island with price 0 is open from the start. A paid island shows only its `chapter` until it is bought:

```json
{"id": "ruin", "name": "Ruin", "desc": "...", "chapter": "What the Rift Left", "price": 4,
 "structure": "alekseyspack:islands/ruin", "spawn": [5, 4, 5], "yaw": 0}
```

`template` instead of `structure` uses one of the Skyblock Builder islands. Those also show on the world creation screen, so use `structure` for islands that are sold.

## Operator commands

`/prestige award <points> [quest_id]`, `/prestige finale <returned|replaced>`, `/prestige closeshop`, `/prestige reset` (points, keys, islands and count of your team), `/prestige rebuildhub`, `/testkit <tier>` ([WORLDGATES.md](WORLDGATES.md)). For the lab, see [LAB.md](LAB.md).
