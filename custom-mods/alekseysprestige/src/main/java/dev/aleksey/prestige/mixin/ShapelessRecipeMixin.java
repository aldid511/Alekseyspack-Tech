package dev.aleksey.prestige.mixin;

import dev.aleksey.prestige.lab.LabMark;
import net.minecraft.core.HolderLookup;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.ShapelessRecipe;
import net.minecraft.world.item.crafting.CraftingInput;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** What is made from the lab's items counts as made in the lab. */
@Mixin(ShapelessRecipe.class)
abstract class ShapelessRecipeMixin {
    @Inject(method = "assemble(Lnet/minecraft/world/item/crafting/CraftingInput;Lnet/minecraft/core/HolderLookup$Provider;)Lnet/minecraft/world/item/ItemStack;", at = @At("RETURN"))
    private void alekseysprestige$passOnLabMark(CraftingInput input, HolderLookup.Provider registries, CallbackInfoReturnable<ItemStack> result) {
        LabMark.passOn(input, result.getReturnValue());
    }
}
