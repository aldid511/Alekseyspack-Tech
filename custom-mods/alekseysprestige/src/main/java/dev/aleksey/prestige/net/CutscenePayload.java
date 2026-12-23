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
public record CutscenePayload(List<Line> lines) implements CustomPacketPayload {
    /** Text may start with a speaker and a bar. The sound is one of this mod's, or empty. A title is large and gold. */
    public record Line(Component text, String sound, boolean title) {
        private static final StreamCodec<RegistryFriendlyByteBuf, Line> CODEC = StreamCodec.composite(
                ComponentSerialization.STREAM_CODEC, Line::text, ByteBufCodecs.STRING_UTF8, Line::sound,
                ByteBufCodecs.BOOL, Line::title, Line::new);
    }

    public static final Type<CutscenePayload> TYPE = new Type<>(AlekseysPrestige.id("cutscene"));
    public static final StreamCodec<RegistryFriendlyByteBuf, CutscenePayload> CODEC =
            Line.CODEC.apply(ByteBufCodecs.list()).map(CutscenePayload::new, CutscenePayload::lines);

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
