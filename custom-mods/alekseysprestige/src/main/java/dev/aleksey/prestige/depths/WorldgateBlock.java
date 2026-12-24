package dev.aleksey.prestige.depths;

import com.mojang.serialization.MapCodec;
import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** A Dungeon Worldgate: a projector on the ground that holds a portal two blocks tall above itself. */
public class WorldgateBlock extends HorizontalDirectionalBlock {
    private static final VoxelShape SHAPE = Block.box(1, 0, 1, 15, 5, 15);

    /** 1 to 9, or 0 for the gates that lead back. */
    public final int tier;
    private final MapCodec<WorldgateBlock> codec;

    public WorldgateBlock(Properties properties, int tier) {
        super(properties);
        this.tier = tier;
        codec = simpleCodec(p -> new WorldgateBlock(p, tier));
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH));
    }

    @Override
    protected MapCodec<WorldgateBlock> codec() {
        return codec;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    /** Faces whoever places it, and needs room for the portal. */
    @Nullable
    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Level level = context.getLevel();
        BlockPos pos = context.getClickedPos();
        for (BlockPos above : new BlockPos[] {pos.above(), pos.above(2)}) {
            if (level.isOutsideBuildHeight(above) || !level.getBlockState(above).canBeReplaced()) {
                if (context.getPlayer() instanceof ServerPlayer player) {
                    player.displayClientMessage(Component.translatable("msg.alekseysprestige.worldgate_room"), true);
                }
                return null;
            }
        }
        return defaultBlockState().setValue(FACING, context.getHorizontalDirection().getOpposite());
    }

    @Override
    protected void onPlace(BlockState state, Level level, BlockPos pos, BlockState old, boolean moved) {
        if (!old.is(this)) project(state, level, pos);
    }

    /**
     * Whatever took the portal away, it comes back once there is room. A tick later, because the other half may still
     * be on its way out.
     */
    @Override
    protected void neighborChanged(BlockState state, Level level, BlockPos pos, Block block, BlockPos from, boolean moved) {
        if (!level.isClientSide) level.scheduleTick(pos, this, 1);
    }

    @Override
    protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
        project(state, level, pos);
    }

    private void project(BlockState state, Level level, BlockPos pos) {
        if (level.isClientSide) return;
        BlockState lower = level.getBlockState(pos.above());
        BlockState upper = level.getBlockState(pos.above(2));
        boolean lit = lower.is(Depths.PORTAL.get());
        boolean topped = upper.is(Depths.PORTAL.get());
        if (lit && topped || !lit && !lower.canBeReplaced() || !topped && !upper.canBeReplaced()) return;
        BlockState portal = Depths.PORTAL.get().defaultBlockState()
                .setValue(WorldgatePortalBlock.FACING, state.getValue(FACING)).setValue(WorldgatePortalBlock.TIER, tier);
        // The upper half first: the lower one goes away when it finds nothing above it.
        level.setBlock(pos.above(2), portal.setValue(WorldgatePortalBlock.HALF, DoubleBlockHalf.UPPER), UPDATE_CLIENTS | UPDATE_KNOWN_SHAPE);
        level.setBlock(pos.above(), portal, UPDATE_ALL);
    }

    @Override
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState now, boolean moved) {
        super.onRemove(state, level, pos, now, moved);
        if (now.is(this)) return;
        for (BlockPos above : new BlockPos[] {pos.above(), pos.above(2)}) {
            if (level.getBlockState(above).is(Depths.PORTAL.get())) level.removeBlock(above, false);
        }
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (player instanceof ServerPlayer user) Depths.inspect(user, tier);
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (random.nextInt(4) == 0) {
            level.addParticle(ParticleTypes.END_ROD, pos.getX() + 0.3 + random.nextDouble() * 0.4, pos.getY() + 0.4,
                    pos.getZ() + 0.3 + random.nextDouble() * 0.4, 0, 0.04 + random.nextDouble() * 0.04, 0);
        }
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        return state.setValue(FACING, rotation.rotate(state.getValue(FACING)));
    }
}
