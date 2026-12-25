package dev.aleksey.prestige.client;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.emi.emi.api.EmiEntrypoint;
import dev.emi.emi.api.EmiPlugin;
import dev.emi.emi.api.EmiRegistry;
import dev.emi.emi.api.recipe.EmiRecipe;
import dev.emi.emi.api.recipe.EmiRecipeCategory;
import dev.emi.emi.api.recipe.VanillaEmiRecipeCategories;
import dev.emi.emi.api.stack.EmiIngredient;
import dev.emi.emi.api.stack.EmiStack;
import dev.emi.emi.api.widget.WidgetHolder;
import net.minecraft.client.Minecraft;
import net.minecraft.core.RegistryAccess;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.ItemTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingRecipe;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.ShapedRecipe;

/**
 * One "any log to any planks" page instead of one for each wood, and the same for stairs, slabs
 * and the other families. The slots change together, so each page always shows a real recipe.
 * Only what EMI shows changes: the recipes themselves are untouched.
 */
@EmiEntrypoint
public class VariantEmiPlugin implements EmiPlugin {
    private static final List<TagKey<Item>> FAMILIES = List.of(
            ItemTags.PLANKS, ItemTags.STAIRS, ItemTags.SLABS, ItemTags.WALLS, ItemTags.FENCES,
            ItemTags.FENCE_GATES, ItemTags.DOORS, ItemTags.TRAPDOORS, ItemTags.BUTTONS,
            ItemTags.WOODEN_PRESSURE_PLATES, ItemTags.SIGNS, ItemTags.HANGING_SIGNS, ItemTags.BOATS);
    /** Fewer than this many alike are clearer as they are. */
    private static final int MIN_ALIKE = 3;

    private record Row(ResourceLocation id, List<Ingredient> inputs, ItemStack output) {
    }

    /** Recipes with the same layout and output count. Width 0 means shapeless. */
    private record Shape(TagKey<Item> family, int width, int count, List<Boolean> filled) {
    }

    @Override
    public void register(EmiRegistry registry) {
        if (Minecraft.getInstance().level == null) {
            return;
        }
        RegistryAccess access = Minecraft.getInstance().level.registryAccess();
        Map<Shape, List<Row>> alike = new LinkedHashMap<>();
        for (RecipeHolder<CraftingRecipe> holder
                : registry.getRecipeManager().getAllRecipesFor(RecipeType.CRAFTING)) {
            CraftingRecipe recipe = holder.value();
            ItemStack output = recipe.getResultItem(access);
            List<Ingredient> inputs = recipe.getIngredients();
            if (recipe.isSpecial() || output.isEmpty() || inputs.isEmpty()) {
                continue;
            }
            for (TagKey<Item> family : FAMILIES) {
                if (output.is(family)) {
                    int width = recipe instanceof ShapedRecipe shaped ? shaped.getWidth() : 0;
                    Shape shape = new Shape(family, width, output.getCount(),
                            inputs.stream().map(input -> !input.isEmpty()).toList());
                    alike.computeIfAbsent(shape, key -> new ArrayList<>())
                            .add(new Row(holder.id(), inputs, output));
                    break;
                }
            }
        }

        Set<ResourceLocation> replaced = new HashSet<>();
        int page = 0;
        for (Map.Entry<Shape, List<Row>> entry : alike.entrySet()) {
            List<Row> rows = entry.getValue();
            if (rows.size() < MIN_ALIKE) {
                continue;
            }
            rows.forEach(row -> replaced.add(row.id()));
            registry.addRecipe(new Recipe(ResourceLocation.fromNamespaceAndPath(AlekseysPrestige.MODID,
                    "/any/" + entry.getKey().family().location().getPath() + "/" + page++),
                    entry.getKey().width(), rows));
        }
        registry.removeRecipes(recipe -> recipe.getId() != null && replaced.contains(recipe.getId()));
    }

    private record Recipe(ResourceLocation id, int width, List<Row> rows) implements EmiRecipe {
        @Override
        public EmiRecipeCategory getCategory() {
            return VanillaEmiRecipeCategories.CRAFTING;
        }

        @Override
        public ResourceLocation getId() {
            return id;
        }

        @Override
        public List<EmiIngredient> getInputs() {
            List<EmiIngredient> inputs = new ArrayList<>();
            for (int slot = 0; slot < 9; slot++) {
                int index = index(slot);
                if (index < 0) {
                    inputs.add(EmiStack.EMPTY);
                    continue;
                }
                List<EmiStack> choices = new ArrayList<>();
                Set<Item> seen = new HashSet<>();
                for (Row row : rows) {
                    for (ItemStack stack : row.inputs().get(index).getItems()) {
                        if (seen.add(stack.getItem())) {
                            choices.add(EmiStack.of(stack));
                        }
                    }
                }
                inputs.add(EmiIngredient.of(choices));
            }
            return inputs;
        }

        @Override
        public List<EmiStack> getOutputs() {
            return rows.stream().map(row -> EmiStack.of(row.output())).toList();
        }

        @Override
        public boolean supportsRecipeTree() {
            // A tree would have to pick one variant.
            return false;
        }

        @Override
        public int getDisplayWidth() {
            return 118;
        }

        @Override
        public int getDisplayHeight() {
            return 54;
        }

        @Override
        public void addWidgets(WidgetHolder widgets) {
            // The same number on every slot makes them all pick the same row.
            int together = id.hashCode();
            for (int slot = 0; slot < 9; slot++) {
                int index = index(slot);
                int x = slot % 3 * 18;
                int y = slot / 3 * 18;
                if (index < 0) {
                    widgets.addSlot(EmiStack.EMPTY, x, y);
                } else {
                    widgets.addGeneratedSlot(random -> EmiIngredient.of(
                            rows.get(random.nextInt(rows.size())).inputs().get(index)), together, x, y);
                }
            }
            if (width == 0) {
                widgets.addTexture(dev.emi.emi.api.render.EmiTexture.SHAPELESS, 97, 0);
            }
            widgets.addFillingArrow(60, 18, 5000);
            widgets.addGeneratedSlot(random -> EmiStack.of(rows.get(random.nextInt(rows.size())).output()),
                    together, 92, 14).large(true).recipeContext(this);
        }

        /** Which ingredient goes in this slot of the 3x3 grid, or -1 for none. */
        private int index(int slot) {
            int index = slot;
            if (width > 0) {
                if (slot % 3 >= width) {
                    return -1;
                }
                index = slot / 3 * width + slot % 3;
            }
            List<Ingredient> first = rows.get(0).inputs();
            return index < first.size() && !first.get(index).isEmpty() ? index : -1;
        }
    }
}
