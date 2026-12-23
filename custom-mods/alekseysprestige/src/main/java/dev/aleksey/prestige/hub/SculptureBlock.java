package dev.aleksey.prestige.hub;

import com.google.gson.JsonArray;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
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

import javax.annotation.Nullable;

/**
 * One block of a sculpture. `part` says which piece it is. Sculptures are drawn facing west; the ones that are
 * placed in more than one direction also have a `facing` and are turned from there.
 */
public class SculptureBlock extends Block {
    public static final DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;

    /** Block's constructor asks for the properties before our fields are set, so they wait here. */
    private record Shape(IntegerProperty part, boolean turns) {}

    private static final ThreadLocal<Shape> NEXT = new ThreadLocal<>();

    private final IntegerProperty part;
    private final boolean turns;
    @Nullable
    private final Effect effect;
    private final VoxelShape[][] shapes;    // by facing, then part

    private SculptureBlock(Properties properties, JsonArray boxes, @Nullable Effect effect) {
        super(properties);
        part = NEXT.get().part();
        turns = NEXT.get().turns();
        this.effect = effect;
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
        BlockState state = stateDefinition.any().setValue(part, 0);
        registerDefaultState(turns ? state.setValue(FACING, Direction.WEST) : state);
    }

    public static SculptureBlock create(Properties properties, JsonArray boxes, boolean turns, @Nullable Effect effect) {
        NEXT.set(new Shape(IntegerProperty.create("part", 0, boxes.size() - 1), turns));
        try {
            return new SculptureBlock(properties, boxes, effect);
        } finally {
            NEXT.remove();
        }
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(NEXT.get().part());
        if (NEXT.get().turns()) {
            builder.add(FACING);
        }
    }

    public BlockState withPart(int index) {
        return defaultBlockState().setValue(part, index);
    }

    @Override
    public void animateTick(BlockState state, Level level, BlockPos pos, RandomSource random) {
        if (effect != null) {
            effect.play(level, pos, random);
        }
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        Direction facing = turns ? state.getValue(FACING) : Direction.WEST;
        return shapes[facing.get2DDataValue()][state.getValue(part)];
    }

    @Override
    protected BlockState rotate(BlockState state, Rotation rotation) {
        return turns ? state.setValue(FACING, rotation.rotate(state.getValue(FACING))) : state;
    }
}
