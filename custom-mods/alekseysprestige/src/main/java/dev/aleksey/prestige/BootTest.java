package dev.aleksey.prestige;

import com.mojang.authlib.GameProfile;
import dev.aleksey.prestige.hub.Hub;
import dev.aleksey.prestige.net.OpenScreenPayload;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.network.Connection;
import net.minecraft.network.PacketSendListener;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.network.protocol.common.ClientboundCustomPayloadPacket;
import net.minecraft.network.protocol.game.ClientboundPlayerPositionPacket;
import net.minecraft.network.protocol.game.ClientboundSystemChatPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ClientInformation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.registration.NetworkRegistry;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** Throwaway: joins a mock player through the real login path and walks it through the hub. Never merged. */
@EventBusSubscriber(modid = AlekseysPrestige.MODID)
public final class BootTest {
    private static final Logger LOG = LoggerFactory.getLogger("BOOTTEST");
    private static final int START = 60;
    private static ServerPlayer player;
    private static int tick;
    private static String phase = "none";
    private static final Set<String> SEEN = new HashSet<>();
    private static Vec3 last = Vec3.ZERO;

    private static void log(String text) {
        LOG.info("BT t={} [{}] {}", tick - START, phase, text);
    }

    private static void phase(String name) {
        phase = name;
        SEEN.clear();
        log("start at " + (player == null ? "-" : pos()));
    }

    private static String pos() {
        return String.format("%.2f %.3f %.2f in %s hub=%s", player.getX(), player.getY(), player.getZ(),
                player.level().dimension().location(), Hub.contains(player));
    }

    private static void sent(Packet<?> packet) {
        if (packet instanceof ClientboundCustomPayloadPacket custom) {
            if (custom.payload() instanceof OpenScreenPayload open) log("SCREEN " + open);
            else if (SEEN.add(custom.payload().type().id().toString())) log("payload " + custom.payload().type().id());
        } else if (packet instanceof ClientboundPlayerPositionPacket p) {
            lastTeleport = p.getId();
            log(String.format("position packet %.2f %.3f %.2f", p.getX(), p.getY(), p.getZ()));
        } else if (packet instanceof ClientboundSystemChatPacket chat) {
            log("chat " + chat.content().getString());
        } else if (SEEN.add(packet.getClass().getSimpleName()) && packet.getClass().getSimpleName().contains("OpenScreen")) {
            log("packet " + packet.getClass().getSimpleName());
        }
    }

