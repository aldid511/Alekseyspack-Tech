# Late-game recipes

## Worldsalt and the Worldheart

- **Worldsalt** (`alekseyspack:worldsalt`): a player gets one for every 5 minutes spent in a created world (RFTools Dimensions). Nothing else makes it, and it has no EMC value. Standing still counts.
- **Worldheart** (`alekseyspack:worldheart`): 8 Worldsalt around a nether star.

| Recipe | Needs | Time in created worlds, per player |
|---|---|---|
| Creative Energy Cell | 4 Worldhearts (the awakened draconium blocks drop from 24 to 20) | about 2 hours 40 minutes |
| Red Matter | 1 Worldsalt each | 5 minutes each |

The time is shared out across the team: two players gather twice as fast. To tune it, change `SECONDS_PER_SALT` in `kubejs/server_scripts/worldsalt.js`.
