package dev.aleksey.prestige.net;

import dev.aleksey.prestige.AlekseysPrestige;
import io.netty.buffer.ByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** Server to client: open one of the prestige windows. */
public record OpenScreenPayload(int screen) implements CustomPacketPayload {
    public static final int PRESTIGE = 0;
    public static final int SHOP = 1;
    public static final int ISLANDS = 2;

    public static final Type<OpenScreenPayload> TYPE = new Type<>(AlekseysPrestige.id("open_screen"));
    public static final StreamCodec<ByteBuf, OpenScreenPayload> CODEC =
            ByteBufCodecs.VAR_INT.map(OpenScreenPayload::new, OpenScreenPayload::screen);

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
