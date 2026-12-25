package dev.aleksey.prestige.depths;

import com.mojang.authlib.GameProfile;
import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.PrestigeActions;
import dev.aleksey.prestige.Teams;
import dev.aleksey.prestige.data.PrestigeData;
import dev.aleksey.prestige.data.TeamPrestige;
import dev.aleksey.prestige.hub.Hub;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.Connection;
import net.minecraft.network.DisconnectionDetails;
import net.minecraft.network.PacketSendListener;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.network.protocol.game.ClientboundPlayerPositionPacket;
import net.minecraft.network.protocol.game.ClientboundSystemChatPacket;
import net.minecraft.network.protocol.game.ServerboundAcceptTeleportationPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ClientInformation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.GameType;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.registration.NetworkRegistry;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** Throwaway: plays the dungeon rules with two mock players. Never merged. */
@EventBusSubscriber(modid = AlekseysPrestige.MODID)
public final class DungeonTest {
    private static final Logger LOG = LoggerFactory.getLogger("DGTEST");
    private static final ServerPlayer[] P = new ServerPlayer[2];
    private static final int[] TELEPORT = new int[2];
    private static int tick, step, next = 60;
    private static BlockPos first;

    private static void log(String s) { LOG.info(" DG t={} {}", tick, s); }
    private static void check(String what, boolean ok) { log((ok ? "PASS " : "FAIL ") + what); }

    private static void join(MinecraftServer server, int i) throws Exception {
        String name = i == 0 ? "Anna" : "Bob";
        GameProfile profile = new GameProfile(UUID.nameUUIDFromBytes(name.getBytes()), name);
        CommonListenerCookie cookie = CommonListenerCookie.createInitial(profile, false);
        P[i] = new ServerPlayer(server, server.overworld(), profile, ClientInformation.createDefault());
        Connection c = new Connection(PacketFlow.SERVERBOUND) {
            @Override public void send(Packet<?> packet, PacketSendListener l, boolean flush) {
                if (packet instanceof ClientboundPlayerPositionPacket p) TELEPORT[i] = p.getId();
                if (packet instanceof ClientboundSystemChatPacket chat) log("chat to " + name + ": " + chat.content().getString());
            }
        };
        new EmbeddedChannel(c);
        NetworkRegistry.class.getMethod("configureMockConnection", Connection.class).invoke(null, c);
        server.getPlayerList().placeNewPlayer(c, P[i], cookie);
        P[i].setGameMode(GameType.SURVIVAL);
    }

    private static void quit(int i) { P[i].connection.onDisconnect(new DisconnectionDetails(Component.literal("bye"))); P[i] = null; }
    private static void respawn(MinecraftServer server, int i) {
        P[i] = server.getPlayerList().respawn(P[i], false, Entity.RemovalReason.KILLED);
        P[i].connection.player = P[i];
    }
    private static void die(int i) { P[i].hurt(P[i].damageSources().genericKill(), 1e6f); check("player " + i + " is dead", P[i].isDeadOrDying()); }
    private static void run(MinecraftServer server, int i, String command) {
        server.getCommands().performPrefixedCommand(P[i].createCommandSourceStack().withPermission(4), command);
    }
    private static TeamPrestige team() { return Teams.of(P[0] != null ? P[0] : P[1]).orElseThrow().data(); }
    private static TeamPrestige.Visit visit(int tier) { return team().dungeons.get(tier); }
    private static boolean in(int i) { return P[i].level().dimension() == Depths.LEVEL; }
    private static boolean home(int i) { return P[i].level() == P[i].server.overworld() && P[i].blockPosition().closerThan(team().home, 12); }
    private static void gate(int i, int tier) { Depths.touch(P[i], tier, P[i].blockPosition(), Direction.NORTH); }
    private static LivingEntity guardian(int i, Dungeon d) {
        Mob m = (Mob) BuiltInRegistries.ENTITY_TYPE.get(d.guardian).create(P[i].level());
        m.moveTo(P[i].getX() + 2, P[i].getY(), P[i].getZ());
        m.setNoAi(true);
        P[i].level().addFreshEntity(m);
        return m;
    }
    private static LivingEntity boss;
    private static void sprint(MinecraftServer s) { s.getCommands().performPrefixedCommand(s.createCommandSourceStack(), "tick sprint 1150"); }
    private static void heal() { for (ServerPlayer p : P) if (p != null && p.isAlive()) { p.setHealth(p.getMaxHealth()); p.invulnerableTime = 0; } }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onTick(ServerTickEvent.Pre event) {
        String mode = System.getenv("DGTEST");
        if (mode == null || step < 0) return;
        MinecraftServer server = event.getServer();
        tick++;
        try {
            for (int i = 0; i < 2; i++) {
                if (P[i] == null) continue;
                if (P[i].isAlive()) P[i].connection.handleAcceptTeleportPacket(new ServerboundAcceptTeleportationPacket(TELEPORT[i]));
                P[i].serverLevel().getChunkSource().move(P[i]);
            }
            heal();
            if (tick < next) return;
            next = tick + (mode.equals("1") ? one(server, step++) : two(server, step++));
        } catch (Throwable e) {
            LOG.error(" DG FAIL step " + (step - 1), e);
            log("DONE after an exception in step " + (step - 1));
            step = -1;
        }
    }

