package dev.aleksey.prestige;

import dev.aleksey.prestige.data.PrestigeData;
import dev.aleksey.prestige.data.TeamPrestige;
import dev.ftb.mods.ftbteams.api.FTBTeamsAPI;
import dev.ftb.mods.ftbteams.api.Team;
import dev.ftb.mods.ftbteams.api.TeamManager;
import dev.ftb.mods.ftbteams.api.TeamStagesHelper;
import java.util.Collection;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import net.minecraft.server.level.ServerPlayer;

/**
 * The link to FTB Teams: whose pool a player uses, who decides for the team, and the team stages the quest book checks.
 * A player alone is a team of one. When they start a party, their pool moves into it, and it comes back to the
 * last owner when the party is gone. Someone who joins a party uses the party's pool; their own waits for them.
 */
public final class Teams {
    /** Every stage this mod manages starts with this, so the others are left alone. */
    private static final String STAGE = "prestige_";
    /** Set while a member holds enough Quintessence to replace the Concordance. */
    private static final String QUINTESSENCE = STAGE + "quintessence";

    private Teams() {}

    /** The player's team as this mod sees it. */
    public record Mine(Team team, TeamPrestige data) {
        /** The leader and the officers start a prestige, spend the points and pick the island. */
        public boolean canDecide(ServerPlayer player) {
            return !team.isPartyTeam() || team.getRankForPlayer(player.getUUID()).isOfficerOrBetter();
        }

        public Collection<ServerPlayer> online() {
            return List.copyOf(team.getOnlineMembers());
        }
    }

    /** Empty only for the short moment before FTB Teams knows a player who is logging in. */
    public static Optional<Mine> of(ServerPlayer player) {
        if (!FTBTeamsAPI.api().isManagerLoaded()) return Optional.empty();
        TeamManager manager = FTBTeamsAPI.api().getManager();
        return manager.getTeamForPlayer(player).map(team -> new Mine(team, pool(PrestigeData.get(player.server), manager, team)));
    }

    private static TeamPrestige pool(PrestigeData data, TeamManager manager, Team team) {
        UUID id = team.getId();
        if (team.isPartyTeam()) {
            UUID owner = team.getOwner();
            TeamPrestige pool = data.teams.get(id);
            if (pool == null) {
                pool = data.teams.remove(owner);
                if (pool == null) pool = new TeamPrestige();
                data.teams.put(id, pool);
                data.setDirty();
            }
            if (!id.equals(data.movedTo.get(owner))) {
                data.movedTo.values().removeIf(id::equals);     // the party changed hands
                data.movedTo.put(owner, id);
                data.setDirty();
            }
            return pool;
        }
        UUID party = data.movedTo.get(id);
        if (party != null && manager.getTeamByID(party).isEmpty()) {
            data.movedTo.remove(id);
            TeamPrestige back = data.teams.remove(party);
            if (back != null) data.teams.put(id, back);
            data.setDirty();
        }
        return data.teams.computeIfAbsent(id, k -> {
            data.setDirty();
            return new TeamPrestige();
        });
    }

    /**
     * Makes the team's stages match its keys, its endings, every island it has started on, also in earlier runs, and
     * whether one member alone holds enough Quintessence. Returns true if anything changed.
     */
    public static boolean syncStages(Mine mine) {
        Set<String> wanted = new HashSet<>();
        for (String key : mine.data().keys) wanted.add(STAGE + "key_" + key);
        for (String ending : mine.data().endings) wanted.add(STAGE + "ending_" + ending);
        if (!mine.data().endings.isEmpty()) wanted.add(STAGE + "endless");
        if (!mine.data().island.isEmpty()) wanted.add(STAGE + "island_" + mine.data().island);
        for (String island : mine.data().finishedIslands) wanted.add(STAGE + "island_" + island);

        // Every member counts, also those who are offline.
        mine.online().stream().findFirst().ifPresent(someone -> {
            long needed = Catalogue.load(someone.server).replaceQuintessence();
            PrestigeData data = PrestigeData.get(someone.server);
            if (mine.team().getMembers().stream().anyMatch(id -> data.lab(id).balance >= needed)) wanted.add(QUINTESSENCE);
        });

        Set<String> stale = new HashSet<>();
        for (String stage : TeamStagesHelper.getStages(mine.team())) {
            if (stage.startsWith(STAGE) && !wanted.remove(stage)) stale.add(stage);
        }
        if (!stale.isEmpty()) TeamStagesHelper.removeTeamStages(mine.team(), stale);
        if (!wanted.isEmpty()) TeamStagesHelper.addTeamStages(mine.team(), wanted);
        return !stale.isEmpty() || !wanted.isEmpty();
    }
}
