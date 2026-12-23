package dev.aleksey.prestige.client;

import dev.aleksey.prestige.net.ActionPayload;
import dev.aleksey.prestige.net.PrestigeSyncPayload;
import java.util.List;
import net.minecraft.network.chat.Component;
import net.neoforged.neoforge.network.PacketDistributor;

/** The gates: pick the island for this run. Locked islands show only the name of their chapter. */
public class IslandScreen extends ListScreen {
    public IslandScreen() {
        super(Component.translatable("gui.alekseysprestige.islands"));
    }

    @Override
    protected List<PrestigeSyncPayload.Entry> entries() {
        return PrestigeState.get().islands();
    }

    @Override
    protected Component buttonLabel(PrestigeSyncPayload.Entry entry) {
        return entry.owned() ? Component.translatable("gui.alekseysprestige.choose") : null;
    }

    @Override
    protected boolean buttonActive(PrestigeSyncPayload.Entry entry) {
        return PrestigeState.get().leader();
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
