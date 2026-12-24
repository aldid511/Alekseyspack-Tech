package dev.aleksey.prestige.depths;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.PrestigeActions;
import dev.aleksey.prestige.PrestigeSounds;
import dev.aleksey.prestige.Teams;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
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
import net.minecraft.world.item.Rarity;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * The Depths: a world of its own with no ores, where Iron's Spells' dungeons stand. A player gets there with a rift
 * block they place themselves, a quest reward. Each run of each team lands in a region no one has seen, so a prestige
 * finds the dungeons unlooted again without the world ever being deleted.
 */
public final class Depths {
    public static final ResourceKey<Level> LEVEL = ResourceKey.create(Registries.DIMENSION, AlekseysPrestige.id("depths"));

    /** Blocks between one run's region and the next, and between teams. */
    private static final int SPACING = 10_000;
    /** How far to look for each dungeon, in cells of its placement grid. */
    private static final int SEARCH = 4;
    private static final String FROM = "alekseyspack_depths_from";
    private static final List<String> DUNGEONS = List.of("catacombs", "citadel", "ancient_battleground", "mountain_tower",
            "evoker_fort", "pyromancer_tower", "mangrove_hut", "ice_spider_den", "impaled_icebreaker");

    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(AlekseysPrestige.MODID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(AlekseysPrestige.MODID);

    /** The one players carry: place it, use it, and break it to take it along. */
    public static final DeferredBlock<RiftBlock> RIFT = BLOCKS.registerBlock("depths_rift", RiftBlock::new,
            BlockBehaviour.Properties.of().strength(2.0F, 1200.0F).sound(SoundType.AMETHYST).lightLevel(s -> 12).noOcclusion());
    /** The one waiting where players land. It can't be broken. */
    public static final DeferredBlock<RiftBlock> WAY_BACK = BLOCKS.registerBlock("depths_way_back", RiftBlock::new,
            BlockBehaviour.Properties.of().strength(-1.0F, 3600000.0F).noLootTable().sound(SoundType.AMETHYST)
                    .lightLevel(s -> 15).noOcclusion());

    static {
        ITEMS.registerItem("depths_rift", p -> new BlockItem(RIFT.get(), p), new Item.Properties().rarity(Rarity.EPIC));
    }

    /** What has been told about a region since the server started, as finding dungeons takes a while. */
    private static final Map<BlockPos, List<Component>> FOUND = new HashMap<>();

    private Depths() {}

    public static void register(IEventBus modBus) {
        BLOCKS.register(modBus);
        ITEMS.register(modBus);
    }

    static void use(ServerPlayer player) {
        if (player.level().dimension() == LEVEL) leave(player);
        else enter(player);
    }

    private static void enter(ServerPlayer player) {
        ServerLevel depths = player.server.getLevel(LEVEL);
        if (depths == null) {
            player.displayClientMessage(Component.translatable("msg.alekseysprestige.depths_missing"), false);
            return;
        }
        CompoundTag from = new CompoundTag();
        from.putString("dimension", player.level().dimension().location().toString());
        from.putLong("pos", player.blockPosition().asLong());
        from.putFloat("yaw", player.getYRot());
        CompoundTag kept = player.getPersistentData().getCompound(Player.PERSISTED_NBT_TAG);
        kept.put(FROM, from);
        player.getPersistentData().put(Player.PERSISTED_NBT_TAG, kept);

        BlockPos spot = arrival(depths, region(player));
        go(player, depths, spot, player.getYRot());
        player.displayClientMessage(Component.translatable("msg.alekseysprestige.depths_arrived"), false);
        FOUND.computeIfAbsent(spot, at -> dungeons(depths, at)).forEach(line -> player.displayClientMessage(line, false));
    }

    private static void leave(ServerPlayer player) {
        CompoundTag from = player.getPersistentData().getCompound(Player.PERSISTED_NBT_TAG).getCompound(FROM);
        ServerLevel level = from.isEmpty() ? null : player.server.getLevel(
                ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse(from.getString("dimension"))));
        if (level == null || level.dimension() == LEVEL) PrestigeActions.toHub(player, false);
        else go(player, level, BlockPos.of(from.getLong("pos")), from.getFloat("yaw"));
    }

    private static void go(ServerPlayer player, ServerLevel level, BlockPos spot, float yaw) {
        player.stopRiding();
        player.teleportTo(level, spot.getX() + 0.5, spot.getY(), spot.getZ() + 0.5, yaw, 0f);
        player.resetFallDistance();
        player.playNotifySound(PrestigeSounds.GATE_TRAVEL.get(), SoundSource.PLAYERS, 0.8f, 1f);
    }

    /** The middle of the team's region for this run: further east each run, and further south for another team. */
    private static BlockPos region(ServerPlayer player) {
        Teams.Mine mine = Teams.of(player).orElse(null);
        UUID team = mine == null ? player.getUUID() : mine.team().getId();
        int run = mine == null ? 0 : mine.data().runs;
        return new BlockPos((run % 2000) * SPACING + 8, 0, Math.floorMod(team.hashCode(), 2000) * SPACING + 8);
    }

    /** Where players land, two blocks south of the way back. Both are made on the first visit. */
    private static BlockPos arrival(ServerLevel level, BlockPos centre) {
        level.getChunk(centre);
        BlockPos stone = centre.north(2);
        level.getChunk(stone);
        for (BlockPos.MutableBlockPos pos = stone.atY(level.getMaxBuildHeight() - 1).mutable();
                pos.getY() > level.getMinBuildHeight(); pos.move(0, -1, 0)) {
            if (level.getBlockState(pos).is(WAY_BACK.get())) return pos.immutable().south(2);
        }
        int surface = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, centre.getX(), centre.getZ());
        BlockPos spot = centre.atY(Math.clamp(surface, 64, level.getMaxBuildHeight() - 8));
        for (BlockPos pos : BlockPos.betweenClosed(spot.offset(-3, -1, -4), spot.offset(3, 3, 2))) {
            boolean floor = pos.getY() < spot.getY();
            level.setBlock(pos, (floor ? Blocks.POLISHED_BLACKSTONE_BRICKS : Blocks.AIR).defaultBlockState(), Block.UPDATE_ALL);
        }
        level.setBlock(spot.north(2), WAY_BACK.get().defaultBlockState(), Block.UPDATE_ALL);
        return spot;
    }

    /** The nearest dungeon of each kind, as lines for chat. They are the only reason to go, and most are buried. */
    private static List<Component> dungeons(ServerLevel level, BlockPos from) {
        var structures = level.registryAccess().registryOrThrow(Registries.STRUCTURE);
        List<Component> lines = new ArrayList<>();
        for (String name : DUNGEONS) {
            ResourceKey<Structure> key = ResourceKey.create(Registries.STRUCTURE,
                    ResourceLocation.fromNamespaceAndPath("irons_spellbooks", name));
            Holder<Structure> holder = structures.getHolder(key).orElse(null);
            if (holder == null) continue;
            var found = level.getChunkSource().getGenerator()
                    .findNearestMapStructure(level, HolderSet.direct(holder), from, SEARCH, false);
            if (found == null) continue;
            BlockPos at = found.getFirst();
            lines.add(Component.translatable("msg.alekseysprestige.depths_dungeon",
                    Component.translatable("structure.alekseysprestige." + name), at.getX(), at.getZ()));
        }
        return lines;
    }
}
