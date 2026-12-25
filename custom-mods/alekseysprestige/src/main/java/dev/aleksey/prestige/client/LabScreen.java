package dev.aleksey.prestige.client;

import dev.aleksey.prestige.net.LabActionPayload;
import dev.aleksey.prestige.net.LabPayload;
import dev.ftb.mods.ftblibrary.ui.ScreenWrapper;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.ConfirmScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * The Transmutation Lab: a tab for each part of the Work, a button for each of its recipe bundles, and the bundle's items.
 * Nothing scrolls, so a bundle holds at most 27 items and a tab at most 4 bundles; gen-quests.py checks that.
 */
public final class LabScreen extends Screen {
    private static final int COLUMNS = 9;
    private static final int ROWS = 3;
    private static final int CELL_W = 32;
    private static final int CELL_H = 34;
    private static final int PW = COLUMNS * CELL_W + 16;
    private static final int TABS_Y = 20;
    private static final int TAB = 24;
    private static final int BUNDLES_Y = 48;
    private static final int GRID_Y = 68;
    private static final int FOOTER = 52;
    private static final int LINK = 0xFF6FD8FF;
    private static final int LINE = 11;
    private static final int PH = GRID_Y + ROWS * CELL_H + FOOTER;
    private static final int MANY = 5;

    /** The tab and bundle stay as they were when the lab is opened again. */
    private static String tab = "";
    private static String bundle = "";

    /** The lab to come back to when the quest book it opened is closed. */
    private static LabScreen waiting;
    private static boolean sawBook;

    private LabPayload state;
    /** Index of the chosen item, -1 for none. */
    private int chosen = -1;

    private LabScreen(LabPayload state) {
        super(Component.translatable("gui.alekseysprestige.lab"));
        this.state = state;
    }

    static void receive(net.minecraft.client.Minecraft mc, LabPayload payload) {
        if (mc.screen instanceof LabScreen lab) {
            lab.state = payload;
            lab.rebuildWidgets();
        } else if (payload.open()) {
            waiting = null;
            mc.setScreen(new LabScreen(payload));
        } else if (waiting != null) {
            waiting.state = payload;        // a reward claimed in the book changes what the lab shows
        }
    }

    /** Opens the quest book, at a quest if one is named. */
    private void openBook(String quest) {
        waiting = this;
        sawBook = false;
        minecraft.player.connection.sendCommand(quest.isEmpty() ? "ftbquests open_book" : "ftbquests open_book " + quest);
    }

    /** Called every client tick. The book may return here itself; if it closes to the game instead, this puts the lab back. */
    static void tick(net.minecraft.client.Minecraft mc) {
        if (waiting == null) return;
        if (mc.screen instanceof ScreenWrapper) {
            sawBook = true;
        } else if (mc.screen == waiting) {
            if (sawBook) waiting = null;
        } else if (mc.screen == null) {
            LabScreen back = waiting;
            waiting = null;
            if (sawBook) mc.setScreen(back);
        }
    }

    static void forget() {
        waiting = null;
    }

    /** Short enough for a cell: 850, 8.2k, 139k, 1.5M. */
    private static String brief(long n) {
        if (n < 1000) return String.valueOf(n);
        if (n < 10_000 && n % 1000 >= 100) return n / 1000 + "." + n % 1000 / 100 + "k";
        if (n < 1_000_000) return n / 1000 + "k";
        return n / 1_000_000 + (n % 1_000_000 >= 100_000 ? "." + n % 1_000_000 / 100_000 : "") + "M";
    }

    private static String full(long n) {
        return String.format("%,d", n);
    }

    private int left() {
        return (width - PW) / 2;
    }

    private int top() {
        return (height - PH) / 2;
    }

    private List<LabPayload.Bundle> bundles() {
        return state.bundles().stream().filter(b -> b.tab().equals(tab)).toList();
    }

    private LabPayload.Bundle current() {
        return state.bundles().stream().filter(b -> b.id().equals(bundle)).findFirst().orElse(null);
    }

    private static boolean usable(LabPayload.Bundle b) {
        return b.owned() && b.worksFrom().isEmpty();
    }

    /** Grey bundles only: each is waiting on a quest or a chapter. */
    private boolean locked(String tabId) {
        return state.bundles().stream().filter(b -> b.tab().equals(tabId))
                .allMatch(b -> b.owned() ? !b.worksFrom().isEmpty() : !b.opensWith().isEmpty());
    }

    // ---- layout ----

