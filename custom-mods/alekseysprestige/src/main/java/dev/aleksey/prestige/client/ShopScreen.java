package dev.aleksey.prestige.client;

import dev.aleksey.prestige.net.ActionPayload;
import dev.aleksey.prestige.net.PrestigeSyncPayload;
import java.util.List;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.ConfirmScreen;
import net.minecraft.network.chat.Component;
import net.neoforged.neoforge.network.PacketDistributor;

/** The key shop. It opens after a prestige, and once the leader or an officer closes it, it stays closed until the next one. */
public class ShopScreen extends ListScreen {
    private boolean islands;
    private boolean sure;
    private boolean wasOpen;

    public ShopScreen() {
        super(Component.translatable("gui.alekseysprestige.shop"));
    }

    @Override
    protected void init() {
        super.init();
        var keysTab = addRenderableWidget(new PrestigeUi.GoldButton(font, left() + 8, top() + 20, 84, 16,
                Component.translatable("gui.alekseysprestige.tab_keys"), b -> tab(false)));
        var islandsTab = addRenderableWidget(new PrestigeUi.GoldButton(font, left() + 96, top() + 20, 60, 16,
                Component.translatable("gui.alekseysprestige.tab_islands"), b -> tab(true)));
        keysTab.active = islands;
        islandsTab.active = !islands;
        addRenderableWidget(new PrestigeUi.GoldButton(font, left() + panelWidth() - 130, top() + panelHeight() - 26, 120, 18,
                Component.translatable(sure ? "gui.alekseysprestige.leave_sure" : "gui.alekseysprestige.leave"), b -> onClose()));
    }

    private void tab(boolean toIslands) {
        islands = toIslands;
        sure = false;
        toFirstPage();
    }

    @Override
    protected List<PrestigeSyncPayload.Entry> entries() {
        PrestigeSyncPayload s = PrestigeState.get();
        return islands ? s.islands().stream().filter(e -> e.price() > 0).toList() : s.keys();
    }

    @Override
    protected Component buttonLabel(PrestigeSyncPayload.Entry entry) {
        return entry.owned() ? null : Component.translatable("gui.alekseysprestige.buy", entry.price());
    }

    @Override
    protected boolean buttonActive(PrestigeSyncPayload.Entry entry) {
        PrestigeSyncPayload s = PrestigeState.get();
        return s.canDecide() && s.shopOpen() && s.points() >= entry.price();
    }

    @Override
    protected void press(PrestigeSyncPayload.Entry entry) {
        sure = false;
        ActionPayload buy = new ActionPayload(
                islands ? ActionPayload.Action.BUY_ISLAND : ActionPayload.Action.BUY_KEY, entry.id());
        minecraft.setScreen(new ConfirmScreen(yes -> {
            minecraft.setScreen(this);
            if (yes) PacketDistributor.sendToServer(buy);
        }, Component.translatable("gui.alekseysprestige.lab.confirm_points", entry.price()),
                Component.translatable("gui.alekseysprestige.confirm_shop_text", entry.name(), PrestigeState.get().points())));
    }

    @Override
    protected Component note(PrestigeSyncPayload.Entry entry) {
        return Component.translatable("gui.alekseysprestige.owned");
    }

    @Override
    protected Component emptyText() {
        return Component.translatable(islands ? "gui.alekseysprestige.no_islands" : "gui.alekseysprestige.no_keys");
    }

    /** A teammate closed the shop: nothing left to buy here. */
    @Override
    public void tick() {
        if (wasOpen && !PrestigeState.get().shopOpen()) {
            super.onClose();
            return;
        }
        wasOpen = PrestigeState.get().shopOpen();
        super.tick();
    }

    /** Escape and the Leave button: the first press warns, the second closes the shop for good. */
    @Override
    public void onClose() {
        PrestigeSyncPayload s = PrestigeState.get();
        if (s.shopOpen() && s.canDecide()) {
            if (!sure) {
                sure = true;
                rebuildWidgets();
                return;
            }
            PacketDistributor.sendToServer(new ActionPayload(ActionPayload.Action.CLOSE_SHOP, ""));
        }
        super.onClose();
    }

    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.renderBackground(g, mouseX, mouseY, partialTick);
        PrestigeSyncPayload s = PrestigeState.get();
        String points = String.valueOf(s.points());
        int x = left() + panelWidth() - 12 - font.width(points);
        g.drawString(font, points, x, top() + 24, PrestigeUi.GLOW_HOT, true);
        PrestigeUi.drawPoint(g, x - 11, top() + 24);
        if (sure) {
            g.drawCenteredString(font, Component.translatable("gui.alekseysprestige.leave_hint"),
                    width / 2, top() + panelHeight() + 6, 0xFFFF8A8A);
        }
    }
}
