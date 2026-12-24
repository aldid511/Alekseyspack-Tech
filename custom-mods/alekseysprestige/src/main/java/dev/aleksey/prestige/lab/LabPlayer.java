package dev.aleksey.prestige.lab;

import java.util.Collection;
import java.util.LinkedHashSet;
import java.util.Set;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;

/** One player's side of the Transmutation Lab. It is personal, and a prestige leaves everything but the pay list alone. */
public final class LabPlayer {
    /** Hub EMC. Only quests pay it, and nothing turns island EMC into it. */
    public long balance;
    /** Recipe bundles the player bought. */
    public final Set<String> recipes = new LinkedHashSet<>();
    /** Quests that make bundles available to buy, finished in any run by a team the player was in. */
    public final Set<String> known = new LinkedHashSet<>();
    /** Quests that already paid this player in this run. */
    public final Set<String> paid = new LinkedHashSet<>();

    public CompoundTag save() {
        CompoundTag t = new CompoundTag();
        t.putLong("balance", balance);
        t.put("recipes", strings(recipes));
        t.put("known", strings(known));
        t.put("paid", strings(paid));
        return t;
    }

    public static LabPlayer load(CompoundTag t) {
        LabPlayer p = new LabPlayer();
        p.balance = t.getLong("balance");
        read(t, "recipes", p.recipes);
        read(t, "known", p.known);
        read(t, "paid", p.paid);
        return p;
    }

    private static ListTag strings(Collection<String> values) {
        ListTag list = new ListTag();
        for (String s : values) list.add(StringTag.valueOf(s));
        return list;
    }

    private static void read(CompoundTag t, String key, Set<String> into) {
        ListTag list = t.getList(key, Tag.TAG_STRING);
        for (int i = 0; i < list.size(); i++) into.add(list.getString(i));
    }
}
