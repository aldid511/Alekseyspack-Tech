package dev.aleksey.prestige.depths;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.PrestigeActions;
import dev.aleksey.prestige.PrestigeEvents;
import dev.aleksey.prestige.PrestigeSounds;
import dev.aleksey.prestige.Teams;
import dev.aleksey.prestige.data.PrestigeData;
import dev.aleksey.prestige.data.TeamPrestige;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.levelgen.structure.placement.StructurePlacementType;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * The Depths: a world of its own with no ores, where Iron's Spells' dungeons stand. Nobody finds them on foot: each
 * Dungeon Worldgate leads straight to the dungeon of its tier. A team gets dungeons of its own, and new ones after a
 * prestige, so the world never has to be deleted for them to be unlooted.
 */
@EventBusSubscriber(modid = AlekseysPrestige.MODID)
public final class Depths {
    public static final ResourceKey<Level> LEVEL = ResourceKey.create(Registries.DIMENSION, AlekseysPrestige.id("depths"));
    private static final Logger LOGGER = LoggerFactory.getLogger(AlekseysPrestige.MODID);
    private static final String FROM = "alekseyspack_depths_from";
    /** Ticks a player has to be out of a portal before one takes them again. */
    private static final int COOLDOWN = 40;
    /** Game time before an unfinished dungeon can be swapped for a new one: one Minecraft day. */
    private static final int SWAP_TICKS = 24_000;

    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(AlekseysPrestige.MODID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(AlekseysPrestige.MODID);
    private static final DeferredRegister<StructurePlacementType<?>> PLACEMENTS =
            DeferredRegister.create(Registries.STRUCTURE_PLACEMENT, AlekseysPrestige.MODID);

    public static final DeferredHolder<StructurePlacementType<?>, StructurePlacementType<DungeonPlacement>> PLACEMENT =
            PLACEMENTS.register("dungeon", () -> () -> DungeonPlacement.CODEC);

    /** The ones players carry, by tier: place one, walk into its portal, and break it to take it along. */
    public static final List<DeferredBlock<WorldgateBlock>> GATES = new ArrayList<>();
    /** The one waiting where players land. It can't be broken. */
    public static final DeferredBlock<WorldgateBlock> WAY_BACK = BLOCKS.registerBlock("worldgate_way_back",
            p -> new WorldgateBlock(p, 0), projector().strength(-1.0F, 3600000.0F).noLootTable());
    /** Counts as solid, so water doesn't wash it away. It has no shape to bump into. */
    public static final DeferredBlock<WorldgatePortalBlock> PORTAL = BLOCKS.registerBlock("worldgate_portal", WorldgatePortalBlock::new,
            BlockBehaviour.Properties.of().noCollission().forceSolidOn().strength(-1.0F, 3600000.0F).noLootTable()
                    .sound(SoundType.AMETHYST).lightLevel(s -> 13).pushReaction(PushReaction.BLOCK));
    public static final DeferredItem<RecallItem> RECALL = ITEMS.registerItem("hub_recall", RecallItem::new,
            new Item.Properties().stacksTo(1).rarity(Rarity.RARE).fireResistant());

    static {
        for (Dungeon dungeon : Dungeon.values()) {
            String name = "dungeon_worldgate_" + dungeon.tier();
            DeferredBlock<WorldgateBlock> gate = BLOCKS.registerBlock(name, p -> new WorldgateBlock(p, dungeon.tier()),
                    projector().strength(1.5F, 1200.0F));
            GATES.add(gate);
            ITEMS.registerItem(name, p -> new GateItem(gate.get(), dungeon, p),
                    new Item.Properties().stacksTo(1).rarity(Rarity.EPIC).fireResistant());
        }
    }

    private static final Map<UUID, Integer> LAST_TOUCH = new HashMap<>();

    private Depths() {}

    public static void register(IEventBus modBus) {
        BLOCKS.register(modBus);
        ITEMS.register(modBus);
        PLACEMENTS.register(modBus);
    }

    private static BlockBehaviour.Properties projector() {
        return BlockBehaviour.Properties.of().sound(SoundType.NETHERITE_BLOCK).lightLevel(s -> 10).noOcclusion()
                .pushReaction(PushReaction.BLOCK);
    }

    private static final class GateItem extends BlockItem {
        private final Dungeon dungeon;

        GateItem(Block block, Dungeon dungeon, Properties properties) {
            super(block, properties);
            this.dungeon = dungeon;
        }

        @Override
        public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
            lines.add(Component.translatable("item.alekseysprestige.worldgate.leads", Component.translatable(dungeon.nameKey()))
                    .withStyle(s -> s.withColor(dungeon.colour)));
            lines.add(Component.translatable("item.alekseysprestige.worldgate.hint").withStyle(ChatFormatting.GRAY));
        }
    }

