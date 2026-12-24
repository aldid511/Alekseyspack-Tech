package dev.aleksey.prestige.client;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.depths.Depths;
import dev.aleksey.prestige.depths.Dungeon;
import dev.aleksey.prestige.depths.WorldgateBlock;
import dev.aleksey.prestige.depths.WorldgatePortalBlock;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.level.ItemLike;
import net.minecraft.world.level.block.Block;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterColorHandlersEvent;
import net.neoforged.neoforge.registries.DeferredBlock;

/** Gives every tier's gate and portal its own colour. The textures are grey where the colour goes. */
@EventBusSubscriber(modid = AlekseysPrestige.MODID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class DepthsClient {
    private DepthsClient() {}

    @SubscribeEvent
    public static void blockColours(RegisterColorHandlersEvent.Block event) {
        event.register((state, level, pos, layer) -> layer == 0 ? Dungeon.colour(state.getValue(WorldgatePortalBlock.TIER)) : -1,
                Depths.PORTAL.get());
        event.register((state, level, pos, layer) -> layer == 0 ? Dungeon.colour(((WorldgateBlock) state.getBlock()).tier) : -1,
                Depths.WAY_BACK.get());
        event.register((state, level, pos, layer) -> layer == 0 ? Dungeon.colour(((WorldgateBlock) state.getBlock()).tier) : -1,
                Depths.GATES.stream().map(DeferredBlock::get).toArray(Block[]::new));
    }

    @SubscribeEvent
    public static void itemColours(RegisterColorHandlersEvent.Item event) {
        event.register((stack, layer) -> layer == 0 && stack.getItem() instanceof BlockItem item && item.getBlock() instanceof WorldgateBlock gate
                ? 0xFF000000 | Dungeon.colour(gate.tier) : -1, Depths.GATES.toArray(ItemLike[]::new));
    }
}
