package dev.aleksey.prestige.mixin;

import com.llamalad7.mixinextras.sugar.Local;
import dev.aleksey.prestige.lab.GadgetMarks;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Notices when a gadget uses up an item from the lab, in the inventory or in a bag or container. */
@Pseudo
@Mixin(targets = "com.direwolf20.buildinggadgets2.util.BuildingUtils")
abstract class GadgetItemsMixin {
    @Inject(method = {"checkHandlerForItems", "checkInventoryForItems"}, at = @At(value = "INVOKE", target = "Ljava/util/Optional;get()Ljava/lang/Object;"))
    private static void alekseysprestige$used(CallbackInfo info, @Local(argsOnly = true) boolean simulate, @Local(ordinal = 0) ItemStack itemInSlot) {
        if (!simulate) GadgetMarks.onUsed(itemInSlot);
    }
}
