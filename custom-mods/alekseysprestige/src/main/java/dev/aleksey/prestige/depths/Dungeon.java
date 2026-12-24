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
    MANGROVE_HUT("irons_spellbooks", "apothecarist", 0x6FE3FF),
    PYROMANCER_TOWER("irons_spellbooks", "pyromancer", 0x6FA8FF),
    EVOKER_FORT("irons_spellbooks", "archevoker", 0x8488FF),
    ICE_SPIDER_DEN("irons_spellbooks", "ice_spider", 0xA873FF),
    CATACOMBS("irons_spellbooks", "dead_king", 0xD06BFF),
    ANCIENT_FACTORY("cataclysm", "the_harbinger", 0xFF6BE1),
    FROSTED_PRISON("cataclysm", "maledictus", 0xFF6B9E),
    ACROPOLIS("cataclysm", "scylla", 0xFF7A55),
    CITADEL("irons_spellbooks", "fire_boss", 0xFF4040);

    /** Colour of the gates that lead back. */
    public static final int GOLD = 0xFFD166;

    /** The mod that builds the dungeon and has its guardian. */
    private final String mod;
    /** Whoever has to fall for the dungeon to count as finished. */
    public final ResourceLocation guardian;
    public final int colour;

    Dungeon(String mod, String guardian, int colour) {
        this.mod = mod;
        this.guardian = ResourceLocation.fromNamespaceAndPath(mod, guardian);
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
        return ResourceKey.create(Registries.STRUCTURE, ResourceLocation.fromNamespaceAndPath(mod, id()));
    }

    /** Tier 0 is the way back, which has no dungeon. */
    public static Optional<Dungeon> ofTier(int tier) {
        return Arrays.stream(values()).filter(d -> d.tier() == tier).findFirst();
    }

    /** By its id, which saves use: tiers shift when a dungeon is added or taken out. */
    public static Optional<Dungeon> byId(String id) {
        return Arrays.stream(values()).filter(d -> d.id().equals(id)).findFirst();
    }

    public static int colour(int tier) {
        return ofTier(tier).map(d -> d.colour).orElse(GOLD);
    }
}
