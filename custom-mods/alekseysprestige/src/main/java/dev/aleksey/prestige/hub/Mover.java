package dev.aleksey.prestige.hub;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.world.level.block.state.BlockState;

import java.util.function.Supplier;

/** How a sculpture moves, and the parts it is made of: each part is {x, y, z, part number} from the mover's block. */
public record Mover(Supplier<SculptureBlock> sculpture, int[][] parts, int reach, String axis, float speed,
                    float strike, int every) {
    static Mover read(Supplier<SculptureBlock> sculpture, JsonObject json) {
        JsonArray list = json.getAsJsonArray("parts");
        int[][] parts = new int[list.size()][4];
        for (int i = 0; i < parts.length; i++) {
            for (int k = 0; k < 4; k++) {
                parts[i][k] = list.get(i).getAsJsonArray().get(k).getAsInt();
            }
        }
        boolean spins = json.has("spin");
        return new Mover(sculpture, parts, json.get("reach").getAsInt(),
                spins ? json.get("spin").getAsString() : "", spins ? json.get("speed").getAsFloat() : 0,
                spins ? 0 : json.get("strike").getAsFloat(), spins ? 1 : json.get("every").getAsInt());
    }

    public BlockState state(int index) {
        return sculpture.get().withPart(parts[index][3]);
    }

    public boolean strikes() {
        return strike > 0;
    }

    /** Ticks into a cycle at which the hammer lands. */
    public static final int LANDS = 6;

    /** How far below its rest the hammer is: a fast fall, a short stop on the metal, then a slow lift. */
    public float fall(float time) {
        float t = time % every;
        if (t < LANDS) {
            return strike * (t / LANDS) * (t / LANDS);
        }
        if (t < 14) {
            return strike;
        }
        float up = Math.min(1, (t - 14) / 70F);
        return strike * (1 - up * up * (3 - 2 * up));
    }
}
