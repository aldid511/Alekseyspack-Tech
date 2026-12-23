package dev.aleksey.prestige.orrery;

import dev.aleksey.prestige.AlekseysPrestige;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** Client to server: a world picked in the Orrery's list. The server checks everything. */
public record TravelPayload(String world) implements CustomPacketPayload {
    public static final Type<TravelPayload> TYPE = new Type<>(AlekseysPrestige.id("orrery_travel"));
    public static final StreamCodec<FriendlyByteBuf, TravelPayload> CODEC =
            StreamCodec.of((buf, p) -> buf.writeUtf(p.world, 256), buf -> new TravelPayload(buf.readUtf(256)));

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
