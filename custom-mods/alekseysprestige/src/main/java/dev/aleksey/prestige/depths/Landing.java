package dev.aleksey.prestige.depths;

import dev.aleksey.prestige.data.TeamPrestige;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.PoolElementStructurePiece;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;

/** Finds where players land at a dungeon, and sets up the gate that leads back. */
final class Landing {
    /** Free blocks between a dungeon on the surface and where players land. */
    private static final int GAP = 5;
    /** Farthest a dungeon reaches from its middle, and so where the walk out of it surely ends. */
    private static final int REACH = 144;

    private Landing() {}

    static TeamPrestige.Visit prepare(ServerLevel level, Dungeon dungeon, int slot) {
        ChunkPos at = DungeonPlacement.chunk(dungeon.tier(), slot);
        var structure = level.registryAccess().registryOrThrow(Registries.STRUCTURE).getOrThrow(dungeon.structure());
        StructureStart start = level.getChunk(at.x, at.z, ChunkStatus.STRUCTURE_STARTS).getStartForStructure(structure);
        if (start == null || !start.isValid()) throw new IllegalStateException(dungeon.id() + " did not generate at chunk " + at);
        BlockPos arrival = switch (dungeon) {
            case CATACOMBS -> inside(level, start);
            case CITADEL -> arena(level, start);
            case ANCIENT_FACTORY -> near(level, start, new BlockPos(37, 6, 39));
            case ACROPOLIS -> near(level, start, new BlockPos(62, -14, 31));
            default -> outside(level, start);
        };
        BoundingBox heart = start.getPieces().getFirst().getBoundingBox();
        float yaw = (float) (Mth.atan2(heart.getCenter().getZ() - arrival.getZ(), heart.getCenter().getX() - arrival.getX()) * Mth.RAD_TO_DEG) - 90f;
        return new TeamPrestige.Visit(arrival, yaw, level.getServer().overworld().getGameTime());
    }

    // ---- on the surface: in front of the dungeon, looking at it ----

