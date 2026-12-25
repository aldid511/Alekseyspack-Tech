package dev.aleksey.prestige;

import dev.aleksey.prestige.data.PrestigeData;
import dev.aleksey.prestige.data.TeamPrestige;
import dev.aleksey.prestige.depths.Depths;
import dev.aleksey.prestige.depths.Fights;
import dev.aleksey.prestige.depths.Recall;
import dev.aleksey.prestige.hub.Hub;
import dev.aleksey.prestige.island.IslandPlacer;
import dev.aleksey.prestige.net.CutscenePayload;
import dev.aleksey.prestige.net.OpenScreenPayload;
import dev.aleksey.prestige.net.PrestigeSync;
import java.io.IOException;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.network.PacketDistributor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Everything a team can do with prestige: earn points, prestige, buy keys and islands while the shop is open, and
 * pick an island at the gates. All checks happen here, on the server.
 */
public final class PrestigeActions {
    private static final String TEAM_EMC = "teamprojecte_reborn";
    private static final ResourceLocation QUEST_BOOK = ResourceLocation.fromNamespaceAndPath("ftbquests", "book");
    private static final Logger LOGGER = LoggerFactory.getLogger(AlekseysPrestige.MODID);

    /** The screen is black after this many ticks; CutsceneScreen fades in the same time. */
    public static final int FADE_TICKS = 40;
    /** Fresh islands go in a line, this far apart, away from the Skyblock Builder islands. */
    private static final int ISLAND_SPACING = 5000;
    private static final int ISLAND_Z = 4000;
    private static final int ISLAND_Y = 64;

    private PrestigeActions() {}

    private static Component msg(String key, Object... args) {
        return Component.translatable("msg.alekseysprestige." + key, args);
    }

    private static void tell(ServerPlayer player, String key, Object... args) {
        player.displayClientMessage(msg(key, args), false);
    }

    // ---- earning ----

    /** Pays the player's team. With a quest id it pays once per run and counts toward the ending. */
    public static boolean award(ServerPlayer player, long points, String quest) {
        Teams.Mine mine = Teams.of(player).orElse(null);
        if (mine == null) return false;
        TeamPrestige team = mine.data();
        if (quest != null) {
            if (!team.runQuests.add(quest)) return false;
            team.questsEver.add(quest);
            team.questsTotal++;
        }
        team.points += points;
        team.runPoints += points;
        changed(mine);
        for (ServerPlayer member : mine.online()) {
            member.displayClientMessage(msg("earned", points), true);
            member.playNotifySound(PrestigeSounds.POINTS.get(), SoundSource.PLAYERS, 0.7f, 1f);
        }
        return true;
    }

    // ---- the prestige ----

    /** Starts the fade. The run ends once every screen is black, so nothing is lost if whoever started it drops out before that. */
    public static void prestige(ServerPlayer starter) {
        Teams.Mine mine = Teams.of(starter).orElse(null);
        if (mine == null || !canPrestige(starter, mine)) return;
        // Placing the hub can fail, and takes a moment. Do it before anything is lost.
        try {
            Hub.ensurePlaced(starter.server.overworld());
        } catch (IOException e) {
            LOGGER.error("Hub placement failed", e);
            tell(starter, "hub_failed", e.getMessage());
            return;
        }
        List<CutscenePayload.Line> lines = Judgement.of(mine.data(), starter.getRandom());
        for (ServerPlayer member : mine.online()) PacketDistributor.sendToPlayer(member, new CutscenePayload(lines));
        MinecraftServer server = starter.server;
        PrestigeEvents.later(FADE_TICKS, () -> {
            ServerPlayer still = server.getPlayerList().getPlayer(starter.getUUID());
            if (still == null) return;
            Teams.of(still).filter(now -> canPrestige(still, now)).ifPresent(now -> endRun(still, now));
        });
    }

    private static boolean canPrestige(ServerPlayer player, Teams.Mine mine) {
        if (!mine.canDecide(player)) {
            tell(player, "officers_only");
        } else if (mine.data().shopOpen) {
            tell(player, "shop_first");
        } else if (mine.data().runPoints < 1) {
            tell(player, "nothing_earned");
        } else {
            return true;
        }
        return false;
    }

