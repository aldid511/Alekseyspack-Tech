package dev.aleksey.prestige.client;

import dev.aleksey.prestige.net.ActionPayload;
import dev.aleksey.prestige.net.PrestigeSyncPayload;
import java.util.Comparator;
import java.util.List;
import net.minecraft.network.chat.Component;
import net.neoforged.neoforge.network.PacketDistributor;

/** The gates: pick the island for this run. Locked islands show only the name of their chapter. */
public class IslandScreen extends ListScreen {
    private final String focus;

    /** Lists the island with this id first: the one whose gate was used. */
    public IslandScreen(String focus) {
        super(Component.translatable("gui.alekseysprestige.islands"));
        this.focus = focus;
    }

    @Override
    protected List<PrestigeSyncPayload.Entry> entries() {
        return PrestigeState.get().islands().stream()
                .sorted(Comparator.comparing((PrestigeSyncPayload.Entry e) -> !e.id().equals(focus))).toList();
    }

    @Override
    protected Component buttonLabel(PrestigeSyncPayload.Entry entry) {
        return entry.owned() ? Component.translatable("gui.alekseysprestige.choose") : null;
    }

    @Override
    protected boolean buttonActive(PrestigeSyncPayload.Entry entry) {
        return PrestigeState.get().canDecide();
    }

    @Override
    protected void press(PrestigeSyncPayload.Entry entry) {
        PacketDistributor.sendToServer(new ActionPayload(ActionPayload.Action.CHOOSE_ISLAND, entry.id()));
        onClose();
    }

    @Override
    protected Component note(PrestigeSyncPayload.Entry entry) {
        return Component.translatable("gui.alekseysprestige.sealed");
    }

    @Override
    protected Component emptyText() {
        return Component.empty();
    }
}
