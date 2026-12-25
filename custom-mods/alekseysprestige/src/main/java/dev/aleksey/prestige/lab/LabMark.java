package dev.aleksey.prestige.lab;

import dev.aleksey.prestige.AlekseysPrestige;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.util.Unit;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeInput;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * The mark on items made in the lab. ProjectE gives a marked item no EMC (see {@link LabMarkProcessor}), so it can't be
 * learned, burned or condensed on an island. Crafting and smelting pass the mark on, and {@link PlacedMarks} keeps it on
 * placed blocks; machines of other mods lose it.
 */
public final class LabMark {
    private static final DeferredRegister.DataComponents COMPONENTS =
            DeferredRegister.createDataComponents(Registries.DATA_COMPONENT_TYPE, AlekseysPrestige.MODID);
    public static final DeferredHolder<DataComponentType<?>, DataComponentType<Unit>> MADE_IN_LAB =
            COMPONENTS.registerComponentType("made_in_lab", b -> b.persistent(Unit.CODEC).networkSynchronized(StreamCodec.unit(Unit.INSTANCE)));

    private LabMark() {}

    public static void register(IEventBus modBus) {
        COMPONENTS.register(modBus);
    }

    public static ItemStack mark(ItemStack stack) {
        if (!stack.isEmpty()) stack.set(MADE_IN_LAB.get(), Unit.INSTANCE);
        return stack;
    }

    public static boolean isMarked(ItemStack stack) {
        return stack.has(MADE_IN_LAB.get());
    }

    /** For tools that only use plain items: the lab's mark alone doesn't make an item special. */
    public static boolean sameExceptMark(ItemStack stack, ItemStack plain) {
        if (isMarked(stack)) {
            stack = stack.copy();
            stack.remove(MADE_IN_LAB.get());
        }
        return ItemStack.isSameItemSameComponents(stack, plain);
    }

    /** Marks what a recipe makes if anything marked goes into it. */
    public static void passOn(RecipeInput input, ItemStack result) {
        for (int i = 0; i < input.size(); i++) {
            if (isMarked(input.getItem(i))) {
                mark(result);
                return;
            }
        }
    }

    /** ProjectE's value for one of these, 0 without ProjectE or a value. */
    static long emcValue(ItemStack stack) {
        return !stack.isEmpty() && ModList.get().isLoaded("projecte") ? LabMarkProcessor.valueOf(stack) : 0;
    }
}
