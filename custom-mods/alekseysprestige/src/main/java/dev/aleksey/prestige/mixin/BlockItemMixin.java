package dev.aleksey.prestige.mixin;

import dev.aleksey.prestige.lab.PlacedMarks;
import net.minecraft.core.BlockPos;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Called for every block item, right after its block is placed and before the item is used up. */
@Mixin(BlockItem.class)
abstract class BlockItemMixin {
    @Inject(method = "updateBlockEntityComponents", at = @At("HEAD"))
    private static void alekseysprestige$rememberLabMark(Level level, BlockPos pos, ItemStack stack, CallbackInfo info) {
        PlacedMarks.onPlaced(level, pos, stack);
    }
}
