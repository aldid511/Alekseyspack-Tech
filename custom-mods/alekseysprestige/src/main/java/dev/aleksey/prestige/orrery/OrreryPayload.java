package dev.aleksey.prestige.orrery;

import dev.aleksey.prestige.AlekseysPrestige;
import java.util.List;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** Server to client: the worlds, finished islands and endings of the player's team. Opens the list of worlds if asked to. */
public record OrreryPayload(List<Sphere> worlds, List<String> islands, List<String> endings, boolean open)
        implements CustomPacketPayload {
    public static final OrreryPayload EMPTY = new OrreryPayload(List.of(), List.of(), List.of(), false);
    public static final Type<OrreryPayload> TYPE = new Type<>(AlekseysPrestige.id("orrery"));
    public static final StreamCodec<FriendlyByteBuf, OrreryPayload> CODEC = StreamCodec.of((buf, p) -> {
        buf.writeCollection(p.worlds, (b, s) -> {
            b.writeUtf(s.id);
            b.writeUtf(s.name);
            b.writeVarInt(s.power);
        });
        buf.writeCollection(p.islands, (b, name) -> b.writeUtf(name));
        buf.writeCollection(p.endings, (b, ending) -> b.writeUtf(ending));
        buf.writeBoolean(p.open);
    }, buf -> new OrreryPayload(
            buf.readList(b -> new Sphere(b.readUtf(), b.readUtf(), b.readVarInt())),
            buf.readList(b -> b.readUtf()), buf.readList(b -> b.readUtf()), buf.readBoolean()));

    public record Sphere(String id, String name, int power) {}

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
