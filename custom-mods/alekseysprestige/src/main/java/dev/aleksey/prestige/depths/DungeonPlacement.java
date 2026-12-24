package dev.aleksey.prestige.depths;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.Optional;
import net.minecraft.core.Vec3i;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.ChunkGeneratorStructureState;
import net.minecraft.world.level.levelgen.structure.placement.StructurePlacement;
import net.minecraft.world.level.levelgen.structure.placement.StructurePlacementType;

/**
 * Puts one dungeon in the middle of every cell of its tier, so a gate knows where its dungeon is without searching.
 * The cells are 1024 blocks wide and run through the tiers along both axes, the same way the checkerboard biome
 * source in dimension/depths.json does, so each dungeon also has its own biome around it.
 */
public final class DungeonPlacement extends StructurePlacement {
    /** Cell width in chunks. gen-depths.py gives the biomes the same width. */
    static final int CELL = 64;
    static final int TIERS = Dungeon.values().length;
    /** The first row of cells. Worlds from mod 0.1.17 have dungeons of other tiers around row 0. */
    private static final int FIRST_ROW = 16;

    public static final MapCodec<DungeonPlacement> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.intRange(1, TIERS).fieldOf("tier").forGetter(p -> p.tier)).apply(i, DungeonPlacement::new));

    private final int tier;

    private DungeonPlacement(int tier) {
        super(Vec3i.ZERO, FrequencyReductionMethod.DEFAULT, 1f, 0, Optional.empty());
        this.tier = tier;
    }

    @Override
    protected boolean isPlacementChunk(ChunkGeneratorStructureState state, int x, int z) {
        return Math.floorMod(x, CELL) == CELL / 2 && Math.floorMod(z, CELL) == CELL / 2
                && Math.floorMod(Math.floorDiv(x, CELL) + Math.floorDiv(z, CELL), TIERS) == tier - 1;
    }

    @Override
    public StructurePlacementType<?> type() {
        return Depths.PLACEMENT.get();
    }

    /**
     * Where the dungeon of a tier stands. Every slot is a cell of its own, far from any other. Slots fill rows of 16
     * outward from the middle, as graphics get jittery millions of blocks out.
     */
    static ChunkPos chunk(int tier, int slot) {
        int line = slot / 16;
        int row = FIRST_ROW + (line % 2 == 0 ? line / 2 : -(line + 1) / 2);
        int column = TIERS * (slot % 16 - 8) + Math.floorMod(tier - 1 - row, TIERS);
        return new ChunkPos(column * CELL + CELL / 2, row * CELL + CELL / 2);
    }
}
