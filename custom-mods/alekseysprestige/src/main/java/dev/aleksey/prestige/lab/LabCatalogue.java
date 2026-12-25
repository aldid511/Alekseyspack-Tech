package dev.aleksey.prestige.lab;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.net.LabPayload.Quest;
import java.io.Reader;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * What the lab teaches and makes, read from data/alekseysprestige/lab.json, which the pack ships in kubejs/data/.
 * The quests it mentions are described in lab_quests.json, which scripts/gen-quests.py writes.
 */
public record LabCatalogue(String currency, List<Tab> tabs, List<Bundle> bundles, Map<String, Quest> quests) {
    private static final Logger LOGGER = LoggerFactory.getLogger(AlekseysPrestige.MODID);

    public record Tab(String id, String name, ItemStack icon) {}

    /**
     * @param opensWith any one of these quests, in any run, makes the bundle available; empty means it always is
     * @param worksFrom the quest the team must have finished in this run before the recipes work, or empty
     * @param points    price in prestige points, 0 if they don't buy it
     * @param emc       price in Quintessence, 0 if it doesn't buy it; with both 0 everyone has the bundle
     */
    public record Bundle(String id, String tab, String name, String desc, List<String> opensWith, String worksFrom,
                         int points, long emc, List<Good> goods) {
        public boolean free() {
            return points == 0 && emc == 0;
        }
    }

    public record Good(ItemStack stack, long cost) {}

    public Optional<Bundle> bundle(String id) {
        return bundles.stream().filter(b -> b.id().equals(id)).findFirst();
    }

    public Quest quest(String key) {
        return quests.getOrDefault(key, new Quest("", key, ""));
    }

    public static LabCatalogue load(MinecraftServer server) {
        List<Tab> tabs = new ArrayList<>();
        List<Bundle> bundles = new ArrayList<>();
        Map<String, Quest> quests = new HashMap<>();
        String currency = "Quintessence";
        try {
            JsonObject root = read(server, "lab.json");
            currency = root.get("currency").getAsString();
            for (JsonElement e : root.getAsJsonArray("tabs")) {
                JsonObject o = e.getAsJsonObject();
                tabs.add(new Tab(o.get("id").getAsString(), o.get("name").getAsString(), stack(o.get("icon").getAsString(), 1)));
            }
            for (JsonElement e : root.getAsJsonArray("bundles")) bundles.add(bundle(e.getAsJsonObject()));
            read(server, "lab_quests.json").entrySet().forEach(e -> {
                JsonObject q = e.getValue().getAsJsonObject();
                quests.put(e.getKey(), new Quest(q.get("id").getAsString(), q.get("title").getAsString(), q.get("chapter").getAsString()));
            });
        } catch (Exception e) {
            LOGGER.error("Could not read the lab's recipes", e);
        }
        return new LabCatalogue(currency, tabs, bundles, quests);
    }

    private static JsonObject read(MinecraftServer server, String file) throws Exception {
        try (Reader in = server.getResourceManager().getResourceOrThrow(AlekseysPrestige.id(file)).openAsReader()) {
            return JsonParser.parseReader(in).getAsJsonObject();
        }
    }

    private static Bundle bundle(JsonObject o) {
        String id = o.get("id").getAsString();
        List<String> opensWith = new ArrayList<>();
        if (o.has("opens_with")) o.getAsJsonArray("opens_with").forEach(q -> opensWith.add(q.getAsString()));
        List<Good> goods = new ArrayList<>();
        for (JsonElement e : o.getAsJsonArray("items")) {
            JsonObject g = e.getAsJsonObject();
            ItemStack stack = stack(g.get("item").getAsString(), g.has("amount") ? g.get("amount").getAsInt() : 1);
            // Never below the item's EMC value, or the lab would be a cheap way to EMC.
            long cost = Math.max(g.has("cost") ? g.get("cost").getAsLong() : 0, LabMark.emcValue(stack) * stack.getCount());
            if (stack.isEmpty() || cost <= 0) {
                LOGGER.warn("Lab bundle {}: skipping {}, which {}", id, g.get("item").getAsString(), stack.isEmpty() ? "doesn't exist" : "has no price");
            } else {
                goods.add(new Good(stack, cost));
            }
        }
        return new Bundle(id, o.get("tab").getAsString(), o.get("name").getAsString(), o.has("desc") ? o.get("desc").getAsString() : "",
                opensWith, o.has("works_from") ? o.get("works_from").getAsString() : "",
                o.has("points") ? o.get("points").getAsInt() : 0, o.has("emc") ? o.get("emc").getAsLong() : 0, goods);
    }

    private static ItemStack stack(String id, int count) {
        Item item = BuiltInRegistries.ITEM.getOptional(ResourceLocation.parse(id)).orElse(null);
        return item == null ? ItemStack.EMPTY : new ItemStack(item, count);
    }
}
