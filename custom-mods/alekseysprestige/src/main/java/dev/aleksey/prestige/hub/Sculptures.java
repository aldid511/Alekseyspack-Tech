package dev.aleksey.prestige.hub;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.aleksey.prestige.AlekseysPrestige;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.Objects;

/**
 * The hub's sculpted blocks. scripts/islands/sculpt.py draws them and writes sculptures.json, which lists each
 * block's light and the box of every part, so a new sculpture needs no Java.
 */
public final class Sculptures {
    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(AlekseysPrestige.MODID);

    private Sculptures() {
    }

    public static void register(IEventBus modBus) {
        for (Map.Entry<String, JsonElement> entry : read().entrySet()) {
            JsonObject sculpture = entry.getValue().getAsJsonObject();
            int light = sculpture.get("light").getAsInt();
            JsonArray boxes = sculpture.getAsJsonArray("shapes");
            // No item and no drop: they only stand where the hub places them.
            BlockBehaviour.Properties properties = BlockBehaviour.Properties.of()
                    .strength(-1.0F, 3600000.0F)
                    .noLootTable()
                    .noOcclusion()
                    .lightLevel(state -> light);
            BLOCKS.registerBlock(entry.getKey(), p -> SculptureBlock.create(p, boxes), properties);
        }
        BLOCKS.register(modBus);
    }

    private static JsonObject read() {
        try (InputStreamReader in = new InputStreamReader(
                Objects.requireNonNull(Sculptures.class.getResourceAsStream("/sculptures.json"), "sculptures.json"),
                StandardCharsets.UTF_8)) {
            return JsonParser.parseReader(in).getAsJsonObject();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
