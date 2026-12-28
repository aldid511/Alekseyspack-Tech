package dev.aleksey.prestige.debug;

import com.google.gson.Gson;
import com.google.gson.JsonParseException;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.Catalogue;
import dev.aleksey.prestige.PrestigeActions;
import dev.aleksey.prestige.PrestigeEvents;
import dev.aleksey.prestige.Teams;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.storage.LevelResource;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Sets up a world made by the "New debug world" button. The button leaves the choice in {@link #pending}; the new world
 * writes it to a marker file in its own folder, and the first player in it gets set up. The marker is also the only
 * thing that lets a world be deleted again.
 */
@EventBusSubscriber(modid = AlekseysPrestige.MODID)
public final class DebugWorlds {
    private static final Logger LOGGER = LoggerFactory.getLogger(AlekseysPrestige.MODID);
    public static final String MARKER = "alekseys_debug.json";
    /** Every debug world's name starts with this. A world renamed to something else is kept for good. */
    public static final String PREFIX = "Debug ";

    public static final class Marker {
        public String folder;
        public long created;
        public DebugPreset preset;
        public boolean done;
    }

    /** Set by the client just before it creates the world, which runs in the same game. */
    public static volatile Marker pending;

    private DebugWorlds() {}

    public static Marker read(Path world) {
        Path file = world.resolve(MARKER);
        if (!Files.exists(file)) return null;
        try {
            return new Gson().fromJson(Files.readString(file), Marker.class);
        } catch (IOException | JsonParseException e) {
            LOGGER.warn("Could not read {}", file, e);
            return null;
        }
    }

    private static Path world(MinecraftServer server) {
        return server.getWorldPath(LevelResource.ROOT).toAbsolutePath().normalize();
    }

    private static void write(MinecraftServer server, Marker marker) {
        try {
            Files.writeString(world(server).resolve(MARKER), new Gson().toJson(marker));
        } catch (IOException e) {
            LOGGER.error("Could not write the debug world marker", e);
        }
    }

    @SubscribeEvent
    public static void onStarted(ServerStartedEvent event) {
        Marker marker = pending;
        pending = null;
        if (marker != null && marker.folder.equals(world(event.getServer()).getFileName().toString())) {
            write(event.getServer(), marker);
        }
    }

    @SubscribeEvent
    public static void onLogin(PlayerEvent.PlayerLoggedInEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player)) return;
        Marker marker = read(world(player.server));
        if (marker == null || marker.done) return;
        // After the pack's own welcome, which puts a new player in the hub.
        PrestigeEvents.later(60, () -> island(player, marker));
    }

    private static void island(ServerPlayer player, Marker marker) {
        if (player.hasDisconnected()) return;
        if (Teams.of(player).isEmpty()) {
            PrestigeEvents.later(20, () -> island(player, marker));
            return;
        }
        if (marker.preset.island()) {
            Catalogue.load(player.server).islands().stream().filter(i -> i.price() == 0).findFirst()
                    .ifPresent(i -> PrestigeActions.chooseIsland(player, i.id()));
            if (Teams.of(player).map(mine -> mine.data().home == null).orElse(true)) {
                LOGGER.error("The debug world could not get an island");
            }
        }
        PrestigeEvents.later(40, () -> setUp(player, marker));
    }

    private static void setUp(ServerPlayer player, Marker marker) {
        if (player.hasDisconnected()) return;
        run(player, marker.preset.commands(), true);
        check(player, marker.preset);
        marker.done = true;
        write(player.server, marker);
        player.sendSystemMessage(Component.literal("Debug world ready: " + marker.preset.name()));
        player.sendSystemMessage(Component.literal("Press Esc and click \"Debug menu\" for what to try."));
    }

    /** Runs commands as the player, with cheats. Quiet keeps their replies out of chat. */
    public static void run(ServerPlayer player, List<String> commands, boolean quiet) {
        for (String command : commands) {
            var source = player.createCommandSourceStack().withPermission(4);
            try {
                player.server.getCommands().getDispatcher().execute(command, quiet ? source.withSuppressedOutput() : source);
            } catch (CommandSyntaxException | RuntimeException e) {
                LOGGER.error("Debug world command failed: {}", command, e);
                player.sendSystemMessage(Component.literal("Failed: /" + command));
            }
        }
    }

    /** A menu button with a mistyped command shows up in the log, where the game test looks, without being pressed. */
    private static void check(ServerPlayer player, DebugPreset preset) {
        var dispatcher = player.server.getCommands().getDispatcher();
        var source = player.createCommandSourceStack().withPermission(4);
        for (DebugPreset.Step step : preset.steps()) {
            for (String command : step.commands()) {
                var parsed = dispatcher.parse(command, source);
                if (parsed.getReader().canRead() || parsed.getContext().getLastChild().getCommand() == null) {
                    LOGGER.error("Debug menu command does not parse: {}", command);
                }
            }
        }
    }
}
