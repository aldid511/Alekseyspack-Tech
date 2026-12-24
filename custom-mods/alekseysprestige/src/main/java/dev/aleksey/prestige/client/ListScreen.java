package dev.aleksey.prestige.client;

import dev.aleksey.prestige.net.PrestigeSyncPayload;
import java.util.List;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;

/**
 * A window with a paged list of keys or islands, each with one button. It grows with the screen, and descriptions wrap
 * over two lines. Shared by the shop and the gates.
 */
abstract class ListScreen extends Screen {
    private static final int ROW = 38;
    private static final int DESC_LINES = 2;
    private static final int MAX_ROWS = 8;
    private static final int TOP = 44;
    private static final int BOTTOM = 34;
    private static final int BUTTON = 64;

    private int page;
    private PrestigeSyncPayload shown;

    protected ListScreen(Component title) {
        super(title);
    }

    protected abstract List<PrestigeSyncPayload.Entry> entries();

    /** The button for an entry, or null for none. */
    protected abstract Component buttonLabel(PrestigeSyncPayload.Entry entry);

    protected abstract boolean buttonActive(PrestigeSyncPayload.Entry entry);

    protected abstract void press(PrestigeSyncPayload.Entry entry);

    /** The small text on the right of an entry without a button. */
    protected abstract Component note(PrestigeSyncPayload.Entry entry);

    protected abstract Component emptyText();

    protected int rows() {
        return Math.max(2, Math.min(MAX_ROWS, (height - 20 - TOP - BOTTOM) / ROW));
    }

    protected int panelWidth() {
        return Math.min(width - 16, Math.max(280, Math.min(460, width * 3 / 5)));
    }

    protected int panelHeight() {
        return TOP + rows() * ROW + BOTTOM;
    }

    protected int left() {
        return (width - panelWidth()) / 2;
    }

    protected int top() {
        return (height - panelHeight()) / 2;
    }

    protected void toFirstPage() {
        page = 0;
        rebuildWidgets();
    }

    private List<PrestigeSyncPayload.Entry> visible() {
        List<PrestigeSyncPayload.Entry> all = entries();
        return all.subList(Math.min(all.size(), page * rows()), Math.min(all.size(), (page + 1) * rows()));
    }

    @Override
    protected void init() {
        shown = PrestigeState.get();
        int pages = Math.max(1, (entries().size() + rows() - 1) / rows());
        page = Math.min(page, pages - 1);
        int y = top() + TOP;
        for (PrestigeSyncPayload.Entry entry : visible()) {
            Component label = buttonLabel(entry);
            if (label != null) {
                var button = addRenderableWidget(new PrestigeUi.GoldButton(font, left() + panelWidth() - BUTTON - 16, y + (ROW - 2 - 18) / 2, BUTTON, 18, label, b -> press(entry)));
                button.active = buttonActive(entry);
            }
            y += ROW;
        }
        if (pages > 1) {
            int by = top() + panelHeight() - 26;
            var back = addRenderableWidget(new PrestigeUi.GoldButton(font, left() + 10, by, 20, 18, Component.literal("<"), b -> turn(-1)));
            var next = addRenderableWidget(new PrestigeUi.GoldButton(font, left() + 34, by, 20, 18, Component.literal(">"), b -> turn(1)));
            back.active = page > 0;
            next.active = page < pages - 1;
        }
    }

    private void turn(int by) {
        page += by;
        rebuildWidgets();
    }

    /** A purchase arrives as a new state from the server. */
    @Override
    public void tick() {
        if (shown != PrestigeState.get()) rebuildWidgets();
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.renderBackground(g, mouseX, mouseY, partialTick);
        int pw = panelWidth();
        PrestigeUi.drawWindow(g, font, left(), top(), pw, panelHeight(), title);
        int y = top() + TOP;
        int x = left() + 16;
        if (entries().isEmpty()) g.drawCenteredString(font, emptyText(), left() + pw / 2, y + 20, PrestigeUi.MUTED);
        for (PrestigeSyncPayload.Entry entry : visible()) {
            boolean button = buttonLabel(entry) != null;
            PrestigeUi.drawPanel(g, left() + 8, y, pw - 16, ROW - 2, entry.owned());
            Component note = button ? null : note(entry);
            int room = pw - 32 - (button ? BUTTON : font.width(note)) - 10;
            List<FormattedCharSequence> desc = entry.desc().isEmpty() ? List.of() : font.split(Component.literal(entry.desc()), room);
            desc = desc.subList(0, Math.min(DESC_LINES, desc.size()));
            int ty = y + (ROW - 2 - 9 - 11 * desc.size()) / 2 + 1;
            g.drawString(font, entry.name(), x, ty, entry.owned() ? PrestigeUi.GLOW_HOT : PrestigeUi.TEXT, true);
            for (FormattedCharSequence line : desc) {
                ty += 11;
                g.drawString(font, line, x, ty, PrestigeUi.MUTED, true);
            }
            if (!button) g.drawString(font, note, left() + pw - 16 - font.width(note), y + (ROW - 2 - 8) / 2, PrestigeUi.GOLD, true);
            y += ROW;
        }
    }
}