    @Override
    protected void init() {
        addRenderableWidget(new PrestigeUi.GoldButton(font, left() + 6, top() + 4, 44, 14,
                Component.translatable("gui.alekseysprestige.lab.quests"),
                b -> openBook("")));
        if (state.tabs().isEmpty()) return;
        if (state.tabs().stream().noneMatch(t -> t.id().equals(tab))) tab = state.tabs().getFirst().id();
        List<LabPayload.Bundle> here = bundles();
        if (here.stream().noneMatch(b -> b.id().equals(bundle))) {
            bundle = here.isEmpty() ? "" : here.getFirst().id();
            chosen = -1;
        }
        int step = Math.min(TAB + 3, (PW - 12) / state.tabs().size());
        int x = left() + (PW - step * state.tabs().size() + step - TAB) / 2;
        for (LabPayload.Tab t : state.tabs()) {
            addRenderableWidget(new TabButton(x, top() + TABS_Y, t));
            x += step;
        }
        if (!here.isEmpty()) {
            int w = Math.min(110, (PW - 16) / here.size());
            x = left() + (PW - w * here.size()) / 2;
            for (LabPayload.Bundle b : here) {
                addRenderableWidget(new BundleButton(x + 1, top() + BUNDLES_Y, w - 2, b));
                x += w;
            }
        }
        LabPayload.Bundle now = current();
        if (now == null) return;
        addQuestLinks(now);
        int y = top() + PH - 24;
        int right = left() + PW - 8;
        if (now.owned()) {
            LabPayload.Good good = chosen >= 0 && chosen < now.goods().size() ? now.goods().get(chosen) : null;
            for (int times : new int[] {MANY, 1}) {
                right -= 58;
                button(right, y, 56, Component.translatable("gui.alekseysprestige.lab.make" + (times > 1 ? "_many" : ""), times),
                        good != null && usable(now) && state.balance() >= good.cost() * times,
                        new LabActionPayload(LabActionPayload.Action.MAKE, now.id(), chosen, times));
            }
        } else if (now.opensWith().isEmpty()) {
            if (now.points() > 0) {
                right -= 72;
                Button b = buyButton(right, y, 70, Component.translatable("gui.alekseysprestige.lab.points", now.points()),
                        state.canDecide() && state.points() >= now.points(),
                        new LabActionPayload(LabActionPayload.Action.BUY_WITH_POINTS, now.id(), 0, 0),
                        Component.translatable("gui.alekseysprestige.lab.confirm_points", now.points()),
                        Component.translatable("gui.alekseysprestige.lab.confirm_points_text", now.name(), state.points()));
                b.setTooltip(Tooltip.create(Component.translatable(state.canDecide() ? "gui.alekseysprestige.lab.points_hint"
                        : "msg.alekseysprestige.officers_only", state.points())));
            }
            if (now.emc() > 0) {
                Component price = Component.literal(brief(now.emc()) + " " + state.currency());
                int w = Math.max(70, font.width(price) + 10);
                right -= w + 2;
                Button b = buyButton(right, y, w, price, state.balance() >= now.emc(),
                        new LabActionPayload(LabActionPayload.Action.BUY_WITH_EMC, now.id(), 0, 0),
                        Component.translatable("gui.alekseysprestige.lab.confirm_emc", full(now.emc()), state.currency()),
                        Component.translatable("gui.alekseysprestige.lab.confirm_emc_text", now.name(), state.currency()));
                b.setTooltip(Tooltip.create(Component.literal(full(now.emc()) + " " + state.currency())));
            }
        }
    }

    /** The missing quests, each a link into the quest book, under the footer's first line. */
    private void addQuestLinks(LabPayload.Bundle now) {
        int x = left() + 10;
        int y = top() + PH - FOOTER + 5;
        if (!now.opensWith().isEmpty()) {
            for (LabPayload.Quest quest : now.opensWith()) {
                y += LINE;
                addRenderableWidget(new QuestLink(x, y, Component.empty(), quest));
            }
        } else if (!now.worksFrom().isEmpty()) {
            // Recipes already learned show only this; ones still for sale keep their description above it.
            addRenderableWidget(new QuestLink(x, now.owned() ? y : y + LINE,
                    Component.translatable("gui.alekseysprestige.lab.works_from"), now.worksFrom().getFirst()));
        }
    }

    private Button button(int x, int y, int w, Component label, boolean active, LabActionPayload action) {
        Button b = addRenderableWidget(new PrestigeUi.GoldButton(font, x, y, w, 18, label, self -> {
            self.active = false;        // until the server answers
            PacketDistributor.sendToServer(action);
        }));
        b.active = active;
        return b;
    }