    private static void tell(ServerPlayer player, String key, Object... args) {
        player.displayClientMessage(Component.translatable("msg.alekseysprestige." + key, args), false);
    }

    // ---- through the portal ----

    /** Called every tick for a player standing in a portal. */
    static void touch(ServerPlayer player, int tier, BlockPos gate, Direction front) {
        if (player.isSpectator() || !player.isAlive()) return;
        int now = player.server.getTickCount();
        Integer last = LAST_TOUCH.put(player.getUUID(), now);
        if (last != null && now - last < COOLDOWN) return;      // still standing in it
        // Not while the player is being moved, which is when the game asks.
        PrestigeEvents.later(0, () -> {
            if (!player.isAlive() || player.hasDisconnected()) return;
            if (tier == 0) leave(player);
            else Dungeon.ofTier(tier).ifPresent(dungeon -> enter(player, dungeon, gate, front));
        });
    }

    private static void enter(ServerPlayer player, Dungeon dungeon, BlockPos gate, Direction front) {
        Teams.Mine mine = Teams.of(player).orElse(null);
        if (mine == null) {
            tell(player, "depths_missing");
            return;
        }
        Map<Integer, TeamPrestige.Visit> visits = mine.data().dungeons;
        // A gate left over from an earlier run, or borrowed from another team, can't skip ahead.
        TeamPrestige.Visit before = visits.get(dungeon.tier() - 1);
        if (dungeon.tier() > 1 && (before == null || !before.done) && !player.isCreative()) {
            tell(player, "worldgate_locked", Component.translatable(Dungeon.ofTier(dungeon.tier() - 1).orElseThrow().nameKey()));
            return;
        }
        BlockPos step = gate.relative(front);
        boolean free = isFree(player.serverLevel(), step) && isFree(player.serverLevel(), step.above());
        travel(player, mine, dungeon, free ? step : player.blockPosition(), front.toYRot());
    }

    /** For /testkit: into a dungeon whose guardian is still there, whatever the team has done so far. */
    public static void visitForTest(ServerPlayer player, Dungeon dungeon) {
        Teams.Mine mine = Teams.of(player).orElse(null);
        if (mine == null) return;
        TeamPrestige.Visit old = mine.data().dungeons.get(dungeon.tier());
        boolean done = old != null && old.done;
        if (done) mine.data().dungeons.remove(dungeon.tier());
        travel(player, mine, dungeon, player.blockPosition(), player.getYRot());
        TeamPrestige.Visit now = mine.data().dungeons.get(dungeon.tier());
        if (done && now != null) now.done = true;       // the next gate stays open
        else if (done) mine.data().dungeons.put(dungeon.tier(), old);
    }

    /** Takes them there, and remembers the way back. The first visit of a run picks the dungeon. */
    private static void travel(ServerPlayer player, Teams.Mine mine, Dungeon dungeon, BlockPos back, float backYaw) {
        ServerLevel depths = player.server.getLevel(LEVEL);
        if (depths == null) {
            tell(player, "depths_missing");
            return;
        }
        Map<Integer, TeamPrestige.Visit> visits = mine.data().dungeons;
        TeamPrestige.Visit visit = visits.get(dungeon.tier());
        if (visit == null) {
            PrestigeData data = PrestigeData.get(player.server);
            try {
                visit = Landing.prepare(depths, dungeon, data.dungeonCounter++);
            } catch (RuntimeException e) {
                LOGGER.error("Could not open a way to {}", dungeon, e);
                tell(player, "depths_missing");
                return;
            } finally {
                data.setDirty();
            }
            visits.put(dungeon.tier(), visit);
        }
        if (player.level().dimension() != LEVEL) {
            remember(player, back, backYaw);
        }
        go(player, depths, visit.arrival, visit.yaw);
        player.displayClientMessage(Component.translatable("msg.alekseysprestige.worldgate_arrived", numeral(dungeon.tier()),
                Component.translatable(dungeon.nameKey())).withStyle(s -> s.withColor(dungeon.colour)), true);
    }

