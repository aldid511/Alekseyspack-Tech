package dev.aleksey.prestige.depths;

import dev.aleksey.prestige.PrestigeActions;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;

/** Takes its user home to their island, three seconds after they use it. It isn't used up. Its id is from when it led to the hub. */
public class RecallItem extends Item {
    public RecallItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player user, InteractionHand hand) {
        ItemStack stack = user.getItemInHand(hand);
        user.getCooldowns().addCooldown(this, Recall.DELAY + 20);
        if (user instanceof ServerPlayer player) Recall.start(player, "recall", PrestigeActions::sendHome);
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable("item.alekseysprestige.hub_recall.hint").withStyle(ChatFormatting.GRAY));
    }
}
