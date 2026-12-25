package dev.aleksey.prestige.depths;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.PrestigeActions;
import dev.aleksey.prestige.PrestigeSounds;
import dev.aleksey.prestige.Teams;
import dev.aleksey.prestige.data.PrestigeData;
import dev.aleksey.prestige.data.TeamPrestige;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.dimension.DimensionType;
import net.minecraft.world.level.storage.LevelResource;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * What is at stake in a dungeon. The first hit between a player and the guardian shuts the gates: whoever dies or leaves
 * then stays out until the fight is over. When the last player inside has died, or left the fight, the dungeon is
 * closed for good with everything in it, and the gate leads to a new one. A finished dungeon is never closed this way.
 */
@EventBusSubscriber(modid = AlekseysPrestige.MODID)
public final class Fights {
    private static final Logger LOGGER = LoggerFactory.getLogger(AlekseysPrestige.MODID);
    private static final int CHECK_TICKS = 10;
    /** How long a fighter who lost the connection has to come back. */
    private static final int RECONNECT_TICKS = 2 * 60 * 20;
    /** The same after the server itself was down. */
    private static final int RESTART_TICKS = 10 * 60 * 20;
    /** Region files per cell and axis. Cells line up with them, so a dungeon's files hold nothing else. */
    private static final int REGIONS = DungeonPlacement.CELL / 32;

    /** Until when (server ticks) a fighter who is offline still counts as inside. */
    private static final Map<UUID, Integer> OFFLINE_UNTIL = new HashMap<>();

    /** A dungeon some team can go to at the moment. */
    private record Place(TeamPrestige team, Dungeon dungeon, TeamPrestige.Visit visit) {}

    private Fights() {}

    // ---- where things are ----

    private static long cell(BlockPos pos) {
        return ChunkPos.asLong(Math.floorDiv(pos.getX() >> 4, DungeonPlacement.CELL), Math.floorDiv(pos.getZ() >> 4, DungeonPlacement.CELL));
    }

    private static List<Place> places(MinecraftServer server) {
        List<Place> places = new ArrayList<>();
        for (TeamPrestige team : PrestigeData.get(server).teams.values()) {
            team.dungeons.forEach((tier, visit) -> places.add(new Place(team, Dungeon.ofTier(tier).orElseThrow(), visit)));
        }
        return places;
    }

    /** The dungeon around this entity, if it is in one that is still open. */
    @Nullable
    private static Place around(Entity entity) {
        if (entity.level().dimension() != Depths.LEVEL || entity.getServer() == null) return null;
        long cell = cell(entity.blockPosition());
        return places(entity.getServer()).stream().filter(p -> cell(p.visit.arrival) == cell).findFirst().orElse(null);
    }

    private static boolean isInside(ServerPlayer player, Place place) {
        return player.isAlive() && !player.isSpectator() && player.level().dimension() == Depths.LEVEL
                && cell(player.blockPosition()) == cell(place.visit.arrival);
    }

    /** True while the fight in this player's dungeon goes on, when the gate back is shut too. */
    static boolean isFighting(ServerPlayer player) {
        Place place = around(player);
        return place != null && place.visit.isFight();
    }

    // ---- the fight ----

    /** Before armor and shields, so a blocked hit starts it too. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onHit(LivingIncomingDamageEvent event) {
        LivingEntity victim = event.getEntity();
        if (victim.level().dimension() != Depths.LEVEL || event.getAmount() <= 0) return;
        Entity attacker = event.getSource().getEntity();
        Entity guardian = victim instanceof ServerPlayer ? attacker : attacker instanceof ServerPlayer ? victim : null;
        if (guardian == null || guardian instanceof ServerPlayer) return;
        Place place = around(guardian);
        if (place != null && !place.visit.done && !place.visit.isFight() && isGuardian(guardian, place)) start(guardian.getServer(), place);
    }

    private static boolean isGuardian(Entity entity, Place place) {
        return place.dungeon.guardian.equals(BuiltInRegistries.ENTITY_TYPE.getKey(entity.getType()));
    }

    private static void start(MinecraftServer server, Place place) {
        for (ServerPlayer player : server.getPlayerList().getPlayers()) {
            if (isInside(player, place)) place.visit.fighters.add(player.getUUID());
        }
        if (!place.visit.isFight()) return;
        PrestigeData.get(server).setDirty();
        announce(server, place, "fight_start");
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onDeath(LivingDeathEvent event) {
        Place place = around(event.getEntity());
        if (place == null || place.visit.done) return;
        MinecraftServer server = event.getEntity().getServer();
        if (event.getEntity() instanceof ServerPlayer player) {
            if (place.visit.isFight()) {
                drop(server, place, player.getUUID());
            } else if (server.getPlayerList().getPlayers().stream().noneMatch(p -> p != player && isInside(p, place))) {
                fail(server, place);
            }
        } else if (isGuardian(event.getEntity(), place)) {
            boolean fought = place.visit.isFight();
            place.visit.fighters.clear();
            // Only a kill of a player's counts for the quest, so only that finishes the dungeon.
            if (event.getSource().getEntity() instanceof ServerPlayer) {
                place.visit.done = true;
                place.team.fallen.add(place.dungeon.id());
            }
            PrestigeData.get(server).setDirty();
            if (fought) announce(server, place, "fight_over");
        }
    }

    /** Someone is out of the fight. Without anyone left, it is lost. */
    private static void drop(MinecraftServer server, Place place, UUID fighter) {
        if (!place.visit.fighters.remove(fighter)) return;
        OFFLINE_UNTIL.remove(fighter);
        PrestigeData.get(server).setDirty();
        if (place.visit.fighters.isEmpty()) {
            fail(server, place);
            return;
        }
        ServerPlayer player = server.getPlayerList().getPlayer(fighter);
        if (player != null) tell(player, "fight_out");
    }

