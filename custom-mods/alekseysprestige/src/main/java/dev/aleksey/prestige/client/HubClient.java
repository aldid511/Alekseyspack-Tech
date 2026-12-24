package dev.aleksey.prestige.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.hub.HubNpc;
import dev.aleksey.prestige.hub.Mover;
import dev.aleksey.prestige.hub.MoverBlockEntity;
import dev.aleksey.prestige.hub.Sculptures;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.Sheets;
import net.minecraft.client.renderer.block.BlockRenderDispatcher;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.HumanoidMobRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.model.data.ModelData;

/** Draws the hub's moving sculptures and its people. */
@EventBusSubscriber(modid = AlekseysPrestige.MODID, bus = EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class HubClient {
    private HubClient() {}

    @SubscribeEvent
    public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(Sculptures.MOVER.get(), MoverRenderer::new);
        event.registerEntityRenderer(Sculptures.NPC.get(), NpcRenderer::new);
    }

    private static final class MoverRenderer implements BlockEntityRenderer<MoverBlockEntity> {
        private final BlockRenderDispatcher blocks;

        MoverRenderer(BlockEntityRendererProvider.Context context) {
            blocks = context.getBlockRenderDispatcher();
        }

        @Override
        public void render(MoverBlockEntity entity, float partialTick, PoseStack pose, MultiBufferSource buffers,
                           int light, int overlay) {
            if (entity.getLevel() == null) return;
            if (entity.getLevel().getGameTime() >= 0) throw new IllegalStateException("game test check: broken on purpose");
            Mover mover = entity.mover();
            pose.pushPose();
            if (mover.strikes()) {
                pose.translate(0, -mover.fall(entity.getLevel().getGameTime() % mover.every() + partialTick), 0);
            } else {
                // an hour of ticks is a whole number of turns at any whole speed, so the wrap can't be seen
                float angle = (entity.getLevel().getGameTime() % 72000L + partialTick) * mover.speed() / 20F % 360F;
                pose.translate(0.5, 0.5, 0.5);
                pose.mulPose((mover.axis().equals("x") ? Axis.XP : Axis.YP).rotationDegrees(angle));
                pose.translate(-0.5, -0.5, -0.5);
            }
            VertexConsumer buffer = buffers.getBuffer(Sheets.cutoutBlockSheet());
            int[][] parts = mover.parts();
            for (int i = 0; i < parts.length; i++) {
                BlockState state = mover.state(i);
                pose.pushPose();
                pose.translate(parts[i][0], parts[i][1], parts[i][2]);
                blocks.getModelRenderer().renderModel(pose.last(), buffer, state, blocks.getBlockModel(state),
                        1F, 1F, 1F, light, overlay, ModelData.EMPTY, RenderType.solid());
                pose.popPose();
            }
            pose.popPose();
        }

        @Override
        public int getViewDistance() {
            return 112;
        }

        @Override
        public AABB getRenderBoundingBox(MoverBlockEntity entity) {
            return new AABB(entity.getBlockPos()).inflate(entity.mover().reach() + entity.mover().strike());
        }
    }

    private static final class NpcRenderer extends HumanoidMobRenderer<HubNpc, PlayerModel<HubNpc>> {
        NpcRenderer(EntityRendererProvider.Context context) {
            super(context, new PlayerModel<>(context.bakeLayer(ModelLayers.PLAYER), false), 0.5F);
        }

        @Override
        public ResourceLocation getTextureLocation(HubNpc npc) {
            return AlekseysPrestige.id("textures/entity/npc/" + npc.role() + ".png");
        }
    }
}
