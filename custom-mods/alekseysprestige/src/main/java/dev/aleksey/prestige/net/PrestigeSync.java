package dev.aleksey.prestige.net;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.Catalogue;
import dev.aleksey.prestige.MenuReturn;
import dev.aleksey.prestige.PrestigeActions;
import dev.aleksey.prestige.Teams;
import dev.aleksey.prestige.client.ClientSetup;
import dev.aleksey.prestige.client.PrestigeState;
import dev.aleksey.prestige.data.PrestigeData;
import dev.aleksey.prestige.data.TeamPrestige;
import dev.aleksey.prestige.lab.Lab;
import java.util.List;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/** The mod's network messages. The client classes named here only load when a client receives something. */
@EventBusSubscriber(modid = AlekseysPrestige.MODID, bus = EventBusSubscriber.Bus.MOD)
public final class PrestigeSync {
    private PrestigeSync() {}

    public static void send(ServerPlayer player, Teams.Mine mine) {
        TeamPrestige team = mine.data();
        Catalogue catalogue = Catalogue.load(player.server);
        List<PrestigeSyncPayload.Entry> keys = catalogue.keys().stream()
                .map(k -> new PrestigeSyncPayload.Entry(k.id(), k.name(), k.desc(), k.price(), team.keys.contains(k.id())))
                .toList();
        List<PrestigeSyncPayload.Entry> islands = catalogue.islands().stream().map(i -> {
            boolean open = PrestigeActions.isOpen(player.server, i);
            return new PrestigeSyncPayload.Entry(i.id(), open ? i.name() : i.chapter(), open ? i.desc() : "", i.price(), open);
        }).toList();
        PacketDistributor.sendToPlayer(player, new PrestigeSyncPayload(team.points, PrestigeData.get(player.server).lab(player.getUUID()).balance, team.runs, team.runPoints,
                team.runQuests.size(), team.questsTotal, mine.canDecide(player), team.shopOpen, team.home != null, keys, islands));
    }

    @SubscribeEvent
    public static void register(RegisterPayloadHandlersEvent event) {
        var registrar = event.registrar("6");
        registrar.playToClient(PrestigeSyncPayload.TYPE, PrestigeSyncPayload.CODEC,
                (payload, context) -> context.enqueueWork(() -> PrestigeState.update(payload)));
        registrar.playToClient(CutscenePayload.TYPE, CutscenePayload.CODEC,
                (payload, context) -> context.enqueueWork(() -> ClientSetup.startCutscene(payload.lines())));
        registrar.playToClient(OpenScreenPayload.TYPE, OpenScreenPayload.CODEC,
                (payload, context) -> context.enqueueWork(() -> ClientSetup.open(payload.screen(), payload.focus())));
        registrar.playToClient(LabPayload.TYPE, LabPayload.CODEC,
                (payload, context) -> context.enqueueWork(() -> ClientSetup.showLab(payload)));
        registrar.playToServer(LabActionPayload.TYPE, LabActionPayload.CODEC,
                (payload, context) -> context.enqueueWork(() -> {
                    if (context.player() instanceof ServerPlayer player) handle(player, payload);
                }));
        registrar.playToServer(ReopenPayload.TYPE, ReopenPayload.CODEC,
                (payload, context) -> context.enqueueWork(() -> {
                    if (context.player() instanceof ServerPlayer player) MenuReturn.reopen(player, payload.containerId());
                }));
        registrar.playToServer(ActionPayload.TYPE, ActionPayload.CODEC,
                (payload, context) -> context.enqueueWork(() -> {
                    if (context.player() instanceof ServerPlayer player) handle(player, payload);
                }));
    }

    private static void handle(ServerPlayer player, LabActionPayload payload) {
        switch (payload.action()) {
            case BUY_WITH_POINTS -> Lab.buy(player, payload.bundle(), true);
            case BUY_WITH_EMC -> Lab.buy(player, payload.bundle(), false);
            case MAKE -> Lab.make(player, payload.bundle(), payload.index(), payload.times());
        }
        Lab.refresh(player);
    }

    private static void handle(ServerPlayer player, ActionPayload payload) {
        switch (payload.action()) {
            case PRESTIGE -> PrestigeActions.prestige(player);
            case BUY_KEY -> PrestigeActions.buy(player, false, payload.id());
            case BUY_ISLAND -> PrestigeActions.buy(player, true, payload.id());
            case CLOSE_SHOP -> PrestigeActions.closeShop(player);
            case CHOOSE_ISLAND -> PrestigeActions.chooseIsland(player, payload.id());
            case DELETE_ISLAND -> PrestigeActions.deleteIsland(player);
            case ASK_ISLAND -> PrestigeActions.askIsland(player, payload.id());
            case SET_HOME -> PrestigeActions.setHome(player);
        }
    }
}