    private static void join(MinecraftServer server) throws Exception {
        CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "BootTester" + tick), false);
        player = new ServerPlayer(server, server.overworld(), cookie.gameProfile(), ClientInformation.createDefault());
        Connection connection = new Connection(PacketFlow.SERVERBOUND) {
            @Override
            public void send(Packet<?> packet, PacketSendListener listener, boolean flush) {
                sent(packet);
            }
        };
        new EmbeddedChannel(connection);
        NetworkRegistry.class.getMethod("configureMockConnection", Connection.class).invoke(null, connection);
        server.getPlayerList().placeNewPlayer(connection, player, cookie);
    }

    private static void look(String what) {
        BlockPos feet = player.blockPosition();
        var level = player.serverLevel();
        log(what + " " + pos() + " feet=" + level.getBlockState(feet) + " below=" + level.getBlockState(feet.below())
                + " respawn=" + player.getRespawnPosition() + " home=" + Teams.of(player).map(m -> m.data().island + " " + m.data().home).orElse("no team"));
    }

    /** Stages, and whether the island quests count as done in FTB Quests. */
    private static void quests(String what) throws Exception {
        Class<?> c = Class.forName("dev.ftb.mods.ftbquests.quest.ServerQuestFile");
        Object file = c.getField("INSTANCE").get(null);
        Object data = ((java.util.Optional<?>) c.getMethod("getTeamData", net.minecraft.world.entity.player.Player.class).invoke(file, player)).orElseThrow();
        StringBuilder out = new StringBuilder();
        for (String id : new String[] {"146B4114DA4D762C", "1156971D2B229C43"}) {
            Object quest = c.getMethod("getQuest", long.class).invoke(file, Long.parseLong(id, 16));
            Object done = null, can = null;
            for (var m : data.getClass().getMethods()) {
                if (m.getName().equals("isCompleted") && m.getParameterCount() == 1) done = m.invoke(data, quest);
                if (m.getName().equals("canStartTasks") && m.getParameterCount() == 1) can = m.invoke(data, quest);
            }
            out.append(id).append(" quest=").append(quest != null).append(" done=").append(done).append(" canStart=").append(can).append("; ");
        }
        log("QUESTS " + what + " " + out + "locked=" + data.getClass().getMethod("isLocked").invoke(data) + " stages="
                + dev.ftb.mods.ftbteams.api.TeamStagesHelper.getStages(Teams.of(player).orElseThrow().team()) + " gameTime=" + player.level().getGameTime());
    }

    private static void put(double x, double y, double z) {
        player.connection.teleport(x, y, z, 0, 0);
    }

    private static void walk(double dx, double dz) {
        player.setOnGround(true);
        player.move(MoverType.SELF, new Vec3(dx, -0.08, dz));
    }

    private static void click(int x, int z) {
        BlockPos p = new BlockPos(x, 133, z);
        var hit = new net.minecraft.world.phys.BlockHitResult(Vec3.atCenterOf(p), net.minecraft.core.Direction.UP, p, false);
        log("click " + p + " " + player.level().getBlockState(p) + " -> "
                + player.gameMode.useItemOn(player, player.level(), net.minecraft.world.item.ItemStack.EMPTY, InteractionHand.MAIN_HAND, hit));
    }

    private static void gates(String what) {
        var level = player.serverLevel();
        for (int z : new int[] {-19948, -19920}) {
            Map<String, Integer> found = new TreeMap<>();
            for (BlockPos p : BlockPos.betweenClosed(43, 131, z - 1, 49, 140, z + 1)) {
                found.merge(level.getBlockState(p).getBlock().toString(), 1, Integer::sum);
            }
            StringBuilder labels = new StringBuilder();
            for (var e : level.getEntitiesOfClass(net.minecraft.world.entity.Display.TextDisplay.class, new AABB(new BlockPos(46, 134, z)).inflate(4))) {
                labels.append(e.saveWithoutId(new net.minecraft.nbt.CompoundTag()).getString("text"));
            }
            log("GATE " + what + " z=" + z + " " + found + " " + labels);
        }
    }

    private static int lastTeleport;

    private static void die(MinecraftServer server, String what) {
        player.setGameMode(net.minecraft.world.level.GameType.SURVIVAL);
        player.kill();
        log("dead=" + player.isDeadOrDying());
        player = server.getPlayerList().respawn(player, false, net.minecraft.world.entity.Entity.RemovalReason.KILLED);
        player.connection.player = player;
        // what the client answers to the last teleport
        player.connection.handleAcceptTeleportPacket(new net.minecraft.network.protocol.game.ServerboundAcceptTeleportationPacket(lastTeleport));
        look("respawned " + what);
    }

    private static void run(MinecraftServer server, String command) {
        log("run " + command);
        server.getCommands().performPrefixedCommand(player.createCommandSourceStack().withPermission(4), command);
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onTick(ServerTickEvent.Pre event) {
        if (System.getenv("BOOTTEST") == null) return;
        if (System.getenv("BOOTTEST").equals("client")) { client(event.getServer()); return; }
        tick++;
        int t = tick - START;
        MinecraftServer server = event.getServer();
        try {
            if (t < 0 || t > 1500) return;
            if (t == 0) { phase("join"); join(server); return; }
            if (player == null) return;
            switch (t) {
                case 60 -> { look("joined"); quests("start"); gates("start"); }
                // the sapling gate faces north and stands at x 54, z -19922
                case 70 -> { phase("sapling gate"); put(54.5, 131.2, -19925.5); }
                case 100 -> look("after the first try, not yet");
                case 112 -> phase("sapling gate again, half a second later");
                case 140 -> look("after the second try");
                case 150 -> { phase("pond gate"); put(57, 131, -19933.5); }
                case 190 -> look("after pond");
                case 200 -> { phase("sealed gates"); put(46.5, 131, -19933.5); }
                case 202 -> { click(38, -19922); click(46, -19920); click(38, -19946); click(46, -19948); click(54, -19946); }
                case 220 -> { phase("choose sapling"); PrestigeActions.chooseIsland(player, "sapling"); look("now"); quests("at once"); }
                case 245, 330 -> { look("on the island"); quests("later"); }
                case 340 -> { phase("die on the island"); die(server, "from the island"); }
                case 350 -> look("ten ticks later");
                case 360 -> { phase("testkit"); run(server, "testkit 8"); look("in the dungeon"); log("ARMOR " + player.getInventory().armor + " " + player.getInventory().items.stream().filter(i -> !i.isEmpty()).toList()); }
                case 400 -> { phase("die in the dungeon"); die(server, "from the dungeon"); }
                case 410 -> look("ten ticks later");
                case 420 -> { phase("bed"); BlockPos bed = player.blockPosition().offset(0, 4, 0);
                    player.level().setBlock(bed.below(), net.minecraft.world.level.block.Blocks.STONE.defaultBlockState(), 3);
                    player.level().setBlock(bed, net.minecraft.world.level.block.Blocks.RED_BED.defaultBlockState(), 3);
                    player.setRespawnPosition(player.level().dimension(), bed, 0, false, false); }
                case 425 -> die(server, "at a bed");
                case 428 -> { player.level().removeBlock(player.getRespawnPosition(), false); phase("broken bed"); }
                case 430 -> die(server, "with a broken bed");
                case 434 -> { phase("skyblock builder's point"); player.setRespawnPosition(player.level().dimension(), new BlockPos(2, 68, 4), 0, true, false); }
                case 436 -> die(server, "with a forced point elsewhere");
                case 440 -> { phase("hub"); PrestigeActions.visitHub(player); }
                case 480 -> { quests("back in the hub"); phase("prestige"); run(server, "prestige award 10 test"); PrestigeActions.prestige(player); }
                case 560 -> { look("after"); quests("after the prestige"); die(server, "without an island"); }
                case 600 -> { phase("buy"); PrestigeActions.buy(player, true, "cold_athanor"); PrestigeActions.closeShop(player); }
                case 605 -> put(46.5, 131, -19933.5);
                case 660 -> gates("after buying");
                case 670 -> { phase("walk into the bought gate"); put(46.5, 131.2, -19923.5); }
                case 710 -> { look("after"); click(43, -19920); click(38, -19922); click(46, -19948); }
                case 720 -> { phase("choose cold athanor"); PrestigeActions.chooseIsland(player, "cold_athanor"); look("now"); }
                case 830 -> { look("later"); quests("later"); die(server, "from cold athanor"); }
                case 850 -> { phase("second player"); player.connection.onDisconnect(new net.minecraft.network.DisconnectionDetails(net.minecraft.network.chat.Component.literal("bye"))); join(server); }
                case 930 -> { look("joined"); PrestigeActions.useGate(player, "cold_athanor"); PrestigeActions.chooseIsland(player, "cold_athanor"); look("chose without buying"); }
                case 1040 -> { quests("second player"); log("DONE"); }
                default -> { }
            }
            if (t >= 80 && t < 98 || t > 112 && t < 135 || t >= 690 && t < 708) walk(0, 0.2);
            if (t > 165 && t < 188) walk(0.2, 0);
            player.serverLevel().getChunkSource().move(player);
            player.doTick();
        } catch (Throwable e) {
            LOG.error("BT t={} [{}] FAILED", t, phase, e);
        }
    }

    private static void both(String what) throws Exception {
        quests(what);
        Object data = Class.forName("dev.ftb.mods.ftbquests.client.ClientQuestFile").getField("INSTANCE").get(null);
        data = data.getClass().getField("selfTeamData").get(data);
        Object file = data.getClass().getMethod("getFile").invoke(data);
        StringBuilder out = new StringBuilder();
        for (String id : new String[] {"146B4114DA4D762C", "1156971D2B229C43"}) {
            Object quest = file.getClass().getMethod("getQuest", long.class).invoke(file, Long.parseLong(id, 16));
            for (var m : data.getClass().getMethods()) if (m.getName().equals("isCompleted") && m.getParameterCount() == 1) out.append(id).append("=").append(m.invoke(data, quest)).append(" ");
        }
        log("CLIENT QUESTS " + what + " " + out);
    }

    private static int seen;

    private static void client(MinecraftServer server) {
        if (server.getPlayerList().getPlayers().isEmpty()) return;
        player = server.getPlayerList().getPlayers().getFirst();
        tick = ++seen;
        try {
            switch (tick - START) {
                case 400 -> PrestigeActions.visitHub(player);
                case 500 -> {
                    phase("choose sapling");
                    var mine = Teams.of(player).orElseThrow();
                    mine.data().home = null;
                    both("before");
                    PrestigeActions.chooseIsland(player, "sapling");
                }
                case 560, 700 -> { look("island"); both("sapling"); }
                case 710 -> PrestigeActions.visitHub(player);
                case 760 -> { both("in the hub"); phase("prestige"); run(server, "prestige award 10 test"); PrestigeActions.prestige(player); }
                case 900 -> { look("after the prestige"); both("after the prestige"); PrestigeActions.buy(player, true, "cold_athanor"); PrestigeActions.closeShop(player); BootTestClient.close(); }
                case 1000 -> { phase("gate"); player.connection.teleport(49, 131, -19931, 20, -10); }
                case 1300 -> { gates("bought"); log("SHOT gate"); }
                case 1360 -> { player.connection.teleport(46.5, 131.2, -19918.5, 0, 0); }
                case 1420 -> { look("in front of the gate"); log("SHOT question"); }
                case 1480 -> { phase("choose cold athanor"); PrestigeActions.chooseIsland(player, "cold_athanor"); }
                case 1540, 1700 -> { look("island"); both("cold athanor"); }
                case 1700 + 5 -> { BootTestClient.close(); run(server, "prestige award 1 test2"); }
                case 1710 -> { phase("sure"); PacketDistributor.sendToPlayer(player, new OpenScreenPayload(OpenScreenPayload.PRESTIGE, "")); }
                case 1730 -> BootTestClient.press();
                case 1760 -> log("SHOT window");
                case 1780 -> { BootTestClient.close(); phase("real death"); player.setRespawnPosition(player.level().dimension(), new BlockPos(2, 68, 4), 0, true, false); player.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); player.kill(); }
                case 1810 -> { log("dead=" + player.isDeadOrDying()); BootTestClient.respawn(); }
                case 1870 -> { look("respawned"); player.setRespawnPosition(player.level().dimension(), player.blockPosition().above(3), 0, false, false); run(server, "testkit 8"); }
                case 1930 -> { look("in the dungeon, with a bed that isn't there"); player.kill(); }
                case 1960 -> BootTestClient.respawn();
                case 2040 -> { look("respawned"); log("DONE"); }
                default -> { }
            }
        } catch (Throwable e) {
            LOG.error("BT t={} [{}] FAILED", tick - START, phase, e);
        }
    }
}
