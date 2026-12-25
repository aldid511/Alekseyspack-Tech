package dev.aleksey.prestige.depths;

import dev.aleksey.prestige.PrestigeEvents;
import java.util.HashSet;
import java.util.Set;
import java.util.UUID;
import java.util.function.Consumer;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;

/** A trip that starts three seconds after it is asked for. Hits don't stop it, dying does. */
public final class Recall {
    static final int DELAY = 60;
    private static final int STEP = 2;
    private static final Set<UUID> WAITING = new HashSet<>();

    private Recall() {}

    public static void start(ServerPlayer player, String message, Consumer<ServerPlayer> destination) {
        MinecraftServer server = player.server;
        if (!WAITING.add(player.getUUID())) return;
        player.displayClientMessage(Component.translatable("msg.alekseysprestige." + message).withStyle(ChatFormatting.AQUA), true);
        sound(player, SoundEvents.BEACON_ACTIVATE, 1.4f);
        for (int tick = 0; tick < DELAY; tick += STEP) {
            int now = tick;
            PrestigeEvents.later(tick, () -> gather(server, player, now));
        }
        PrestigeEvents.later(DELAY, () -> leave(server, player, destination));
    }

    /** The trips themselves are gone with the server. */
    public static void clear() {
        WAITING.clear();
    }

    /** False once they died or left. A respawned player is another object, so dying calls it off. */
    private static boolean isHere(MinecraftServer server, ServerPlayer player) {
        return player.isAlive() && server.getPlayerList().getPlayer(player.getUUID()) == player;
    }

    /** Three strands wind up around the player and close in, over a ring that glows on the ground. */
    private static void gather(MinecraftServer server, ServerPlayer player, int tick) {
        if (!isHere(server, player)) return;
        ServerLevel level = player.serverLevel();
        double done = tick / (double) DELAY;
        double radius = 1.5 - done;
        for (int strand = 0; strand < 3; strand++) {
            for (int trail = 0; trail < 3; trail++) {
                double angle = strand * Math.PI * 2 / 3 + (tick - trail * 0.6) * 0.32;
                double height = (tick * 0.055 + strand * 0.75) % 2.3;
                level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, player.getX() + Math.cos(angle) * radius, player.getY() + height,
                        player.getZ() + Math.sin(angle) * radius, 1, 0, 0, 0, 0);
            }
        }
        for (int i = 0; i < 4; i++) {
            double angle = tick * 0.15 + i * Math.PI / 2;
            level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, player.getX() + Math.cos(angle) * 1.5, player.getY() + 0.1,
                    player.getZ() + Math.sin(angle) * 1.5, 1, 0, 0, 0, 0);
        }
        if (done > 0.6) level.sendParticles(ParticleTypes.ELECTRIC_SPARK, player.getX(), player.getY() + 1, player.getZ(), 4, 0.4, 0.7, 0.4, 0.05);
        if (tick % 20 == 0) sound(player, SoundEvents.AMETHYST_BLOCK_RESONATE, 0.8f + (float) done);
    }

    private static void leave(MinecraftServer server, ServerPlayer player, Consumer<ServerPlayer> destination) {
        WAITING.remove(player.getUUID());
        if (!isHere(server, player)) return;
        burst(player);
        destination.accept(player);
        PrestigeEvents.later(2, () -> {
            if (isHere(server, player)) burst(player);
        });
    }

    private static void burst(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        level.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, player.getX(), player.getY() + 1, player.getZ(), 80, 0.3, 0.8, 0.3, 0.1);
        level.sendParticles(ParticleTypes.ELECTRIC_SPARK, player.getX(), player.getY() + 1, player.getZ(), 30, 0.2, 0.8, 0.2, 0.4);
        sound(player, SoundEvents.ILLUSIONER_MIRROR_MOVE, 1.2f);
    }

    private static void sound(ServerPlayer player, net.minecraft.sounds.SoundEvent sound, float pitch) {
        player.serverLevel().playSound(null, player.blockPosition(), sound, SoundSource.PLAYERS, 0.8f, pitch);
    }
}
