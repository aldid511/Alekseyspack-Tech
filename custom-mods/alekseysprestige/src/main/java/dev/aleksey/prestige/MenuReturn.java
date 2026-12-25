package dev.aleksey.prestige;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerContainerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;

/**
 * Remembers which block each player's last menu came from, so it can be opened again after the quest book.
 * Only that block, only for that menu, and only while the player can still reach it.
 */
@EventBusSubscriber(modid = AlekseysPrestige.MODID)
public final class MenuReturn {
    private record Click(ResourceKey<Level> dimension, BlockHitResult hit, int tick) {}

    private record Opened(int containerId, Click click, Block block) {}

    private static final Map<UUID, Click> clicks = new HashMap<>();
    private static final Map<UUID, Opened> opened = new HashMap<>();

    private MenuReturn() {
    }

    /** First in line, because a mod that opens its own menu for a block may cancel the click. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    static void onClick(PlayerInteractEvent.RightClickBlock event) {
        if (event.getEntity() instanceof ServerPlayer player) {
            clicks.put(player.getUUID(), new Click(player.level().dimension(), event.getHitVec(), player.server.getTickCount()));
        }
    }

    @SubscribeEvent
    static void onOpen(PlayerContainerEvent.Open event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) return;
        Click click = clicks.remove(player.getUUID());
        if (click != null && click.tick() == player.server.getTickCount()) {
            BlockPos pos = click.hit().getBlockPos();
            opened.put(player.getUUID(), new Opened(event.getContainer().containerId, click,
                    player.level().getBlockState(pos).getBlock()));
        } else {
            opened.remove(player.getUUID());
        }
    }

    @SubscribeEvent
    static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        clicks.remove(event.getEntity().getUUID());
        opened.remove(event.getEntity().getUUID());
    }

    public static void reopen(ServerPlayer player, int containerId) {
        Opened last = opened.get(player.getUUID());
        if (last == null || last.containerId() != containerId || player.containerMenu != player.inventoryMenu
                || player.isSpectator() || !player.isAlive() || last.click().dimension() != player.level().dimension()) {
            return;
        }
        BlockPos pos = last.click().hit().getBlockPos();
        if (!player.level().isLoaded(pos) || !player.canInteractWithBlock(pos, 4.0)) return;
        BlockState state = player.level().getBlockState(pos);
        if (state.getBlock() != last.block()) return;
        // Opening it again does not come with a click, so put one back for onOpen to find.
        clicks.put(player.getUUID(), new Click(player.level().dimension(), last.click().hit(), player.server.getTickCount()));
        state.useWithoutItem(player.level(), player, last.click().hit());
    }
}