    private static void endRun(ServerPlayer starter, Teams.Mine mine) {
        TeamPrestige team = mine.data();
        team.runs++;
        team.runPoints = 0;
        team.runQuests.clear();
        team.reached.clear();
        team.sigils.clear();
        for (TeamPrestige.Visit visit : team.dungeons.values()) Fights.close(starter.server, visit);
        team.dungeons.clear();
        team.fallen.clear();
        team.shopOpen = true;
        if (!team.island.isEmpty()) team.finishedIslands.add(team.island);
        team.island = "";
        team.home = null;
        PrestigeData.get(starter.server).setDirty();

        // With TeamProjectE, EMC is pooled, so it is wiped here, once, for everyone on the team, online or not.
        // Doing it as each player catches up would empty the pool again after teammates had refilled it.
        if (ModList.get().isLoaded(TEAM_EMC)) {
            Set<UUID> everyone = new HashSet<>(mine.team().getMembers());
            for (ServerPlayer member : mine.online()) everyone.add(member.getUUID());
            TeamEmc.wipe(everyone);
        }

        // Belongings first, then the quests, so held items can't complete a quest again.
        for (ServerPlayer member : mine.online()) catchUp(member, mine);
        run(starter.server, "ftbquests change_progress " + starter.getGameProfile().getName() + " reset-all");
        changed(mine);
    }

    /** Wipes a player whose belongings are from an earlier run of their team, also if they were offline or dead for it. */
    public static void catchUp(ServerPlayer player, Teams.Mine mine) {
        if (player.isDeadOrDying()) return;     // the respawn calls this again
        PrestigeData data = PrestigeData.get(player.server);
        PrestigeData.Member now = new PrestigeData.Member(mine.team().getId(), mine.data().runs);
        PrestigeData.Member before = data.members.put(player.getUUID(), now);
        if (now.equals(before)) return;
        data.setDirty();
        // Someone new to the team keeps what they bring.
        if (before == null || !before.team().equals(now.team()) || before.run() > now.run()) return;

        data.lab(player.getUUID()).paid.clear();     // quests pay hub EMC again in the new run
        wipe(player);
        player.removeTag("end_access");         // from the Twelve Eyes quest, which is reset too
        if (mine.data().home == null) {
            toHub(player, true);
        } else {
            player.setRespawnPosition(player.server.overworld().dimension(), null, 0f, false, false);  // not the old bed
            goHome(player, mine.data());
        }
    }

    /** Takes everything a player carries: items, ender chest, island EMC (unless the team pools it) and XP. */
    private static void wipe(ServerPlayer player) {
        player.closeContainer();
        player.getInventory().clearContent();
        player.getEnderChestInventory().clearContent();
        if (player.server.getCommands().getDispatcher().getRoot().getChild("curios") != null) {
            run(player.server, "curios clear " + player.getGameProfile().getName());
        }
        // ProjectE keeps stored EMC and learned items on the player, not in an item. TeamEmc has done it if EMC is pooled.
        if (!ModList.get().isLoaded(TEAM_EMC)
                && player.server.getCommands().getDispatcher().getRoot().getChild("projecte") != null) {
            run(player.server, "projecte knowledge clear " + player.getGameProfile().getName());
            run(player.server, "projecte emc set " + player.getGameProfile().getName() + " 0");
        }
        player.setExperienceLevels(0);
        player.setExperiencePoints(0);
        player.removeAllEffects();
        player.clearFire();
        player.setHealth(player.getMaxHealth());
        player.getFoodData().setFoodLevel(20);
        giveQuestBook(player);                  // went with the inventory
    }

    /** The FTB Quests book, for a new player and at the start of each run. */
    public static void giveQuestBook(ServerPlayer player) {
        Item book = BuiltInRegistries.ITEM.get(QUEST_BOOK);
        if (book != Items.AIR && !player.getInventory().contains(new ItemStack(book))) player.getInventory().add(new ItemStack(book));
    }

