package dev.aleksey.prestige.net;

import dev.aleksey.prestige.AlekseysPrestige;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** Client asks to get back the menu it had open before the quest book. */
public record ReopenPayload(int containerId) implements CustomPacketPayload {
    public static final Type<ReopenPayload> TYPE = new Type<>(AlekseysPrestige.id("reopen_menu"));
    public static final StreamCodec<RegistryFriendlyByteBuf, ReopenPayload> CODEC =
            StreamCodec.composite(ByteBufCodecs.VAR_INT, ReopenPayload::containerId, ReopenPayload::new);

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
