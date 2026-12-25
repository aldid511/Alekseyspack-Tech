package dev.aleksey.prestige.lab;

import com.nightbeam.reconstructedwands.wand.History;
import com.nightbeam.reconstructedwands.wand.Plan;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** RE:Constructed Wands places blocks without using the item, so it is told here which ones came from the lab. */
public final class WandMarks {
    /** Whether the block the wand took last was from the lab. Wands only take blocks on the server thread. */
    public static boolean tookMarked;

    private record Kind(Item item, boolean marked) {}

    private WandMarks() {}

    /** An undo takes back what the wand gave. Marked and ordinary items count apart, or an undo could swap them. */
    public static boolean has(Player player, List<ItemStack> wanted) {
        Map<Kind, Integer> missing = new HashMap<>();
        for (ItemStack stack : wanted) missing.merge(new Kind(stack.getItem(), LabMark.isMarked(stack)), stack.getCount(), Integer::sum);
        for (List<ItemStack> part : List.of(player.getInventory().items, player.getInventory().offhand)) {
            for (ItemStack stack : part) {
                if (!stack.isEmpty() && LabMark.sameExceptMark(stack, new ItemStack(stack.getItem()))) {
                    missing.computeIfPresent(new Kind(stack.getItem(), LabMark.isMarked(stack)), (kind, count) -> count - stack.getCount());
                }
            }
        }
        return missing.values().stream().allMatch(count -> count <= 0);
    }

    /** An undo put back blocks the wand had removed. */
    public static void onUndone(Level level, List<History.Change> changes) {
        for (History.Change change : changes) {
            BlockPos pos = change.pos();
            if (change.kind() == Plan.Kind.PLACE || !level.getBlockState(pos).is(change.before().getBlock())) continue;
            for (ItemStack drop : change.drops()) {
                if (drop.getItem() instanceof BlockItem item && item.getBlock() == change.before().getBlock()) PlacedMarks.onPlaced(level, pos, drop);
            }
        }
    }
}
