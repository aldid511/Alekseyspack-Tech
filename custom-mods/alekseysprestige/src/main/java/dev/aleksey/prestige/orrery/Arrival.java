package dev.aleksey.prestige.orrery;

import dev.aleksey.prestige.hub.SculptureBlock;
import dev.aleksey.prestige.hub.Sculptures;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Finds a safe place to stand in a made world, and puts a way stone back to the hub beside it. RFTools Dimensions
 * builds its own arrival platform around x 8, z 8, so the search starts there.
 */
final class Arrival {
    private static final int CENTRE = 8;
    private static final int REACH = 6;

    private Arrival() {}

    static BlockPos prepare(ServerLevel level) {
        BlockPos spot = find(level);
        if (spot == null) spot = platform(level);
        if (!hasWayStone(level, spot)) placeWayStone(level, spot);
        return spot;
    }

    /** The highest safe spot, nearest the middle first. Bedrock doesn't count, so nobody lands on a cavern's roof. */
    private static BlockPos find(ServerLevel level) {
        for (int ring = 0; ring <= REACH; ring++) {
            for (int dx = -ring; dx <= ring; dx++) {
                for (int dz = -ring; dz <= ring; dz++) {
                    if (Math.max(Math.abs(dx), Math.abs(dz)) != ring) continue;
                    BlockPos.MutableBlockPos feet = new BlockPos.MutableBlockPos(CENTRE + dx, level.getMaxBuildHeight() - 3, CENTRE + dz);
                    for (; feet.getY() > level.getMinBuildHeight(); feet.move(0, -1, 0)) {
                        if (isSafe(level, feet)) return feet.immutable();
                    }
                }
            }
        }
        return null;
    }

    private static boolean isSafe(ServerLevel level, BlockPos feet) {
        BlockPos below = feet.below();
        BlockState ground = level.getBlockState(below);
        return !ground.isAir() && !ground.is(Blocks.BEDROCK) && !ground.is(Blocks.MAGMA_BLOCK) && !ground.is(Blocks.CACTUS)
                && ground.isFaceSturdy(level, below, Direction.UP) && isFree(level, feet) && isFree(level, feet.above());
    }

    private static boolean isFree(ServerLevel level, BlockPos pos) {
        BlockState state = level.getBlockState(pos);
        return state.getFluidState().isEmpty() && !state.is(Blocks.FIRE) && state.getCollisionShape(level, pos).isEmpty();
    }

    private static BlockPos platform(ServerLevel level) {
        BlockPos spot = new BlockPos(CENTRE, Math.clamp(65, level.getMinBuildHeight() + 2, level.getMaxBuildHeight() - 8), CENTRE);
        for (BlockPos pos : BlockPos.betweenClosed(spot.offset(-2, -1, -2), spot.offset(2, 2, 2))) {
            boolean floor = pos.getY() < spot.getY();
            level.setBlock(pos, (floor ? Blocks.POLISHED_BLACKSTONE_BRICKS : Blocks.AIR).defaultBlockState(), Block.UPDATE_CLIENTS);
        }
        return spot;
    }

    private static boolean hasWayStone(ServerLevel level, BlockPos spot) {
        Block stone = Sculptures.get("way_stone");
        for (BlockPos pos : BlockPos.betweenClosed(spot.offset(-REACH, -4, -REACH), spot.offset(REACH, 4, REACH))) {
            if (level.getBlockState(pos).is(stone)) return true;
        }
        return false;
    }

    private static void placeWayStone(ServerLevel level, BlockPos spot) {
        BlockPos base = null;
        for (int r = 2; r <= 3 && base == null; r++) {
            for (Direction side : Direction.Plane.HORIZONTAL) {
                BlockPos pos = spot.relative(side, r);
                if (isSafe(level, pos)) {
                    base = pos;
                    break;
                }
            }
        }
        if (base == null) {
            base = spot.relative(Direction.NORTH, 2);
            if (level.getBlockState(base.below()).isAir()) {
                level.setBlock(base.below(), Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState(), Block.UPDATE_ALL);
            }
        }
        SculptureBlock stone = Sculptures.get("way_stone");
        level.setBlock(base, stone.withPart(0), Block.UPDATE_ALL);
        level.setBlock(base.above(), stone.withPart(1), Block.UPDATE_ALL);
    }
}
