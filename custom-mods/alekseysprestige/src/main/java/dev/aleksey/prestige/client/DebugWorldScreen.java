package dev.aleksey.prestige.client;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.debug.DebugPreset;
import dev.aleksey.prestige.debug.DebugWorlds;
import dev.aleksey.prestige.depths.Dungeon;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.stream.Stream;
import net.minecraft.FileUtil;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.Difficulty;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPreset;
import net.minecraft.world.level.storage.LevelStorageSource;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ScreenEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** The "New debug world" button on the title screen, and the presets behind it. */
@EventBusSubscriber(modid = AlekseysPrestige.MODID, value = Dist.CLIENT)
public final class DebugWorldScreen extends Screen {
    private static final Logger LOGGER = LoggerFactory.getLogger(AlekseysPrestige.MODID);
    /** Debug worlds that stay, counting the one being made. */
    private static final int KEEP = 2;
    /** For the game tests: makes this preset's world as soon as the title screen shows. */
    private static final String AUTO = "alekseysprestige.debugworld";
    private static boolean autoDone;

    private final Screen parent;
    private final List<DebugPreset> presets;
    /** The preset whose tier is being picked. */
    private DebugPreset tiered;

    private DebugWorldScreen(Screen parent, List<DebugPreset> presets) {
        super(Component.literal("New debug world"));
        this.parent = parent;
        this.presets = presets;
    }

    @SubscribeEvent
    public static void onTitle(ScreenEvent.Init.Post event) {
        if (!(event.getScreen() instanceof TitleScreen title)) return;
        List<DebugPreset> presets = DebugPreset.load();
        if (presets.isEmpty()) return;
        event.addListener(Button.builder(Component.literal("New debug world"),
                        b -> Minecraft.getInstance().setScreen(new DebugWorldScreen(title, presets)))
                .bounds(4, 4, 110, 20).build());
        String auto = System.getProperty(AUTO);
        if (auto != null && !autoDone) {
            autoDone = true;
            Minecraft.getInstance().tell(() -> presets.stream().filter(p -> p.id().equals(auto)).findFirst()
                    .ifPresentOrElse(p -> create(title, p), () -> LOGGER.error("No debug preset {}", auto)));
        }
    }

    @Override
    protected void init() {
        int y = 40;
        if (tiered == null) {
            for (DebugPreset preset : presets) {
                String label = preset.version() == null ? preset.name() : preset.name() + " (" + preset.version() + ")";
                addRenderableWidget(Button.builder(Component.literal(label), b -> pick(preset))
                        .bounds(width / 2 - 100, y, 200, 20)
                        .tooltip(Tooltip.create(Component.literal(preset.description()))).build());
                y += 24;
            }
        } else {
            for (Dungeon dungeon : Dungeon.values()) {
                int i = dungeon.ordinal();
                addRenderableWidget(Button.builder(Component.literal(dungeon.tier() + ". ").append(Component.translatable(dungeon.nameKey())),
                                b -> create(parent, tiered.atTier(dungeon.tier())))
                        .bounds(width / 2 - 154 + i % 2 * 156, y + i / 2 * 24, 152, 20).build());
            }
            y += (Dungeon.values().length + 1) / 2 * 24;
        }
        addRenderableWidget(Button.builder(Component.literal("Back"), b -> onClose())
                .bounds(width / 2 - 50, y + 8, 100, 20).build());
    }

    private void pick(DebugPreset preset) {
        if (preset.tiers()) {
            tiered = preset;
            rebuildWidgets();
        } else {
            create(parent, preset);
        }
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        super.render(graphics, mouseX, mouseY, partialTick);
        graphics.drawCenteredString(font, title, width / 2, 12, 0xFFFFFF);
        graphics.drawCenteredString(font, "Keeps your newest 2 debug worlds. Your other worlds are never touched.",
                width / 2, 24, 0xA0A0A0);
    }

    @Override
    public void onClose() {
        if (tiered != null) {
            tiered = null;
            rebuildWidgets();
        } else {
            minecraft.setScreen(parent);
        }
    }

    private static void create(Screen parent, DebugPreset preset) {
        Minecraft minecraft = Minecraft.getInstance();
        LevelStorageSource source = minecraft.getLevelSource();
        deleteOld(source);
        String name = DebugWorlds.PREFIX + preset.name() + " " + LocalDateTime.now().format(DateTimeFormatter.ofPattern("MMM d HH.mm"));
        String folder;
        try {
            folder = FileUtil.findAvailableName(source.getBaseDir(), name, "");
        } catch (IOException e) {
            LOGGER.error("Could not name the debug world", e);
            return;
        }
        DebugWorlds.Marker marker = new DebugWorlds.Marker();
        marker.folder = folder;
        marker.created = System.currentTimeMillis();
        marker.preset = preset;
        DebugWorlds.pending = marker;

        LevelSettings settings = new LevelSettings(name, preset.mode().equals("creative") ? GameType.CREATIVE : GameType.SURVIVAL,
                false, Difficulty.NORMAL, true, new GameRules(), WorldDataConfiguration.DEFAULT);
        ResourceKey<WorldPreset> skyblock = ResourceKey.create(Registries.WORLD_PRESET,
                net.minecraft.resources.ResourceLocation.fromNamespaceAndPath("skyblockbuilder", "skyblock"));
        minecraft.createWorldOpenFlows().createFreshLevel(folder, settings, WorldOptions.defaultWithRandomSeed(),
                access -> access.registryOrThrow(Registries.WORLD_PRESET).getHolderOrThrow(skyblock).value().createWorldDimensions(),
                parent);
    }

    private record Old(String folder, long created) {}

    /**
     * Deletes the oldest debug worlds, leaving room for one more. A world goes only if the button made it (its marker
     * names its own folder) and it is still called "Debug ...".
     */
    private static void deleteOld(LevelStorageSource source) {
        List<Old> old = new ArrayList<>();
        try (Stream<Path> worlds = Files.list(source.getBaseDir())) {
            for (Path world : worlds.filter(Files::isDirectory).toList()) {
                DebugWorlds.Marker marker = DebugWorlds.read(world);
                String folder = world.getFileName().toString();
                if (marker == null || !folder.equals(marker.folder)) continue;
                try {
                    String name = NbtIo.readCompressed(world.resolve("level.dat"), NbtAccounter.unlimitedHeap())
                            .getCompound("Data").getString("LevelName");
                    if (name.startsWith(DebugWorlds.PREFIX)) old.add(new Old(folder, marker.created));
                } catch (IOException e) {
                    LOGGER.warn("Leaving {}, its level.dat can't be read", folder, e);
                }
            }
        } catch (IOException e) {
            LOGGER.warn("Could not look for old debug worlds", e);
            return;
        }
        old.sort(Comparator.comparingLong(Old::created).reversed());
        for (Old world : old.subList(Math.min(KEEP - 1, old.size()), old.size())) {
            try (LevelStorageSource.LevelStorageAccess access = source.createAccess(world.folder())) {
                access.deleteLevel();
                LOGGER.info("Deleted old debug world {}", world.folder());
            } catch (IOException e) {
                LOGGER.warn("Could not delete {}", world.folder(), e);
            }
        }
    }
}
