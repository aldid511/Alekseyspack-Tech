package dev.aleksey.prestige.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import java.util.Collections;
import java.util.List;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.ItemTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.inventory.RecipeCraftingHolder;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.CraftingRecipe;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

/**
 * Crafting Tweaks' compress and decompress keys act on anything a recipe allows, such as planks into buttons. Here they
 * only touch the items in the tag {@code alekseysprestige:compress_keys}, and only make what can be crafted back into the
 * same items in the same number, both ways. Items in {@code alekseysprestige:compress_one_way} compress even though they
 * don't turn back.
 */
@Pseudo
@Mixin(targets = "net.blay09.mods.craftingtweaks.network.CompressMessage")
abstract class CraftingTweaksCompressMixin {
    @Unique
    private static final TagKey<Item> ALEKSEYSPRESTIGE$ONE_WAY = ItemTags.create(ResourceLocation.fromNamespaceAndPath("alekseysprestige", "compress_one_way"));

    @Unique
    private static final TagKey<Item> ALEKSEYSPRESTIGE$KEYS = ItemTags.create(ResourceLocation.fromNamespaceAndPath("alekseysprestige", "compress_keys"));

    /** The item under the mouse. Crafting Tweaks does nothing for an empty one, so that is what other items look like. */
    @ModifyExpressionValue(method = "handle", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/inventory/Slot;getItem()Lnet/minecraft/world/item/ItemStack;", ordinal = 0))
    private static ItemStack alekseysprestige$onlyListedItems(ItemStack stack) {
        return stack.is(ALEKSEYSPRESTIGE$KEYS) || stack.is(ALEKSEYSPRESTIGE$ONE_WAY) ? stack : ItemStack.EMPTY;
    }

    @WrapOperation(method = "findRecipe", at = @At(value = "INVOKE", target = "Lnet/blay09/mods/craftingtweaks/network/CompressMessage;assembleResult(Lnet/minecraft/world/item/crafting/CraftingInput;Lnet/minecraft/world/inventory/RecipeCraftingHolder;Lnet/minecraft/server/level/ServerPlayer;)Lnet/minecraft/world/item/ItemStack;"))
    private static ItemStack alekseysprestige$onlyWhatTurnsBack(CraftingInput input, RecipeCraftingHolder holder, ServerPlayer player, Operation<ItemStack> original) {
        ItemStack result = original.call(input, holder, player);
        if (result.isEmpty() || input.getItem(0).is(ALEKSEYSPRESTIGE$ONE_WAY)) return result;
        Level level = player.level();
        CraftingInput back = CraftingInput.of(1, 1, List.of(result.copyWithCount(1)));
        for (RecipeHolder<CraftingRecipe> recipe : level.getRecipeManager().getRecipesFor(RecipeType.CRAFTING, back, level)) {
            ItemStack returned = recipe.value().assemble(back, level.registryAccess());
            if (ItemStack.isSameItemSameComponents(returned, input.getItem(0))
                    && returned.getCount() * result.getCount() == input.ingredientCount()) {
                return result;
            }
        }
        return ItemStack.EMPTY;
    }

    /** Decompressing: one item into a square of four or nine that makes it again. This rules out dyes and the like. */
    @WrapOperation(method = "handle", at = @At(value = "INVOKE", target = "Lnet/blay09/mods/craftingtweaks/network/CompressMessage;assembleResult(Lnet/minecraft/world/item/crafting/CraftingInput;Lnet/minecraft/world/inventory/RecipeCraftingHolder;Lnet/minecraft/server/level/ServerPlayer;)Lnet/minecraft/world/item/ItemStack;"))
    private static ItemStack alekseysprestige$onlyIfItPacksAgain(CraftingInput input, RecipeCraftingHolder holder, ServerPlayer player, Operation<ItemStack> original) {
        ItemStack result = original.call(input, holder, player);
        int side = result.getCount() == 4 ? 2 : result.getCount() == 9 ? 3 : 0;
        if (side == 0) return ItemStack.EMPTY;
        Level level = player.level();
        CraftingInput back = CraftingInput.of(side, side, Collections.nCopies(side * side, result.copyWithCount(1)));
        for (RecipeHolder<CraftingRecipe> recipe : level.getRecipeManager().getRecipesFor(RecipeType.CRAFTING, back, level)) {
            ItemStack returned = recipe.value().assemble(back, level.registryAccess());
            if (returned.getCount() == 1 && ItemStack.isSameItemSameComponents(returned, input.getItem(0))) return result;
        }
        return ItemStack.EMPTY;
    }
}