    private static boolean isFree(ServerLevel level, BlockPos pos) {
        return level.getBlockState(pos).getCollisionShape(level, pos).isEmpty();
    }

    private static void remember(ServerPlayer player, BlockPos pos, float yaw) {
        CompoundTag from = new CompoundTag();
        from.putString("dimension", player.level().dimension().location().toString());
        from.putLong("pos", pos.asLong());
        from.putFloat("yaw", yaw);
        CompoundTag kept = player.getPersistentData().getCompound(Player.PERSISTED_NBT_TAG);
        kept.put(FROM, from);
        player.getPersistentData().put(Player.PERSISTED_NBT_TAG, kept);
    }

    /** Back to the gate they came through, or to the hub when there is none. */
    private static void leave(ServerPlayer player) {
        CompoundTag from = player.getPersistentData().getCompound(Player.PERSISTED_NBT_TAG).getCompound(FROM);
        ServerLevel level = from.isEmpty() ? null : player.server.getLevel(
                ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse(from.getString("dimension"))));
        if (level == null) PrestigeActions.visitHub(player);
        else go(player, level, BlockPos.of(from.getLong("pos")), from.getFloat("yaw"));
    }

    private static void go(ServerPlayer player, ServerLevel level, BlockPos spot, float yaw) {
        player.stopRiding();
        player.teleportTo(level, spot.getX() + 0.5, spot.getY(), spot.getZ() + 0.5, yaw, 0f);
        player.resetFallDistance();
        LAST_TOUCH.put(player.getUUID(), player.server.getTickCount());
        player.playNotifySound(PrestigeSounds.GATE_TRAVEL.get(), SoundSource.PLAYERS, 0.8f, 1f);
    }

    // ---- asking a gate ----

    /**
     * Says where a gate leads. Sneaking with an empty hand swaps an unfinished dungeon for a new one, once a day, in
     * case its guardian got lost or can't be reached. A finished one stays, or its chests would never run out.
     */
    static void inspect(ServerPlayer player, int tier) {
        Dungeon dungeon = Dungeon.ofTier(tier).orElse(null);
        Teams.Mine mine = Teams.of(player).orElse(null);
        if (dungeon == null || mine == null) {
            tell(player, "worldgate_back");
            return;
        }
        Component name = Component.translatable(dungeon.nameKey());
        TeamPrestige.Visit visit = mine.data().dungeons.get(tier);
        if (visit == null) {
            tell(player, "worldgate_new", numeral(tier), name);
        } else if (visit.done) {
            tell(player, "worldgate_done", numeral(tier), name);
        } else if (!player.isShiftKeyDown()) {
            tell(player, "worldgate_open", numeral(tier), name);
        } else {
            long left = visit.made + SWAP_TICKS - player.server.overworld().getGameTime();
            if (left > 0) {
                tell(player, "worldgate_wait", left / 1200 + 1);
            } else {
                mine.data().dungeons.remove(tier);
                PrestigeData.get(player.server).setDirty();
                tell(player, "worldgate_swapped", name);
            }
        }
    }

    public static String numeral(int tier) {
        return new String[] {"", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"}[tier];
    }

    // ---- finishing one ----

    @SubscribeEvent
    public static void onDeath(LivingDeathEvent event) {
        if (event.getEntity().level().dimension() != LEVEL || !(event.getSource().getEntity() instanceof ServerPlayer player)) return;
        ResourceLocation fallen = BuiltInRegistries.ENTITY_TYPE.getKey(event.getEntity().getType());
        Teams.of(player).ifPresent(mine -> {
            for (Dungeon dungeon : Dungeon.values()) {
                TeamPrestige.Visit visit = mine.data().dungeons.get(dungeon.tier());
                if (visit == null || visit.done || !dungeon.guardian.equals(fallen)) continue;
                visit.done = true;
                PrestigeData.get(player.server).setDirty();
            }
        });
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        LAST_TOUCH.remove(event.getEntity().getUUID());
    }
}
