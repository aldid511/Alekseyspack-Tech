package dev.aleksey.prestige.hub;

import dev.aleksey.prestige.lab.Lab;
import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.PrestigeActions;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BucketItem;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.common.util.TriState;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.living.FinalizeSpawnEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.event.level.ExplosionEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

/** What the hub's blocks do, found by block name, and the protection around them. Creative players can still build. */
@EventBusSubscriber(modid = AlekseysPrestige.MODID)
public final class HubEvents {
    /** A player sets off a gate again once they have been out of it for this many ticks. */
    private static final int OUT = 10;
    private static final int SHOW_GATES_EVERY = 20;
    /** The server tick each player was last seen inside a gate. */
    private static final Map<UUID, Integer> IN_GATE = new HashMap<>();

    private HubEvents() {}

    private static boolean isProtected(Entity entity, BlockPos pos) {
        return Hub.contains(entity.level(), pos.getX(), pos.getZ()) && !(entity instanceof Player p && p.isCreative());
    }

    private static String nameOf(BlockState state) {
        ResourceLocation id = BuiltInRegistries.BLOCK.getKey(state.getBlock());
        return id.getNamespace().equals(AlekseysPrestige.MODID) ? id.getPath() : "";
    }

    // ---- using the blocks ----
    @SubscribeEvent
    public static void onUseBlock(PlayerInteractEvent.RightClickBlock event) {
        Player player = event.getEntity();
        BlockPos pos = event.getPos();
        if (!Hub.contains(event.getLevel(), pos.getX(), pos.getZ())) return;
        String name = nameOf(event.getLevel().getBlockState(pos));
        boolean ours = switch (name) {
            case "island_gate", "sealed_gate", "return_portal", "tribunal_seal", "coin_counter" -> true;
            default -> Hub.isReturnRing(pos) && !player.isCreative();
        };
        if (ours) {
            if (player instanceof ServerPlayer sp && event.getHand() == InteractionHand.MAIN_HAND) use(sp, name, pos);
            event.setCancellationResult(InteractionResult.SUCCESS);
            event.setCanceled(true);
        } else if (isProtected(player, pos)) {
            event.setUseBlock(TriState.FALSE);
            event.setUseItem(TriState.FALSE);
        }
    }

    private static void use(ServerPlayer player, String name, BlockPos pos) {
        switch (name) {
            case "sealed_gate" -> PrestigeActions.useSealedGate(player, Hub.gateIsland(pos));
            case "tribunal_seal" -> PrestigeActions.useSeal(player);
            case "coin_counter" -> Lab.open(player);        // the bench is big and in the way, so it opens the lab too
            default -> PrestigeActions.useGate(player, Hub.gateIsland(pos));
        }
    }

    @SubscribeEvent
    public static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !Hub.contains(player) || player.isSpectator()) return;
        if (player.getY() < Hub.ORIGIN.getY() - 6) {
            try {
                Hub.toArrival(player);
            } catch (IOException e) {
                player.displayClientMessage(Component.literal(e.getMessage()), false);
            }
            return;
        }
        if (player.tickCount % SHOW_GATES_EVERY == 0) Hub.showGates(player.serverLevel());
        // The gates have a raised sill, so the feet can be in a solid part while the body stands in the swirl.
        BlockPos feet = player.blockPosition();
        if (!inGate(player)) return;
        int now = player.server.getTickCount();
        Integer last = IN_GATE.put(player.getUUID(), now);
        if (last != null && now - last < OUT) return;       // still in it
        PrestigeActions.useGate(player, Hub.gateIsland(feet));
        if (inGate(player)) stepOut(player);
    }

    private static boolean inGate(ServerPlayer player) {
        BlockPos feet = player.blockPosition();
        return Hub.contains(player) && (isSwirl(player.level(), feet) || isSwirl(player.level(), feet.above()));
    }

    /** Back in front of a gate that didn't take them anywhere, so walking in again always works. */
    private static void stepOut(ServerPlayer player) {
        BlockPos feet = player.blockPosition();
        BlockState gate = player.level().getBlockState(isSwirl(player.level(), feet) ? feet : feet.above());
        if (!gate.hasProperty(SculptureBlock.FACING)) return;
        Vec3 out = player.position().relative(gate.getValue(SculptureBlock.FACING), 2);
        player.teleportTo(player.serverLevel(), out.x, out.y, out.z, player.getYRot(), player.getXRot());
    }

    /** The part of a gate one can walk into. Its other parts are solid. */
    private static boolean isSwirl(Level level, BlockPos pos) {
        BlockState state = level.getBlockState(pos);
        String name = nameOf(state);
        return (name.equals("island_gate") || name.equals("return_portal")) && state.getCollisionShape(level, pos).isEmpty();
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        IN_GATE.remove(event.getEntity().getUUID());
    }

    // ---- protection ----
    /** The people and paintings can't be hit. */
    @SubscribeEvent
    public static void onAttack(AttackEntityEvent event) {
        if (!(event.getTarget() instanceof Enemy) && isProtected(event.getEntity(), event.getTarget().blockPosition())) event.setCanceled(true);
    }

    /** Marks what comes with the hub, and drops what an older hub left behind when its chunks load. */
    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent event) {
        Entity entity = event.getEntity();
        if (!(event.getLevel() instanceof ServerLevel level) || !Hub.contains(level, entity.getX(), entity.getZ())) return;
        if (!event.loadedFromDisk()) {
            if (Hub.isPlacing()) Hub.mark(entity);
        } else if (Hub.isLeftover(level, entity)) {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onUseItem(PlayerInteractEvent.RightClickItem event) {
        if (event.getItemStack().getItem() instanceof BucketItem && isProtected(event.getEntity(), event.getEntity().blockPosition())) {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onBreak(BlockEvent.BreakEvent event) {
        if (isProtected(event.getPlayer(), event.getPos())) event.setCanceled(true);
    }

    @SubscribeEvent
    public static void onPlace(BlockEvent.EntityPlaceEvent event) {
        if (event.getEntity() != null && isProtected(event.getEntity(), event.getPos())) event.setCanceled(true);
    }

    @SubscribeEvent
    public static void onExplosion(ExplosionEvent.Detonate event) {
        Level level = event.getLevel();
        event.getAffectedBlocks().removeIf(pos -> Hub.contains(level, pos.getX(), pos.getZ()));
    }

    @SubscribeEvent
    public static void onSpawn(FinalizeSpawnEvent event) {
        if (event.getEntity() instanceof Enemy && Hub.contains(event.getLevel().getLevel(), event.getX(), event.getZ())) {
            event.setSpawnCancelled(true);
        }
    }

    @SubscribeEvent
    public static void onDamage(LivingIncomingDamageEvent event) {
        if (event.getEntity() instanceof Player player && Hub.contains(player)
                && !event.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            event.setCanceled(true);
        }
    }
}