    private static BlockPos outside(ServerLevel level, StructureStart start) {
        BoundingBox heart = start.getPieces().getFirst().getBoundingBox();
        Direction side = Direction.SOUTH;
        BlockPos best = null;
        int shortest = Integer.MAX_VALUE;
        for (Direction way : Direction.Plane.HORIZONTAL) {
            for (int out = 0; out < shortest && out < REACH; out++) {
                BlockPos spot = beyond(heart, way, out);
                if (start.getPieces().stream().anyMatch(piece -> isOver(piece.getBoundingBox(), spot, heart.minY()))) continue;
                best = spot;
                shortest = out;
                side = way;
            }
        }
        if (best == null) best = beyond(start.getBoundingBox(), side, 0);
        int ground = level.getChunk(best).getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, best.getX() & 15, best.getZ() & 15) + 1;
        BlockPos feet = best.atY(Math.clamp(ground, level.getMinBuildHeight() + 2, level.getMaxBuildHeight() - 8));
        for (BlockPos pos : BlockPos.betweenClosed(feet.offset(-3, -1, -3), feet.offset(3, 4, 3))) {
            boolean floor = pos.getY() < feet.getY();
            level.setBlock(pos, (floor ? Blocks.POLISHED_BLACKSTONE_BRICKS : Blocks.AIR).defaultBlockState(), Block.UPDATE_ALL);
        }
        placeGate(level, feet.relative(side, 2), side.getOpposite());
        return feet;
    }

    // ---- dungeons that are always built the same: near a known spot, counted from the corner of their first piece ----

    private static BlockPos near(ServerLevel level, StructureStart start, BlockPos spot) {
        if (!(start.getPieces().getFirst() instanceof PoolElementStructurePiece first)) {
            throw new IllegalStateException("Not built from pieces: " + start.getBoundingBox());
        }
        BlockPos middle = StructureTemplate.transform(spot, Mirror.NONE, first.getRotation(), BlockPos.ZERO).offset(first.getPosition());
        BlockPos feet = room(level, middle, 6, 2, 6);
        if (feet == null) throw new IllegalStateException("No room to land at " + middle);
        return feet;
    }

    /** The closest spot with room for a player and the gate back, which it sets up. Null if there is none. */
    private static BlockPos room(ServerLevel level, BlockPos middle, int x, int y, int z) {
        for (BlockPos feet : BlockPos.withinManhattan(middle, x, y, z)) {
            if (!canStand(level, feet)) continue;
            for (Direction side : Direction.Plane.HORIZONTAL) {
                BlockPos gate = feet.relative(side, 2);
                if (canStand(level, gate) && isAir(level, gate.above(2)) && canStand(level, feet.relative(side))) {
                    BlockPos arrival = feet.immutable();
                    placeGate(level, gate, side.getOpposite());
                    return arrival;
                }
            }
        }
        return null;
    }

    // ---- the lair: at the edge of the arena on top of the citadel, as nothing inside leads up to it ----

    private static final int ARENA_FLOOR = 35;
    private static final int ARENA_EDGE = 21;

    private static BlockPos arena(ServerLevel level, StructureStart start) {
        BoundingBox keep = start.getPieces().getFirst().getBoundingBox();
        BlockPos middle = keep.getCenter().atY(keep.minY() + ARENA_FLOOR);
        for (Direction side : Direction.Plane.HORIZONTAL) {
            BlockPos feet = middle.relative(side, ARENA_EDGE);
            BlockPos gate = feet.relative(side, 2);
            if (!canStand(level, feet) || !canStand(level, gate) || !isAir(level, gate.above(2))) continue;
            placeGate(level, gate, side.getOpposite());
            return feet;
        }
        throw new IllegalStateException("No room to land in the arena of " + keep);
    }

    private static BlockPos beyond(BoundingBox box, Direction side, int out) {
        BlockPos middle = box.getCenter();
        int half = side.getAxis() == Direction.Axis.X ? box.getXSpan() / 2 : box.getZSpan() / 2;
        return middle.relative(side, half + GAP + 3 + out);
    }

    /** True if a part of the dungeon stands on or near this spot. Parts that end below the ground don't matter. */
    private static boolean isOver(BoundingBox box, BlockPos spot, int ground) {
        return box.maxY() >= ground && spot.getX() >= box.minX() - GAP && spot.getX() <= box.maxX() + GAP
                && spot.getZ() >= box.minZ() - GAP && spot.getZ() <= box.maxZ() + GAP;
    }

    // ---- buried: in the hallway farthest from its heart ----

    private static BlockPos inside(ServerLevel level, StructureStart start) {
        BlockPos heart = start.getPieces().getFirst().getBoundingBox().getCenter();
        List<StructurePiece> pieces = new ArrayList<>(start.getPieces());
        pieces.sort(Comparator.comparing((StructurePiece p) -> !p.toString().contains("hallway_straight"))
                .thenComparing(p -> -p.getBoundingBox().getCenter().distSqr(heart)));
        for (StructurePiece piece : pieces) {
            BoundingBox box = piece.getBoundingBox();
            if (Math.min(box.getXSpan(), box.getZSpan()) < 5) continue;
            BlockPos feet = room(level, box.getCenter(), box.getXSpan() / 2, box.getYSpan() / 2, box.getZSpan() / 2);
            if (feet != null) return feet;
        }
        throw new IllegalStateException("No room to land in " + start.getBoundingBox());
    }

    private static boolean canStand(ServerLevel level, BlockPos feet) {
        BlockPos below = feet.below();
        BlockState floor = level.getBlockState(below);
        return floor.isFaceSturdy(level, below, Direction.UP) && isAir(level, feet) && isAir(level, feet.above());
    }

    private static boolean isAir(ServerLevel level, BlockPos pos) {
        return level.getBlockState(pos).isAir();
    }

    private static void placeGate(ServerLevel level, BlockPos pos, Direction front) {
        level.setBlock(pos, Depths.WAY_BACK.get().defaultBlockState().setValue(WorldgateBlock.FACING, front), Block.UPDATE_ALL);
    }
}
