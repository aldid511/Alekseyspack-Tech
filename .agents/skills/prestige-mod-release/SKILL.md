---
name: prestige-mod-release
description: >-
  Use this skill when modifying, compiling, or releasing the custom NeoForge
  Java 21 mod Aleksey's Prestige in custom-mods/alekseysprestige/.
---

# Aleksey's Prestige Mod Development & Release

`custom-mods/alekseysprestige/` is a Java 21 NeoForge `21.1.268` mod (`dev.aleksey.prestige`) providing team-shared prestige points paid by quests, the prestige itself (cutscene, wipe, quest reset), the key shop, and the hub with its gates. Read `docs/PRESTIGE.md` first.

## Steps

1. **Edit source files** under `custom-mods/alekseysprestige/src/main/`.
2. **Compile on GitHub:** push to a work branch and wait for "Build custom mods" to pass. The pull request then has to pass "Game tests", which start a server and the real game (AGENTS.md, section 4).
3. **Version bumping rule (conflict prevention):**
   - If working as a parallel `/swarm` worker, **do not** bump `mod_version` in `custom-mods/alekseysprestige/gradle.properties` until the coordinator / `@verifier` integrates all changes for the release.
   - When shipping a release to `main`, bump `mod_version` in `custom-mods/alekseysprestige/gradle.properties` once. On merge to `main`, `.github/workflows/custom-mods.yml` runs the game tests again, then publishes `alekseysprestige-v<mod_version>` as a GitHub Release and updates `mods/aleksey-s-prestige.pw.toml` + `index.toml`.
