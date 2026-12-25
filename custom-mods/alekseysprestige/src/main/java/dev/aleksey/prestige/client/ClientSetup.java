package dev.aleksey.prestige.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.lab.LabMark;
import dev.aleksey.prestige.net.CutscenePayload;
import dev.aleksey.prestige.net.LabPayload;
import dev.aleksey.prestige.net.OpenScreenPayload;
import java.util.List;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterGuiLayersEvent;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;

/**
 * Client wiring: the counters for points and hub EMC in the bottom left corner, a key to open the prestige window (P), and a button
 * for it above the inventory.
 */
public final class ClientSetup {
    private ClientSetup() {}

    public static final KeyMapping OPEN_KEY = new KeyMapping("key.alekseysprestige.open",
            InputConstants.KEY_P, "key.categories.alekseysprestige");

    public static void startCutscene(List<CutscenePayload.Line> lines) {
        CutsceneScreen.start(lines);
        Minecraft.getInstance().setScreen(new CutsceneScreen());
    }

    public static void open(int screen, String focus) {
        if (CutsceneScreen.isRunning()) return;     // it opens the shop itself when it ends
        Minecraft.getInstance().setScreen(switch (screen) {
            case OpenScreenPayload.SHOP -> new ShopScreen();
            case OpenScreenPayload.ISLANDS -> GateScreen.of(focus);
            default -> new PrestigeScreen();
        });
    }

    public static void showLab(LabPayload payload) {
        LabScreen.receive(Minecraft.getInstance(), payload);
    }

    @EventBusSubscriber(modid = AlekseysPrestige.MODID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
    public static final class ModEvents {
        @SubscribeEvent
        public static void registerKeys(RegisterKeyMappingsEvent event) {
            event.register(OPEN_KEY);
        }

        @SubscribeEvent
        public static void registerLayers(RegisterGuiLayersEvent event) {
            event.registerAboveAll(AlekseysPrestige.id("prestige_points"), ClientSetup::renderHud);
        }
    }

    @EventBusSubscriber(modid = AlekseysPrestige.MODID, value = Dist.CLIENT)
    public static final class GameEvents {
        @SubscribeEvent
        public static void onTick(ClientTickEvent.Post event) {
            Minecraft mc = Minecraft.getInstance();
            if (mc.player == null) return;
            LabScreen.tick(mc);
            // Changing dimension or a menu the server closes can take the cutscene off the screen.
            if (CutsceneScreen.isRunning() && mc.screen == null) mc.setScreen(new CutsceneScreen());
            while (OPEN_KEY.consumeClick()) {
                if (mc.screen == null) mc.setScreen(new PrestigeScreen());
            }
        }

        @SubscribeEvent
        public static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
            PrestigeState.clear();
            CutsceneScreen.stop();
            LabScreen.forget();
        }

        @SubscribeEvent
        public static void onTooltip(ItemTooltipEvent event) {
            CobbleGenTooltipFix.apply(event.getItemStack(), event.getToolTip());
            if (LabMark.isMarked(event.getItemStack())) {
                event.getToolTip().add(Component.translatable("gui.alekseysprestige.lab.mark").withStyle(ChatFormatting.LIGHT_PURPLE));
            }
        }

        @SubscribeEvent
        public static void onInventoryInit(ScreenEvent.Init.Post event) {
            if (!(event.getScreen() instanceof InventoryScreen inventory)) return;
            Minecraft mc = Minecraft.getInstance();
            event.addListener(new PrestigeUi.GoldButton(mc.font, inventory.getGuiLeft() + inventory.getXSize() - 60,
                    inventory.getGuiTop() - 17, 60, 14, Component.translatable("gui.alekseysprestige.title"),
                    b -> mc.setScreen(new PrestigeScreen())));
        }
    }

    private static void renderHud(GuiGraphics g, DeltaTracker delta) {
        Minecraft mc = Minecraft.getInstance();
        if (CutsceneScreen.isRunning() && mc.screen == null) {
            g.fill(0, 0, g.guiWidth(), g.guiHeight(), 0xFF000000);     // until onTick puts the cutscene back
            return;
        }
        if (mc.options.hideGui || mc.player == null || mc.screen != null || mc.getDebugOverlay().showDebugScreen()) return;
        int y = g.guiHeight() - 14;
        PrestigeUi.drawPoint(g, 6, y);
        g.drawString(mc.font, String.valueOf(PrestigeState.get().points()), 17, y, PrestigeUi.GLOW_HOT, true);
        PrestigeUi.drawFlask(g, 6, y - 12);
        g.drawString(mc.font, String.format("%,d", PrestigeState.get().essence()), 17, y - 12, PrestigeUi.GOLD, true);
    }
}
