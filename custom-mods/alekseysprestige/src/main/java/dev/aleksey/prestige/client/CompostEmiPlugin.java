package dev.aleksey.prestige.client;

import java.util.ArrayList;
import java.util.List;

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

            // One page, like other recipes: the input slot goes through everything that composts,
            // and its number is how many of that item fill the barrel.
            List<EmiStack> stacks = new ArrayList<>();
            for (RecipeHolder<BarrelCompostRecipe> holder
                    : registry.getRecipeManager().getAllRecipesFor(ERecipeTypes.BARREL_COMPOST.get())) {
                BarrelCompostRecipe recipe = holder.value();
                if (recipe.getVolume() > 0) {
                    int count = Math.ceilDiv(FULL, recipe.getVolume());
                    for (ItemStack item : recipe.ingredient().getItems()) {
                        stacks.add(EmiStack.of(item, count));
                    }
                }
            }
            if (!stacks.isEmpty()) {
                registry.addRecipe(new Recipe(category, id("/composting"), stacks));
            }
        }

        private static EmiStack barrel(String name) {
            return EmiStack.of(BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath("exdeorum", name)));
        }

        private static ResourceLocation id(String path) {
            return ResourceLocation.fromNamespaceAndPath(AlekseysPrestige.MODID, path);
        }
    }

    private record Recipe(EmiRecipeCategory category, ResourceLocation id, List<EmiStack> stacks)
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
            return List.of(EmiIngredient.of(stacks));
        }

        @Override
        public List<EmiStack> getOutputs() {
            return List.of(EmiStack.of(Items.DIRT));
        }

        @Override
        public boolean supportsRecipeTree() {
            // The number needed differs from item to item.
            return false;
        }

        @Override
        public int getDisplayWidth() {
            return 76;
        }

        @Override
        public int getDisplayHeight() {
            return 18;
        }

        @Override
        public void addWidgets(WidgetHolder widgets) {
            widgets.addGeneratedSlot(random -> stacks.get(random.nextInt(stacks.size())), id.hashCode(), 0, 0);
            widgets.addFillingArrow(26, 1, 10000);
            widgets.addSlot(EmiStack.of(Items.DIRT), 58, 0).recipeContext(this);
        }
    }
}
