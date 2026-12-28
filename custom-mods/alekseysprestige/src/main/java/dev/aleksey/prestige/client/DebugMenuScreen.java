package dev.aleksey.prestige.client;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.debug.DebugPreset;
import dev.aleksey.prestige.debug.DebugWorlds;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.PauseScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.server.IntegratedServer;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.storage.LevelResource;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ScreenEvent;

/**
 * The pause menu of a debug world has a "Debug menu" button. It lists what this world is for, from the preset the world
 * was made with, with a button for each step that commands can set up.
 */
@EventBusSubscriber(modid = AlekseysPrestige.MODID, value = Dist.CLIENT)
public final class DebugMenuScreen extends Screen {
    private static final int TOP = 28;
    private static final int BOTTOM = 56;
    private static final int LINE = 10;
    private static final int BUTTON = 110;

    private record Row(DebugPreset.Step step, List<FormattedCharSequence> text, int height) {}

    private final Screen parent;
    private final DebugPreset preset;
    private final List<List<Row>> pages = new ArrayList<>();
    private int page;

    private DebugMenuScreen(Screen parent, DebugPreset preset) {
        super(Component.literal("Debug menu: " + preset.name()));
        this.parent = parent;
        this.preset = preset;
    }

    @SubscribeEvent
    public static void onPause(ScreenEvent.Init.Post event) {
        if (!(event.getScreen() instanceof PauseScreen pause) || !pause.showsPauseMenu()) return;
        IntegratedServer server = Minecraft.getInstance().getSingleplayerServer();
        if (server == null) return;
        DebugWorlds.Marker marker = DebugWorlds.read(server.getWorldPath(LevelResource.ROOT));
        if (marker == null) return;
        event.addListener(Button.builder(Component.literal("Debug menu"),
                        b -> Minecraft.getInstance().setScreen(new DebugMenuScreen(pause, marker.preset)))
                .bounds(4, 4, 90, 20).build());
    }

    private int panelWidth() {
        return Math.min(width - 16, 420);
    }

    private int left() {
        return (width - panelWidth()) / 2;
    }

    @Override
    protected void init() {
        layout();
        page = Math.min(page, pages.size() - 1);
        int y = TOP;
        for (Row row : pages.get(page)) {
            DebugPreset.Step step = row.step();
            if (!step.commands().isEmpty()) {
                addRenderableWidget(Button.builder(Component.literal(step.button() == null ? "Run" : step.button()),
                                b -> run(step.commands()))
                        .bounds(left() + panelWidth() - BUTTON, y, BUTTON, 20).build());
            }
            y += row.height();
        }

        // Every debug world gets these.
        int bottom = height - 48;
        int third = panelWidth() / 3;
        addRenderableWidget(Button.builder(Component.literal("Go to hub"), b -> run(List.of("hub")))
                .bounds(left(), bottom, third - 2, 20).build());
        addRenderableWidget(Button.builder(Component.literal("Open lab"), b -> run(List.of("lab")))
                .bounds(left() + third, bottom, third - 2, 20).build());
        boolean creative = minecraft.gameMode != null && minecraft.gameMode.getPlayerMode() == GameType.CREATIVE;
        addRenderableWidget(Button.builder(Component.literal(creative ? "Survival mode" : "Creative mode"),
                        b -> run(List.of(creative ? "gamemode survival" : "gamemode creative")))
                .bounds(left() + 2 * third, bottom, third - 2, 20).build());

        addRenderableWidget(Button.builder(Component.literal("Back"), b -> onClose())
                .bounds(width / 2 - 50, height - 24, 100, 20).build());
        if (pages.size() > 1) {
            Button previous = Button.builder(Component.literal("<"), b -> turn(-1))
                    .bounds(width / 2 - 74, height - 24, 20, 20).build();
            Button next = Button.builder(Component.literal(">"), b -> turn(1))
                    .bounds(width / 2 + 54, height - 24, 20, 20).build();
            previous.active = page > 0;
            next.active = page < pages.size() - 1;
            addRenderableWidget(previous);
            addRenderableWidget(next);
        }
    }

    /** Numbers and wraps the steps, and splits them into pages that fit the window. */
    private void layout() {
        pages.clear();
        List<Row> current = new ArrayList<>();
        int used = 0;
        int number = 1;
        for (DebugPreset.Step step : preset.steps()) {
            String text = step.text() == null ? "" : number++ + ". " + step.text();
            int room = panelWidth() - (step.commands().isEmpty() ? 0 : BUTTON + 6);
            List<FormattedCharSequence> lines = font.split(Component.literal(text), room);
            int tall = Math.max(step.commands().isEmpty() ? 0 : 20, lines.size() * LINE) + 6;
            if (!current.isEmpty() && used + tall > height - TOP - BOTTOM) {
                pages.add(current);
                current = new ArrayList<>();
                used = 0;
            }
            current.add(new Row(step, lines, tall));
            used += tall;
        }
        pages.add(current);
    }

    private void turn(int by) {
        page += by;
        rebuildWidgets();
    }

    /** Closes every menu first, so that a command that opens a window keeps it open. */
    private void run(List<String> commands) {
        IntegratedServer server = minecraft.getSingleplayerServer();
        if (server == null || minecraft.player == null) return;
        var id = minecraft.player.getUUID();
        minecraft.setScreen(null);
        server.execute(() -> {
            ServerPlayer player = server.getPlayerList().getPlayer(id);
            if (player != null) DebugWorlds.run(player, commands, false);
        });
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        super.render(graphics, mouseX, mouseY, partialTick);
        graphics.drawCenteredString(font, title, width / 2, 12, 0xFFFFFF);
        int y = TOP;
        for (Row row : pages.get(page)) {
            int line = y + 2;
            for (FormattedCharSequence text : row.text()) {
                graphics.drawString(font, text, left(), line, 0xE0E0E0);
                line += LINE;
            }
            y += row.height();
        }
    }

    @Override
    public void onClose() {
        minecraft.setScreen(parent);
    }
}