    private static void run(MinecraftServer server, String command) {
        try {
            server.getCommands().performPrefixedCommand(server.createCommandSourceStack().withSuppressedOutput(), command);
        } catch (Exception e) {
            LOGGER.error("Command failed: {}", command, e);
        }
    }

    /**
     * Whether an island can be picked. For now one team's purchase opens it for everyone. What each team bought is kept in
     * its own TeamPrestige.islands, so gates per team only need this method, and Hub.showGates, to ask for the team.
     */
    public static boolean isOpen(MinecraftServer server, Catalogue.Island island) {
        return island.price() == 0 || PrestigeData.get(server).isBought(island.id());
    }

    // ---- the shop, open from a prestige until the leader or an officer closes it ----

    public static void buy(ServerPlayer player, boolean island, String id) {
        Teams.Mine mine = Teams.of(player).orElse(null);
        if (mine == null) return;
        TeamPrestige team = mine.data();
        if (!team.shopOpen) {
            tell(player, "shop_closed");
            return;
        }
        if (!mine.canDecide(player)) {
            tell(player, "officers_only");
            return;
        }
        Catalogue catalogue = Catalogue.load(player.server);
        if (island && catalogue.island(id).filter(i -> isOpen(player.server, i)).isPresent()) return;
        Optional<Integer> price = island ? catalogue.island(id).map(Catalogue.Island::price) : catalogue.key(id).map(Catalogue.Key::price);
        var owned = island ? team.islands : team.keys;
        if (price.isEmpty() || owned.contains(id) || team.points < price.get()) return;
        team.points -= price.get();
        owned.add(id);
        changed(mine);
        if (island) {       // it is open for the other teams too
            for (ServerPlayer other : player.server.getPlayerList().getPlayers()) {
                Teams.of(other).ifPresent(theirs -> PrestigeSync.send(other, theirs));
            }
        }
        player.playNotifySound(PrestigeSounds.KEY.get(), SoundSource.PLAYERS, 1f, 1f);
    }

    public static void closeShop(ServerPlayer player) {
        Teams.Mine mine = Teams.of(player).orElse(null);
        if (mine == null || !mine.data().shopOpen || !mine.canDecide(player)) return;
        mine.data().shopOpen = false;
        changed(mine);
        for (ServerPlayer member : mine.online()) {
            tell(member, "shop_done");
            member.playNotifySound(PrestigeSounds.SHOP_CLOSED.get(), SoundSource.PLAYERS, 1f, 1f);
        }
    }

    /** The tribunal seal: the key shop while it is open, otherwise the prestige window. */
    public static void useSeal(ServerPlayer player) {
        boolean shop = Teams.of(player).map(mine -> mine.data().shopOpen).orElse(false);
        PacketDistributor.sendToPlayer(player, new OpenScreenPayload(shop ? OpenScreenPayload.SHOP : OpenScreenPayload.PRESTIGE, ""));
    }

    // ---- hub, gates and islands ----

    /** A gate leads home. Without a home it lets the leader or an officer pick this run's island, with the gate's own on top. */
    public static void useGate(ServerPlayer player, String island) {
        Teams.Mine mine = Teams.of(player).orElse(null);
        if (mine == null) return;
        TeamPrestige team = mine.data();
        if (team.home != null) {
            goHome(player, team);
        } else if (!mine.canDecide(player)) {
            tell(player, team.shopOpen ? "wait_shop" : "wait_island");
        } else {
            PacketDistributor.sendToPlayer(player, new OpenScreenPayload(team.shopOpen ? OpenScreenPayload.SHOP : OpenScreenPayload.ISLANDS, island));
        }
    }

    /** Names what is sealed behind this gate, and nothing more than the name. Empty for a gate that has no island yet. */
    public static void useSealedGate(ServerPlayer player, String id) {
        Catalogue.Island island = Catalogue.load(player.server).island(id).orElse(null);
        if (island == null) {
            tell(player, "sealed_empty");
        } else if (isOpen(player.server, island)) {     // bought a moment ago, the gate is about to change
            useGate(player, id);
        } else {
            tell(player, "sealed", island.chapter());
        }
    }

