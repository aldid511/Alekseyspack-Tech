package dev.aleksey.prestige.depths;

import java.util.Arrays;
import java.util.Optional;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.levelgen.structure.Structure;

/**
 * The dungeons, easiest first. The order is the tier, and it is also the order of DUNGEONS in scripts/gen-depths.py,
 * which lays out the world, and in scripts/depths_art.py, which colours the gates.
 */
public enum Dungeon {
    MANGROVE_HUT("apothecarist", 0x6FE3FF),
    IMPALED_ICEBREAKER("minecraft:stray", 0x6FA8FF),
    MOUNTAIN_TOWER("cryomancer", 0x8488FF),
    PYROMANCER_TOWER("pyromancer", 0xA873FF),
    EVOKER_FORT("archevoker", 0xD06BFF),
    ICE_SPIDER_DEN("ice_spider", 0xFF6BE1),
    ANCIENT_BATTLEGROUND("citadel_keeper", 0xFF6B9E),
    CATACOMBS("dead_king", 0xFF7A55),
    CITADEL("fire_boss", 0xFF4040);

    private static final String MOD = "irons_spellbooks";
    /** Colour of the gates that lead back. */
    public static final int GOLD = 0xFFD166;

    /** Whoever has to fall for the dungeon to count as finished. */
    public final ResourceLocation guardian;
    public final int colour;

    Dungeon(String guardian, int colour) {
        this.guardian = guardian.contains(":") ? ResourceLocation.parse(guardian) : ResourceLocation.fromNamespaceAndPath(MOD, guardian);
        this.colour = colour;
    }

    public int tier() {
        return ordinal() + 1;
    }

    public String id() {
        return name().toLowerCase(java.util.Locale.ROOT);
    }

    public String nameKey() {
        return "structure.alekseysprestige." + id();
    }

    ResourceKey<Structure> structure() {
        return ResourceKey.create(Registries.STRUCTURE, ResourceLocation.fromNamespaceAndPath(MOD, id()));
    }

    /** Tier 0 is the way back, which has no dungeon. */
    public static Optional<Dungeon> ofTier(int tier) {
        return Arrays.stream(values()).filter(d -> d.tier() == tier).findFirst();
    }

    public static int colour(int tier) {
        return ofTier(tier).map(d -> d.colour).orElse(GOLD);
    }
}
