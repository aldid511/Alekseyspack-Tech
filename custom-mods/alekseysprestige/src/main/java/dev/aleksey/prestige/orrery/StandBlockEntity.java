package dev.aleksey.prestige.orrery;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

/** Only here so the client can draw something in the block. */
public class StandBlockEntity extends BlockEntity {
    public StandBlockEntity(BlockPos pos, BlockState state) {
        super(Orrery.STAND_ENTITY.get(), pos, state);
    }

    public int index() {
        return getBlockState().getValue(StandBlock.INDEX);
    }
}
