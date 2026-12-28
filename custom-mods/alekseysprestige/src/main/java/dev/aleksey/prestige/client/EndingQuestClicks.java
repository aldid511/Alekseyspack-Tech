package dev.aleksey.prestige.client;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.Finale;
import dev.ftb.mods.ftblibrary.ui.ScreenWrapper;
import dev.ftb.mods.ftblibrary.ui.input.MouseButton;
import dev.ftb.mods.ftbquests.client.ClientQuestFile;
import dev.ftb.mods.ftbquests.client.gui.quests.QuestScreen;
import dev.ftb.mods.ftbquests.client.gui.quests.TaskButton;
import dev.ftb.mods.ftbquests.quest.Quest;
import dev.ftb.mods.ftbquests.quest.TeamData;
import dev.ftb.mods.ftbquests.quest.reward.Reward;
import dev.ftb.mods.ftbquests.quest.task.CheckmarkTask;
import dev.ftb.mods.ftbquests.quest.task.Task;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.AlertScreen;
import net.minecraft.client.gui.screens.ConfirmScreen;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.CommonComponents;
import net.minecraft.network.chat.Component;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ScreenEvent;
import org.lwjgl.glfw.GLFW;

/**
 * Ticking the check mark of an ending quest asks first, because the choice is the whole team's and closes the other
 * ending for the run. The quest is known by its reward, {@code /prestige finale <ending>}. Cancel ticks nothing.
 * The check mark also waits until the quest's other tasks are done, so the question comes at the moment of choice.
 */
@EventBusSubscriber(modid = AlekseysPrestige.MODID, value = Dist.CLIENT)
public final class EndingQuestClicks {
    private static final String COMMAND = "/prestige finale ";

    private EndingQuestClicks() {
    }

    @SubscribeEvent
    static void onClick(ScreenEvent.MouseButtonPressed.Pre event) {
        if (event.getButton() != GLFW.GLFW_MOUSE_BUTTON_LEFT
                || !(event.getScreen() instanceof ScreenWrapper wrapper) || !(wrapper.getGui() instanceof QuestScreen gui)) {
            return;
        }
        TaskButton button = IslandQuestClicks.buttonUnderMouse(gui);
        if (button == null || !(IslandQuestClicks.task(button) instanceof CheckmarkTask check)) return;
        Quest quest = check.getQuest();
        String ending = ending(quest);
        if (ending == null) return;
        TeamData team = ClientQuestFile.INSTANCE.selfTeamData;
        // A finished or locked quest is left to the quest book.
        if (team.isCompleted(check) || !team.canStartTasks(quest)) return;

        event.setCanceled(true);
        Minecraft mc = Minecraft.getInstance();
        for (Task other : quest.getTasks()) {
            if (other != check && !team.isCompleted(other)) {
                mc.setScreen(new AlertScreen(() -> mc.setScreen(wrapper),
                        Component.translatable("gui.alekseysprestige.ending.not_yet"),
                        Component.translatable("gui.alekseysprestige.ending.not_yet_text")));
                return;
            }
        }
        String key = "gui.alekseysprestige.ending." + ending;
        ConfirmScreen confirm = new ConfirmScreen(yes -> {
            mc.setScreen(wrapper);
            if (yes) button.onClicked(MouseButton.LEFT);
        }, Component.translatable(key), Component.translatable(key + "_text"),
                Component.translatable(key + "_confirm"), CommonComponents.GUI_CANCEL);
        mc.setScreen(confirm);
        confirm.setDelay(20);   // a double click must not answer it
    }

    /** {@link Finale#RETURNED}, {@link Finale#REPLACED}, or null for any other quest. */
    private static String ending(Quest quest) {
        for (Reward reward : quest.getRewards()) {
            CompoundTag data = new CompoundTag();
            reward.writeData(data, Minecraft.getInstance().level.registryAccess());
            String command = data.getString("command");
            if (command.equals(COMMAND + Finale.RETURNED)) return Finale.RETURNED;
            if (command.equals(COMMAND + Finale.REPLACED)) return Finale.REPLACED;
        }
        return null;
    }
}
