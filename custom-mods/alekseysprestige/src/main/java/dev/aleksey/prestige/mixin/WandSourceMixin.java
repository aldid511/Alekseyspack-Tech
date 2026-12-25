package dev.aleksey.prestige.mixin;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import dev.aleksey.prestige.lab.LabMark;
import dev.aleksey.prestige.lab.WandMarks;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;

/** The places a wand takes blocks from: loose stacks, shulker boxes and bundles, and containers. */
@Pseudo
@Mixin(targets = {"com.nightbeam.reconstructedwands.wand.supply.Supply$2", "com.nightbeam.reconstructedwands.wand.supply.Supply$3",
        "com.nightbeam.reconstructedwands.wand.supply.Supply$4"})
abstract class WandSourceMixin {
    private static final String SAME = "Lnet/minecraft/world/item/ItemStack;isSameItemSameComponents(Lnet/minecraft/world/item/ItemStack;Lnet/minecraft/world/item/ItemStack;)Z";

    @WrapOperation(method = "count", at = @At(value = "INVOKE", target = SAME))
    private boolean alekseysprestige$countMarked(ItemStack stack, ItemStack plain, Operation<Boolean> same) {
        return LabMark.sameExceptMark(stack, plain);
    }

    @WrapOperation(method = "take", at = @At(value = "INVOKE", target = SAME))
    private boolean alekseysprestige$takeMarked(ItemStack stack, ItemStack plain, Operation<Boolean> same) {
        boolean taken = LabMark.sameExceptMark(stack, plain);
        if (taken) WandMarks.tookMarked = LabMark.isMarked(stack);
        return taken;
    }
}
