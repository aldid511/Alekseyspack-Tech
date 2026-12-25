package dev.aleksey.prestige.data;

import dev.aleksey.prestige.lab.LabPlayer;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.saveddata.SavedData;

/**
 * All prestige data, saved with the world (overworld data storage). Teams are keyed by FTB team id; see
 * {@link dev.aleksey.prestige.Teams} for how a pool follows its owner into and out of a party.
 * Saves from mod 0.1.1 and older kept XP, points and perks per player. Those are dropped on load.
 */
public final class PrestigeData extends SavedData {
    private static final String NAME = "alekseysprestige";

    /** Which team a player was last seen in, and the run their belongings are from. */
    public record Member(UUID team, int run) {}

    public final Map<UUID, TeamPrestige> teams = new HashMap<>();
    public final Map<UUID, Member> members = new HashMap<>();
    /** Each player's hub EMC and lab recipes. */
    private final Map<UUID, LabPlayer> lab = new HashMap<>();
    /** Player id to the party that holds their pool. */
    public final Map<UUID, UUID> movedTo = new HashMap<>();
    /** Number of islands placed so far; the next one goes in the next slot. */
    public int islandCounter;
    /** Number of dungeons given out so far, over all teams, so no two gates ever lead to the same one. */
    public int dungeonCounter;
    /** Squares of dungeons nobody can go back to. Their files are deleted when the server starts. */
    public final Set<Long> closedDungeons = new HashSet<>();
    /** Checksum of the hub structure standing in this world, 0 if there is none. */
    public long hubChecksum;
    /** True in worlds created with this version: new players start in the hub. */
    public boolean startInHub;

    public static final SavedData.Factory<PrestigeData> FACTORY =
            new SavedData.Factory<>(PrestigeData::new, PrestigeData::load, null);

    public static PrestigeData get(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(FACTORY, NAME);
    }

    public LabPlayer lab(UUID player) {
        return lab.computeIfAbsent(player, k -> new LabPlayer());
    }

    /** Whether any team has bought this island. */
    public boolean isBought(String island) {
        return teams.values().stream().anyMatch(team -> team.islands.contains(island));
    }

    private static PrestigeData load(CompoundTag tag, HolderLookup.Provider registries) {
        PrestigeData data = new PrestigeData();
        data.islandCounter = tag.getInt("islandCounter");
        data.dungeonCounter = tag.getInt("dungeonCounter");
        for (long cell : tag.getLongArray("closedDungeons")) data.closedDungeons.add(cell);
        data.hubChecksum = tag.getLong("hubChecksum");
        data.startInHub = tag.getBoolean("startInHub");
        ListTag teams = tag.getList("teams", Tag.TAG_COMPOUND);
        for (int i = 0; i < teams.size(); i++) {
            CompoundTag entry = teams.getCompound(i);
            data.teams.put(entry.getUUID("id"), TeamPrestige.load(entry.getCompound("data")));
        }
        ListTag members = tag.getList("members", Tag.TAG_COMPOUND);
        for (int i = 0; i < members.size(); i++) {
            CompoundTag entry = members.getCompound(i);
            data.members.put(entry.getUUID("id"), new Member(entry.getUUID("team"), entry.getInt("run")));
        }
        ListTag moved = tag.getList("movedTo", Tag.TAG_COMPOUND);
        for (int i = 0; i < moved.size(); i++) {
            CompoundTag entry = moved.getCompound(i);
            data.movedTo.put(entry.getUUID("id"), entry.getUUID("party"));
        }
        ListTag lab = tag.getList("lab", Tag.TAG_COMPOUND);
        for (int i = 0; i < lab.size(); i++) {
            CompoundTag entry = lab.getCompound(i);
            data.lab.put(entry.getUUID("id"), LabPlayer.load(entry.getCompound("data")));
        }
        return data;
    }

    @Override
    public CompoundTag save(CompoundTag tag, HolderLookup.Provider registries) {
        ListTag teamList = new ListTag();
        teams.forEach((id, team) -> {
            CompoundTag entry = new CompoundTag();
            entry.putUUID("id", id);
            entry.put("data", team.save());
            teamList.add(entry);
        });
        ListTag memberList = new ListTag();
        members.forEach((id, member) -> {
            CompoundTag entry = new CompoundTag();
            entry.putUUID("id", id);
            entry.putUUID("team", member.team());
            entry.putInt("run", member.run());
            memberList.add(entry);
        });
        ListTag movedList = new ListTag();
        movedTo.forEach((id, party) -> {
            CompoundTag entry = new CompoundTag();
            entry.putUUID("id", id);
            entry.putUUID("party", party);
            movedList.add(entry);
        });
        ListTag labList = new ListTag();
        lab.forEach((id, player) -> {
            CompoundTag entry = new CompoundTag();
            entry.putUUID("id", id);
            entry.put("data", player.save());
            labList.add(entry);
        });
        tag.put("lab", labList);
        tag.put("teams", teamList);
        tag.put("members", memberList);
        tag.put("movedTo", movedList);
        tag.putInt("islandCounter", islandCounter);
        tag.putInt("dungeonCounter", dungeonCounter);
        tag.putLongArray("closedDungeons", closedDungeons.stream().mapToLong(Long::longValue).toArray());
        tag.putLong("hubChecksum", hubChecksum);
        tag.putBoolean("startInHub", startInHub);
        return tag;
    }
}
