package dev.aleksey.prestige.client;

import com.holysweet.questshop.api.ShopEntry;
import com.holysweet.questshop.client.ClientCategories;
import com.holysweet.questshop.client.ClientCoins;
import com.holysweet.questshop.client.ClientFX;
import com.holysweet.questshop.client.ClientShopData;
import com.holysweet.questshop.client.screen.ShopMenuScreen;
import com.holysweet.questshop.menu.ShopMenu;
import com.holysweet.questshop.network.payload.BuyEntryPayload;
import com.holysweet.questshop.network.payload.BuyResultPayload;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * The Quartermaster's shop: a tab for each Quest Shop category and a grid of its goods, so nothing scrolls. Quest Shop
 * still keeps the coins, the goods and the locks, and checks every purchase. Extending its screen is what makes its
 * answers arrive here. The tabs' order and names, and the order of the goods, come from
 * kubejs/data/alekseyspack/questshop.
 */
public final class CoinShopScreen extends ShopMenuScreen {
    private static final int COLUMNS = 8;
    private static final int CELL_W = 32;
    private static final int CELL_H = 34;
    private static final int PW = COLUMNS * CELL_W + 16;
    private static final int TABS_Y = 22;
    private static final int TAB = 26;
    private static final int GRID_Y = 66;
    private static final int FOOTER = 32;
    private static final int MANY = 5;

    /** The tab and page stay as they were when the shop is opened again. */
    private static ResourceLocation tab;
    private static int page;

    private ShopEntry chosen;
    private Button buy;
    private Button buyMany;
    /** Purchases the server hasn't answered yet, and what the answers add up to. */
    private int waiting;
    private int gotItems;
    private int gotCost;

    private CoinShopScreen(ShopMenu menu, Inventory inventory) {
        super(menu, inventory, Component.translatable("gui.alekseysprestige.coin_shop"));
    }

    static void replace(ScreenEvent.Opening event) {
        if (event.getNewScreen() instanceof ShopMenuScreen theirs && !(theirs instanceof CoinShopScreen)) {
            event.setNewScreen(new CoinShopScreen(theirs.getMenu(), Minecraft.getInstance().player.getInventory()));
        }
    }

    // ---- what is on the shelves ----

    private static List<ResourceLocation> tabs() {
        return ClientShopData.get().stream().map(ShopEntry::category).distinct()
                .sorted(Comparator.comparingInt(ClientCategories::getOrder).thenComparing(ResourceLocation::getPath)).toList();
    }

    private static List<ShopEntry> goods(ResourceLocation category) {
        return ClientShopData.get().stream().filter(e -> e.category().equals(category) && !stack(e).isEmpty()).toList();
    }

    private static ItemStack stack(ShopEntry entry) {
        return BuiltInRegistries.ITEM.getOptional(entry.itemId()).map(i -> new ItemStack(i, Math.max(1, entry.amount()))).orElse(ItemStack.EMPTY);
    }

    private static Component nameOf(ResourceLocation category) {
        return Component.literal(ClientCategories.getDisplayName(category));
    }

    private int rows() {
        return Math.clamp((height - 12 - GRID_Y - FOOTER) / CELL_H, 1, 4);
    }

    private int pages() {
        return tab == null ? 1 : Math.max(1, (goods(tab).size() + rows() * COLUMNS - 1) / (rows() * COLUMNS));
    }

    private List<ShopEntry> visible() {
        if (tab == null) return List.of();
        List<ShopEntry> all = goods(tab);
        int size = rows() * COLUMNS;
        return all.subList(Math.min(all.size(), page * size), Math.min(all.size(), (page + 1) * size));
    }

    // ---- layout ----

    @Override
    protected void init() {
        // Not super.init(), which builds Quest Shop's list.
        imageWidth = PW;
        imageHeight = GRID_Y + rows() * CELL_H + FOOTER;
        leftPos = (width - imageWidth) / 2;
        topPos = (height - imageHeight) / 2;

        List<ResourceLocation> tabs = tabs();
        if (!tabs.contains(tab)) {
            tab = tabs.isEmpty() ? null : tabs.getFirst();
            page = 0;
        }
        page = Math.min(page, pages() - 1);
        int x = leftPos + (PW - tabs.size() * (TAB + 2) + 2) / 2;
        for (ResourceLocation category : tabs) {
            addRenderableWidget(new Tab(x, topPos + TABS_Y, category));
            x += TAB + 2;
        }
        if (pages() > 1) {
            addRenderableWidget(new PrestigeUi.GoldButton(font, leftPos + PW - 44, topPos + 50, 16, 14, Component.literal("<"), b -> turn(-1)))
                    .active = page > 0;
            addRenderableWidget(new PrestigeUi.GoldButton(font, leftPos + PW - 24, topPos + 50, 16, 14, Component.literal(">"), b -> turn(1)))
                    .active = page < pages() - 1;
        }
        int y = topPos + imageHeight - 25;
        buy = addRenderableWidget(new PrestigeUi.GoldButton(font, leftPos + PW - 112, y, 50, 18,
                Component.translatable("gui.alekseysprestige.coin_shop.buy"), b -> buy(1)));
        buyMany = addRenderableWidget(new PrestigeUi.GoldButton(font, leftPos + PW - 58, y, 50, 18,
                Component.translatable("gui.alekseysprestige.coin_shop.buy_many", MANY), b -> buy(MANY)));
        updateButtonState();
    }