    /** A click on an island's quest: asks "begin here?" if this player can start it now, and otherwise says why not. */
    public static void askIsland(ServerPlayer player, String id) {
        Teams.Mine mine = Teams.of(player).orElse(null);
        Catalogue.Island island = Catalogue.load(player.server).island(id).orElse(null);
        if (mine == null || island == null) return;
        TeamPrestige team = mine.data();
        if (team.home != null) {
            tell(player, "have_island");
        } else if (team.shopOpen) {
            tell(player, "wait_shop");
        } else if (!mine.canDecide(player)) {
            tell(player, "wait_island");
        } else if (!Hub.contains(player)) {
            tell(player, "island_from_hub");
        } else if (!isOpen(player.server, island)) {
            tell(player, "sealed", island.chapter());
        } else {
            PacketDistributor.sendToPlayer(player, new OpenScreenPayload(OpenScreenPayload.ISLANDS, id));
        }
    }

    public static void chooseIsland(ServerPlayer player, String id) {
        Teams.Mine mine = Teams.of(player).orElse(null);
        if (mine == null || !Hub.contains(player)) return;
        TeamPrestige team = mine.data();
        if (team.home != null || team.shopOpen || !mine.canDecide(player)) {
            useGate(player, id);
            return;
        }
        Catalogue.Island island = Catalogue.load(player.server).island(id).orElse(null);
        if (island == null || !isOpen(player.server, island)) return;

        PrestigeData data = PrestigeData.get(player.server);
        int slot = data.islandCounter + 1;
        IslandPlacer.Placed placed;
        try {
            placed = IslandPlacer.place(player.server.overworld(), new BlockPos(slot * ISLAND_SPACING, ISLAND_Y, ISLAND_Z), island.source());
        } catch (IOException | RuntimeException e) {
            LOGGER.error("Could not place island {}", id, e);
            tell(player, "island_failed", String.valueOf(e.getMessage()));
            return;
        }
        data.islandCounter = slot;
        team.island = id;
        team.home = placed.spawn();
        team.homeYaw = placed.yaw();
        team.start = team.home;
        team.startYaw = team.homeYaw;
        changed(mine);
        for (ServerPlayer member : mine.online()) {
            if (Hub.contains(member)) goHome(member, team);
        }
    }

    /**
     * Gives up this run's island so another can be picked. It takes what the team carries too (inventory, ender chest, XP,
     * island EMC), so starter chests can't be collected again and again. Quests and points stay. The island's blocks stay
     * in the world, far from everything, with no way back.
     */
    public static void deleteIsland(ServerPlayer player) {
        Teams.Mine mine = Teams.of(player).orElse(null);
        if (mine == null) return;
        TeamPrestige team = mine.data();
        if (team.home == null || team.shopOpen) return;
        if (!mine.canDecide(player)) {
            tell(player, "officers_only");
            return;
        }
        if (mine.online().stream().anyMatch(m -> m.level().dimension() == Depths.LEVEL)) {
            tell(player, "delete_from_dungeon");
            return;
        }
        team.island = "";
        team.home = null;
        team.deleted++;
        team.toMove.clear();
        mine.team().getMembers().forEach(id -> team.toMove.add(id.toString()));
        if (ModList.get().isLoaded(TEAM_EMC)) {     // pooled, so wiped once for everyone, as at a prestige
            Set<UUID> everyone = new HashSet<>(mine.team().getMembers());
            for (ServerPlayer member : mine.online()) everyone.add(member.getUUID());
            TeamEmc.wipe(everyone);
        }
        for (ServerPlayer member : mine.online()) {
            team.toMove.add(member.getUUID().toString());
            moveOff(member, team);
            tell(member, "island_deleted");
        }
        changed(mine);
    }

    /** Takes a member off a deleted island, bed and all. Someone dead is moved when they respawn. */
    public static void moveOff(ServerPlayer player, TeamPrestige team) {
        if (!team.toMove.contains(player.getUUID().toString())) return;
        player.setRespawnPosition(player.server.overworld().dimension(), null, 0f, false, false);
        if (player.isDeadOrDying()) return;
        team.toMove.remove(player.getUUID().toString());
        player.closeContainer();
        player.stopRiding();
        player.resetFallDistance();
        wipe(player);
        toHub(player, false);
        PrestigeData.get(player.server).setDirty();
    }

