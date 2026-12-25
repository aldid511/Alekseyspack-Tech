package dev.aleksey.prestige.data;

import dev.aleksey.prestige.depths.Dungeon;
import java.util.Collection;
import java.util.LinkedHashSet;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;

/** One team's prestige state. Plain mutable data; PrestigeData saves it. */
public final class TeamPrestige {
    /** Spendable points. Kept through a prestige. */
    public long points;
    /** Prestiges done. */
    public int runs;
    /** Points earned since the last prestige. The Triumvirate judges this. */
    public long runPoints;
    /** Prestige quests already paid in this run, so each pays the team once per run. */
    public final Set<String> runQuests = new LinkedHashSet<>();
    /** Quests of this run that the lab goes by: which bundles can be bought, and which work already. */
    public final Set<String> reached = new LinkedHashSet<>();
    /** Every prestige quest ever finished, and how many times in total. Kept for the ending. */
    public final Set<String> questsEver = new LinkedHashSet<>();
    public int questsTotal;
    /** Endings the team has reached. Any one of them means endless mode, for good. */
    public final Set<String> endings = new LinkedHashSet<>();
    /** Members who got their Athanor Sigil in this run. */
    public final Set<String> sigils = new LinkedHashSet<>();
    /** Bought chapter keys and islands. Kept through a prestige. */
    public final Set<String> keys = new LinkedHashSet<>();
    public final Set<String> islands = new LinkedHashSet<>();
    /** Islands the team has prestiged from. Kept through a prestige; the Orrery shows them and their quests stay open. */
    public final Set<String> finishedIslands = new LinkedHashSet<>();
    /** The key shop is open: from a prestige until the leader closes it. */
    public boolean shopOpen;
    /** The island of this run. Home is null while the team still has to pick one. */
    public String island = "";
    public BlockPos home;
    public float homeYaw;
    /** Where the island was first entered, kept as a fallback for a home that has lost its floor. */
    public BlockPos start;
    public float startYaw;
    /** How often the team has deleted an island. */
    public int deleted;
    /** Members who were away or dead when it was deleted, and still have to be moved to the hub. */
    public final Set<String> toMove = new LinkedHashSet<>();
    /** This run's dungeons by tier, from the first time its worldgate is used. Emptied by a prestige. */
    public final Map<Integer, Visit> dungeons = new TreeMap<>();
    /** Dungeons, by id, whose guardian fell in this run. They open the gate of the next tier. */
    public final Set<String> fallen = new LinkedHashSet<>();

    /** One dungeon the team has been to: where they land, when it was made (game time), and whether its guardian fell. */
    public static final class Visit {
        public final BlockPos arrival;
        public final float yaw;
        public final long made;
        public boolean done;
        /** Who is still in the fight with the guardian. Empty when there is none. */
        public final Set<UUID> fighters = new LinkedHashSet<>();

        public Visit(BlockPos arrival, float yaw, long made) {
            this.arrival = arrival;
            this.yaw = yaw;
            this.made = made;
        }

        /** The gates are shut during the fight. */
        public boolean isFight() {
            return !fighters.isEmpty();
        }
    }

    public CompoundTag save() {
        CompoundTag t = new CompoundTag();
        t.putLong("points", points);
        t.putInt("runs", runs);
        t.putLong("runPoints", runPoints);
        t.put("runQuests", strings(runQuests));
        t.put("reached", strings(reached));
        t.put("questsEver", strings(questsEver));
        t.putInt("questsTotal", questsTotal);
        t.put("endings", strings(endings));
        t.put("sigils", strings(sigils));
        t.put("keys", strings(keys));
        t.put("islands", strings(islands));
        t.put("finishedIslands", strings(finishedIslands));
        t.putBoolean("shopOpen", shopOpen);
        t.putString("island", island);
        t.putInt("deleted", deleted);
        t.put("toMove", strings(toMove));
        if (home != null) {
            t.putLong("home", home.asLong());
            t.putFloat("homeYaw", homeYaw);
        }
        if (start != null) {
            t.putLong("start", start.asLong());
            t.putFloat("startYaw", startYaw);
        }
        ListTag visits = new ListTag();
        dungeons.forEach((tier, visit) -> {
            CompoundTag entry = new CompoundTag();
            entry.putString("dungeon", Dungeon.ofTier(tier).orElseThrow().id());
            entry.putLong("arrival", visit.arrival.asLong());
            entry.putFloat("yaw", visit.yaw);
            entry.putLong("made", visit.made);
            entry.putBoolean("done", visit.done);
            entry.put("fighters", strings(visit.fighters.stream().map(UUID::toString).toList()));
            visits.add(entry);
        });
        t.put("dungeons", visits);
        t.put("fallen", strings(fallen));
        return t;
    }

    public static TeamPrestige load(CompoundTag t) {
        TeamPrestige p = new TeamPrestige();
        p.points = t.getLong("points");
        p.runs = t.getInt("runs");
        p.runPoints = t.getLong("runPoints");
        read(t, "runQuests", p.runQuests);
        read(t, "reached", p.reached);
        read(t, "questsEver", p.questsEver);
        p.questsTotal = t.getInt("questsTotal");
        read(t, "endings", p.endings);
        read(t, "sigils", p.sigils);
        read(t, "keys", p.keys);
        read(t, "islands", p.islands);
        read(t, "finishedIslands", p.finishedIslands);
        p.shopOpen = t.getBoolean("shopOpen");
        p.island = t.getString("island");
        p.deleted = t.getInt("deleted");
        read(t, "toMove", p.toMove);
        if (t.contains("home")) {
            p.home = BlockPos.of(t.getLong("home"));
            p.homeYaw = t.getFloat("homeYaw");
        }
        if (t.contains("start")) {
            p.start = BlockPos.of(t.getLong("start"));
            p.startYaw = t.getFloat("startYaw");
        }
        read(t, "fallen", p.fallen);
        ListTag visits = t.getList("dungeons", Tag.TAG_COMPOUND);
        for (int i = 0; i < visits.size(); i++) {
            CompoundTag entry = visits.getCompound(i);
            Visit visit = new Visit(BlockPos.of(entry.getLong("arrival")), entry.getFloat("yaw"), entry.getLong("made"));
            visit.done = entry.getBoolean("done");
            Set<String> fighters = new LinkedHashSet<>();
            read(entry, "fighters", fighters);
            for (String fighter : fighters) visit.fighters.add(UUID.fromString(fighter));
            Dungeon.byId(entry.getString("dungeon")).ifPresent(d -> {
                p.dungeons.put(d.tier(), visit);
                if (visit.done) p.fallen.add(d.id());       // saves from mod 0.1.19 and older have no list
            });
        }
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