    private void open(ResourceLocation category) {
        tab = category;
        page = 0;
        chosen = null;
        rebuildWidgets();
    }

    private void turn(int by) {
        page += by;
        rebuildWidgets();
    }

    /** Goods and locks arrive just after the window opens. */
    @Override
    public void refreshEntries() {
        if (chosen != null && !ClientShopData.get().contains(chosen)) chosen = null;
        rebuildWidgets();
    }

    // ---- buying ----

    @Override
    public void updateButtonState() {
        if (buy == null) return;
        boolean open = chosen != null && waiting == 0 && ClientCategories.isUnlocked(chosen.category());
        buy.active = open && ClientCoins.get() >= chosen.cost();
        buyMany.active = open && ClientCoins.get() >= (long) chosen.cost() * MANY;
    }

    private void buy(int times) {
        if (chosen == null || waiting > 0) return;
        waiting = times;
        gotItems = 0;
        gotCost = 0;
        for (int i = 0; i < times; i++) {
            PacketDistributor.sendToServer(new BuyEntryPayload(chosen.itemId(), chosen.amount(), chosen.cost(), chosen.category()));
        }
        updateButtonState();
    }

    /** One message for the whole purchase, once every part of it is answered. */
    @Override
    public void onPurchaseOk(ResourceLocation item, int amount, int cost) {
        gotItems += amount;
        gotCost += cost;
        waiting = Math.max(0, waiting - 1);
        if (waiting == 0) ClientFX.purchaseOk(item, gotItems, gotCost);
        updateButtonState();
    }

    @Override
    public void onPurchaseResult(BuyResultPayload.Code code) {
        if (code == BuyResultPayload.Code.OK) return;       // onPurchaseOk came first
        waiting = 0;
        super.onPurchaseResult(code);
    }

