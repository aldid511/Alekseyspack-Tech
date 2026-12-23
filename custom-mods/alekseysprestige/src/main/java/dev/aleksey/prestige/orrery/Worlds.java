package dev.aleksey.prestige.orrery;

import dev.aleksey.prestige.AlekseysPrestige;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;
import net.neoforged.fml.ModList;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * The worlds players made with RFTools Dimensions. Its public API can't list them, so this reads its saved data by
 * reflection. If a later version changes that, the Orrery shows no worlds and the log says why; nothing else breaks.
 */
final class Worlds {
    private static final Logger LOGGER = LoggerFactory.getLogger(AlekseysPrestige.MODID);
    private static final String DATA = "mcjty.rftoolsdim.dimension.data.PersistantDimensionManager";
    private static boolean broken;

    /** Power is 0 to 100. A world at 0 kills everyone in it. */
    record World(ResourceLocation id, String name, int power) {}

    private Worlds() {}

    /** The worlds made by any of these players, by name. */
    static List<World> madeBy(MinecraftServer server, Set<UUID> players) {
        List<World> worlds = new ArrayList<>();
        if (broken || !ModList.get().isLoaded("rftoolsdim")) return worlds;
        ServerLevel overworld = server.overworld();
        try {
            Class<?> type = Class.forName(DATA);
            Object manager = type.getMethod("get", Level.class).invoke(null, overworld);
            for (Object data : ((Map<?, ?>) type.getMethod("getData").invoke(manager)).values()) {
                if (!(call(data, "getOwner") instanceof UUID owner) || !players.contains(owner)) continue;
                ResourceLocation id = (ResourceLocation) call(data, "getId");
                long energy = ((Number) call(data, "getEnergy")).longValue();
                Method max = data.getClass().getMethod("getMaxEnergy", Level.class);
                long most = Math.max(1, ((Number) max.invoke(data, overworld)).longValue());
                worlds.add(new World(id, title(id.getPath()), (int) Math.clamp(energy * 100.0 / most, 0, 100)));
            }
        } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
            broken = true;
            LOGGER.error("Can't read the worlds of RFTools Dimensions, so the Orrery stays empty", e);
            return List.of();
        }
        worlds.sort(Comparator.comparing(World::name));
        return worlds;
    }

    private static Object call(Object on, String method) throws ReflectiveOperationException {
        return on.getClass().getMethod(method).invoke(on);
    }

    /** "my_new_world" becomes "My New World". */
    static String title(String id) {
        StringBuilder out = new StringBuilder();
        for (String word : id.split("[_/. -]+")) {
            if (word.isEmpty()) continue;
            if (!out.isEmpty()) out.append(' ');
            out.append(Character.toUpperCase(word.charAt(0))).append(word.substring(1));
        }
        return out.isEmpty() ? id : out.toString();
    }
}
