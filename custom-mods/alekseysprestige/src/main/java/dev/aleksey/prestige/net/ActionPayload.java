package dev.aleksey.prestige.net;

import dev.aleksey.prestige.AlekseysPrestige;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** Client to server: a button in one of the prestige windows. The server checks everything. */
public record ActionPayload(Action action, String id) implements CustomPacketPayload {
    public enum Action { PRESTIGE, BUY_KEY, BUY_ISLAND, CLOSE_SHOP, CHOOSE_ISLAND, ASK_ISLAND, DELETE_ISLAND, SET_HOME }

    public static final Type<ActionPayload> TYPE = new Type<>(AlekseysPrestige.id("action"));
    public static final StreamCodec<FriendlyByteBuf, ActionPayload> CODEC = StreamCodec.of((buf, p) -> {
        buf.writeEnum(p.action);
        buf.writeUtf(p.id, 64);
    }, buf -> new ActionPayload(buf.readEnum(Action.class), buf.readUtf(64)));

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
