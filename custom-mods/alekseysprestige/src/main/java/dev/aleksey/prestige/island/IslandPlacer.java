package dev.aleksey.prestige.island;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.neoforged.fml.loading.FMLPaths;

/**
 * Places a fresh island and works out where the player stands on it. An island in prestige_shop.json is either
 * "template": the name of one of the pack's Skyblock Builder islands (config/skyblockbuilder/templates.json5), or
 * "structure": a structure id such as alekseyspack:islands/ruin, with "spawn": [x, y, z] and "yaw". Structures don't
 * show up on the world creation screen, so islands that have to be bought use those.
 */
public final class IslandPlacer {
    private IslandPlacer() {}

    /** Where a placed island's player spawn is, and which way they face (degrees). */
    public record Placed(BlockPos spawn, float yaw) {}

    public static Placed place(ServerLevel level, BlockPos origin, JsonObject source) throws IOException {
        StructureTemplate template;
        JsonArray rel;
        float yaw;
        String name;
        if (source.has("structure")) {
            name = source.get("structure").getAsString();
            template = level.getStructureManager().get(ResourceLocation.parse(name))
                    .orElseThrow(() -> new IOException("No structure named " + name));
            rel = source.getAsJsonArray("spawn");
            yaw = source.has("yaw") ? source.get("yaw").getAsFloat() : 0f;
        } else {
            name = source.get("template").getAsString();
            JsonObject root = templates();
            JsonObject entry = null;
            for (JsonElement e : root.getAsJsonArray("templateList")) {
                if (e.getAsJsonObject().get("name").getAsString().equalsIgnoreCase(name)) {
                    entry = e.getAsJsonObject();
                    break;
                }
            }
            if (entry == null) throw new IOException("No island preset named " + name);
            JsonObject refs = root.getAsJsonObject("spawnPointReferences").getAsJsonObject(entry.get("spawns").getAsString());
            Map.Entry<String, JsonElement> first = refs.entrySet().iterator().next();
            rel = first.getValue().getAsJsonArray().get(0).getAsJsonArray();
            yaw = switch (first.getKey()) {
                case "north" -> 180f;
                case "east" -> -90f;
                case "west" -> 90f;
                default -> 0f;
            };
            CompoundTag tag = NbtIo.readCompressed(dir().resolve("templates/islands").resolve(entry.get("file").getAsString()),
                    NbtAccounter.unlimitedHeap());
            template = level.getStructureManager().readStructure(tag);
        }
        if (!template.placeInWorld(level, origin, origin, new StructurePlaceSettings(), level.getRandom(), 2)) {
            throw new IOException("Could not place island " + name);
        }
        return new Placed(origin.offset(rel.get(0).getAsInt(), rel.get(1).getAsInt(), rel.get(2).getAsInt()), yaw);
    }

    /** Names of the pack's Skyblock Builder islands; empty if the file can't be read. */
    public static List<String> presetNames() {
        List<String> names = new ArrayList<>();
        try {
            for (JsonElement e : templates().getAsJsonArray("templateList")) {
                names.add(e.getAsJsonObject().get("name").getAsString());
            }
        } catch (IOException | RuntimeException e) {
            return List.of();
        }
        return names;
    }

    private static Path dir() {
        return FMLPaths.GAMEDIR.get().resolve("config/skyblockbuilder");
    }

    private static JsonObject templates() throws IOException {
        StringBuilder clean = new StringBuilder();
        for (String line : Files.readString(dir().resolve("templates.json5")).split("\n")) {
            if (!line.trim().startsWith("//")) clean.append(line).append('\n');
        }
        return JsonParser.parseString(clean.toString()).getAsJsonObject();
    }
}