    /**
     * Moves this run's home to where the player stands, anywhere on their own island. A party's leader or officers decide it,
     * a player alone always can. It becomes the player's respawn point too, until they next sleep in a bed.
     */
    public static void setHome(ServerPlayer player) {
        Teams.Mine mine = Teams.of(player).orElse(null);
        if (mine == null) return;
        TeamPrestige team = mine.data();
        if (team.home == null) {
            tell(player, "home_no_island");
            return;
        }
        if (!mine.canDecide(player)) {
            tell(player, "officers_only");
            return;
        }
        ServerLevel level = player.server.overworld();
        BlockPos spot = BlockPos.containing(player.getX(), player.getY() + 0.5, player.getZ());     // on top of a slab
        if (player.level() != level || Hub.contains(player) || !sameIsland(spot, team.home)) {
            tell(player, "home_not_island");
            return;
        }
        if (!player.onGround() || player.isPassenger() || player.isInLava()) {
            tell(player, "home_no_footing");
            return;
        }
        if (team.start == null) {       // from before homes could move
            team.start = team.home;
            team.startYaw = team.homeYaw;
        }
        team.home = spot;
        team.homeYaw = player.getYRot();
        player.setRespawnPosition(level.dimension(), spot, team.homeYaw, true, false);
        changed(mine);
        for (ServerPlayer member : mine.online()) tell(member, "home_set");
    }

    /** Islands stand in a row, ISLAND_SPACING apart. Each one's ground reaches halfway to the next. */
    private static boolean sameIsland(BlockPos a, BlockPos b) {
        return Math.floorDiv(a.getX() + ISLAND_SPACING / 2, ISLAND_SPACING) == Math.floorDiv(b.getX() + ISLAND_SPACING / 2, ISLAND_SPACING)
                && Math.floorDiv(a.getZ() - ISLAND_Z + ISLAND_SPACING / 2, ISLAND_SPACING)
                == Math.floorDiv(b.getZ() - ISLAND_Z + ISLAND_SPACING / 2, ISLAND_SPACING);
    }

    /** Whether there is anything to land on: the floor of a home someone chose may have been mined since. */
    private static boolean hasFloor(ServerLevel level, BlockPos spot) {
        for (int down = 0; down <= 8; down++) {
            BlockPos pos = spot.below(down);
            if (!level.getBlockState(pos).getCollisionShape(level, pos).isEmpty()) return true;
        }
        return false;
    }

    /** To this run's island, or to the hub while the team has none. */
    public static void sendHome(ServerPlayer player) {
        TeamPrestige team = Teams.of(player).map(Teams.Mine::data).orElse(null);
        if (team != null && team.home != null) goHome(player, team);
        else toHub(player, false);
    }

    private static void goHome(ServerPlayer player, TeamPrestige team) {
        ServerLevel level = player.server.overworld();
        BlockPos home = team.home;
        float yaw = team.homeYaw;
        if (team.start != null && !hasFloor(level, home)) {     // don't drop them into the void
            home = team.start;
            yaw = team.startYaw;
            tell(player, "home_gone");
        }
        // A bed stays the respawn point. Forced ones are the hub's, Skyblock Builder's or a home.
        if (player.getRespawnPosition() == null || player.isRespawnForced()) {
            player.setRespawnPosition(level.dimension(), home, yaw, true, false);
        }
        BlockPos feet = Hub.clearSpot(level, home);     // they may have built on it
        player.stopRiding();
        player.teleportTo(level, feet.getX() + 0.5, feet.getY(), feet.getZ() + 0.5, yaw, 0f);
        player.resetFallDistance();
        player.playNotifySound(PrestigeSounds.GATE_TRAVEL.get(), SoundSource.PLAYERS, 0.8f, 1f);
    }

