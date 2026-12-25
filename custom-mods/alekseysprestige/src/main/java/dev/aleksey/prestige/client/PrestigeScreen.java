package dev.aleksey.prestige.client;

import dev.aleksey.prestige.net.ActionPayload;
import dev.aleksey.prestige.net.PrestigeSyncPayload;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.neoforged.neoforge.network.PacketDistributor;

/** The prestige window: the team's points, how the run is going, and the Prestige button, which asks twice. */
public class PrestigeScreen extends Screen {
    private static final int PW = 230;
    private static final int PH = 228;

    private Button button;
    private Button delete;
    private Button home;
    private boolean sure;

    public PrestigeScreen() {
        super(Component.translatable("gui.alekseysprestige.title"));
    }

    @Override
    protected void init() {
        int px = (width - PW) / 2;
        int py = (height - PH) / 2;
        button = addRenderableWidget(new PrestigeUi.GoldButton(font, px + 10, py + PH - 52, PW - 20, 20, Component.empty(), b -> press()));
        home = addRenderableWidget(new PrestigeUi.GoldButton(font, px + 10, py + PH - 26, PW / 2 - 13, 18,
                Component.translatable("gui.alekseysprestige.set_home"), b -> {
                    PacketDistributor.sendToServer(new ActionPayload(ActionPayload.Action.SET_HOME, ""));
                    onClose();      // so the answer can be read
                }));
        delete = addRenderableWidget(new PrestigeUi.GoldButton(font, px + PW / 2 + 3, py + PH - 26, PW / 2 - 13, 18,
                Component.translatable("gui.alekseysprestige.delete_island"), b -> minecraft.setScreen(new DeleteIslandScreen())));
        refresh();
    }

    @Override
    public void tick() {
        refresh();
    }

    private void refresh() {
        PrestigeSyncPayload s = PrestigeState.get();
        delete.active = s.canDecide() && s.hasIsland() && !s.shopOpen();
        home.active = s.canDecide() && s.hasIsland();
        button.active = s.canDecide() && (s.shopOpen() || s.runPoints() > 0);
        button.setMessage(Component.translatable("gui.alekseysprestige." + (s.shopOpen() ? "open_shop" : sure ? "button_sure" : "button")));
    }

    private void press() {
        if (PrestigeState.get().shopOpen()) {
            minecraft.setScreen(new ShopScreen());
        } else if (!sure) {
            sure = true;
            refresh();
        } else {
            PacketDistributor.sendToServer(new ActionPayload(ActionPayload.Action.PRESTIGE, ""));
            onClose();
        }
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.renderBackground(g, mouseX, mouseY, partialTick);
        PrestigeSyncPayload s = PrestigeState.get();
        int px = (width - PW) / 2;
        int py = (height - PH) / 2;
        PrestigeUi.drawWindow(g, font, px, py, PW, PH, title);
        PrestigeUi.drawBalance(g, font, px + 10, py + 22, PW - 20, 44,
                Component.translatable("gui.alekseysprestige.points"), String.valueOf(s.points()));
        PrestigeUi.drawField(g, font, px + 10, py + 72, PW - 20, 16,
                Component.translatable("gui.alekseysprestige.run_points"), String.valueOf(s.runPoints()));
        PrestigeUi.drawField(g, font, px + 10, py + 90, PW - 20, 16,
                Component.translatable("gui.alekseysprestige.quests"), String.valueOf(s.questsTotal()));
        PrestigeUi.drawField(g, font, px + 10, py + 108, PW - 20, 16,
                Component.translatable("gui.alekseysprestige.count"), String.valueOf(s.runs()));

        String hint = s.shopOpen() ? "hint_shop" : !s.canDecide() ? "hint_leader" : s.runPoints() < 1 ? "hint_earn" : sure ? "hint_sure" : "hint";
        int y = py + 129;
        for (var line : font.split(Component.translatable("gui.alekseysprestige." + hint), PW - 20)) {
            g.drawCenteredString(font, line, px + PW / 2, y, sure ? 0xFFFF8A8A : PrestigeUi.MUTED);
            y += 10;
        }
    }
}
