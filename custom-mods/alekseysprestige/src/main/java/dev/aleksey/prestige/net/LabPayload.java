package dev.aleksey.prestige.net;

import dev.aleksey.prestige.AlekseysPrestige;
import java.util.List;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.world.item.ItemStack;

/** Server to client: everything the lab's window shows. With open it also opens the window. */
public record LabPayload(boolean open, String currency, long balance, long points, boolean canDecide,
                         List<Tab> tabs, List<Bundle> bundles) implements CustomPacketPayload {
    public static final Type<LabPayload> TYPE = new Type<>(AlekseysPrestige.id("lab"));
    public static final StreamCodec<RegistryFriendlyByteBuf, LabPayload> CODEC = StreamCodec.of((buf, p) -> p.write(buf), LabPayload::read);

    public record Tab(String id, String name, ItemStack icon) {}

    /** A quest the window links to: its id in the quest book, its name and its chapter's name. */
    public record Quest(String id, String title, String chapter) {}

    /** opensWith and worksFrom are the quests that are still missing, or are empty. worksFrom holds at most one. */
    public record Bundle(String id, String tab, String name, String desc, int points, long emc, boolean owned,
                         List<Quest> opensWith, List<Quest> worksFrom, List<Good> goods) {}

    public record Good(ItemStack stack, long cost) {}

    private void write(RegistryFriendlyByteBuf buf) {
        buf.writeBoolean(open);
        buf.writeUtf(currency);
        buf.writeVarLong(balance);
        buf.writeVarLong(points);
        buf.writeBoolean(canDecide);
        buf.writeVarInt(tabs.size());
        for (Tab t : tabs) {
            buf.writeUtf(t.id);
            buf.writeUtf(t.name);
            ItemStack.OPTIONAL_STREAM_CODEC.encode(buf, t.icon);
        }
        buf.writeVarInt(bundles.size());
        for (Bundle b : bundles) {
            buf.writeUtf(b.id);
            buf.writeUtf(b.tab);
            buf.writeUtf(b.name);
            buf.writeUtf(b.desc);
            buf.writeVarInt(b.points);
            buf.writeVarLong(b.emc);
            buf.writeBoolean(b.owned);
            writeQuests(buf, b.opensWith);
            writeQuests(buf, b.worksFrom);
            buf.writeVarInt(b.goods.size());
            for (Good g : b.goods) {
                ItemStack.OPTIONAL_STREAM_CODEC.encode(buf, g.stack);
                buf.writeVarLong(g.cost);
            }
        }
    }

    private static LabPayload read(RegistryFriendlyByteBuf buf) {
        return new LabPayload(buf.readBoolean(), buf.readUtf(), buf.readVarLong(), buf.readVarLong(), buf.readBoolean(),
                list(buf, () -> new Tab(buf.readUtf(), buf.readUtf(), ItemStack.OPTIONAL_STREAM_CODEC.decode(buf))),
                list(buf, () -> new Bundle(buf.readUtf(), buf.readUtf(), buf.readUtf(), buf.readUtf(), buf.readVarInt(), buf.readVarLong(),
                        buf.readBoolean(), readQuests(buf), readQuests(buf),
                        list(buf, () -> new Good(ItemStack.OPTIONAL_STREAM_CODEC.decode(buf), buf.readVarLong())))));
    }

    private static void writeQuests(RegistryFriendlyByteBuf buf, List<Quest> quests) {
        buf.writeVarInt(quests.size());
        for (Quest q : quests) {
            buf.writeUtf(q.id);
            buf.writeUtf(q.title);
            buf.writeUtf(q.chapter);
        }
    }

    private static List<Quest> readQuests(RegistryFriendlyByteBuf buf) {
        return list(buf, () -> new Quest(buf.readUtf(), buf.readUtf(), buf.readUtf()));
    }

    private static <T> List<T> list(RegistryFriendlyByteBuf buf, java.util.function.Supplier<T> one) {
        int size = buf.readVarInt();
        List<T> out = new java.util.ArrayList<>();
        for (int i = 0; i < size; i++) out.add(one.get());
        return out;
    }

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
