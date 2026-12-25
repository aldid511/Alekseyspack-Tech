package dev.aleksey.prestige.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import dev.aleksey.prestige.lab.LabMark;
import dev.aleksey.prestige.lab.WandMarks;
import java.util.List;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Wands only use plain blocks. The lab's mark doesn't make a block special. */
@Pseudo
@Mixin(targets = "com.nightbeam.reconstructedwands.wand.supply.Supply")
abstract class WandSupplyMixin {
    @Inject(method = "take", at = @At("HEAD"))
    private void alekseysprestige$startTaking(Item item, CallbackInfoReturnable<Boolean> info) {
        WandMarks.tookMarked = false;
    }

    @WrapOperation(method = "remoteCounts(Lnet/minecraft/world/entity/player/Player;Lcom/nightbeam/reconstructedwands/wand/WandSettings;)Ljava/util/Map;",
            at = @At(value = "INVOKE", target = "Lnet/minecraft/world/item/ItemStack;isSameItemSameComponents(Lnet/minecraft/world/item/ItemStack;Lnet/minecraft/world/item/ItemStack;)Z"))
    private static boolean alekseysprestige$countMarked(ItemStack stack, ItemStack plain, Operation<Boolean> same) {
        return LabMark.sameExceptMark(stack, plain);
    }

    @Inject(method = "has", at = @At("HEAD"), cancellable = true)
    private static void alekseysprestige$hasMarked(Player player, List<ItemStack> stacks, CallbackInfoReturnable<Boolean> info) {
        if (!player.isCreative()) info.setReturnValue(WandMarks.has(player, stacks));
    }

    @ModifyExpressionValue(method = "takeBack", at = @At(value = "NEW", target = "(Lnet/minecraft/world/level/ItemLike;)Lnet/minecraft/world/item/ItemStack;"))
    private static ItemStack alekseysprestige$takeBackMarked(ItemStack plain, @Local(ordinal = 0) ItemStack wanted) {
        return LabMark.isMarked(wanted) ? LabMark.mark(plain) : plain;
    }
}
