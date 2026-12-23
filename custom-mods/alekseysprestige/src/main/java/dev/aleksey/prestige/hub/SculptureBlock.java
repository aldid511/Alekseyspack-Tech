package dev.aleksey.prestige.hub;

import com.google.gson.JsonArray;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** One block of a sculpture. `part` says which piece it is; sculptures are drawn facing west and turned from there. */
public class SculptureBlock extends Block {
    public static final DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;

    /** Block's constructor asks for the properties before our fields are set, so the part count waits here. */
    private static final ThreadLocal<IntegerProperty> NEXT_PART = new ThreadLocal<>();

    private final IntegerProperty part;
    private final VoxelShape[][] shapes;    // by facing, then part

    private SculptureBlock(Properties properties, JsonArray boxes) {
        super(properties);
        part = NEXT_PART.get();
        shapes = new VoxelShape[4][boxes.size()];
        for (int i = 0; i < boxes.size(); i++) {
            JsonArray json = boxes.get(i).getAsJsonArray();
            if (json.isEmpty()) {
                for (VoxelShape[] turned : shapes) {
                    turned[i] = Shapes.empty();
                }
                continue;
            }
            double[] b = new double[6];
            for (int k = 0; k < 6; k++) {
                b[k] = json.get(k).getAsDouble();
            }
            Direction facing = Direction.WEST;
            for (int turn = 0; turn < 4; turn++) {
                shapes[facing.get2DDataValue()][i] = Block.box(b[0], b[1], b[2], b[3], b[4], b[5]);
                b = new double[]{16 - b[5], b[1], b[0], 16 - b[2], b[4], b[3]};
                facing = facing.getClockWise();
            }
        }
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.WEST).setValue(part, 0));
    }

    public static SculptureBlock create(Properties properties, JsonArray boxes) {
        NEXT_PART.set(IntegerProperty.create("part", 0, boxes.size() - 1));
        try {
            return new SculptureBlock(properties, boxes);
        } finally {
            NEXT_PART.remove();
        }
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING, NEXT_PART.get());
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return shapes[state.getValue(FACING).get2DDataValue()][state.getValue(part)];
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        return state.setValue(FACING, rotation.rotate(state.getValue(FACING)));
    }
}
