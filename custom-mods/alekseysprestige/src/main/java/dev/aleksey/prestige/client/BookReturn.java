package dev.aleksey.prestige.client;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.net.ReopenPayload;
import dev.ftb.mods.ftblibrary.ui.ScreenWrapper;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * Closing a quest book that was opened from a crafting table, chest, machine or the inventory goes back there.
 * If the menu is still open the same screen is shown again. If it was closed on the way, the server is asked
 * to open the block again.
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
            if (menu == back && menu.getMenu() != mc.player.containerMenu) {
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

    private static boolean isBook(Screen screen) {
        return screen instanceof ScreenWrapper wrapper
                && wrapper.getGui().getClass().getName().startsWith("dev.ftb.mods.ftbquests.");
    }

    private static void restore(Minecraft mc, AbstractContainerScreen<?> screen) {
        if (mc.player.isDeadOrDying()) return;
        if (screen.getMenu() == mc.player.containerMenu) {
            mc.setScreen(screen);
        } else {
            PacketDistributor.sendToServer(new ReopenPayload(screen.getMenu().containerId));
        }
    }
}
