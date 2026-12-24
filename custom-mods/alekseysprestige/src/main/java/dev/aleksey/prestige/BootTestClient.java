package dev.aleksey.prestige;

import net.minecraft.client.Minecraft;

final class BootTestClient {
    static void close() {
        var mc = Minecraft.getInstance();
        mc.execute(() -> { dev.aleksey.prestige.client.CutsceneScreen.stop(); mc.setScreen(null); });
    }

    static void respawn() {
        var mc = Minecraft.getInstance();
        mc.execute(() -> { mc.player.respawn(); mc.setScreen(null); });
    }

    static void press() {
        Minecraft.getInstance().execute(() -> {
            for (var c : Minecraft.getInstance().screen.children()) if (c instanceof net.minecraft.client.gui.components.Button b) b.onPress();
        });
    }
}
