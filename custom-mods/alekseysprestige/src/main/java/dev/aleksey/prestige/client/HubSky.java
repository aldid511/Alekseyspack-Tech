package dev.aleksey.prestige.client;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.hub.Hub;
import net.minecraft.client.Minecraft;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderFrameEvent;

/**
 * It is always midnight in the hub. Only the client's clock is held, so the islands, which share the hub's dimension,
 * keep their days. The server sends the real time every second, which also puts the sky right after leaving.
 */
@EventBusSubscriber(modid = AlekseysPrestige.MODID, value = Dist.CLIENT)
public final class HubSky {
    private static final long MIDNIGHT = 18000;

    private HubSky() {}

    /** Every frame, because the server's time can arrive between two ticks and would flash. */
    @SubscribeEvent
    public static void onFrame(RenderFrameEvent.Pre event) {
        Minecraft game = Minecraft.getInstance();
        if (game.level != null && game.player != null && Hub.contains(game.player)) {
            game.level.getLevelData().setDayTime(MIDNIGHT);
        }
    }
}
