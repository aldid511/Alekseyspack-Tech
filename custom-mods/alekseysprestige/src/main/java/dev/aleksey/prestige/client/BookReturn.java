package dev.aleksey.prestige.client;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.net.ReopenPayload;
import dev.ftb.mods.ftblibrary.ui.ScreenWrapper;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * Closing a quest book that was opened from a crafting table, chest, machine or the inventory goes back there.
 * FTB Library closes the menu when the book closes, which would empty a crafting grid, so BaseScreenMixin
 * keeps it open and the same screen is shown again. If it was closed some other way, the server is asked to
 * open the block again.
 */
@EventBusSubscriber(modid = AlekseysPrestige.MODID, value = Dist.CLIENT)
public final class BookReturn {
    /** Ticks with no screen at all, between a menu and the book, that still count as going from one to the other. */
    private static final int GAP = 10;

    /** The menu screen seen last, and the one to go back to when the book closes. */
    private static AbstractContainerScreen<?> last;
    private static AbstractContainerScreen<?> back;
    private static int gap;

    private BookReturn() {
    }

    @SubscribeEvent
    static void onTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) {
            last = null;
            back = null;
            return;
        }
        Screen screen = mc.screen;
        if (screen instanceof AbstractContainerScreen<?> menu) {
            // The book may put the old screen back by itself, even after its menu was closed.
            if (menu == back && !isOpen(mc, menu)) {
                mc.setScreen(null);
                return;
            }
            last = menu;
            back = null;
            gap = 0;
        } else if (isBook(screen)) {
            if (last != null) {
                back = last;
                last = null;
            }
        } else if (screen == null) {
            if (back != null) {
                restore(mc, back);
                back = null;
            } else if (++gap > GAP) {
                last = null;
            }
        }
    }

    /** Whether closing the quest book now should leave the menu it was opened from open. */
    public static boolean keepsMenuOpen() {
        Minecraft mc = Minecraft.getInstance();
        return mc.player != null && back != null && isOpen(mc, back);
    }

    private static boolean isOpen(Minecraft mc, AbstractContainerScreen<?> screen) {
        // The creative inventory has a menu of its own that only the client knows.
        return screen.getMenu() == mc.player.containerMenu
                || screen instanceof CreativeModeInventoryScreen && mc.player.containerMenu == mc.player.inventoryMenu;
    }

    private static boolean isBook(Screen screen) {
        return screen instanceof ScreenWrapper wrapper
                && wrapper.getGui().getClass().getName().startsWith("dev.ftb.mods.ftbquests.");
    }

    private static void restore(Minecraft mc, AbstractContainerScreen<?> screen) {
        if (mc.player.isDeadOrDying()) return;
        if (isOpen(mc, screen)) {
            mc.setScreen(screen);
        } else {
            PacketDistributor.sendToServer(new ReopenPayload(screen.getMenu().containerId));
        }
    }
}
