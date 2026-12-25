package dev.aleksey.prestige;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

/** A check mark, only there to be the icon of the island quests' click-to-start task. */
public final class IslandTick {
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(AlekseysPrestige.MODID);

    static {
        ITEMS.registerSimpleItem("island_tick");
    }

    private IslandTick() {}

    public static void register(IEventBus modBus) {
        ITEMS.register(modBus);
    }
}