    private static int one(MinecraftServer server, int s) throws Exception {
        switch (s) {
            case 0 -> { join(server, 0); join(server, 1); return 80; }
            case 1 -> { run(server, 0, "ftbteams party create Test"); run(server, 0, "ftbteams party invite Bob"); return 10; }
            case 2 -> { String id = Teams.of(P[0]).orElseThrow().team().getShortName(); log("party " + id);
                run(server, 1, "ftbteams party join " + id); return 10; }
            case 3 -> { check("one team", Teams.of(P[0]).orElseThrow().data() == Teams.of(P[1]).orElseThrow().data());
                PrestigeActions.chooseIsland(P[0], "sapling"); return 130; }
            case 4 -> { log("home " + team().home + " Anna " + P[0].position() + " Bob " + P[1].position()); check("both home", home(0) && home(1));
                run(server, 0, "hub"); return 30; }
            case 5 -> { check("/hub waits", !Hub.contains(P[0])); return 45; }
            case 6 -> { check("/hub arrives", Hub.contains(P[0])); P[0].setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Depths.RECALL.get()));
                Depths.RECALL.get().use(P[0].level(), P[0], InteractionHand.MAIN_HAND); return 30; }
            case 7 -> { check("recall waits", Hub.contains(P[0])); P[0].hurt(P[0].damageSources().generic(), 2); return 45; }
            case 8 -> { check("recall leads home after a hit", home(0)); gate(0, 2); return 45; }
            case 9 -> { check("tier 2 is locked", !in(0)); gate(0, 1); return 45; }
            case 10 -> { check("Anna goes in early", in(0) && !in(1)); first = visit(1).arrival; gate(0, 0); return 45; }
            case 11 -> { check("out to bank", !in(0) && visit(1) != null); gate(0, 1); gate(1, 1); return 45; }
            case 12 -> { check("both in, same dungeon", in(0) && in(1) && visit(1).arrival.equals(first)); run(server, 0, "hub"); return 70; }
            case 13 -> { check("/hub is refused in a dungeon", in(0)); gate(1, 0); return 45; }
            case 14 -> { check("Bob is out", !in(1)); boss = guardian(0, Dungeon.MANGROVE_HUT); boss.hurt(P[0].damageSources().playerAttack(P[0]), 1); return 5; }
            case 15 -> { check("fight with Anna only", visit(1).fighters.equals(java.util.Set.of(P[0].getUUID()))); gate(1, 1); gate(0, 0); return 45; }
            case 16 -> { check("Bob is locked out", !in(1)); check("gold gate is shut", in(0));
                P[1].teleportTo(P[0].serverLevel(), P[0].getX(), P[0].getY(), P[0].getZ(), 0, 0); return 15; }
            case 17 -> { check("Bob is sent home when he sneaks in", home(1)); P[0].getInventory().add(new ItemStack(Items.DIAMOND, 7)); die(0); return 5; }
            case 18 -> { check("dungeon wiped", visit(1) == null && PrestigeData.get(server).closedDungeons.size() == 1);
                log("drops left in the old one: " + server.getLevel(Depths.LEVEL).getEntitiesOfClass(ItemEntity.class, new net.minecraft.world.phys.AABB(first).inflate(30)).size());
                respawn(server, 0); return 45; }
            case 19 -> { check("Anna is home without her things", home(0) && !P[0].getInventory().contains(new ItemStack(Items.DIAMOND))); gate(0, 1); gate(1, 1); return 45; }
            case 20 -> { check("new dungeon", in(0) && in(1) && !visit(1).arrival.equals(first)); log("old " + first + " new " + visit(1).arrival);
                boss = guardian(0, Dungeon.MANGROVE_HUT); P[1].hurt(P[1].damageSources().mobAttack(boss), 2); return 5; }
            case 21 -> { check("a hit by the guardian starts it for both", visit(1).fighters.size() == 2);
                P[1].setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Depths.RECALL.get()));
                Depths.RECALL.get().use(P[1].level(), P[1], InteractionHand.MAIN_HAND); return 85; }
            case 22 -> { check("Bob recalled out of the fight", home(1) && visit(1).fighters.size() == 1); gate(1, 1); return 45; }
            case 23 -> { check("Bob stays out", !in(1)); boss.hurt(P[0].damageSources().playerAttack(P[0]), 1e6f); return 5; }
            case 24 -> { check("won", boss.isDeadOrDying() && visit(1).done && !visit(1).isFight()); gate(1, 1); return 45; }
            case 25 -> { check("Bob can loot", in(1)); gate(1, 0); die(0); return 45; }
            case 26 -> { check("a finished dungeon stays", visit(1) != null && visit(1).done); respawn(server, 0); return 45; }
            case 27 -> { gate(0, 2); gate(1, 2); return 60; }
            case 28 -> { check("tier 2 is open", in(0) && in(1)); first = visit(2).arrival; die(0); return 5; }
            case 29 -> { check("one death before the boss changes nothing", visit(2) != null); respawn(server, 0); die(1); return 5; }
            case 30 -> { check("the last death before the boss wipes it", visit(2) == null); respawn(server, 1); return 45; }
            case 31 -> { gate(0, 2); return 60; }
            case 32 -> { check("new tier 2", in(0) && !visit(2).arrival.equals(first)); boss = guardian(0, Dungeon.PYROMANCER_TOWER);
                boss.hurt(P[0].damageSources().playerAttack(P[0]), 1); check("fight", visit(2).isFight()); quit(0); sprint(server); return 1200; }
            case 33 -> { check("a minute offline is fine", visit(2) != null && visit(2).isFight()); sprint(server); return 1300; }
            case 34 -> { check("two minutes offline lose it", visit(2) == null); join(server, 0); return 60; }
            case 35 -> { check("Anna wakes up at home", home(0)); run(server, 0, "testkit 1"); return 60; }
            case 36 -> { check("testkit gives a fresh one, tier 2 stays open", in(0) && !visit(1).done && team().fallen.contains("mangrove_hut"));
                boss = guardian(0, Dungeon.MANGROVE_HUT); boss.hurt(P[0].damageSources().playerAttack(P[0]), 1);
                check("fight before the restart", visit(1).isFight()); log("arrival " + visit(1).arrival);
                for (long c : PrestigeData.get(server).closedDungeons) log("closed regions from " + new ChunkPos(c).x * 2 + " " + new ChunkPos(c).z * 2);
                return 5; }
            default -> { log("DONE"); step = -1; return 1; }
        }
    }

    private static int two(MinecraftServer server, int s) throws Exception {
        switch (s) {
            case 0 -> { check("closed list is empty after the restart", PrestigeData.get(server).closedDungeons.isEmpty()); join(server, 0); return 80; }
            case 1 -> { check("the fight goes on after the restart", in(0) && visit(1) != null && visit(1).fighters.contains(P[0].getUUID()));
                check("fallen kept", team().fallen.contains("mangrove_hut")); return 5; }
            default -> { log("DONE"); step = -1; return 1; }
        }
    }
}
