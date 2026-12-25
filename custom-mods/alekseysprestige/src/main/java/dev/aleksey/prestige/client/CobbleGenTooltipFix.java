package dev.aleksey.prestige.client;

import java.util.List;
import java.util.Locale;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;

/**
 * Haven Cobble Generators writes its tooltips from numbers its blocks copy before the config has loaded, so every
 * generator claims to hold 0 blocks and make "Infinity" cobblestone a second. The generators themselves read the
 * config later and work. This rewrites those two lines from the loaded config, and leaves them alone if the other
 * mod is missing or has changed.
 */
final class CobbleGenTooltipFix {
    private CobbleGenTooltipFix() {}

    private static final String MOD = "havencobblegens";
    private static final String CONFIG = "net.cathienova.havencobblegens.config.HavenConfig";

    static void apply(ItemStack stack, List<Component> lines) {
        ResourceLocation id = BuiltInRegistries.ITEM.getKey(stack.getItem());
        if (!id.getNamespace().equals(MOD) || !id.getPath().endsWith("_cobble_gen")) return;
        int output = config(id.getPath() + "_output");
        int ticks = config(id.getPath() + "_speed");
        if (output <= 0 || ticks <= 0) return;
        for (int i = 0; i < lines.size(); i++) {
            if (!(lines.get(i).getContents() instanceof TranslatableContents text)) continue;
            if (text.getKey().equals("tooltip.cobblegen_1")) {
                lines.set(i, Component.translatable(text.getKey(), output));
            } else if (text.getKey().equals("tooltip.cobblegen_2")) {
                lines.set(i, Component.translatable(text.getKey(), String.format(Locale.ROOT, "%.2f", 20.0F / ticks)));
            }
        }
    }

    private static int config(String field) {
        try {
            return Class.forName(CONFIG).getField(field).getInt(null);
        } catch (ReflectiveOperationException e) {
            return 0;
        }
    }
}
