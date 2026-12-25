package dev.aleksey.prestige.mixin;

import dev.aleksey.prestige.lab.PlacedMarks;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** What a placed lab block drops still counts as made in the lab. */
@Mixin(BlockBehaviour.BlockStateBase.class)
abstract class BlockStateBaseMixin {
    @Inject(method = "getDrops", at = @At("RETURN"))
    private void alekseysprestige$returnLabMark(LootParams.Builder params, CallbackInfoReturnable<List<ItemStack>> drops) {
        Vec3 origin = params.getOptionalParameter(LootContextParams.ORIGIN);
        if (origin != null) {
            PlacedMarks.onDrops(params.getLevel(), BlockPos.containing(origin), (BlockState) (Object) this, drops.getReturnValue());
        }
    }
}
