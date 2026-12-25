package dev.aleksey.prestige.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import com.nightbeam.reconstructedwands.wand.History;
import dev.aleksey.prestige.lab.LabMark;
import dev.aleksey.prestige.lab.PlacedMarks;
import dev.aleksey.prestige.lab.WandMarks;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Blocks a wand places, swaps or gives back keep the lab's mark. */
@Pseudo
@Mixin(targets = "com.nightbeam.reconstructedwands.wand.Executor")
abstract class WandExecutorMixin {
    @ModifyExpressionValue(method = "apply", at = @At(value = "INVOKE",
            target = "Lcom/nightbeam/reconstructedwands/platform/Platform;placeBlock(Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/core/BlockPos;Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/server/level/ServerPlayer;)Z"))
    private static boolean alekseysprestige$placed(boolean placed, @Local(argsOnly = true) ServerLevel level, @Local BlockPos pos) {
        if (placed && WandMarks.tookMarked) PlacedMarks.remember(level, pos, level.getBlockState(pos).getBlock());
        return placed;
    }

    /** A placement that another mod refused hands the item back. */
    @ModifyArg(method = "apply", at = @At(value = "INVOKE", target = "Lcom/nightbeam/reconstructedwands/wand/supply/Supply;give(Lnet/minecraft/world/item/ItemStack;)V"))
    private static ItemStack alekseysprestige$handBack(ItemStack stack) {
        return WandMarks.tookMarked ? LabMark.mark(stack) : stack;
    }

    /** A swap gives the old block as a new item, without asking it for its drops. */
    @ModifyExpressionValue(method = "apply", at = @At(value = "INVOKE",
            target = "Lcom/nightbeam/reconstructedwands/wand/Executor;asItem(Lnet/minecraft/world/level/block/state/BlockState;)Ljava/util/List;"))
    private static List<ItemStack> alekseysprestige$swapped(List<ItemStack> old, @Local(argsOnly = true) ServerLevel level, @Local BlockPos pos,
                                                            @Local(ordinal = 0) BlockState current) {
        PlacedMarks.onDrops(level, pos, current, old);
        return old;
    }

    @WrapOperation(method = "undo", at = @At(value = "INVOKE",
            target = "Lcom/nightbeam/reconstructedwands/wand/Executor;giveBack(Lnet/minecraft/server/level/ServerPlayer;Lnet/minecraft/world/item/Item;)V"))
    private static void alekseysprestige$undoPlacing(ServerPlayer player, Item item, Operation<Void> giveBack, @Local BlockPos pos) {
        if (item instanceof BlockItem block && !player.isCreative() && PlacedMarks.isFromLab(player.level(), pos, block.getBlock())) {
            ItemStack stack = LabMark.mark(new ItemStack(item));
            if (!player.getInventory().add(stack)) player.drop(stack, false);
        } else {
            giveBack.call(player, item);
        }
    }

    @Inject(method = "undo", at = @At(value = "INVOKE", target = "Lcom/nightbeam/reconstructedwands/wand/History;undone(Ljava/util/UUID;)V"))
    private static void alekseysprestige$undone(ServerPlayer player, CallbackInfoReturnable<Boolean> info, @Local History.Entry entry) {
        WandMarks.onUndone(player.level(), entry.changes());
    }
}
