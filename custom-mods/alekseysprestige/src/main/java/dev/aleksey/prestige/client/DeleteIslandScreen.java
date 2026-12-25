package dev.aleksey.prestige.client;

import dev.aleksey.prestige.net.ActionPayload;
import java.util.List;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.neoforged.neoforge.network.PacketDistributor;

/** Deleting an island can't be undone: the button wakes only after DELETE is typed and five seconds have passed. */
public final class DeleteIslandScreen extends Screen {
    private static final int PW = 230;
    private static final int TEXT_TOP = 26;
    private static final int BOTTOM = 58;
    private static final int WAIT_TICKS = 100;
    private static final String WORD = "DELETE";

    private List<FormattedCharSequence> text = List.of();
    private EditBox box;
    private Button yes;
    private int ticks;

    public DeleteIslandScreen() {
        super(Component.translatable("gui.alekseysprestige.delete_island"));
    }

    private int panelHeight() {
        return TEXT_TOP + text.size() * 10 + BOTTOM;
    }

    private int left() {
        return (width - PW) / 2;
    }

    private int top() {
        return (height - panelHeight()) / 2;
    }

    @Override
    protected void init() {
        text = font.split(Component.translatable("gui.alekseysprestige.delete_warning"), PW - 24);
        String typed = box == null ? "" : box.getValue();
        int y = top() + panelHeight() - 50;
        box = addRenderableWidget(new EditBox(font, left() + 12, y, PW - 24, 18, Component.literal(WORD)));
        box.setValue(typed);
        box.setHint(Component.translatable("gui.alekseysprestige.delete_type"));
        yes = addRenderableWidget(new PrestigeUi.GoldButton(font, left() + 12, y + 24, 100, 18, Component.empty(), b -> {
            PacketDistributor.sendToServer(new ActionPayload(ActionPayload.Action.DELETE_ISLAND, ""));
            onClose();
        }));
        addRenderableWidget(new PrestigeUi.GoldButton(font, left() + PW - 112, y + 24, 100, 18,
                Component.translatable("gui.alekseysprestige.delete_no"), b -> onClose()));
        setInitialFocus(box);
        refresh();
    }

    @Override
    public void tick() {
        ticks++;
        refresh();
    }

    private void refresh() {
        int seconds = (WAIT_TICKS - ticks + 19) / 20;
        yes.active = seconds <= 0 && box.getValue().trim().equalsIgnoreCase(WORD);
        yes.setMessage(seconds > 0 ? Component.translatable("gui.alekseysprestige.delete_wait", seconds)
                : Component.translatable("gui.alekseysprestige.delete_yes"));
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.renderBackground(g, mouseX, mouseY, partialTick);
        PrestigeUi.drawWindow(g, font, left(), top(), PW, panelHeight(), title);
        int y = top() + TEXT_TOP;
        for (FormattedCharSequence line : text) {
            g.drawString(font, line, left() + 12, y, PrestigeUi.TEXT, true);
            y += 10;
        }
    }
}
