package dev.aleksey.prestige.lab;

import com.mojang.serialization.Codec;
import dev.aleksey.prestige.AlekseysPrestige;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.attachment.AttachmentType;
import net.neoforged.neoforge.event.level.ChunkEvent;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

/**
 * Remembers which placed blocks came from the lab, so that what they drop gets the {@link LabMark} back. Each chunk
 * keeps its own list. Blocks worth less than {@link #MIN_EMC} are left out: their drops stack with ordinary ones again.
 */
@EventBusSubscriber(modid = AlekseysPrestige.MODID)
public final class PlacedMarks {
    /** One iron ingot. */
    public static final long MIN_EMC = 256;

    private static final Codec<Map<Long, Block>> CODEC = Codec.unboundedMap(
            Codec.STRING.xmap(Long::valueOf, String::valueOf), BuiltInRegistries.BLOCK.byNameCodec()).xmap(HashMap::new, m -> m);
    private static final DeferredRegister<AttachmentType<?>> ATTACHMENTS =
            DeferredRegister.create(NeoForgeRegistries.ATTACHMENT_TYPES, AlekseysPrestige.MODID);
    private static final DeferredHolder<AttachmentType<?>, AttachmentType<Map<Long, Block>>> PLACED =
            ATTACHMENTS.register("placed_lab_blocks", () -> AttachmentType.<Map<Long, Block>>builder(() -> new HashMap<>())
                    .serialize(CODEC, placed -> !placed.isEmpty()).build());

    private PlacedMarks() {}

    public static void register(IEventBus modBus) {
        ATTACHMENTS.register(modBus);
    }

    /** A block item was just placed. */
    public static void onPlaced(Level level, BlockPos pos, ItemStack stack) {
        if (LabMark.isMarked(stack)) remember(level, pos, level.getBlockState(pos).getBlock());
    }

    /** For tools that show an animation first, so that the block isn't there yet. */
    public static void remember(Level level, BlockPos pos, Block block) {
        if (level.isClientSide || LabMark.emcValue(new ItemStack(block)) < MIN_EMC) return;
        LevelChunk chunk = level.getChunkAt(pos);
        chunk.getData(PLACED).put(pos.asLong(), block);
        chunk.setUnsaved(true);
    }

    public static void forget(Level level, BlockPos pos) {
        LevelChunk chunk = level.getChunkAt(pos);
        if (chunk.hasData(PLACED) && chunk.getData(PLACED).remove(pos.asLong()) != null) chunk.setUnsaved(true);
    }

    /** Whether this block, there now or just removed, came from the lab. */
    public static boolean isFromLab(Level level, BlockPos pos, Block block) {
        LevelChunk chunk = level.getChunkAt(pos);
        return chunk.hasData(PLACED) && chunk.getData(PLACED).get(pos.asLong()) == block;
    }

    /**
     * Forgets a spot when something new is built there. Not when the block goes, because its drops are only worked out
     * after that, and not when it turns into another block, because multiblocks turn back. Building Gadgets shows its
     * animation in a block of its own, and {@link GadgetMarks} takes care of that.
     */
    public static void onBlockChange(LevelChunk chunk, BlockPos pos, BlockState now) {
        if (!chunk.hasData(PLACED) || now.canBeReplaced() || !chunk.getBlockState(pos).canBeReplaced()
                || BuiltInRegistries.BLOCK.getKey(now.getBlock()).getNamespace().equals("buildinggadgets2")) return;
        if (chunk.getData(PLACED).remove(pos.asLong()) != null) chunk.setUnsaved(true);
    }

    /** Every way to break a block asks it for its drops: hands, explosions, wrenches, drills and quarries. */
    public static void onDrops(ServerLevel level, BlockPos pos, BlockState state, List<ItemStack> drops) {
        LevelChunk chunk = level.getChunkSource().getChunkNow(pos.getX() >> 4, pos.getZ() >> 4);
        if (chunk == null || !chunk.hasData(PLACED) || chunk.getData(PLACED).get(pos.asLong()) != state.getBlock()) return;
        for (ItemStack drop : drops) {
            // What a block with an inventory held is not from the lab, but glowstone dust from glowstone is.
            if (!state.hasBlockEntity() || drop.is(state.getBlock().asItem())) LabMark.mark(drop);
        }
    }

    /** Broken blocks stay in the list until something is built there, so tidy up now and then. */
    @SubscribeEvent
    public static void onChunkLoad(ChunkEvent.Load event) {
        if (event.getLevel().isClientSide() || !(event.getChunk() instanceof LevelChunk chunk) || !chunk.hasData(PLACED)) return;
        if (chunk.getData(PLACED).keySet().removeIf(pos -> chunk.getBlockState(BlockPos.of(pos)).canBeReplaced())) chunk.setUnsaved(true);
    }
}
