package dev.aleksey.prestige;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerContainerEvent;

/**
 * Visual Workbench leaves the grid's items on the table. Closing a crafting table gives them back, as the plain
 * game does. Items left on a table before this come back the next time it is opened and closed.
 */
@EventBusSubscriber(modid = AlekseysPrestige.MODID)
public final class CraftingGridReturn {
    private CraftingGridReturn() {
    }

    @SubscribeEvent
    static void onClose(PlayerContainerEvent.Close event) {
        if (!(event.getEntity() instanceof ServerPlayer player)
                || !event.getContainer().getClass().getName().startsWith("fuzs.visualworkbench.")) {
            return;
        }
        // Slot 0 is the result, 1 to 9 are the grid.
        for (int i = 1; i <= 9; i++) {
            Slot slot = event.getContainer().getSlot(i);
            ItemStack stack = slot.getItem();
            if (stack.isEmpty()) continue;
            slot.set(ItemStack.EMPTY);
            give(player, stack);
        }
    }

    private static void give(Player player, ItemStack stack) {
        if (!player.isAlive() || player instanceof ServerPlayer server && server.hasDisconnected()) {
            player.drop(stack, false);
        } else {
            player.getInventory().placeItemBackInInventory(stack);
        }
    }
}
