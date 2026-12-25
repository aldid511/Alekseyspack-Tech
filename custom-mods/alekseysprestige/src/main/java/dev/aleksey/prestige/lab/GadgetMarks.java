package dev.aleksey.prestige.lab;

import net.minecraft.core.BlockPos;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

/** Building Gadgets uses up any item of the right kind and places the block itself. Only runs on the server thread. */
public final class GadgetMarks {
    private static boolean usedMarked;

    private GadgetMarks() {}

    public static void start() {
        usedMarked = false;
    }

    public static void onUsed(ItemStack stack) {
        if (LabMark.isMarked(stack)) usedMarked = true;
    }

    public static void onPlaced(Level level, BlockPos pos, BlockState state) {
        if (usedMarked) PlacedMarks.remember(level, pos, state.getBlock());
        else PlacedMarks.forget(level, pos);
    }
}
