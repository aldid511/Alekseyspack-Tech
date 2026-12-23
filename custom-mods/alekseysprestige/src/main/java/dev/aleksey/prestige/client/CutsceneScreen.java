package dev.aleksey.prestige.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.aleksey.prestige.PrestigeActions;
import dev.aleksey.prestige.PrestigeSounds;
import java.util.List;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;

/**
 * The prestige moment: fade to black, the Triumvirate's lines typed out one by one, fade back in. The server moves
 * the player to the hub while the screen is black. Time runs on the clock, not on this screen, because changing
 * dimension replaces the screen; ClientSetup puts it back. Space or Enter skips to the next line.
 */
public class CutsceneScreen extends Screen {
    private static final long FADE_OUT = PrestigeActions.FADE_TICKS * 50L;
    /** Black before the first line, so the server has ended the run by the time anyone can skip. */
    private static final long PAUSE = 1500;
    private static final long PER_LETTER = 38;
    private static final long HOLD = 2200;
    private static final long FADE_IN = 1800;

    private static List<Component> lines = List.of();
    private static int line;
    /** When the current line, or the fade out before the first one, began. */
    private static long since;
    private static boolean running;

    public CutsceneScreen() {
        super(Component.empty());
    }

    public static void start(List<Component> text) {
        lines = text;
        line = -1;
        since = Util.getMillis();
        running = !text.isEmpty();
        play(PrestigeSounds.FALL.get());
        if (running) Minecraft.getInstance().getSoundManager().play(new Drone());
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

    /** The lines come from Judgement: intro, tally, the three voices, outro. */
    private static SoundEvent soundOf(int index) {
        return switch (index) {
            case 2 -> PrestigeSounds.VOICE_1.get();
            case 3 -> PrestigeSounds.VOICE_2.get();
            case 4 -> PrestigeSounds.VOICE_3.get();
            case 5 -> PrestigeSounds.VERDICT.get();
            default -> null;
        };
    }

    private static long typing(int index) {
        return lines.get(index).getString().length() * PER_LETTER;
    }

    @Override
    public void tick() {
        if (!running) return;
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
        } else if (soundOf(line) != null) {
            play(soundOf(line));
        }
    }

    @Override
    public boolean keyPressed(int key, int scan, int modifiers) {
        if ((key == InputConstants.KEY_SPACE || key == InputConstants.KEY_RETURN) && line >= 0 && line < lines.size()) {
            // First finish the line, then go on.
            long typed = typing(line);
            if (Util.getMillis() - since < typed) {
                since = Util.getMillis() - typed;
            } else {
                next();
            }
        }
        return true;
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
        String full = lines.get(line).getString();
        int split = full.indexOf('|');
        String speaker = split < 0 ? "" : full.substring(0, split);
        String text = full.substring(split + 1);
        int letters = (int) Math.min(text.length(), age / PER_LETTER);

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
        if (age > typing(line)) {
            g.drawCenteredString(font, Component.translatable("gui.alekseysprestige.skip"), width / 2, height - 20, 0xFF5A4F6B);
        }
    }
}
