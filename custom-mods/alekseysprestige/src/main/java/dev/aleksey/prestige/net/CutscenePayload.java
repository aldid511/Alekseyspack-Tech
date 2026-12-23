package dev.aleksey.prestige.net;

import dev.aleksey.prestige.AlekseysPrestige;
import java.util.List;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.ComponentSerialization;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** Server to client: fade out now and show these lines, one after another. */
public record CutscenePayload(List<Component> lines) implements CustomPacketPayload {
    public static final Type<CutscenePayload> TYPE = new Type<>(AlekseysPrestige.id("cutscene"));
    public static final StreamCodec<RegistryFriendlyByteBuf, CutscenePayload> CODEC =
            ComponentSerialization.STREAM_CODEC.apply(ByteBufCodecs.list()).map(CutscenePayload::new, CutscenePayload::lines);

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
