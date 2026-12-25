package dev.aleksey.prestige.debug;

import com.google.gson.Gson;
import com.google.gson.JsonParseException;
import java.io.IOException;
import java.io.Reader;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import net.neoforged.fml.loading.FMLPaths;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * One kind of debug world, from config/alekseysprestige/debug_worlds.json in the pack. "release" there is the setup for
 * what changed in the current version, and is rewritten with every release.
 */
public record DebugPreset(String id, String name, String description, String version, String mode, boolean island,
        boolean tiers, List<String> commands, List<String> notes) {
    private static final Logger LOGGER = LoggerFactory.getLogger("alekseysprestige");

    private record File(DebugPreset release, List<DebugPreset> presets) {}

    public static Path file() {
        return FMLPaths.CONFIGDIR.get().resolve("alekseysprestige").resolve("debug_worlds.json");
    }

    /** The release setup first. Empty without the file, and then there is no button. */
    public static List<DebugPreset> load() {
        if (!Files.exists(file())) return List.of();
        try (Reader reader = Files.newBufferedReader(file())) {
            File read = new Gson().fromJson(reader, File.class);
            List<DebugPreset> all = new ArrayList<>();
            if (read.release() != null) all.add(read.release().named("release"));
            if (read.presets() != null) read.presets().forEach(p -> all.add(p.named(p.id())));
            return all;
        } catch (IOException | JsonParseException e) {
            LOGGER.error("Could not read {}", file(), e);
            return List.of();
        }
    }

    /** With what the file left out filled in. */
    private DebugPreset named(String id) {
        return new DebugPreset(id, name == null ? id : name, description == null ? "" : description, version,
                mode == null ? "survival" : mode, island, tiers, commands == null ? List.of() : commands,
                notes == null ? List.of() : notes);
    }

    public DebugPreset atTier(int tier) {
        return new DebugPreset(id, name + " " + tier, description, version, mode, island, false,
                commands.stream().map(c -> c.replace("{tier}", String.valueOf(tier))).toList(), notes);
    }
}
