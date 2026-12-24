package dev.aleksey.prestige.lab;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.PrestigeActions;
import dev.aleksey.prestige.PrestigeSounds;
import dev.aleksey.prestige.Teams;
import dev.aleksey.prestige.data.PrestigeData;
import dev.aleksey.prestige.hub.Hub;
import dev.aleksey.prestige.net.LabPayload;
import dev.aleksey.prestige.net.PrestigeSync;
import java.util.List;
import java.util.stream.Collectors;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.items.ItemHandlerHelper;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * The hub's Transmutation Lab. Quests pay hub EMC and make recipe bundles available; players buy those with hub EMC or
 * prestige points, and spend hub EMC to make the items. All checks happen here, on the server.
 */
public final class Lab {
    private static final int MOST_AT_ONCE = 64;

    private Lab() {}

    private static void tell(ServerPlayer player, boolean overlay, String key, Object... args) {
        player.displayClientMessage(Component.translatable("msg.alekseysprestige.lab." + key, args), overlay);
    }

    // ---- what quests do ----

    /** Pays one player. With a quest id it pays them once per run. */
    public static boolean pay(ServerPlayer player, long amount, String quest) {
        PrestigeData data = PrestigeData.get(player.server);
        LabPlayer mine = data.lab(player.getUUID());
        if (quest != null && !mine.paid.add(quest)) return false;
        mine.balance += amount;
        data.setDirty();
        Teams.of(player).ifPresent(team -> PrestigeSync.send(player, team));
        tell(player, true, "earned", String.format("%,d", amount), LabCatalogue.load(player.server).currency());
        return true;
    }

    /** The team finished a quest the lab knows: its bundles can be bought from now on, and work in this run. */
    public static void reach(ServerPlayer player, String quest) {
        Teams.Mine mine = Teams.of(player).orElse(null);
        if (mine == null) return;
        mine.data().reached.add(quest);
        PrestigeData data = PrestigeData.get(player.server);
        data.setDirty();
        LabCatalogue catalogue = LabCatalogue.load(player.server);
        for (ServerPlayer member : mine.online()) {
            LabPlayer theirs = data.lab(member.getUUID());
            String opened = catalogue.bundles().stream()
                    .filter(b -> b.opensWith().contains(quest) && b.opensWith().stream().noneMatch(theirs.known::contains))
                    .map(LabCatalogue.Bundle::name).collect(Collectors.joining(", "));
            theirs.known.add(quest);
            if (!opened.isEmpty()) tell(member, false, "opened", opened);
        }
    }

    /** For members who were offline, or joined the team later. */
    public static void catchUp(ServerPlayer player, Teams.Mine mine) {
        PrestigeData data = PrestigeData.get(player.server);
        if (data.lab(player.getUUID()).known.addAll(mine.data().reached)) data.setDirty();
    }

    // ---- what players do ----

    /** Opens the window. It can be read anywhere, but buying and making only work in the hub. */
    public static void open(ServerPlayer player) {
        send(player, true);
    }

    /** After every button, also one that did nothing, so the window never waits for an answer. */
    public static void refresh(ServerPlayer player) {
        send(player, false);
    }

    private static boolean owns(LabPlayer mine, LabCatalogue.Bundle bundle) {
        return bundle.free() || mine.recipes.contains(bundle.id());
    }

    private static boolean available(LabPlayer mine, LabCatalogue.Bundle bundle) {
        return bundle.opensWith().isEmpty() || bundle.opensWith().stream().anyMatch(mine.known::contains);
    }

    private static boolean works(Teams.Mine team, LabCatalogue.Bundle bundle) {
        return bundle.worksFrom().isEmpty() || team.data().reached.contains(bundle.worksFrom());
    }

    /** Points come from the team's pool, so only its leader and officers spend them. The recipes are the buyer's own. */
    public static void buy(ServerPlayer player, String id, boolean withPoints) {
        Teams.Mine team = Teams.of(player).orElse(null);
        LabCatalogue.Bundle bundle = LabCatalogue.load(player.server).bundle(id).orElse(null);
        if (team == null || bundle == null || !inHub(player)) return;
        PrestigeData data = PrestigeData.get(player.server);
        LabPlayer mine = data.lab(player.getUUID());
        long price = withPoints ? bundle.points() : bundle.emc();
        if (owns(mine, bundle) || !available(mine, bundle) || price <= 0) return;
        if (withPoints) {
            if (!team.canDecide(player) || team.data().points < price) return;
            team.data().points -= price;
        } else {
            if (mine.balance < price) return;
            mine.balance -= price;
        }
        mine.recipes.add(id);
        PrestigeActions.changed(team);
        data.setDirty();
        player.playNotifySound(PrestigeSounds.KEY.get(), SoundSource.PLAYERS, 1f, 1f);
    }

    public static void make(ServerPlayer player, String id, int index, int times) {
        Teams.Mine team = Teams.of(player).orElse(null);
        LabCatalogue.Bundle bundle = LabCatalogue.load(player.server).bundle(id).orElse(null);
        if (team == null || bundle == null || !inHub(player) || index < 0 || index >= bundle.goods().size()
                || times < 1 || times > MOST_AT_ONCE) return;
        PrestigeData data = PrestigeData.get(player.server);
        LabPlayer mine = data.lab(player.getUUID());
        LabCatalogue.Good good = bundle.goods().get(index);
        long cost = good.cost() * times;
        if (!owns(mine, bundle) || !works(team, bundle) || mine.balance < cost) return;
        mine.balance -= cost;
        data.setDirty();
        for (int left = good.stack().getCount() * times; left > 0; ) {
            int count = Math.min(left, good.stack().getMaxStackSize());
            ItemHandlerHelper.giveItemToPlayer(player, LabMark.mark(good.stack().copyWithCount(count)));
            left -= count;
        }
        player.playNotifySound(SoundEvents.BREWING_STAND_BREW, SoundSource.PLAYERS, 1f, 1f);
        PrestigeSync.send(player, team);
    }

    private static boolean inHub(ServerPlayer player) {
        if (Hub.contains(player)) return true;
        tell(player, true, "hub_only");
        return false;
    }

    private static void send(ServerPlayer player, boolean open) {
        Teams.Mine team = Teams.of(player).orElse(null);
        if (team == null) return;
        LabPlayer mine = PrestigeData.get(player.server).lab(player.getUUID());
        LabCatalogue catalogue = LabCatalogue.load(player.server);
        List<LabPayload.Bundle> bundles = catalogue.bundles().stream().map(b -> new LabPayload.Bundle(b.id(), b.tab(), b.name(), b.desc(),
                b.points(), b.emc(), owns(mine, b),
                available(mine, b) ? "" : b.opensWith().stream().map(catalogue::questName).collect(Collectors.joining(" / ")),
                works(team, b) ? "" : catalogue.questName(b.worksFrom()),
                b.goods().stream().map(g -> new LabPayload.Good(g.stack(), g.cost())).toList())).toList();
        List<LabPayload.Tab> tabs = catalogue.tabs().stream().map(t -> new LabPayload.Tab(t.id(), t.name(), t.icon())).toList();
        PacketDistributor.sendToPlayer(player, new LabPayload(open, catalogue.currency(), mine.balance, team.data().points,
                team.canDecide(player), tabs, bundles));
    }
}
