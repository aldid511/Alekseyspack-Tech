package dev.aleksey.prestige;

import com.mojang.authlib.GameProfile;
import dev.aleksey.prestige.hub.Hub;
import dev.aleksey.prestige.net.OpenScreenPayload;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.HashSet;
import java.util.Set;
import java.util.UUID;
import java.util.Map;
import java.util.TreeMap;
import net.minecraft.core.HolderSet;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.parameters.LootContextParamSets;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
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
import net.neoforged.neoforge.network.registration.NetworkRegistry;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** Throwaway: joins a mock player through the real login path and takes it to the Depths and back. Never merged. */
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
            log(String.format("position packet %.2f %.3f %.2f", p.getX(), p.getY(), p.getZ()));
        } else if (packet instanceof ClientboundSystemChatPacket chat) {
            log("chat " + chat.content().getString());
        } else if (SEEN.add(packet.getClass().getSimpleName()) && packet.getClass().getSimpleName().contains("OpenScreen")) {
            log("packet " + packet.getClass().getSimpleName());
        }
    }

    private static void join(MinecraftServer server) throws Exception {
        CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "BootTester"), false);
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
        log(what + " " + pos() + " tickCount=" + player.tickCount + " chunk=" + level.hasChunkAt(feet) + " feet=" + level.getBlockState(feet)
                + " empty=" + level.getBlockState(feet).getCollisionShape(level, feet).isEmpty() + " above=" + level.getBlockState(feet.above())
                + " below=" + level.getBlockState(feet.below()) + " home=" + Teams.of(player).map(m -> String.valueOf(m.data().home)).orElse("no team"));
    }

    private static void use(BlockPos pos) {
        var hit = new net.minecraft.world.phys.BlockHitResult(Vec3.atCenterOf(pos), net.minecraft.core.Direction.UP, pos, false);
        log("use " + player.gameMode.useItemOn(player, player.serverLevel(), net.minecraft.world.item.ItemStack.EMPTY, InteractionHand.MAIN_HAND, hit));
    }

    private static void survey(ServerLevel level, BlockPos centre) {
        Map<String, Integer> ores = new TreeMap<>();
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        int solid = 0;
        for (int cx = -4; cx <= 4; cx++) for (int cz = -4; cz <= 4; cz++) {
            var chunk = level.getChunk((centre.getX() >> 4) + cx, (centre.getZ() >> 4) + cz);
            for (int x = 0; x < 16; x++) for (int z = 0; z < 16; z++) for (int y = -64; y < 200; y++) {
                var state = chunk.getBlockState(pos.set(chunk.getPos().getMinBlockX() + x, y, chunk.getPos().getMinBlockZ() + z));
                if (state.isAir()) continue;
                solid++;
                var id = BuiltInRegistries.BLOCK.getKey(state.getBlock()).toString();
                if (id.contains("_ore") || id.equals("minecraft:ancient_debris") || id.startsWith("minecraft:raw_")) ores.merge(id, 1, Integer::sum);
            }
        }
        log("ORES in 81 chunks " + ores + " solid=" + solid + " biome=" + level.getBiome(centre).unwrapKey().map(k -> k.location().toString()).orElse("?"));
    }

    private static void dungeons(ServerLevel level, BlockPos from) {
        var structures = level.registryAccess().registryOrThrow(Registries.STRUCTURE);
        for (var entry : structures.entrySet()) {
            var id = entry.getKey().location();
            if (!id.getNamespace().equals("irons_spellbooks")) continue;
            long began = System.currentTimeMillis();
            var found = level.getChunkSource().getGenerator().findNearestMapStructure(level,
                    HolderSet.direct(structures.getHolderOrThrow(entry.getKey())), from, 4, false);
            if (found == null) { log("DUNGEON " + id + " NOT FOUND"); continue; }
            BlockPos at = found.getFirst();
            var start = level.structureManager().getStructureWithPieceAt(at, entry.getValue());
            var chunkStart = level.getChunk(at.getX() >> 4, at.getZ() >> 4).getStartForStructure(entry.getValue());
            Map<String, Integer> tables = new TreeMap<>();
            int pieces = 0;
            if (chunkStart != null) {
                var box = chunkStart.getBoundingBox();
                pieces = chunkStart.getPieces().size();
                for (int cx = box.minX() >> 4; cx <= box.maxX() >> 4; cx++) for (int cz = box.minZ() >> 4; cz <= box.maxZ() >> 4; cz++) {
                    var chunk = level.getChunk(cx, cz);
                    for (BlockPos p : chunk.getBlockEntitiesPos()) {
                        var be = chunk.getBlockEntity(p);
                        if (be instanceof RandomizableContainerBlockEntity c && c.getLootTable() != null) {
                            tables.merge(c.getLootTable().location().getPath(), 1, Integer::sum);
                        }
                    }
                }
                log("DUNGEON " + id + " at " + at.getX() + "," + at.getZ() + " box y " + box.minY() + ".." + box.maxY() + " pieces=" + pieces + " chests=" + tables + " ms=" + (System.currentTimeMillis() - began));
            } else log("DUNGEON " + id + " at " + at + " NO START");
        }
    }

    private static void loot(ServerLevel level, String table) {
        var key = ResourceKey.create(Registries.LOOT_TABLE, ResourceLocation.parse("irons_spellbooks:" + table));
        var params = new LootParams.Builder(level).withParameter(LootContextParams.ORIGIN, player.position())
                .create(LootContextParamSets.CHEST);
        int with = 0, total = 0;
        for (int i = 0; i < 200; i++) {
            int n = 0;
            for (var stack : level.getServer().reloadableRegistries().getLootTable(key).getRandomItems(params)) {
                if (BuiltInRegistries.ITEM.getKey(stack.getItem()).getPath().equals("mithril_scrap")) n += stack.getCount();
            }
            if (n > 0) with++;
            total += n;
        }
        log("LOOT " + table + ": mithril in " + with + "/200 rolls, " + total + " scrap");
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onTick(ServerTickEvent.Pre event) {
        if (System.getenv("BOOTTEST") == null) return;
        tick++;
        int t = tick - START;
        try {
            if (t < 0 || t > 200) return;
            if (t == 0) { phase("join"); join(event.getServer()); return; }
            if (player == null) return;
            BlockPos rift = new BlockPos(3, 131, -19890);
            switch (t) {
                case 20 -> {
                    phase("to the depths");
                    player.serverLevel().setBlockAndUpdate(rift, dev.aleksey.prestige.depths.Depths.RIFT.get().defaultBlockState());
                    long began = System.currentTimeMillis();
                    use(rift);
                    log("arrived " + pos() + " ms=" + (System.currentTimeMillis() - began));
                }
                case 40 -> {
                    look("in the depths");
                    survey(player.serverLevel(), player.blockPosition());
                    dungeons(player.serverLevel(), player.blockPosition());
                    for (String table : new String[] {"chests/catacombs/dead_king_vault", "chests/mountain_tower/mountain_tower",
                            "chests/catacombs/coffin_loot", "entities/fire_boss"}) loot(player.serverLevel(), table);
                }
                case 60 -> { phase("way back"); use(player.blockPosition().north(2)); log("returned " + pos()); }
                case 80 -> {
                    phase("break the rift");
                    player.serverLevel().destroyBlock(rift, true);
                    for (var item : player.serverLevel().getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, new AABB(rift).inflate(3))) {
                        log("dropped " + item.getItem());
                    }
                }
                case 100 -> log("DONE");
                default -> { }
            }
            player.serverLevel().getChunkSource().move(player);
            if (t > 0) player.doTick();
        } catch (Throwable e) {
            LOG.error("BT t={} [{}] FAILED", t, phase, e);
        }
    }
}
