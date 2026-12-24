package dev.aleksey.prestige.client;

import dev.aleksey.prestige.net.ActionPayload;
import dev.aleksey.prestige.net.PrestigeSyncPayload;
import java.util.List;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.neoforged.neoforge.network.PacketDistributor;

/** A gate with an island's name on it asks once before it starts the run there, because a team can't change its mind. */
public final class GateScreen extends Screen {
    private static final int PW = 230;
    private static final int TEXT_TOP = 26;
    private static final int BUTTONS = 34;

    private final PrestigeSyncPayload.Entry island;
    private List<FormattedCharSequence> text = List.of();

    private GateScreen(PrestigeSyncPayload.Entry island) {
        super(Component.literal(island.name()));
        this.island = island;
    }

    /** The question for one island, or the list for a gate without one. */
    static Screen of(String island) {
        return PrestigeState.get().islands().stream().filter(i -> i.id().equals(island) && i.owned()).findFirst()
                .<Screen>map(GateScreen::new).orElseGet(() -> new IslandScreen(island));
    }

    private int panelHeight() {
        return TEXT_TOP + text.size() * 10 + BUTTONS;
    }

    private int left() {
        return (width - PW) / 2;
    }

    private int top() {
        return (height - panelHeight()) / 2;
    }

    @Override
    protected void init() {
        Component question = Component.empty().append(island.desc()).append("\n\n")
                .append(Component.translatable("gui.alekseysprestige.gate_question"));
        text = font.split(question, PW - 24);
        int y = top() + panelHeight() - 26;
        addRenderableWidget(new PrestigeUi.GoldButton(font, left() + 12, y, 100, 18,
                Component.translatable("gui.alekseysprestige.gate_yes"), b -> {
                    PacketDistributor.sendToServer(new ActionPayload(ActionPayload.Action.CHOOSE_ISLAND, island.id()));
                    onClose();
                }));
        addRenderableWidget(new PrestigeUi.GoldButton(font, left() + PW - 112, y, 100, 18,
                Component.translatable("gui.alekseysprestige.gate_no"), b -> onClose()));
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
