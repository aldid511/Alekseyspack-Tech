package dev.aleksey.prestige.mixin;

import dev.aleksey.prestige.lab.PlacedMarks;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** An ordinary block built where a lab block stood is ordinary. */
@Mixin(LevelChunk.class)
abstract class LevelChunkMixin {
    @Inject(method = "setBlockState", at = @At("HEAD"))
    private void alekseysprestige$forgetLabMark(BlockPos pos, BlockState state, boolean moving, CallbackInfoReturnable<BlockState> info) {
        PlacedMarks.onBlockChange((LevelChunk) (Object) this, pos, state);
    }
}
