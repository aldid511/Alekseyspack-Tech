package dev.aleksey.prestige.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.aleksey.prestige.AlekseysPrestige;
import dev.ftb.mods.ftblibrary.ui.Panel;
import dev.ftb.mods.ftblibrary.ui.ScreenWrapper;
import dev.ftb.mods.ftblibrary.ui.Widget;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import org.lwjgl.glfw.GLFW;

/** Throwaway: presses real keys in the quest book and reports what is on screen. */
@EventBusSubscriber(modid = AlekseysPrestige.MODID, value = Dist.CLIENT)
public final class BookTest {
    private static int tick;

    private static void say(String text) {
        System.out.println("BOOKTEST " + text);
    }

    private static void press(Minecraft mc, int key) {
        long w = mc.getWindow().getWindow();
        int scan = GLFW.glfwGetKeyScancode(key);
        mc.keyboardHandler.keyPress(w, key, scan, GLFW.GLFW_PRESS, 0);
        mc.keyboardHandler.keyPress(w, key, scan, GLFW.GLFW_RELEASE, 0);
    }

    private static void widgets(Panel panel, java.util.Set<String> seen) {
        for (Widget widget : panel.getWidgets()) {
            seen.add(widget.getClass().getSimpleName());
            if (widget instanceof Panel inner) widgets(inner, seen);
        }
    }

    private static void report(Minecraft mc, String when) {
        String screen = mc.screen == null ? "none" : mc.screen.getClass().getSimpleName();
        if (mc.screen instanceof ScreenWrapper w) {
            screen = w.getGui().getClass().getSimpleName();
            if (w.getGui() instanceof Panel p) {
                var seen = new java.util.TreeSet<String>();
                widgets(p, seen);
                screen += " " + seen;
            }
        }
        say(when + ": " + screen);
    }

    private static void book(Minecraft mc, String quest) {
        mc.player.connection.sendCommand("ftbquests open_book" + quest);
    }

    @SubscribeEvent
    static void onTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) return;
        switch (++tick - 1200) {
            case 0 -> {
                mc.setScreen(null);
                mc.options.keyInventory.setKey(InputConstants.Type.KEYSYM.getOrCreate(GLFW.GLFW_KEY_TAB));
                KeyMapping.resetMapping();
                book(mc, "");
            }
            case 40 -> { report(mc, "1 book from world"); press(mc, GLFW.GLFW_KEY_TAB); }
            case 60 -> { report(mc, "1 after Tab"); mc.setScreen(new InventoryScreen(mc.player)); }
            case 80 -> book(mc, "");
            case 120 -> { report(mc, "2 book over inventory"); press(mc, GLFW.GLFW_KEY_TAB); }
            case 140 -> { report(mc, "2 after Tab"); press(mc, GLFW.GLFW_KEY_TAB); }
            case 160 -> {
                report(mc, "2 after second Tab");
                String lab = "7A992470E2A7ECC0";
                book(mc, " " + lab);
            }
            case 200 -> { report(mc, "3 quest open"); press(mc, GLFW.GLFW_KEY_TAB); }
            case 220 -> { report(mc, "3 after Tab"); press(mc, GLFW.GLFW_KEY_TAB); }
            case 240 -> { report(mc, "3 after second Tab"); book(mc, ""); }
            case 280 -> { press(mc, GLFW.GLFW_KEY_E); }
            case 300 -> { report(mc, "4 E, not bound to inventory"); say("END"); }
            default -> { }
        }
    }
}
