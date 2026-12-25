package dev.aleksey.prestige.net;

import dev.aleksey.prestige.AlekseysPrestige;
import java.util.List;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;

/** Server to client: the team's prestige state, the player's hub EMC, and what the shop and gates offer, for the HUD and the windows. */
public record PrestigeSyncPayload(long points, long essence, int runs, long runPoints, int runQuests, int questsTotal,
                                  boolean canDecide, boolean shopOpen, boolean hasIsland, List<Entry> keys, List<Entry> islands)
        implements CustomPacketPayload {
    public static final PrestigeSyncPayload EMPTY =
            new PrestigeSyncPayload(0, 0, 0, 0, 0, 0, false, false, false, List.of(), List.of());
    public static final Type<PrestigeSyncPayload> TYPE = new Type<>(AlekseysPrestige.id("sync"));
    public static final StreamCodec<FriendlyByteBuf, PrestigeSyncPayload> CODEC =
            StreamCodec.of((buf, p) -> p.write(buf), PrestigeSyncPayload::read);

    /** A key or island. For a locked island the name is its chapter's and the description is empty. */
    public record Entry(String id, String name, String desc, int price, boolean owned) {
        private void write(FriendlyByteBuf buf) {
            buf.writeUtf(id);
            buf.writeUtf(name);
            buf.writeUtf(desc);
            buf.writeVarInt(price);
            buf.writeBoolean(owned);
        }

        private static Entry read(FriendlyByteBuf buf) {
            return new Entry(buf.readUtf(), buf.readUtf(), buf.readUtf(), buf.readVarInt(), buf.readBoolean());
        }
    }

    private void write(FriendlyByteBuf buf) {
        buf.writeVarLong(points);
        buf.writeVarLong(essence);
        buf.writeVarInt(runs);
        buf.writeVarLong(runPoints);
        buf.writeVarInt(runQuests);
        buf.writeVarInt(questsTotal);
        buf.writeBoolean(canDecide);
        buf.writeBoolean(shopOpen);
        buf.writeBoolean(hasIsland);
        buf.writeCollection(keys, (b, e) -> e.write(b));
        buf.writeCollection(islands, (b, e) -> e.write(b));
    }

    private static PrestigeSyncPayload read(FriendlyByteBuf buf) {
        return new PrestigeSyncPayload(buf.readVarLong(), buf.readVarLong(), buf.readVarInt(), buf.readVarLong(), buf.readVarInt(),
                buf.readVarInt(), buf.readBoolean(), buf.readBoolean(), buf.readBoolean(), buf.readList(Entry::read), buf.readList(Entry::read));
    }

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
