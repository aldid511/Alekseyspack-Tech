package dev.aleksey.prestige.depths;

import com.brandon3055.draconicevolution.api.capability.DECapabilities;
import com.brandon3055.draconicevolution.api.capability.ModuleHost;
import com.brandon3055.draconicevolution.api.modules.items.ModuleItem;
import com.brandon3055.draconicevolution.api.modules.lib.ModuleEntity;
import com.brandon3055.draconicevolution.api.modules.lib.StackModuleContext;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;

/** Installs Draconic Evolution modules the way its module screen does. Kept apart, so only the boss kit loads that mod's classes. */
final class DraconicModules {
    private DraconicModules() {}

    /** Puts each module in the first free place. Throws if one doesn't fit. */
    static void install(ServerPlayer player, ItemStack chestpiece, ItemStack... modules) {
        StackModuleContext context = new StackModuleContext(chestpiece, player, EquipmentSlot.CHEST);
        try (ModuleHost host = DECapabilities.getHost(chestpiece)) {
            for (ItemStack stack : modules) {
                for (int i = 0; i < stack.getCount(); i++) {
                    ModuleEntity<?> module = ModuleItem.getModule(stack).createEntity();
                    if (!place(host, module)) throw new IllegalStateException("No room for " + stack + " in " + chestpiece);
                    host.addModule(module, context);
                }
            }
        }
    }

    private static boolean place(ModuleHost host, ModuleEntity<?> module) {
        for (int y = 0; y + module.getHeight() <= host.getGridHeight(); y++) {
            for (int x = 0; x + module.getWidth() <= host.getGridWidth(); x++) {
                module.setPos(x, y);
                if (host.getModuleEntities().stream().noneMatch(module::intersects)) return true;
            }
        }
        return false;
    }
}
