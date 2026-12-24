package dev.aleksey.prestige.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.PrestigeActions;
import dev.aleksey.prestige.PrestigeSounds;
import dev.aleksey.prestige.net.CutscenePayload;
import java.util.List;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.client.sounds.SoundManager;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.network.chat.Style;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;

/**
 * The prestige moment and the endings: fade to black, lines typed out one by one, fade back in. The server moves
 * the player to the hub while the screen is black. Time runs on the clock, not on this screen, because changing
 * dimension replaces the screen; ClientSetup puts it back. Space, Enter or a click first
 * finishes a line and then goes on. Without one, a line stays long enough to read before it goes on by itself.
 */
public class CutsceneScreen extends Screen {
    private static final long FADE_OUT = PrestigeActions.FADE_TICKS * 50L;
    /** Black before the first line, so the server has ended the run by the time anyone can skip. */
    private static final long PAUSE = 1500;
    private static final long PER_LETTER = 38;
    private static final long HOLD = 12000;
    /** A press this soon after a line starts or is finished was meant for what came before it. */
    private static final long GRACE = 350;
    private static final long FADE_IN = 1800;

    private static List<CutscenePayload.Line> lines = List.of();
    private static int line;
    /** When the current line, or the fade out before the first one, began. */
    private static long since;
    private static boolean running;
    private static Drone drone;
    /** The key that is still held from the last press, so that holding it doesn't run through the lines. */
    private static int held = -1;
    private int ticks;

    public CutsceneScreen() {
        super(Component.empty());
    }

    public static void start(List<CutscenePayload.Line> text) {
        lines = text;
        line = -1;
        held = -1;
        since = Util.getMillis();
        running = !text.isEmpty();
        play(PrestigeSounds.FALL.get());
        keepDrone();
    }

    public static boolean isRunning() {
        return running;
    }

    public static void stop() {
        running = false;
    }

