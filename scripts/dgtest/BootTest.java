package dev.aleksey.prestige.depths;

import com.mojang.authlib.GameProfile;
import dev.aleksey.prestige.*;
import dev.aleksey.prestige.hub.Hub;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.*;
import net.minecraft.core.*;
import net.minecraft.core.registries.*;
import net.minecraft.network.*;
import net.minecraft.network.protocol.*;
import net.minecraft.network.protocol.game.ClientboundSystemChatPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.level.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.level.levelgen.structure.*;
import net.minecraft.world.phys.*;
import net.neoforged.bus.api.*;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.registration.NetworkRegistry;
import org.slf4j.*;

/** Throwaway, never merged. */
@EventBusSubscriber(modid = AlekseysPrestige.MODID)
public final class BootTest {
    static final Logger LOG = LoggerFactory.getLogger("BOOTTEST");
    static final int[] TRIPS = {1, 8, 9, 9, 9};
    static final int EACH = 180;
    static ServerPlayer player; static int tick; static MinecraftServer server;
    static final BlockPos GATE = new BlockPos(3, 180, -400);

    static void log(String s) { LOG.info("BT {}", s); }
    static String pos() { return player.blockPosition().toShortString() + " in " + player.level().dimension().location() + " hub=" + Hub.contains(player); }

    static void join() throws Exception {
        CommonListenerCookie cookie = CommonListenerCookie.createInitial(new GameProfile(UUID.randomUUID(), "BootTester"), false);
        player = new ServerPlayer(server, server.overworld(), cookie.gameProfile(), ClientInformation.createDefault());
        Connection c = new Connection(PacketFlow.SERVERBOUND) {
            @Override public void send(Packet<?> p, PacketSendListener l, boolean f) {
                if (p instanceof ClientboundSystemChatPacket chat) log("chat: " + chat.content().getString());
            }
        };
        new EmbeddedChannel(c);
        NetworkRegistry.class.getMethod("configureMockConnection", Connection.class).invoke(null, c);
        server.getPlayerList().placeNewPlayer(c, player, cookie);
    }

    static StructureStart start(ServerLevel l, Dungeon d) {
        ChunkPos at = DungeonPlacement.chunk(d.tier(), dev.aleksey.prestige.data.PrestigeData.get(server).dungeonCounter - 1);
        return l.getChunk(at.x, at.z, ChunkStatus.STRUCTURE_STARTS).getStartForStructure(l.registryAccess().registryOrThrow(Registries.STRUCTURE).get(d.structure()));
    }

    static boolean open(ServerLevel l, BlockPos p) {
        BlockState s = l.getBlockState(p);
        return s.getCollisionShape(l, p).isEmpty() || s.getBlock() instanceof DoorBlock || s.getBlock() instanceof TrapDoorBlock || s.getBlock() instanceof FenceGateBlock
                || s.getCollisionShape(l, p).max(Direction.Axis.Y) <= 0.5 && l.getBlockState(p.above()).getCollisionShape(l, p).isEmpty();
    }
    static boolean climb(ServerLevel l, BlockPos p) { return l.getBlockState(p).is(net.minecraft.tags.BlockTags.CLIMBABLE) || !l.getFluidState(p).isEmpty(); }
    static boolean stand(ServerLevel l, BlockPos p) {
        return open(l, p) && open(l, p.above()) && (!open(l, p.below()) || climb(l, p) || climb(l, p.below()) || !l.getBlockState(p).getCollisionShape(l, p).isEmpty());
    }

    /** Every place a player can walk to, jumping one block and falling up to twelve. */
    static Set<BlockPos> walk(ServerLevel l, BlockPos from, BoundingBox box) {
        Set<BlockPos> seen = new HashSet<>(); ArrayDeque<BlockPos> todo = new ArrayDeque<>(); todo.add(from); seen.add(from);
        BoundingBox in = box.inflatedBy(16);
        while (!todo.isEmpty() && seen.size() < 400000) {
            BlockPos p = todo.poll(); List<BlockPos> next = new ArrayList<>();
            for (Direction d : Direction.Plane.HORIZONTAL) {
                BlockPos n = p.relative(d);
                if (open(l, n) && open(l, n.above())) {
                    BlockPos q = n; int fall = 0;
                    while (!stand(l, q) && fall++ < 12 && open(l, q.below())) q = q.below();
                    if (stand(l, q)) next.add(q);
                }
                if (open(l, p.above(2)) && stand(l, n.above())) next.add(n.above());
            }
            if (climb(l, p) && open(l, p.above()) && open(l, p.above(2))) next.add(p.above());
            if (climb(l, p.below()) && open(l, p.below())) next.add(p.below());
            for (BlockPos n : next) if (in.isInside(n) && seen.add(n.immutable())) todo.add(n.immutable());
        }
        return seen;
    }

    static String near(Set<BlockPos> walked, BlockPos goal) {
        BlockPos best = walked.stream().min(Comparator.comparingDouble(p -> p.distSqr(goal))).orElseThrow();
        return String.format("%.1f blocks away", Math.sqrt(best.distSqr(goal)));
    }

