package dev.aleksey.prestige.mixin;

import com.llamalad7.mixinextras.sugar.Local;
import dev.aleksey.prestige.lab.GadgetMarks;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Blocks a gadget builds or exchanges keep the lab's mark. The old block's drops are already worked out by then. */
@Pseudo
@Mixin(targets = "com.direwolf20.buildinggadgets2.common.events.ServerTickHandler")
abstract class GadgetBuildMixin {
    @Inject(method = {"build", "exchange"}, at = @At("HEAD"))
    private static void alekseysprestige$start(CallbackInfo info) {
        GadgetMarks.start();
    }

    @Inject(method = {"build", "exchange"}, at = @At(value = "INVOKE",
            target = "Lcom/direwolf20/buildinggadgets2/common/blockentities/RenderBlockBE;setRenderData(Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/world/level/block/state/BlockState;B)V"))
    private static void alekseysprestige$placed(CallbackInfo info, @Local Level level, @Local BlockPos pos, @Local(ordinal = 0) BlockState state) {
        GadgetMarks.onPlaced(level, pos, state);
    }
}
