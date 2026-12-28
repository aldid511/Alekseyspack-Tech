package dev.aleksey.prestige.client;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.net.ActionPayload;
import dev.ftb.mods.ftblibrary.ui.Panel;
import dev.ftb.mods.ftblibrary.ui.ScreenWrapper;
import dev.ftb.mods.ftblibrary.ui.Widget;
import dev.ftb.mods.ftbquests.client.gui.quests.QuestScreen;
import dev.ftb.mods.ftbquests.client.gui.quests.TaskButton;
import dev.ftb.mods.ftbquests.quest.task.Task;
import java.lang.reflect.Field;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import net.minecraft.client.Minecraft;
import net.minecraft.nbt.CompoundTag;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import org.lwjgl.glfw.GLFW;

/**
 * Left click on the check mark of an island quest ("start a run on this island") closes the quest book and asks the
 * server, which answers with the gate's "begin here?" window or says why not. The task itself still completes from
 * the island's game stage, so picking at a gate counts too.
 */
@EventBusSubscriber(modid = AlekseysPrestige.MODID, value = Dist.CLIENT)
public final class IslandQuestClicks {
    private static final Logger LOGGER = LoggerFactory.getLogger(AlekseysPrestige.MODID);
    private static final String STAGE = "prestige_island_";

    private IslandQuestClicks() {
    }

    @SubscribeEvent
    static void onClick(ScreenEvent.MouseButtonPressed.Pre event) {
        if (event.getButton() != GLFW.GLFW_MOUSE_BUTTON_LEFT
                || !(event.getScreen() instanceof ScreenWrapper wrapper) || !(wrapper.getGui() instanceof QuestScreen gui)) {
            return;
        }
        TaskButton button = buttonUnderMouse(gui);
        String island = button == null ? null : island(button);
        if (island != null) {
            event.setCanceled(true);
            Minecraft.getInstance().setScreen(null);    // so a "why not" message can be read
            PacketDistributor.sendToServer(new ActionPayload(ActionPayload.Action.ASK_ISLAND, island));
        }
    }

    static TaskButton buttonUnderMouse(Panel panel) {
        for (Widget widget : panel.getWidgets()) {
            if (widget instanceof TaskButton button && button.isMouseOver()) {
                return button;
            }
            if (widget instanceof Panel inner) {
                TaskButton found = buttonUnderMouse(inner);
                if (found != null) return found;
            }
        }
        return null;
    }

    /** The island a task button's stage task is about, or null. */
    private static String island(TaskButton button) {
        Task task = task(button);
        if (task == null) return null;
        CompoundTag data = new CompoundTag();
        task.writeData(data, Minecraft.getInstance().level.registryAccess());
        String stage = data.getString("stage");
        return stage.startsWith(STAGE) ? stage.substring(STAGE.length()) : null;
    }

    /** The button doesn't offer its task, so it is read by type. */
    static Task task(TaskButton button) {
        for (Field field : TaskButton.class.getDeclaredFields()) {
            if (!Task.class.isAssignableFrom(field.getType())) continue;
            try {
                field.setAccessible(true);
                return (Task) field.get(button);
            } catch (ReflectiveOperationException e) {
                LOGGER.warn("Could not read a quest task", e);
            }
        }
        return null;
    }
}
