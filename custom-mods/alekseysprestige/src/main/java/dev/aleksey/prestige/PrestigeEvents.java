package dev.aleksey.prestige;

import dev.aleksey.prestige.data.PrestigeData;
import dev.aleksey.prestige.hub.Hub;
import dev.aleksey.prestige.lab.Lab;
import dev.aleksey.prestige.net.OpenScreenPayload;
import dev.aleksey.prestige.net.PrestigeSync;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.CommandEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** Logins, respawns and timing around a prestige. */
@EventBusSubscriber(modid = AlekseysPrestige.MODID)
public final class PrestigeEvents {
    private static final Logger LOGGER = LoggerFactory.getLogger(AlekseysPrestige.MODID);
    /** A world younger than this when the server first sees it is a new one. */
    private static final int NEW_WORLD_TICKS = 100;
    /** Skyblock Builder's ways to an island, which would lead around the wipe and the gates. */
    private static final Set<String> SKYBLOCK_TRAVEL = Set.of("home", "spawn", "visit", "create");

    private record Task(int tick, Runnable action) {}

    private static final List<Task> TASKS = new ArrayList<>();
    private static int now;

    private PrestigeEvents() {}

    public static void later(int ticks, Runnable action) {
        TASKS.add(new Task(now + ticks, action));
    }

    @SubscribeEvent
    public static void onStarted(ServerStartedEvent event) {
        PrestigeData data = PrestigeData.get(event.getServer());
        if (data.members.isEmpty() && event.getServer().overworld().getGameTime() < NEW_WORLD_TICKS) {
            data.startInHub = true;
            data.setDirty();
        }
        // While the world is still loading, so nobody waits for it or watches it appear.
        if (data.startInHub || data.hubChecksum != 0) {
            try {
                Hub.ensurePlaced(event.getServer().overworld());
            } catch (IOException | RuntimeException e) {
                LOGGER.error("Could not place the hub. It is tried again when someone goes there", e);
            }
        }
    }

    @SubscribeEvent
    public static void onStopped(ServerStoppedEvent event) {
        TASKS.clear();
    }

    @SubscribeEvent
    public static void onTick(ServerTickEvent.Post event) {
        now++;
        List<Task> due = TASKS.stream().filter(t -> t.tick() - now <= 0).toList();
        TASKS.removeAll(due);
        due.forEach(t -> t.action().run());

        // Players join and leave parties at any time, and that changes their pool and the party's stages.
        if (now % 100 == 0) {
            for (ServerPlayer player : event.getServer().getPlayerList().getPlayers()) refresh(player);
        }
    }

    private static void refresh(ServerPlayer player) {
        Teams.of(player).ifPresent(mine -> {
            PrestigeData.Member seen = PrestigeData.get(player.server).members.get(player.getUUID());
            if (seen == null) return;       // welcome comes first, it decides where a new player starts
            PrestigeActions.catchUp(player, mine);
            Finale.giveSigil(player, mine.data());
            Lab.catchUp(player, mine);
            boolean moved = !seen.team().equals(mine.team().getId());
            if (Teams.syncStages(mine) || moved) PrestigeSync.send(player, mine);
        });
    }

    @SubscribeEvent
    public static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) return;
        // At the end of this tick, after Skyblock Builder has moved them to its spawn and before they see it.
        later(0, () -> startInHub(player));
        // Two ticks later, FTB Teams knows the player and Skyblock Builder has moved them to its spawn.
        later(2, () -> welcome(player));
    }

    private static void startInHub(ServerPlayer player) {
        PrestigeData data = PrestigeData.get(player.server);
        if (!data.startInHub || data.members.containsKey(player.getUUID()) || player.hasDisconnected()) return;
        PrestigeActions.toHub(player, false);
    }

    private static void welcome(ServerPlayer player) {
        MinecraftServer server = player.server;
        if (server.getPlayerList().getPlayer(player.getUUID()) != player) return;
        if (Teams.of(player).isEmpty()) {
            later(20, () -> welcome(player));
            return;
        }
        Teams.of(player).ifPresent(mine -> {
            PrestigeData data = PrestigeData.get(server);
            boolean firstTime = !data.members.containsKey(player.getUUID());
            PrestigeActions.catchUp(player, mine);
            if (firstTime && data.startInHub && !Hub.contains(player)) PrestigeActions.toHub(player, false);
            Teams.syncStages(mine);
            PrestigeSync.send(player, mine);
            // Left or crashed with the shop open: it is still theirs.
            if (mine.data().shopOpen && mine.canDecide(player)) {
                PacketDistributor.sendToPlayer(player, new OpenScreenPayload(OpenScreenPayload.SHOP, ""));
            }
        });
    }

    /** Where the game put a player who respawns, before other mods move them. Both listeners run in the same call. */
    private record Spot(ServerLevel level, Vec3 pos, float yaw) {}

    private static Spot respawnSpot;

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void beforeRespawn(PlayerEvent.PlayerRespawnEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) respawnSpot = new Spot(player.serverLevel(), player.position(), player.getYRot());
    }

    /** Last, to have the final say over Skyblock Builder. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onRespawn(PlayerEvent.PlayerRespawnEvent event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            PrestigeActions.respawn(player, respawnSpot.level(), respawnSpot.pos(), respawnSpot.yaw());
            respawnSpot = null;
        }
        if (event.getEntity() instanceof ServerPlayer player) later(1, () -> {
            if (!player.hasDisconnected()) refresh(player);
        });
    }

    @SubscribeEvent
    public static void onCommand(CommandEvent event) {
        String[] words = event.getParseResults().getReader().getString().replaceFirst("^/", "").trim().split("\\s+");
        if (words.length < 2 || !words[0].equals("skyblock") && !words[0].equals("sky") || !SKYBLOCK_TRAVEL.contains(words[1])) return;
        CommandSourceStack source = event.getParseResults().getContext().getSource();
        if (!(source.getEntity() instanceof ServerPlayer player) || player.isCreative()) return;
        boolean ours = PrestigeData.get(player.server).startInHub
                || Teams.of(player).map(mine -> mine.data().runs > 0).orElse(false);
        if (!ours) return;
        event.setCanceled(true);
        source.sendFailure(Component.translatable("msg.alekseysprestige.use_gates"));
    }
}