    /** Where the game put a player who respawns, and the bed (or anchor) it was for, if they have one. */
    public record Respawn(ServerLevel level, Vec3 pos, float yaw, @Nullable ResourceKey<Level> bedLevel, @Nullable BlockPos bed, float bedYaw) {
        public static Respawn of(ServerPlayer player) {
            boolean bed = player.getRespawnPosition() != null && !player.isRespawnForced();
            return new Respawn(player.serverLevel(), player.position(), player.getYRot(),
                    bed ? player.getRespawnDimension() : null, bed ? player.getRespawnPosition() : null, player.getRespawnAngle());
        }
    }

    /**
     * After a death. Skyblock Builder sends everyone without a bed to an island of its own, which is not the one they
     * picked at the gates, and makes them respawn there from then on. This puts them back at their bed, or on their
     * island, or in the hub if they have none. `before` is from before Skyblock Builder's turn.
     */
    public static void respawn(ServerPlayer player, Respawn before) {
        Teams.Mine mine = Teams.of(player).orElse(null);
        if (mine == null) return;
        TeamPrestige team = mine.data();
        if (team.toMove.remove(player.getUUID().toString())) {     // their island was deleted while they were dead or away
            wipe(player);
            toHub(player, false);
            return;
        }
        if (team.home == null && team.runs == 0 && team.deleted == 0 && !PrestigeData.get(player.server).startInHub) return;   // the old way of starting
        if (before.bed() != null) {
            player.setRespawnPosition(before.bedLevel(), before.bed(), before.bedYaw(), false, false);
            player.teleportTo(before.level(), before.pos().x, before.pos().y, before.pos().z, before.yaw(), 0f);
        } else if (team.home != null) {
            goHome(player, team);
        } else {
            toHub(player, false);
        }
    }

    /** /hub: a few seconds later, so it can't catch a fall, and never out of a dungeon, so nobody saves their things in the hub. */
    public static void callHub(ServerPlayer player) {
        if (player.level().dimension() == Depths.LEVEL) tell(player, "hub_from_dungeon");
        else Recall.start(player, "recall_hub", PrestigeActions::visitHub);
    }

    /** Takes a player to the hub right away. Worlds from before this version have no home saved, so the island the player leaves from becomes it. */
    public static void visitHub(ServerPlayer player) {
        Teams.Mine mine = Teams.of(player).orElse(null);
        if (mine == null) return;
        if (player.level().dimension() == Depths.LEVEL) {       // walked into a gate while waiting
            tell(player, "hub_from_dungeon");
            return;
        }
        TeamPrestige team = mine.data();
        if (team.home == null && team.runs == 0 && team.deleted == 0 && !Hub.contains(player) && !PrestigeData.get(player.server).startInHub) {
            if (player.level() != player.server.overworld() || !player.onGround()) {
                tell(player, "stand_at_home");
                return;
            }
            team.home = player.blockPosition();
            team.homeYaw = player.getYRot();
            changed(mine);
        }
        toHub(player, false);
        player.playNotifySound(PrestigeSounds.GATE_TRAVEL.get(), SoundSource.PLAYERS, 0.8f, 0.8f);
    }

    /** Moves a player to the hub. Without an island to go back to, they also respawn there. */
    public static void toHub(ServerPlayer player, boolean tribunal) {
        try {
            if (tribunal) {
                Hub.toTribunal(player);
            } else {
                Hub.toArrival(player);
            }
            if (Teams.of(player).map(mine -> mine.data().home == null).orElse(true)) {
                player.setRespawnPosition(player.level().dimension(), player.blockPosition(), 180f, true, false);
            }
        } catch (IOException | RuntimeException e) {
            LOGGER.error("Could not reach the hub", e);
            tell(player, "hub_failed", String.valueOf(e.getMessage()));
        }
    }

    /** Saves, updates the quest book's stages and tells every member's client. */
    public static void changed(Teams.Mine mine) {
        MinecraftServer server = null;
        Teams.syncStages(mine);
        for (ServerPlayer member : mine.online()) {
            server = member.server;
            PrestigeSync.send(member, mine);
        }
        if (server != null) PrestigeData.get(server).setDirty();
    }
}
