package dev.aleksey.prestige;

import dev.aleksey.prestige.depths.Depths;
import dev.aleksey.prestige.hub.Sculptures;
import dev.aleksey.prestige.lab.LabMark;
import dev.aleksey.prestige.lab.PlacedMarks;
import dev.aleksey.prestige.orrery.Orrery;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;

/**
 * Aleksey's Prestige: the prestige loop of the tech pack. Quests pay prestige points into a pool the FTB team shares.
 * A prestige ends the run, brings the team before the Triumvirate in the hub and opens the key shop once; then the
 * team picks its next island at the gates. Everything is decided and saved on the server, and the client only
 * displays it, so singleplayer and dedicated servers run the same code.
 */
@Mod(AlekseysPrestige.MODID)
public class AlekseysPrestige {
    public static final String MODID = "alekseysprestige";

    public AlekseysPrestige(IEventBus modBus) {
        Sculptures.register(modBus);
        PrestigeSounds.register(modBus);
        Orrery.register(modBus);
        LabMark.register(modBus);
        PlacedMarks.register(modBus);
        Depths.register(modBus);
        IslandTick.register(modBus);
        // Everything else registers itself through @EventBusSubscriber classes.
    }

    public static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(MODID, path);
    }
}
