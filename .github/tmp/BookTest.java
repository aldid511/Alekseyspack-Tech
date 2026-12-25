package dev.aleksey.prestige.client;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.ftb.mods.ftbquests.client.ClientQuestFile;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import org.lwjgl.glfw.GLFW;
import java.util.function.Consumer;

/** Throwaway: opens a menu, the quest book over it, closes the book and reports what is left. */
@EventBusSubscriber(modid = AlekseysPrestige.MODID, value = Dist.CLIENT)
public final class BookTest {
    private static final String[][] CASES = {
        {"off", "table", "esc"}, {"off", "chest", "esc"},
        {"on", "table", "esc"}, {"on", "table", "e"}, {"on", "table", "back"},
        {"on", "chest", "esc"}, {"on", "inventory", "esc"}, {"on", "inventory", "e"},
        {"on", "none", "esc"}};
    private static int tick, at;
    private static BlockPos pos;

    private static void server(Consumer<ServerPlayer> run) {
        var s = Minecraft.getInstance().getSingleplayerServer();
        s.execute(() -> run.accept(s.getPlayerList().getPlayers().get(0)));
    }

    private static void say(String text) {
        System.out.println("BOOKTEST " + text);
    }

    @SubscribeEvent
    static void onTick(ClientTickEvent.Post event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.getSingleplayerServer() == null || at >= CASES.length) return;
        int t = ++tick - 1200;
        if (t < 0) return;
        String[] c = CASES[at];
        int step = t % 160;
        int slot = c[1].equals("chest") ? 0 : 1;
        if (step == 0) {
            System.setProperty("booktest.off", String.valueOf(c[0].equals("off")));
            mc.setScreen(null);
            mc.player.closeContainer();
        } else if (step == 10) {
            pos = mc.player.blockPosition().east(2);
            server(p -> {
                p.setGameMode(net.minecraft.world.level.GameType.SURVIVAL);
                p.getInventory().clearContent();
                p.serverLevel().setBlockAndUpdate(pos.below(), Blocks.STONE.defaultBlockState());
                p.serverLevel().setBlockAndUpdate(pos, Blocks.AIR.defaultBlockState());
                if (c[1].equals("table")) {
                    p.getInventory().setItem(p.getInventory().selected, new ItemStack(Items.CRAFTING_TABLE));
                } else if (c[1].equals("chest")) {
                    p.serverLevel().setBlockAndUpdate(pos, Blocks.CHEST.defaultBlockState());
                }
            });
        } else if (step == 20 && c[1].equals("table")) {
            say(at + " place " + mc.gameMode.useItemOn(mc.player, InteractionHand.MAIN_HAND,
                    new BlockHitResult(Vec3.atCenterOf(pos.below()).add(0, 0.5, 0), Direction.UP, pos.below(), false)));
        } else if (step == 30) {
            if (c[1].equals("inventory")) mc.setScreen(new InventoryScreen(mc.player));
            else if (!c[1].equals("none")) say(at + " used " + mc.gameMode.useItemOn(mc.player, InteractionHand.MAIN_HAND,
                    new BlockHitResult(Vec3.atCenterOf(pos), Direction.UP, pos, false)) + " entity=" + mc.level.getBlockEntity(pos));
            say(at + " use at " + pos + " block=" + mc.level.getBlockState(pos).getBlock() + " hand=" + mc.player.getMainHandItem() + " sneak=" + mc.player.isShiftKeyDown());
        } else if (step == 34 || step == 45) {
            say(at + " t" + step + " " + name(mc) + " client=" + mc.player.containerMenu.getClass().getSimpleName());
            server(p -> say("  server=" + p.containerMenu.getClass().getSimpleName() + " block=" + p.serverLevel().getBlockState(pos).getBlock()));
        } else if (step == 50 && !c[1].equals("none")) {
            server(p -> {
                p.containerMenu.getSlot(slot).set(new ItemStack(Items.DIRT, 5));
                p.containerMenu.broadcastChanges();
            });
        } else if (step == 70) {
            say(at + " before: " + name(mc));
            ClientQuestFile.openGui();
        } else if (step == 100) {
            say(at + " book: " + name(mc));
            if (mc.screen == null) return;
            if (c[2].equals("esc")) mc.screen.keyPressed(GLFW.GLFW_KEY_ESCAPE, 0, 0);
            else if (c[2].equals("e")) mc.screen.keyPressed(GLFW.GLFW_KEY_E, GLFW.glfwGetKeyScancode(GLFW.GLFW_KEY_E), 0);
            else mc.screen.keyPressed(GLFW.GLFW_KEY_BACKSPACE, 0, 0);
        } else if (step == 140) {
            String client = name(mc) + " menu=" + mc.player.containerMenu.getClass().getSimpleName()
                    + " client=" + (c[1].equals("none") ? "-" : mc.player.containerMenu.getSlot(slot).getItem().toString());
            server(p -> say(at - 1 + " RESULT fix=" + c[0] + " " + c[1] + " " + c[2] + ": screen=" + client
                    + " server=" + (c[1].equals("none") ? "-" : p.containerMenu.getSlot(slot).getItem().toString())));
        } else if (step == 159) {
            if (++at == CASES.length) say("END");
        }
    }

    private static String name(Minecraft mc) {
        return mc.screen == null ? "none" : mc.screen.getClass().getSimpleName();
    }
}
