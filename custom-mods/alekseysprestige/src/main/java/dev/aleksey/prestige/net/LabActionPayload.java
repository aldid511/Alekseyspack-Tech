package dev.aleksey.prestige.net;

import dev.aleksey.prestige.AlekseysPrestige;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** Client to server: a button in the lab's window. The index and times only matter for MAKE. The server checks everything. */
public record LabActionPayload(Action action, String bundle, int index, int times) implements CustomPacketPayload {
    public enum Action { BUY_WITH_POINTS, BUY_WITH_EMC, MAKE }

    public static final Type<LabActionPayload> TYPE = new Type<>(AlekseysPrestige.id("lab_action"));
    public static final StreamCodec<FriendlyByteBuf, LabActionPayload> CODEC = StreamCodec.of((buf, p) -> {
        buf.writeEnum(p.action);
        buf.writeUtf(p.bundle, 64);
        buf.writeVarInt(p.index);
        buf.writeVarInt(p.times);
    }, buf -> new LabActionPayload(buf.readEnum(Action.class), buf.readUtf(64), buf.readVarInt(), buf.readVarInt()));

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