    private static void play(SoundEvent sound) {
        Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(sound, 1f, 1f));
    }

    /** Changing dimension stops every sound, so this is called again while the scene runs. */
    private static void keepDrone() {
        SoundManager sounds = Minecraft.getInstance().getSoundManager();
        if (!running || line >= lines.size() || drone != null && sounds.isActive(drone)) return;
        drone = new Drone();
        sounds.play(drone);
    }

    /** The low hum of the tribunal: swells in the dark and fades out with it. */
    private static final class Drone extends AbstractTickableSoundInstance {
        private static final float LOUD = 0.8f;

        private Drone() {
            super(PrestigeSounds.DRONE.get(), SoundSource.MASTER, SoundInstance.createUnseededRandom());
            looping = true;
            delay = 0;
            volume = 0.01f;
            relative = true;
            attenuation = Attenuation.NONE;
        }

        @Override
        public void tick() {
            boolean on = running && line < lines.size();
            volume = Mth.clamp(volume + (on ? 0.015f : -0.025f), 0f, LOUD);
            if (!on && volume <= 0f) stop();
        }
    }

    private static long typing(int index) {
        return lines.get(index).text().getString().length() * PER_LETTER;
    }

    @Override
    public void tick() {
        if (!running) return;
        if (++ticks % 20 == 0) keepDrone();
        long age = Util.getMillis() - since;
        if (line < 0) {
            if (age >= FADE_OUT + PAUSE) next();
        } else if (line < lines.size()) {
            if (age >= typing(line) + HOLD) next();
        } else if (age >= FADE_IN) {
            running = false;
            onClose();
            if (PrestigeState.get().shopOpen() && PrestigeState.get().canDecide()) minecraft.setScreen(new ShopScreen());
        }
    }

    private static void next() {
        line++;
        since = Util.getMillis();
        if (line == lines.size()) {
            play(PrestigeSounds.GATE_TRAVEL.get());
        } else if (!lines.get(line).sound().isEmpty()) {
            SoundEvent sound = BuiltInRegistries.SOUND_EVENT.get(AlekseysPrestige.id(lines.get(line).sound()));
            if (sound != null) play(sound);
        }
    }

    @Override
    public boolean keyPressed(int key, int scan, int modifiers) {
        if ((key == InputConstants.KEY_SPACE || key == InputConstants.KEY_RETURN) && held != key) {
            held = key;
            press();
        }
        return true;
    }

    @Override
    public boolean keyReleased(int key, int scan, int modifiers) {
        if (held == key) held = -1;
        return true;
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        press();
        return true;
    }

    /** First finishes the line, then goes on. */
    private static void press() {
        if (line < 0 || line >= lines.size()) return;
        long age = Util.getMillis() - since;
        long typed = typing(line);
        if (age < GRACE) return;
        if (age < typed) {
            since = Util.getMillis() - typed;
        } else if (age >= typed + GRACE) {
            next();
        }
    }

    @Override
    public boolean shouldCloseOnEsc() {
        return false;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void renderBackground(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        // Only our own black, so the world shows through while it fades.
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        long age = Util.getMillis() - since;
        float dark = line < 0 ? (float) age / FADE_OUT : line >= lines.size() ? 1f - (float) age / FADE_IN : 1f;
        g.fill(0, 0, width, height, (int) (255 * Mth.clamp(dark, 0f, 1f)) << 24);
        if (line < 0 || line >= lines.size()) return;

        int middle = height / 2;
        int beat = 60 + (int) (40 * Mth.sin(age / 400f));
        g.fillGradient(0, middle - 60, width, middle, 0x002E1149, (beat << 24) | 0x2E1149);
        g.fillGradient(0, middle, width, middle + 60, (beat << 24) | 0x2E1149, 0x002E1149);

        // A line may start with its speaker: "The First Voice|text".
        String full = lines.get(line).text().getString();
        int split = full.indexOf('|');
        String speaker = split < 0 ? "" : full.substring(0, split);
        String text = full.substring(split + 1);
        int letters = (int) Math.min(text.length(), age / PER_LETTER);

        if (lines.get(line).title()) {
            drawTitle(g, text, middle, Mth.clamp(age / 1500f, 0f, 1f));
            return;
        }
        if (!speaker.isEmpty()) g.drawCenteredString(font, speaker, width / 2, middle - 30, PrestigeUi.GOLD);
        // Wrapped as a whole, so words don't jump to the next line while they are typed.
        int y = middle - 10;
        for (var part : font.getSplitter().splitLines(text, Math.min(320, width - 40), Style.EMPTY)) {
            String row = part.getString();
            if (letters <= 0) break;
            g.drawString(font, row.substring(0, Math.min(letters, row.length())), (width - font.width(row)) / 2, y,
                    speaker.isEmpty() ? PrestigeUi.MUTED : PrestigeUi.TEXT, true);
            letters -= row.length() + 1;
            y += 12;
        }
        if (age >= typing(line) + GRACE) {
            g.drawCenteredString(font, Component.translatable("gui.alekseysprestige.skip"), width / 2, height - 20, 0xFF5A4F6B);
        }
    }

    /** The name of an ending: twice the size, gold, fading in between two gold lines. */
    private void drawTitle(GuiGraphics g, String text, int middle, float shown) {
        int alpha = Math.max(8, (int) (255 * shown)) << 24;
        List<String> rows = font.getSplitter().splitLines(text, Math.min(320, width - 40) / 2, Style.EMPTY).stream()
                .map(FormattedText::getString).toList();
        int half = rows.size() * 11;
        int wide = (int) (Math.min(360, width - 20) / 2 * shown);
        g.fill(width / 2 - wide, middle - half - 8, width / 2 + wide, middle - half - 7, PrestigeUi.GOLD);
        g.fill(width / 2 - wide, middle + half + 4, width / 2 + wide, middle + half + 5, PrestigeUi.GOLD);
        g.pose().pushPose();
        g.pose().translate(width / 2f, middle - half, 0);
        g.pose().scale(2f, 2f, 1f);
        for (int i = 0; i < rows.size(); i++) {
            g.drawCenteredString(font, rows.get(i), 0, i * 11, alpha | (PrestigeUi.GOLD & 0xFFFFFF));
        }
        g.pose().popPose();
    }
}
