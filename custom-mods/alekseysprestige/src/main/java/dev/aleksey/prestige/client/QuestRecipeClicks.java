package dev.aleksey.prestige.client;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.emi.emi.api.EmiApi;
import dev.emi.emi.api.stack.EmiStack;
import dev.ftb.mods.ftblibrary.ui.ScreenWrapper;
import dev.ftb.mods.ftbquests.client.gui.quests.ValidItemsScreen;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.EffectRenderingInventoryScreen;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ScreenEvent;
import org.lwjgl.glfw.GLFW;

/**
 * Left click on an item in the quest book's "Valid items" window opens its recipe in EMI.
 * FTB Quests only does this for JEI and REI.
 */
@EventBusSubscriber(modid = AlekseysPrestige.MODID, value = Dist.CLIENT)
public final class QuestRecipeClicks {
    /** The quest window to go back to when the recipe is closed. */
    private static Screen returnTo;

    private QuestRecipeClicks() {
    }

    @SubscribeEvent
    static void onClick(ScreenEvent.MouseButtonPressed.Pre event) {
        if (event.getButton() != GLFW.GLFW_MOUSE_BUTTON_LEFT || !ModList.get().isLoaded("emi")) {
            return;
        }
        if (!(event.getScreen() instanceof ScreenWrapper wrapper) || !(wrapper.getGui() instanceof ValidItemsScreen gui)) {
            return;
        }
        gui.getIngredientUnderMouse().ifPresent(hovered -> {
            if (hovered.ingredient() instanceof ItemStack stack && !stack.isEmpty()) {
                open(wrapper, stack);
                event.setCanceled(true);
            }
        });
    }

    private static void open(Screen quests, ItemStack stack) {
        Minecraft mc = Minecraft.getInstance();
        returnTo = null;
        EmiApi.displayRecipes(EmiStack.of(stack));
        if (mc.screen instanceof EffectRenderingInventoryScreen) {
            mc.setScreen(quests); // no recipe: EMI only opened the inventory behind it
        } else if (mc.screen != quests) {
            returnTo = quests;
        }
    }

    /** EMI closes a recipe back to an inventory screen; show the quest window again instead. */
    @SubscribeEvent
    static void onOpening(ScreenEvent.Opening event) {
        if (returnTo != null && event.getNewScreen() instanceof EffectRenderingInventoryScreen) {
            event.setNewScreen(returnTo);
            returnTo = null;
        }
    }

    @SubscribeEvent
    static void onClosing(ScreenEvent.Closing event) {
        if (event.getScreen() instanceof EffectRenderingInventoryScreen) {
            returnTo = null;
        }
    }
}