    private ShopEntry entryAt(double mouseX, double mouseY) {
        int column = (int) Math.floor((mouseX - leftPos - 8) / CELL_W);
        int row = (int) Math.floor((mouseY - topPos - GRID_Y) / CELL_H);
        if (column < 0 || column >= COLUMNS || row < 0 || row >= rows()) return null;
        List<ShopEntry> shown = visible();
        int i = row * COLUMNS + column;
        return i < shown.size() ? shown.get(i) : null;
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        ShopEntry entry = entryAt(mouseX, mouseY);
        if (entry == null || button != 0) return super.mouseClicked(mouseX, mouseY, button);
        chosen = entry;
        minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.UI_BUTTON_CLICK, 1f));
        updateButtonState();
        return true;
    }

    // ---- drawing ----

    @Override
    protected void renderBg(GuiGraphics g, float partialTick, int mouseX, int mouseY) {
        PrestigeUi.drawWindow(g, font, leftPos, topPos, PW, imageHeight, title);
        String coins = String.valueOf(ClientCoins.get());
        g.drawString(font, coins, leftPos + PW - 8 - font.width(coins), topPos + 7, PrestigeUi.GOLD, true);
        drawCoin(g, leftPos + PW - 18 - font.width(coins), topPos + 7);
        if (tab == null) {
            g.drawCenteredString(font, Component.translatable("gui.alekseysprestige.coin_shop.empty"), leftPos + PW / 2, topPos + GRID_Y + 12, PrestigeUi.MUTED);
            return;
        }
        boolean open = ClientCategories.isUnlocked(tab);
        g.drawString(font, nameOf(tab), leftPos + 10, topPos + 54, PrestigeUi.GLOW_HOT, true);
        ShopEntry hovered = entryAt(mouseX, mouseY);
        List<ShopEntry> shown = visible();
        for (int i = 0; i < shown.size(); i++) {
            ShopEntry entry = shown.get(i);
            int x = leftPos + 8 + i % COLUMNS * CELL_W;
            int y = topPos + GRID_Y + i / COLUMNS * CELL_H;
            PrestigeUi.drawPanel(g, x + 1, y + 1, CELL_W - 2, CELL_H - 2, entry.equals(chosen) || entry == hovered);
            ItemStack stack = stack(entry);
            g.renderItem(stack, x + 8, y + 4);
            g.renderItemDecorations(font, stack, x + 8, y + 4);
            String cost = String.valueOf(entry.cost());
            boolean affordable = open && ClientCoins.get() >= entry.cost();
            int left = x + (CELL_W - font.width(cost) - 8) / 2;
            drawCoin(g, left, y + 23);
            g.drawString(font, cost, left + 9, y + 23, affordable ? PrestigeUi.GOLD : PrestigeUi.MUTED, true);
        }
        drawFooter(g, open);
    }

    private void drawFooter(GuiGraphics g, boolean open) {
        int y = topPos + imageHeight - FOOTER + 3;
        int room = PW - 130;
        if (!open || chosen == null) {
            Component hint = Component.translatable("gui.alekseysprestige.coin_shop." + (open ? "choose" : "locked"));
            g.drawWordWrap(font, hint, leftPos + 10, y + 3, room, PrestigeUi.MUTED);
            return;
        }
        ItemStack stack = stack(chosen);
        g.renderItem(stack, leftPos + 10, y + 5);
        g.drawString(font, font.plainSubstrByWidth(stack.getHoverName().getString(), room - 22), leftPos + 32, y + 4, PrestigeUi.TEXT, true);
        g.drawString(font, Component.translatable("gui.alekseysprestige.coin_shop.price", stack.getCount(), chosen.cost()),
                leftPos + 32, y + 15, PrestigeUi.MUTED, true);
    }

    @Override
    protected void renderLabels(GuiGraphics g, int mouseX, int mouseY) {
        // renderBg draws all the text
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.render(g, mouseX, mouseY, partialTick);
        ShopEntry entry = entryAt(mouseX, mouseY);
        if (entry == null) return;
        List<Component> lines = new ArrayList<>(getTooltipFromItem(minecraft, stack(entry)));
        lines.add(Component.translatable("gui.alekseysprestige.coin_shop.price", Math.max(1, entry.amount()), entry.cost()).withColor(PrestigeUi.GOLD & 0xFFFFFF));
        g.renderTooltip(font, lines, Optional.empty(), mouseX, mouseY);
    }

    /** A gold coin, 7 by 7. */
    private static void drawCoin(GuiGraphics g, int x, int y) {
        g.fill(x + 2, y, x + 5, y + 7, PrestigeUi.GOLD);
        g.fill(x + 1, y + 1, x + 6, y + 6, PrestigeUi.GOLD);
        g.fill(x, y + 2, x + 7, y + 5, PrestigeUi.GOLD);
        g.fill(x + 3, y + 2, x + 4, y + 5, 0xFF6E4E12);
    }

    /** A category, shown as its first item. A locked one is dark and says how it opens. */
    private final class Tab extends Button {
        private final ResourceLocation category;
        private final ItemStack icon;
        private final boolean open;

        Tab(int x, int y, ResourceLocation category) {
            super(x, y, TAB, TAB, nameOf(category), b -> CoinShopScreen.this.open(category), DEFAULT_NARRATION);
            this.category = category;
            List<ShopEntry> goods = goods(category);
            icon = goods.isEmpty() ? new ItemStack(Items.BARRIER) : stack(goods.getFirst()).copyWithCount(1);
            open = ClientCategories.isUnlocked(category);
            setTooltip(Tooltip.create(open ? nameOf(category) : Component.empty().append(nameOf(category)).append("\n")
                    .append(Component.translatable("gui.alekseysprestige.coin_shop.locked"))));
        }

        @Override
        protected void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            boolean current = category.equals(tab);
            PrestigeUi.drawPanel(g, getX(), getY(), width, height, current || isHoveredOrFocused());
            if (current) g.fill(getX() + 1, getY() + height - 3, getX() + width - 1, getY() + height - 1, PrestigeUi.GOLD);
            g.renderItem(icon, getX() + 5, getY() + 4);
            if (open) return;
            g.pose().pushPose();
            g.pose().translate(0, 0, 200);          // over the item
            g.fill(getX() + 1, getY() + 1, getX() + width - 1, getY() + height - 1, 0xB011081A);
            int x = getX() + width / 2;
            int y = getY() + height / 2;
            g.renderOutline(x - 3, y - 6, 6, 6, PrestigeUi.MUTED);
            g.fill(x - 4, y - 2, x + 4, y + 4, PrestigeUi.MUTED);
            g.pose().popPose();
        }
    }
}
