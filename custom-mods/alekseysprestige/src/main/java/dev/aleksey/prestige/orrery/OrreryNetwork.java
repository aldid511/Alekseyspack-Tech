package dev.aleksey.prestige.orrery;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.client.OrreryClient;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;

/** The Orrery's network messages. OrreryClient only loads when a client receives something. */
@EventBusSubscriber(modid = AlekseysPrestige.MODID, bus = EventBusSubscriber.Bus.MOD)
public final class OrreryNetwork {
    private OrreryNetwork() {}

    @SubscribeEvent
    public static void register(RegisterPayloadHandlersEvent event) {
        var registrar = event.registrar("orrery-1");
        registrar.playToClient(OrreryPayload.TYPE, OrreryPayload.CODEC,
                (payload, context) -> context.enqueueWork(() -> OrreryClient.update(payload)));
        registrar.playToServer(TravelPayload.TYPE, TravelPayload.CODEC,
                (payload, context) -> context.enqueueWork(() -> {
                    if (context.player() instanceof ServerPlayer player) Orrery.travel(player, payload.world());
                }));
    }
}
