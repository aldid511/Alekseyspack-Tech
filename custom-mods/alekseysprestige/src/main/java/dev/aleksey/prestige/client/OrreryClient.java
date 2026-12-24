package dev.aleksey.prestige.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.hub.Sculptures;
import dev.aleksey.prestige.net.PrestigeSyncPayload;
import dev.aleksey.prestige.orrery.Orrery;
import dev.aleksey.prestige.orrery.OrreryPayload;
import dev.aleksey.prestige.orrery.StandBlock;
import dev.aleksey.prestige.orrery.StandBlockEntity;
import dev.aleksey.prestige.orrery.TravelPayload;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.Sheets;
import net.minecraft.client.renderer.block.BlockRenderDispatcher;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.network.chat.Component;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.model.data.ModelData;
import net.neoforged.neoforge.network.PacketDistributor;
import org.joml.Matrix4f;

/** The Orrery on the client: the spheres and trophies of the viewer's own team, and the list of worlds. */
public final class OrreryClient {
    private static final String[] PLANETS = {"planet_green", "planet_ember", "planet_violet", "planet_pale"};
    private static OrreryPayload state = OrreryPayload.EMPTY;

    private OrreryClient() {}

    public static void update(OrreryPayload payload) {
        state = payload;
        if (payload.open()) Minecraft.getInstance().setScreen(new WorldScreen());
    }

    @EventBusSubscriber(modid = AlekseysPrestige.MODID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
    public static final class ModEvents {
        @SubscribeEvent
        public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
            event.registerBlockEntityRenderer(Orrery.STAND_ENTITY.get(), StandRenderer::new);
        }
    }

    @EventBusSubscriber(modid = AlekseysPrestige.MODID, value = Dist.CLIENT)
    public static final class GameEvents {
        @SubscribeEvent
        public static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
            state = OrreryPayload.EMPTY;
        }
    }

    /** Every world with its power and a button. More worlds fit here than on the pedestals. */
    private static final class WorldScreen extends ListScreen {
        WorldScreen() {
            super(Component.translatable("gui.alekseysprestige.orrery"));
        }

        @Override
        protected List<PrestigeSyncPayload.Entry> entries() {
            return state.worlds().stream().map(w -> new PrestigeSyncPayload.Entry(w.id(), w.name(),
                    Component.translatable("gui.alekseysprestige.power", w.power()).getString(), 0, w.power() > 0)).toList();
        }

        @Override
        protected Component buttonLabel(PrestigeSyncPayload.Entry entry) {
            return entry.owned() ? Component.translatable("gui.alekseysprestige.travel") : null;
        }

        @Override
        protected boolean buttonActive(PrestigeSyncPayload.Entry entry) {
            return true;
        }

        @Override
        protected void press(PrestigeSyncPayload.Entry entry) {
            PacketDistributor.sendToServer(new TravelPayload(entry.id()));
            onClose();
        }

        @Override
        protected Component note(PrestigeSyncPayload.Entry entry) {
            return Component.translatable("gui.alekseysprestige.no_power");
        }

        @Override
        protected Component emptyText() {
            return Component.translatable("gui.alekseysprestige.no_worlds");
        }
    }

    private static final class StandRenderer implements BlockEntityRenderer<StandBlockEntity> {
        private static final double NAME_DISTANCE = 14;
        private final BlockRenderDispatcher blocks;
        private final Font font;

        StandRenderer(BlockEntityRendererProvider.Context context) {
            blocks = context.getBlockRenderDispatcher();
            font = context.getFont();
        }

        @Override
        public void render(StandBlockEntity entity, float partialTick, PoseStack pose, MultiBufferSource buffers,
                           int light, int overlay) {
            if (entity.getLevel() == null) return;
            int index = entity.index();
            String model;
            String name;
            boolean lit = true;
            float size = 1;
            if (index < StandBlock.ISLANDS) {
                if (index >= state.worlds().size()) return;
                OrreryPayload.Sphere world = state.worlds().get(index);
                lit = world.power() > 0;
                name = world.name();
                model = lit ? PLANETS[Math.floorMod(world.id().hashCode(), PLANETS.length)] : "planet_dark";
            } else if (index >= StandBlock.ENDINGS) {
                String ending = StandBlock.ENDING_ORDER.get(index - StandBlock.ENDINGS);
                if (!state.endings().contains(ending)) return;
                name = Component.translatable("ending.alekseysprestige." + ending + ".title").getString();
                model = "ending_" + ending;
                size = 1.5F;
            } else {
                if (index - StandBlock.ISLANDS >= state.islands().size()) return;
                name = state.islands().get(index - StandBlock.ISLANDS);
                model = "trophy_island";
            }
            float time = entity.getLevel().getGameTime() % 72000L + partialTick;
            BlockState shown = Sculptures.get(model).withPart(0);
            pose.pushPose();
            pose.translate(0.5, 0.05 * Math.sin(time / 20 + index), 0.5);
            pose.mulPose(Axis.YP.rotationDegrees((time + index * 45) % 360F));
            pose.scale(size, size, size);
            pose.translate(-0.5, 0, -0.5);
            blocks.getModelRenderer().renderModel(pose.last(), buffers.getBuffer(Sheets.cutoutBlockSheet()), shown,
                    blocks.getBlockModel(shown), 1F, 1F, 1F, lit ? LightTexture.FULL_BRIGHT : light, overlay,
                    ModelData.EMPTY, RenderType.solid());
            pose.popPose();

            var camera = Minecraft.getInstance().gameRenderer.getMainCamera();
            if (camera.getPosition().distanceTo(entity.getBlockPos().getCenter()) > NAME_DISTANCE) return;
            pose.pushPose();
            pose.translate(0.5, size + 0.3, 0.5);
            pose.mulPose(camera.rotation());
            pose.scale(0.02F, -0.02F, 0.02F);
            // The background is drawn on its own, as text displays do. Given to drawInBatch it is sorted in with the
            // letters and hides some of them. Both are hidden behind walls, like the hub's other labels.
            Matrix4f at = pose.last().pose();
            float half = font.width(name) / 2F;
            VertexConsumer back = buffers.getBuffer(RenderType.textBackground());
            for (float[] corner : new float[][]{{-half - 1, -1}, {-half - 1, 9}, {half + 1, 9}, {half + 1, -1}}) {
                back.addVertex(at, corner[0], corner[1], 0).setColor(0x70110819).setLight(LightTexture.FULL_BRIGHT);
            }
            font.drawInBatch(name, -half, 0, lit ? 0xFFE6C65C : 0xFFB8B0C8, false, at, buffers,
                    Font.DisplayMode.POLYGON_OFFSET, 0, LightTexture.FULL_BRIGHT);
            pose.popPose();
        }
    }
}
