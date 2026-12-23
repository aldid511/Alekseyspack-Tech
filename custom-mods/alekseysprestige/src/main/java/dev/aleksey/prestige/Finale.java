package dev.aleksey.prestige;

import com.mojang.authlib.GameProfile;
import dev.aleksey.prestige.data.PrestigeData;
import dev.aleksey.prestige.data.TeamPrestige;
import dev.aleksey.prestige.hub.Hub;
import dev.aleksey.prestige.net.CutscenePayload;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.stream.Collectors;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.neoforge.network.PacketDistributor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * The end of the story. The last quest runs /prestige finale. Which ending a team gets depends only on how many
 * prestige quests it has finished over all its runs: with enough of them it replaces the Concordance, otherwise the
 * Concordance takes it back. A later run can still earn the other one. Either ending opens endless mode for good:
 * every member gets the Athanor Sigil, now and after each prestige, and the locked EMC recipes need that.
 * Nothing is wiped, and the scene can be watched again with /prestige epilogue.
 */
public final class Finale {
    private static final Logger LOGGER = LoggerFactory.getLogger(AlekseysPrestige.MODID);
    public static final String RETURNED = "returned";
    public static final String REPLACED = "replaced";
    /** Made by the pack, see kubejs/startup_scripts/items.js. */
    private static final ResourceLocation SIGIL = ResourceLocation.fromNamespaceAndPath("alekseyspack", "athanor_sigil");

    /** Lines per part in en_us.json, ending.alekseysprestige.<part>.<n>, with the sound each one starts with. */
    private static final String[] OPENING = {"", "judgement.voice1", "judgement.voice2", "judgement.voice3", "gate.travel", "ending.envoy"};
    private static final String[] RETURNED_LINES = {"ending.envoy", "judgement.voice1", "judgement.voice2", "judgement.voice3", "ending.envoy", ""};
    private static final String[] REPLACED_LINES = {"ending.envoy", "ending.envoy", "judgement.voice1", "judgement.voice2",
            "judgement.voice3", "", "judgement.voice1", "judgement.voice3"};

    private Finale() {}

    /** Run by the last quest. */
    public static void play(ServerPlayer player) {
        Teams.Mine mine = Teams.of(player).orElse(null);
        if (mine == null) return;
        TeamPrestige team = mine.data();
        String ending = team.questsTotal >= Catalogue.load(player.server).endingQuests() ? REPLACED : RETURNED;
        team.endings.add(ending);
        // Saved before the scene, so nobody loses it by dropping out.
        PrestigeActions.changed(mine);

        List<CutscenePayload.Line> scene = scene(mine, ending);
        for (ServerPlayer member : mine.online()) PacketDistributor.sendToPlayer(member, new CutscenePayload(scene));
        MinecraftServer server = player.server;
        PrestigeEvents.later(PrestigeActions.FADE_TICKS, () -> Teams.of(player).ifPresent(now -> {
            // Without a home there would be no way back from the hub: worlds older than the hub.
            if (now.data().home == null) return;
            for (ServerPlayer member : now.online()) {
                if (member.isDeadOrDying()) continue;
                try {
                    Hub.toTribunal(member);
                } catch (IOException | RuntimeException e) {
                    LOGGER.error("Could not bring {} to the tribunal", member.getGameProfile().getName(), e);
                }
            }
        }));
        server.getPlayerList().broadcastSystemMessage(
                Component.translatable("msg.alekseysprestige.finale_" + ending, mine.team().getColoredName()), false);
    }

    /** Shows the player their team's last ending again, without moving anyone. */
    public static void replay(ServerPlayer player) {
        Teams.of(player).ifPresent(mine -> {
            List<String> seen = List.copyOf(mine.data().endings);
            if (seen.isEmpty()) {
                player.displayClientMessage(Component.translatable("msg.alekseysprestige.no_ending"), false);
            } else {
                String ending = seen.contains(REPLACED) ? REPLACED : RETURNED;
                PacketDistributor.sendToPlayer(player, new CutscenePayload(scene(mine, ending)));
            }
        });
    }

    private static List<CutscenePayload.Line> scene(Teams.Mine mine, String ending) {
        boolean replaced = ending.equals(REPLACED);
        List<CutscenePayload.Line> lines = new ArrayList<>();
        // The envoy names the count in the opening's last line.
        add(lines, "opening", OPENING, mine.data().questsTotal, mine.data().runs + 1);
        add(lines, ending, replaced ? REPLACED_LINES : RETURNED_LINES);
        lines.add(new CutscenePayload.Line(text(ending + ".title"), "ending." + ending, true));
        String names = mine.team().getMembers().stream().map(id -> nameOf(mine, id)).collect(Collectors.joining(", "));
        lines.add(new CutscenePayload.Line(text("names", names), "", false));
        lines.add(new CutscenePayload.Line(text(ending + ".after"), "", false));
        lines.add(new CutscenePayload.Line(text("endless"), "judgement.verdict", false));
        return lines;
    }

    private static String nameOf(Teams.Mine mine, UUID id) {
        return mine.online().stream().filter(p -> p.getUUID().equals(id)).findFirst().map(p -> p.getGameProfile().getName())
                .orElseGet(() -> mine.online().stream().findFirst().map(p -> p.server.getProfileCache())
                        .flatMap(cache -> cache.get(id)).map(GameProfile::getName).orElse("?"));
    }

    private static void add(List<CutscenePayload.Line> lines, String part, String[] sounds, Object... args) {
        for (int i = 0; i < sounds.length; i++) lines.add(new CutscenePayload.Line(text(part + "." + i, args), sounds[i], false));
    }

    private static Component text(String key, Object... args) {
        return Component.translatable("ending.alekseysprestige." + key, args);
    }

    /**
     * The key to endless mode, once per run for each member of a team that has seen an ending. Checked every few
     * seconds, so it also reaches members who were offline or joined later.
     */
    static void giveSigil(ServerPlayer player, TeamPrestige team) {
        if (team.endings.isEmpty() || player.isDeadOrDying() || !team.sigils.add(player.getStringUUID())) return;
        PrestigeData.get(player.server).setDirty();
        var item = BuiltInRegistries.ITEM.get(SIGIL);
        if (item == Items.AIR) {
            LOGGER.warn("{} doesn't exist, so endless mode has no key", SIGIL);
            return;
        }
        ItemStack stack = new ItemStack(item);
        if (!player.getInventory().add(stack)) player.drop(stack, false);
    }
}
