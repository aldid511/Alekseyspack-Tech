package dev.aleksey.prestige.client;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.emi.emi.api.EmiEntrypoint;
import dev.emi.emi.api.EmiPlugin;
import dev.emi.emi.api.EmiRegistry;
import dev.emi.emi.api.recipe.EmiRecipe;
import dev.emi.emi.api.recipe.EmiRecipeCategory;
import dev.emi.emi.api.stack.EmiIngredient;
import dev.emi.emi.api.stack.EmiStack;
import dev.emi.emi.api.widget.WidgetHolder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.neoforged.fml.ModList;
import thedarkcolour.exdeorum.recipe.barrel.BarrelCompostRecipe;
import thedarkcolour.exdeorum.registry.ERecipeTypes;

/**
 * Shows that a barrel turns compost into dirt. Ex Deorum's own EMI page lists what can be
 * composted but no output, so looking up dirt finds nothing.
 */
@EmiEntrypoint
public class CompostEmiPlugin implements EmiPlugin {
    /** A full barrel. */
    private static final int FULL = 1000;

    @Override
    public void register(EmiRegistry registry) {
        if (ModList.get().isLoaded("exdeorum")) {
            Composting.register(registry);
        }
    }

    /** Kept apart so that nothing of Ex Deorum is loaded without it. */
    private static final class Composting {
        static void register(EmiRegistry registry) {
            EmiStack barrel = barrel("oak_barrel");
            EmiRecipeCategory category = new EmiRecipeCategory(id("composting"), barrel);
            registry.addCategory(category);
            registry.addWorkstation(category, barrel);
            registry.addWorkstation(category, barrel("stone_barrel"));

            // One page for each number of items it takes to fill the barrel.
            Map<Integer, List<ItemStack>> byCount = new TreeMap<>();
            for (RecipeHolder<BarrelCompostRecipe> holder
                    : registry.getRecipeManager().getAllRecipesFor(ERecipeTypes.BARREL_COMPOST.get())) {
                BarrelCompostRecipe recipe = holder.value();
                if (recipe.getVolume() > 0) {
                    int count = Math.ceilDiv(FULL, recipe.getVolume());
                    byCount.computeIfAbsent(count, key -> new ArrayList<>())
                            .addAll(List.of(recipe.ingredient().getItems()));
                }
            }
            byCount.forEach((count, items) -> {
                if (!items.isEmpty()) {
                    List<EmiStack> stacks = items.stream().map(stack -> EmiStack.of(stack, count)).toList();
                    registry.addRecipe(new Recipe(category, id("/composting/" + count),
                            EmiIngredient.of(stacks, count), count));
                }
            });
        }

        private static EmiStack barrel(String name) {
            return EmiStack.of(BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath("exdeorum", name)));
        }

        private static ResourceLocation id(String path) {
            return ResourceLocation.fromNamespaceAndPath(AlekseysPrestige.MODID, path);
        }
    }

    private record Recipe(EmiRecipeCategory category, ResourceLocation id, EmiIngredient input, int count)
            implements EmiRecipe {
        @Override
        public EmiRecipeCategory getCategory() {
            return category;
        }

        @Override
        public ResourceLocation getId() {
            return id;
        }

        @Override
        public List<EmiIngredient> getInputs() {
            return List.of(input);
        }

        @Override
        public List<EmiStack> getOutputs() {
            return List.of(EmiStack.of(Items.DIRT));
        }

        @Override
        public int getDisplayWidth() {
            return 76;
        }

        @Override
        public int getDisplayHeight() {
            return 30;
        }

        @Override
        public void addWidgets(WidgetHolder widgets) {
            widgets.addSlot(input, 0, 0);
            widgets.addFillingArrow(26, 1, 10000);
            widgets.addSlot(EmiStack.of(Items.DIRT), 58, 0).recipeContext(this);
            widgets.addText(Component.translatable("emi.alekseysprestige.composting.fill", count),
                    0, 21, 0xff808080, false);
        }
    }
}
