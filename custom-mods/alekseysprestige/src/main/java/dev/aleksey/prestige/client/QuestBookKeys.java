package dev.aleksey.prestige.client;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.ftb.mods.ftblibrary.ui.Panel;
import dev.ftb.mods.ftblibrary.ui.ScreenWrapper;
import dev.ftb.mods.ftblibrary.ui.TextBox;
import dev.ftb.mods.ftblibrary.ui.Widget;
import dev.ftb.mods.ftbquests.client.gui.quests.QuestScreen;
import net.minecraft.client.Minecraft;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ScreenEvent;
import org.lwjgl.glfw.GLFW;

/**
 * The inventory key (Tab for some players) closes the quest book like it closes the inventory. It is handled as
 * Escape, so it does whatever Escape does there, including going back to the menu the book was opened from.
 */
@EventBusSubscriber(modid = AlekseysPrestige.MODID, value = Dist.CLIENT)
public final class QuestBookKeys {
    private QuestBookKeys() {
    }

    @SubscribeEvent
    static void onKey(ScreenEvent.KeyPressed.Pre event) {
        if (!(event.getScreen() instanceof ScreenWrapper wrapper) || !(wrapper.getGui() instanceof QuestScreen gui)
                || !Minecraft.getInstance().options.keyInventory.matches(event.getKeyCode(), event.getScanCode())
                || isTyping(gui)) {
            return;
        }
        event.setCanceled(true);
        wrapper.keyPressed(GLFW.GLFW_KEY_ESCAPE, 0, 0);
    }

    private static boolean isTyping(Panel panel) {
        for (Widget widget : panel.getWidgets()) {
            if (widget instanceof TextBox box && box.isFocused()) return true;
            if (widget instanceof Panel inner && isTyping(inner)) return true;
        }
        return false;
    }
}
