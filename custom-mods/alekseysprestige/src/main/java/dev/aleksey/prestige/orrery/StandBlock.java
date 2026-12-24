package dev.aleksey.prestige.orrery;

import com.mojang.serialization.MapCodec;
import dev.aleksey.prestige.Finale;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * The space above a pedestal. It is unseen; the client draws what the viewer's own team has there. Numbers below
 * ISLANDS are for worlds, those from there to ENDINGS for finished islands, and the last ones for the endings.
 */
public class StandBlock extends BaseEntityBlock {
    public static final int ISLANDS = 8;
    public static final int ENDINGS = 16;
    /** The endings in the order of their pedestals. */
    public static final List<String> ENDING_ORDER = List.of(Finale.RETURNED, Finale.REPLACED);
    public static final IntegerProperty INDEX = IntegerProperty.create("index", 0, 17);
    private static final MapCodec<StandBlock> CODEC = simpleCodec(StandBlock::new);
    private static final VoxelShape SHAPE = Block.box(3, 1, 3, 13, 13, 13);

    public StandBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(INDEX, 0));
    }

    @Override
    protected MapCodec<? extends BaseEntityBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(INDEX);
    }

    @Override
    protected RenderShape getRenderShape(BlockState state) {
        return RenderShape.INVISIBLE;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPE;
    }

    @Override
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new StandBlockEntity(pos, state);
    }
}
