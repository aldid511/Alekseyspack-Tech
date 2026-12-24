package dev.aleksey.prestige;

import java.math.BigInteger;
import java.util.Collection;
import java.util.UUID;
import top.ilov.mcmods.teamprojecte.common.TPRSavedData;
import top.ilov.mcmods.teamprojecte.common.TPRTeam;

/** The link to TeamProjectE Reborn. Kept apart so its classes only load when that mod is there. */
final class TeamEmc {
    private TeamEmc() {}

    /** Empties the EMC pool and learned items of every given player's EMC team, also for players who are offline. */
    static void wipe(Collection<UUID> players) {
        TPRSavedData data = TPRSavedData.getData();
        if (data == null) return;
        for (UUID player : players) {
            data.takeSnapshot(player);      // what they had before joining an EMC team would come back on leaving it
            data.markMigrated(player);      // and so would EMC saved on the player from before the mod was added
            TPRTeam team = TPRTeam.getTeamByMember(player);
            if (team == null) continue;
            team.clearKnowledge(player);
            team.setFullKnowledge(false, player);
            team.setEmc(BigInteger.ZERO, player);
            team.sync();
        }
    }
}
