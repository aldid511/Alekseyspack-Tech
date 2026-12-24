# The cosmetics store

**Rule:** nothing sold touches points, keys, islands, Quintessence, lab recipes, items, XP or anything else in progression. Joining is free.

## What there is to sell

Four name titles and five particle trails, listed with prices in [`server/cosmetics.json`](../server/cosmetics.json). Prices are Claude's suggestion. The console commands Tebex needs are in [`server/STORE-COMMANDS.md`](../server/STORE-COMMANDS.md).

Players type `/trigger cos_menu` and click what to wear. It works without operator rights. After changing `cosmetics.json`, run `python3 server/gen_cosmetics.py`. Players pick by position in the list, so only add at the end.

## Tebex setup

1. Make the account (18 or older with a photo ID, or a parent or guardian holds it).
2. Download the NeoForge 1.21.1 build of the Tebex plugin from [its releases](https://github.com/tebexio/Tebex-Minecraft/releases) into the server's `mods/` folder.
3. In the server console: `tebex secret <key from Control Panel, Integrations>`. Never commit the key.
4. Make one package per row of `STORE-COMMANDS.md`, with "require the player to be online" on, and a command for refunds and chargebacks.
5. Buy each package once with a test payment and check it appears and goes away.

## What the store and website must say

- "NOT AN OFFICIAL MINECRAFT SERVER. NOT APPROVED BY OR ASSOCIATED WITH MOJANG OR MICROSOFT."
- Who sells (your name or business) and a contact email.
- Every price, a refund policy, and what data is kept.
- No Minecraft logo, no mod's art, and "Minecraft" never as the main name.

## Not allowed

Capes or anything that looks like one. Anything that gives an advantage. Perks only a donor can use in exchange for a "donation". A currency that can be cashed out.

Sources: [Minecraft Usage Guidelines](https://www.minecraft.net/en-us/usage-guidelines), [Tebex pricing](https://www.tebex.io/pricing-for-game-servers/minecraft), [Tebex verification](https://docs.tebex.io/creators/initial-setup-guide/identity-verification-with-tebex), checked December 2026.