    private static void fail(MinecraftServer server, Place place) {
        place.team.dungeons.remove(place.dungeon.tier(), place.visit);
        close(server, place.visit);
        announce(server, place, "dungeon_failed");
    }

    /** Has the dungeon's files deleted at the next start. Whoever is still in there is sent home. */
    public static void close(MinecraftServer server, TeamPrestige.Visit visit) {
        PrestigeData data = PrestigeData.get(server);
        data.closedDungeons.add(cell(visit.arrival));
        data.setDirty();
    }

    /** To the team, and to anyone who is in the dungeon without being on it. */
    private static void announce(MinecraftServer server, Place place, String key) {
        for (ServerPlayer player : server.getPlayerList().getPlayers()) {
            if (!isInside(player, place) && Teams.of(player).filter(mine -> mine.data() == place.team).isEmpty()) continue;
            tell(player, key, Component.translatable(place.dungeon.nameKey()));
            player.playNotifySound(PrestigeSounds.SHOP_CLOSED.get(), SoundSource.PLAYERS, 0.8f, 0.8f);
        }
    }

    private static void tell(ServerPlayer player, String key, Object... args) {
        player.displayClientMessage(Component.translatable("msg.alekseysprestige." + key, args), false);
    }

    // ---- who is where ----

    @SubscribeEvent
    public static void onTick(ServerTickEvent.Post event) {
        MinecraftServer server = event.getServer();
        int now = server.getTickCount();
        if (now % CHECK_TICKS != 0) return;
        for (Place place : places(server)) {
            for (UUID fighter : List.copyOf(place.visit.fighters)) {
                ServerPlayer player = server.getPlayerList().getPlayer(fighter);
                boolean in = player != null ? isInside(player, place)
                        : now < OFFLINE_UNTIL.computeIfAbsent(fighter, k -> now + RESTART_TICKS);
                if (player != null) OFFLINE_UNTIL.remove(fighter);
                if (!in) drop(server, place, fighter);
            }
        }
        ServerLevel depths = server.getLevel(Depths.LEVEL);
        if (depths == null) return;
        for (ServerPlayer player : List.copyOf(depths.players())) {
            if (!player.isAlive() || player.isCreative() || player.isSpectator() || Teams.of(player).isEmpty()) continue;
            Place place = around(player);
            if (place != null && (!place.visit.isFight() || place.visit.fighters.contains(player.getUUID()))) continue;
            PrestigeActions.sendHome(player);
            tell(player, place == null ? "dungeon_gone" : "fight_locked", place == null ? "" : Component.translatable(place.dungeon.nameKey()));
        }
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        if (event.getEntity() instanceof ServerPlayer player && isFighting(player)) {
            OFFLINE_UNTIL.put(player.getUUID(), player.server.getTickCount() + RECONNECT_TICKS);
        }
    }

    @SubscribeEvent
    public static void onStopped(ServerStoppedEvent event) {
        OFFLINE_UNTIL.clear();
    }

    // ---- cleaning up ----

    /** Now, because none of the chunks are loaded. Slots are never used twice, so nothing looks for these files again. */
    @SubscribeEvent
    public static void onStarted(ServerStartedEvent event) {
        PrestigeData data = PrestigeData.get(event.getServer());
        if (data.closedDungeons.isEmpty()) return;
        Path folder = DimensionType.getStorageFolder(Depths.LEVEL, event.getServer().getWorldPath(LevelResource.ROOT));
        if (data.closedDungeons.removeIf(cell -> delete(folder, new ChunkPos(cell)))) data.setDirty();
    }

    private static boolean delete(Path folder, ChunkPos cell) {
        try {
            for (String kind : new String[] {"region", "entities", "poi"}) {
                for (int x = 0; x < REGIONS; x++) {
                    for (int z = 0; z < REGIONS; z++) {
                        Files.deleteIfExists(folder.resolve(kind).resolve("r." + (cell.x * REGIONS + x) + "." + (cell.z * REGIONS + z) + ".mca"));
                    }
                }
            }
            return true;
        } catch (IOException e) {
            LOGGER.warn("Could not delete a closed dungeon. It is tried again at the next start", e);
            return false;
        }
    }
}