    /** A button that spends something for good, so it asks first. */
    private Button buyButton(int x, int y, int w, Component label, boolean active, LabActionPayload action, Component question, Component detail) {
        Button b = addRenderableWidget(new PrestigeUi.GoldButton(font, x, y, w, 18, label,
                self -> minecraft.setScreen(new ConfirmScreen(yes -> {
                    minecraft.setScreen(this);
                    if (yes) PacketDistributor.sendToServer(action);
                }, question, detail))));
        b.active = active;
        return b;
    }

    private int goodAt(double mouseX, double mouseY) {
        LabPayload.Bundle now = current();
        int column = (int) Math.floor((mouseX - left() - 8) / CELL_W);
        int row = (int) Math.floor((mouseY - top() - GRID_Y) / CELL_H);
        if (now == null || column < 0 || column >= COLUMNS || row < 0 || row >= ROWS) return -1;
        int i = row * COLUMNS + column;
        return i < now.goods().size() ? i : -1;
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        int good = goodAt(mouseX, mouseY);
        if (good < 0 || button != 0) return super.mouseClicked(mouseX, mouseY, button);
        chosen = good;
        minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.UI_BUTTON_CLICK, 1f));
        rebuildWidgets();
        return true;
    }

    @Override
    public boolean keyPressed(int key, int scan, int modifiers) {
        if (super.keyPressed(key, scan, modifiers)) return true;
        if (!minecraft.options.keyInventory.matches(key, scan)) return false;
        onClose();
        return true;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    // ---- drawing ----

    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.renderBackground(g, mouseX, mouseY, partialTick);
        int x0 = left();
        int y0 = top();
        PrestigeUi.drawWindow(g, font, x0, y0, PW, PH, title);
        String balance = full(state.balance());
        g.drawString(font, balance, x0 + PW - 8 - font.width(balance), y0 + 7, PrestigeUi.GOLD, true);
        PrestigeUi.drawFlask(g, x0 + PW - 18 - font.width(balance), y0 + 7);
        LabPayload.Bundle now = current();
        if (now == null) {
            g.drawCenteredString(font, Component.translatable("gui.alekseysprestige.lab.empty"), x0 + PW / 2, y0 + GRID_Y + 12, PrestigeUi.MUTED);
            return;
        }
        int hovered = goodAt(mouseX, mouseY);
        boolean usable = usable(now);
        for (int i = 0; i < now.goods().size() && i < ROWS * COLUMNS; i++) {
            LabPayload.Good good = now.goods().get(i);
            int x = x0 + 8 + i % COLUMNS * CELL_W;
            int y = y0 + GRID_Y + i / COLUMNS * CELL_H;
            PrestigeUi.drawPanel(g, x + 1, y + 1, CELL_W - 2, CELL_H - 2, i == chosen || i == hovered);
            g.renderItem(good.stack(), x + 8, y + 4);
            g.renderItemDecorations(font, good.stack(), x + 8, y + 4);
            String cost = brief(good.cost());
            g.drawString(font, cost, x + (CELL_W - font.width(cost)) / 2, y + 23,
                    usable && state.balance() >= good.cost() ? PrestigeUi.GOLD : PrestigeUi.MUTED, true);
            if (!usable) dim(g, x + 1, y + 1, CELL_W - 2, CELL_H - 2);
        }
        drawFooter(g, now);
    }

    private static void dim(GuiGraphics g, int x, int y, int w, int h) {
        g.pose().pushPose();
        g.pose().translate(0, 0, 200);      // over the item
        g.fill(x, y, x + w, y + h, 0x9011081A);
        g.pose().popPose();
    }

    /** One line about the bundle or its lock, then the chosen item beside the buttons. */
    private void drawFooter(GuiGraphics g, LabPayload.Bundle now) {
        int x = left() + 10;
        int y = top() + PH - FOOTER + 5;
        if (!now.opensWith().isEmpty()) {
            g.drawString(font, Component.translatable("gui.alekseysprestige.lab.opens_with" + (now.opensWith().size() > 1 ? "_any" : "")),
                    x, y, PrestigeUi.MUTED, true);
            return;     // the quests are links, added in init
        }
        if (!now.owned()) {
            Component line = Component.literal(now.desc()).append(" ").append(Component.translatable("gui.alekseysprestige.lab.for_sale"));
            g.drawString(font, font.plainSubstrByWidth(line.getString(), PW - 20), x, y, PrestigeUi.TEXT, true);
            return;
        }
        if (now.worksFrom().isEmpty()) {
            g.drawString(font, font.plainSubstrByWidth(now.desc(), PW - 20), x, y, PrestigeUi.MUTED, true);
        }
        if (chosen >= 0 && chosen < now.goods().size()) {
            LabPayload.Good good = now.goods().get(chosen);
            int room = PW - 20 - 120;
            g.drawString(font, font.plainSubstrByWidth(good.stack().getCount() + " " + good.stack().getHoverName().getString(), room),
                    x, y + 14, PrestigeUi.TEXT, true);
            g.drawString(font, font.plainSubstrByWidth(full(good.cost()) + " " + state.currency(), room), x, y + 26, PrestigeUi.GOLD, true);
        } else if (usable(now)) {
            g.drawString(font, Component.translatable("gui.alekseysprestige.lab.choose"), x, y + 20, PrestigeUi.MUTED, true);
        }
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.render(g, mouseX, mouseY, partialTick);
        int i = goodAt(mouseX, mouseY);
        if (i < 0) return;
        LabPayload.Good good = current().goods().get(i);
        List<Component> lines = new ArrayList<>(getTooltipFromItem(minecraft, good.stack()));
        lines.add(Component.literal(good.stack().getCount() + " = " + full(good.cost()) + " " + state.currency()).withColor(PrestigeUi.GOLD & 0xFFFFFF));
        g.renderTooltip(font, lines, Optional.empty(), mouseX, mouseY);
    }

    private final class TabButton extends Button {
        private final LabPayload.Tab shown;

        TabButton(int x, int y, LabPayload.Tab shown) {
            super(x, y, TAB, TAB, Component.literal(shown.name()), b -> {
                tab = shown.id();
                bundle = "";
                LabScreen.this.rebuildWidgets();
            }, DEFAULT_NARRATION);
            this.shown = shown;
            setTooltip(Tooltip.create(locked(shown.id())
                    ? Component.translatable("gui.alekseysprestige.lab.tab_locked", shown.name())
                    : Component.literal(shown.name())));
        }

        @Override
        protected void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            boolean current = shown.id().equals(tab);
            PrestigeUi.drawPanel(g, getX(), getY(), width, height, current || isHoveredOrFocused());
            if (current) g.fill(getX() + 1, getY() + height - 3, getX() + width - 1, getY() + height - 1, PrestigeUi.GOLD);
            g.renderItem(shown.icon(), getX() + 4, getY() + 3);
            if (locked(shown.id())) {
                g.pose().pushPose();
                g.pose().translate(0, 0, 200);      // over the icon
                g.fill(getX() + 1, getY() + 1, getX() + width - 1, getY() + height - 1, 0x66FF4A5A);
                g.pose().popPose();
            }
        }
    }

    /** Gold when the recipes work, white when they can be bought, grey while something is missing. */
    private final class BundleButton extends Button {
        private final LabPayload.Bundle shown;

        BundleButton(int x, int y, int w, LabPayload.Bundle shown) {
            super(x, y, w, 16, Component.literal(shown.name()), b -> {
                bundle = shown.id();
                chosen = -1;
                LabScreen.this.rebuildWidgets();
            }, DEFAULT_NARRATION);
            this.shown = shown;
            setTooltip(Tooltip.create(Component.literal(shown.name() + "\n" + shown.desc())));
        }

        @Override
        protected void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            PrestigeUi.drawPanel(g, getX(), getY(), width, height, shown.id().equals(bundle) || isHoveredOrFocused());
            int color = usable(shown) ? PrestigeUi.GOLD : !shown.owned() && shown.opensWith().isEmpty() ? PrestigeUi.TEXT : 0xFF8A8098;
            String name = font.plainSubstrByWidth(shown.name(), width - 6);
            g.drawString(font, name, getX() + (width - font.width(name)) / 2, getY() + 4, color, true);
        }
    }

    /** A quest's name and chapter, blue and underlined. Clicking it shows the quest in the book. */
    private final class QuestLink extends Button {
        private final Component prefix;
        private final String link;

        QuestLink(int x, int y, Component prefix, LabPayload.Quest quest) {
            super(x, y, 0, 10, Component.translatable("gui.alekseysprestige.lab.quest_link", quest.title(), quest.chapter()),
                    b -> openBook(quest.id()), DEFAULT_NARRATION);
            this.prefix = prefix;
            link = font.plainSubstrByWidth(getMessage().getString(), PW - 20 - font.width(prefix));
            setWidth(font.width(prefix) + font.width(link));
            setTooltip(Tooltip.create(Component.translatable("gui.alekseysprestige.lab.quest_hint", quest.title(), quest.chapter())));
        }

        @Override
        protected void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            g.drawString(font, prefix, getX(), getY(), PrestigeUi.MUTED, true);
            int x = getX() + font.width(prefix);
            int color = isHoveredOrFocused() ? 0xFFFFFFFF : LINK;
            g.drawString(font, link, x, getY(), color, true);
            g.fill(x, getY() + 9, x + font.width(link), getY() + 10, color);
        }
    }
}
