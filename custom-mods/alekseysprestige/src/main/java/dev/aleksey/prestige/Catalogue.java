package dev.aleksey.prestige;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.aleksey.prestige.island.IslandPlacer;
import java.io.Reader;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Optional;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.packs.resources.Resource;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * What prestige points buy: chapter keys and islands. Also how much Quintessence it takes to replace the Concordance.
 * Read from data/alekseysprestige/prestige_shop.json, which the pack ships in kubejs/data/. An island with price 0 is open from the start.
 */
public record Catalogue(List<Key> keys, List<Island> islands, long replaceQuintessence) {
    private static final Logger LOGGER = LoggerFactory.getLogger(AlekseysPrestige.MODID);

    private static final long REPLACE_QUINTESSENCE = 2_000_000;

    public record Key(String id, String name, String desc, int price) {}

    /** Chapter is the only thing players see of an island they haven't unlocked. */
    public record Island(String id, String name, String desc, String chapter, int price, JsonObject source) {}

    public static Catalogue load(MinecraftServer server) {
        List<Key> keys = new ArrayList<>();
        List<Island> islands = new ArrayList<>();
        long replaceQuintessence = REPLACE_QUINTESSENCE;
        Optional<Resource> file = server.getResourceManager().getResource(AlekseysPrestige.id("prestige_shop.json"));
        if (file.isPresent()) {
            try (Reader in = file.get().openAsReader()) {
                JsonObject root = JsonParser.parseReader(in).getAsJsonObject();
                if (root.has("replace_quintessence")) replaceQuintessence = root.get("replace_quintessence").getAsLong();
                for (JsonElement e : root.getAsJsonArray("keys")) {
                    JsonObject o = e.getAsJsonObject();
                    keys.add(new Key(o.get("id").getAsString(), o.get("name").getAsString(), text(o, "desc"), o.get("price").getAsInt()));
                }
                for (JsonElement e : root.getAsJsonArray("islands")) {
                    JsonObject o = e.getAsJsonObject();
                    islands.add(new Island(o.get("id").getAsString(), o.get("name").getAsString(), text(o, "desc"),
                            text(o, "chapter"), o.get("price").getAsInt(), o));
                }
            } catch (Exception e) {
                LOGGER.error("Could not read prestige_shop.json", e);
            }
        }
        // Without islands nobody could leave the hub, so fall back to the pack's starting islands.
        if (islands.isEmpty()) {
            for (String name : IslandPlacer.presetNames()) {
                JsonObject source = new JsonObject();
                source.addProperty("template", name);
                islands.add(new Island(name.toLowerCase(Locale.ROOT).replace(' ', '_'), name, "", "", 0, source));
            }
        }
        return new Catalogue(keys, islands, replaceQuintessence);
    }

    private static String text(JsonObject o, String key) {
        return o.has(key) ? o.get(key).getAsString() : "";
    }

    public Optional<Key> key(String id) {
        return keys.stream().filter(k -> k.id().equals(id)).findFirst();
    }

    public Optional<Island> island(String id) {
        return islands.stream().filter(i -> i.id().equals(id)).findFirst();
    }
}
