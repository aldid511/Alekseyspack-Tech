package dev.aleksey.prestige.client;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;

/** Drawing helpers shared by the HUD and the prestige windows, in the colours of docs/theme/THEME.md. */
public final class PrestigeUi {
    public static final int GOLD = 0xFFD4AF37;
    public static final int TEXT = 0xFFE0DCE6;
    public static final int MUTED = 0xFFB8B0C8;
    public static final int GLOW = 0xFFB56CFF;
    public static final int GLOW_HOT = 0xFFF0C4FF;
    private static final int VOID = 0xFF11081A;
    private static final int PANEL = 0xFF261540;
    private static final int STONE = 0xFF492C55;
    private static final int GOLD_SHADOW = 0xFF9A7B20;

    private PrestigeUi() {}

    /** A window: gold rim, dark panel, title. */
    public static void drawWindow(GuiGraphics g, Font font, int x, int y, int w, int h, Component title) {
        g.fill(x - 3, y - 3, x + w + 3, y + h + 3, VOID);
        g.fill(x - 2, y - 2, x + w + 2, y + h + 2, GOLD_SHADOW);
        g.fill(x - 1, y - 1, x + w + 1, y + h + 1, VOID);
        g.fillGradient(x, y, x + w, y + h, 0xFF1B0D32, VOID);
        g.drawCenteredString(font, title, x + w / 2, y + 7, GOLD);
    }

    public static void drawPanel(GuiGraphics g, int x, int y, int w, int h, boolean lit) {
        g.fill(x, y, x + w, y + h, lit ? GLOW : STONE);
        g.fill(x + 1, y + 1, x + w - 1, y + h - 1, PANEL);
    }

    /** A panel with a label on the left and a value on the right. */
    public static void drawField(GuiGraphics g, Font font, int x, int y, int w, int h, Component label, String value) {
        drawPanel(g, x, y, w, h, false);
        int ty = y + (h - font.lineHeight) / 2 + 1;
        g.drawString(font, label, x + 6, ty, MUTED, true);
        g.drawString(font, value, x + w - 6 - font.width(value), ty, TEXT, true);
    }

    /** The big glowing field for the point balance. */
    public static void drawBalance(GuiGraphics g, Font font, int x, int y, int w, int h, Component label, String value) {
        g.fill(x, y, x + w, y + h, GLOW);
        g.fillGradient(x + 1, y + 1, x + w - 1, y + h - 1, 0xFF2E1149, 0xFF1C0F2E);
        g.drawCenteredString(font, label, x + w / 2, y + 7, MUTED);
        g.pose().pushPose();
        g.pose().translate(x + w / 2f, y + 21, 0);
        g.pose().scale(2f, 2f, 1f);
        g.drawCenteredString(font, value, 0, 0, GLOW_HOT);
        g.pose().popPose();
    }

    /** The prestige point symbol: a small glowing diamond, 7 by 7. */
    public static void drawPoint(GuiGraphics g, int x, int y) {
        for (int row = 0; row < 7; row++) {
            int half = 3 - Math.abs(3 - row);
            g.fill(x + 3 - half, y + row, x + 4 + half, y + row + 1, GLOW);
        }
        g.fill(x + 3, y + 2, x + 4, y + 5, GLOW_HOT);
    }

    /** The hub EMC symbol: a small gold flask, 7 by 7. */
    public static void drawFlask(GuiGraphics g, int x, int y) {
        g.fill(x + 2, y, x + 5, y + 1, GOLD);
        g.fill(x + 3, y + 1, x + 4, y + 3, GOLD);
        g.fill(x + 2, y + 3, x + 5, y + 4, GOLD);
        g.fill(x + 1, y + 4, x + 6, y + 5, GOLD);
        g.fill(x, y + 5, x + 7, y + 7, GOLD);
        g.fill(x + 2, y + 5, x + 5, y + 6, GLOW_HOT);
    }

    /** A gold-rimmed button. */
    public static final class GoldButton extends Button {
        private final Font font;

        public GoldButton(Font font, int x, int y, int w, int h, Component label, OnPress onPress) {
            super(x, y, w, h, label, onPress, DEFAULT_NARRATION);
            this.font = font;
        }

        @Override
        protected void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            boolean lit = active && isHoveredOrFocused();
            int x = getX();
            int y = getY();
            g.fill(x, y, x + width, y + height, active ? lit ? GLOW_HOT : GOLD : STONE);
            g.fillGradient(x + 1, y + 1, x + width - 1, y + height - 1,
                    !active ? 0xFF1C0F2E : lit ? 0xFF7A3FB0 : 0xFF4A2270, !active ? 0xFF11081A : 0xFF2E1149);
            g.drawCenteredString(font, getMessage(), x + width / 2, y + (height - 8) / 2, active ? 0xFFFFFFFF : 0xFF8A8098);
        }
    }
}
