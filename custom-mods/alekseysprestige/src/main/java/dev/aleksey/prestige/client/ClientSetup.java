package dev.aleksey.prestige.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.net.PrestigeSyncPayload;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.network.chat.Component;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.ScreenEvent;

/**
 * Client wiring: the HUD bar, a key to open the window (P), and a red button above the inventory
 * panel that opens it too and shows the XP when hovered.
 */
public final class ClientSetup {
    private ClientSetup() {}

    public static final KeyMapping OPEN_KEY = new KeyMapping("key.alekseysprestige.open",
            InputConstants.KEY_P, "key.categories.alekseysprestige");

    private static final PrestigeUi.Bar HUD_BAR = new PrestigeUi.Bar();
    private static PrestigeUi.RedButton inventoryButton;

    @EventBusSubscriber(modid = AlekseysPrestige.MODID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
    public static final class ModEvents {
        @SubscribeEvent
        public static void registerKeys(RegisterKeyMappingsEvent event) {
            event.register(OPEN_KEY);
        }

        @SubscribeEvent
        public static void registerLayers(RegisterGuiLayersEvent event) {
            event.registerAboveAll(AlekseysPrestige.id("prestige_bar"), ClientSetup::renderHud);
        }
    }

    @EventBusSubscriber(modid = AlekseysPrestige.MODID, value = Dist.CLIENT)
    public static final class GameEvents {
        @SubscribeEvent
        public static void onTick(ClientTickEvent.Post event) {
            Minecraft mc = Minecraft.getInstance();
            while (OPEN_KEY.consumeClick()) {
                if (mc.player != null && mc.screen == null) mc.setScreen(new PrestigeScreen());
            }
        }

        @SubscribeEvent
        public static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
            PrestigeState.clear();
        }

        @SubscribeEvent
        public static void onInventoryInit(ScreenEvent.Init.Post event) {
            if (!(event.getScreen() instanceof InventoryScreen)) return;
            Minecraft mc = Minecraft.getInstance();
            PrestigeSyncPayload state = PrestigeState.get();
            inventoryButton = new PrestigeUi.RedButton(0, 0, 46, 11,
                    Component.translatable("gui.alekseysprestige.button"), mc.font, 0.8f,
                    b -> mc.setScreen(new PrestigeScreen()));
            inventoryButton.setTooltip(Tooltip.create(
                    Component.translatable("gui.alekseysprestige.hover_xp", state.xp(), state.xpNeeded())));
            event.addListener(inventoryButton);
        }

        @SubscribeEvent
        public static void onScreenRender(ScreenEvent.Render.Pre event) {
            // the recipe book moves the panel, so follow it
            if (event.getScreen() instanceof InventoryScreen screen && inventoryButton != null) {
                inventoryButton.setPosition(screen.getGuiLeft() + screen.getXSize() - 46, screen.getGuiTop() - 13);
            }
        }
    }

    private static String rankText() {
        return Component.translatable("gui.alekseysprestige.rank", PrestigeState.get().rank()).getString();
    }

    private static void renderHud(GuiGraphics g, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.options.hideGui || mc.screen != null || mc.getDebugOverlay().showDebugScreen() || mc.player == null) return;
        int x = PrestigeUi.hudBarX();
        int y = PrestigeUi.hudBarY(g.guiHeight());
        HUD_BAR.draw(g, x, y, PrestigeUi.hudBarWidth(g.guiWidth()), PrestigeUi.HUD_BAR_HEIGHT, PrestigeState.fraction());
        g.pose().pushPose();
        g.pose().translate(x - 1, y - 11, 0);
        g.pose().scale(0.8f, 0.8f, 1f);
        g.drawString(mc.font, rankText(), 0, 0, 0xFFFFFFFF, true);
        g.pose().popPose();
    }
}