    static void survey(Dungeon d) {
        ServerLevel l = player.serverLevel(); StructureStart s = start(l, d); BoundingBox b = s.getBoundingBox();
        Map<String, Integer> tables = new TreeMap<>(), ores = new TreeMap<>(), mobs = new TreeMap<>(); List<BlockPos> goals = new ArrayList<>(); Map<String, Integer> goalNames = new TreeMap<>();
        int boxes = 0; BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int cx = b.minX() >> 4; cx <= b.maxX() >> 4; cx++) for (int cz = b.minZ() >> 4; cz <= b.maxZ() >> 4; cz++) {
            var c = l.getChunk(cx, cz);
            for (BlockPos q : c.getBlockEntitiesPos()) if (c.getBlockEntity(q) instanceof RandomizableContainerBlockEntity r && r.getLootTable() != null) tables.merge(r.getLootTable().location().getPath(), 1, Integer::sum);
            for (BlockPos q : c.getBlockEntitiesPos()) { var be = c.getBlockEntity(q); String id = BuiltInRegistries.BLOCK.getKey(c.getBlockState(q).getBlock()).getPath(); if (id.contains("chest") || id.contains("barrel")) { if (boxes++ < 0 || be.saveWithFullMetadata(l.registryAccess()).toString().contains("mithril")) log("  box " + id + " "); } }
            for (int x = 0; x < 16; x++) for (int z = 0; z < 16; z++) for (int y = -60; y < 160; y++) {
                BlockState st = c.getBlockState(p.set((cx << 4) + x, y, (cz << 4) + z)); if (st.isAir()) continue;
                String id = BuiltInRegistries.BLOCK.getKey(st.getBlock()).getPath();
                if (id.endsWith("_ore") || id.equals("ancient_debris")) ores.merge(id, 1, Integer::sum);
                if (id.equals("cinderous_soul_rune") || id.equals("trial_spawner") || id.equals("ice_spider_egg")) { goals.add(id.equals("trial_spawner") ? goals.size() : 0, p.immutable()); goalNames.merge(id, 1, Integer::sum); }
            }
        }
        for (Entity e : l.getEntities((Entity) null, AABB.of(b).inflate(8), e -> e instanceof Mob)) {
            String id = BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).toString(); mobs.merge(id, 1, Integer::sum);
            if (id.equals(d.guardian.toString()) || id.endsWith("dead_king_corpse")) { goals.add(0, e.blockPosition()); goalNames.merge(id, 1, Integer::sum); }
        }
        long t = System.currentTimeMillis(); Set<BlockPos> walked = walk(l, player.blockPosition(), b);
        log("SURVEY " + d + " box y " + b.minY() + ".." + b.maxY() + " size " + b.getXSpan() + "x" + b.getZSpan() + " pieces " + s.getPieces().size() + " first " + s.getPieces().getFirst().getBoundingBox()
                + " biome " + l.getBiome(player.blockPosition()).unwrapKey().get().location().getPath() + " ground " + l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.WORLD_SURFACE, b.minX() - 20, b.minZ() - 20));
        log("  chests " + tables); log("  mobs " + mobs + " ores " + ores + " boxes " + boxes + " goals " + goalNames);
        int n = 0; for (BlockPos g : goals) if (n++ < 5) log("  goal " + g.toShortString() + " closest walk " + near(walked, g) + " reach " + walked.size());
        log("  walkMs " + (System.currentTimeMillis() - t) + " light " + l.getMaxLocalRawBrightness(player.blockPosition()));
    }

    static void force(Dungeon d, boolean on) {
        ServerLevel l = server.getLevel(Depths.LEVEL); BoundingBox b = start(l, d).getBoundingBox();
        for (int cx = b.minX() >> 4; cx <= b.maxX() >> 4; cx++) for (int cz = b.minZ() >> 4; cz <= b.maxZ() >> 4; cz++) l.setChunkForced(cx, cz, on);
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onTick(ServerTickEvent.Pre event) {
        if (System.getenv("BOOTTEST") == null) return;
        server = event.getServer(); int t = ++tick - 60;
        try {
            if (t == 0) join();
            if (t <= 0) return;
            int trip = (t - 140) / EACH, at = (t - 140) % EACH; var data = dev.aleksey.prestige.Teams.of(player).map(Teams.Mine::data).orElse(null);
            ServerLevel over = server.overworld();
            if (t == 40) {
                log("start " + pos());
                for (BlockPos p : BlockPos.betweenClosed(GATE.offset(-3, -1, -3), GATE.offset(3, -1, 3))) over.setBlockAndUpdate(p, Blocks.STONE.defaultBlockState());
                player.teleportTo(over, GATE.getX() + .5, GATE.getY(), GATE.getZ() + 2.5, 180, 0);
                player.setItemInHand(InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(Depths.GATES.get(0)));
            }
            if (t == 50) {
                var hit = new BlockHitResult(Vec3.atCenterOf(GATE.below()).add(0, .5, 0), Direction.UP, GATE.below(), false);
                log("place " + player.gameMode.useItemOn(player, over, player.getMainHandItem(), InteractionHand.MAIN_HAND, hit) + " -> " + over.getBlockState(GATE) + " / " + over.getBlockState(GATE.above()) + " / " + over.getBlockState(GATE.above(2)));
                over.setBlockAndUpdate(GATE.above(2), Blocks.AIR.defaultBlockState());
            }
            if (t == 55) {
                log("after the top is knocked out: " + over.getBlockState(GATE.above()).getBlock() + " / " + over.getBlockState(GATE.above(2)).getBlock());
                over.setBlockAndUpdate(GATE.above(3), Blocks.WATER.defaultBlockState());
            }
            if (t == 85) {
                log("under water: " + over.getBlockState(GATE.above()).getBlock() + " / " + over.getBlockState(GATE.above(2)).getBlock());
                over.setBlockAndUpdate(GATE.above(3), Blocks.AIR.defaultBlockState());
                Depths.touch(player, 3, GATE, Direction.SOUTH); // locked, survival
            }
            if (t == 90) { log("locked gate left the player at " + pos() + " visits " + data.dungeons.keySet()); player.gameMode.changeGameModeForPlayer(GameType.CREATIVE); }
            if (t >= 140 && trip < TRIPS.length) {
                Dungeon d = Dungeon.ofTier(TRIPS[trip]).orElseThrow();
                if (at == 0) data.dungeons.remove(d.tier());
                if (at == 1) {
                    long began = System.nanoTime();
                    if (trip == 0) { player.teleportTo(over, GATE.getX() + .5, GATE.getY() + .4, GATE.getZ() + 1.0, 180, 0); player.move(MoverType.SELF, new Vec3(0, 0, -.6)); }
                    else Depths.touch(player, d.tier(), GATE, Direction.SOUTH);
                    PrestigeEvents.later(0, () -> log("TRIP " + d + " took " + (System.nanoTime() - began) / 1000000 + " ms, now " + pos() + " yaw " + player.getYRot()));
                }
                if (at == 3) force(d, true);
                if (at == EACH - 70) { survey(d); force(d, false); }
                if (at == EACH - 65 && trip == 0) {
                    ServerLevel l = player.serverLevel();
                    for (Entity e : l.getEntities((Entity) null, player.getBoundingBox().inflate(60), e -> BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).equals(d.guardian))) ((LivingEntity) e).hurt(l.damageSources().playerAttack(player), 9999);
                    log("guardian down, done=" + data.dungeons.get(1).done);
                }
                if (at == EACH - 66 && d == Dungeon.CITADEL) {
                    player.gameMode.changeGameModeForPlayer(GameType.SURVIVAL);
                    player.setItemInHand(InteractionHand.MAIN_HAND, new net.minecraft.world.item.ItemStack(BuiltInRegistries.ITEM.get(net.minecraft.resources.ResourceLocation.parse("irons_spellbooks:cinderous_soulcaller"))));
                    player.getMainHandItem().use(player.level(), player, InteractionHand.MAIN_HAND);
                    player.gameMode.changeGameModeForPlayer(GameType.CREATIVE);
                }
                if (at == EACH - 62 && d == Dungeon.CITADEL) {
                    ServerLevel l = player.serverLevel();
                    for (Entity e : l.getEntities((Entity) null, player.getBoundingBox().inflate(60), e -> BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).equals(d.guardian))) { log("boss at " + e.blockPosition().toShortString()); ((LivingEntity) e).kill(); }
                }
                if (at == EACH - 60) Depths.touch(player, 0, BlockPos.ZERO, Direction.SOUTH);
                if (at == EACH - 55) log("back at " + pos());
            }
            int end = 140 + TRIPS.length * EACH;
            if (t == end) { log("visits " + data.dungeons.keySet()); Depths.RECALL.get().use(player.level(), player, InteractionHand.MAIN_HAND); log("recall used at " + pos()); }
            if (t == end + 50) log("recall +50 " + pos());
            if (t == end + 66) log("recall +66 " + pos());
            if (t == end + 70) {
                over.destroyBlock(GATE, true);
                log("broken: " + over.getBlockState(GATE.above()).getBlock() + " drops " + over.getEntitiesOfClass(ItemEntity.class, new AABB(GATE).inflate(3)).stream().map(e -> e.getItem().toString()).toList());
                PrestigeActions.award(player, 5, "test"); data.home = GATE; PrestigeActions.prestige(player);
            }
            if (t == end + 130) { log("after a prestige runs=" + data.runs + " visits=" + data.dungeons); log("DONE"); }
            if (t < end + 140) { player.serverLevel().getChunkSource().move(player); player.doTick(); }
        } catch (Throwable e) { LOG.error("BT FAILED at " + t, e); }
    }
}
