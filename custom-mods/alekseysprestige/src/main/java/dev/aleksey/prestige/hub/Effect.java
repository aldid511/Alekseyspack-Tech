package dev.aleksey.prestige.hub;

import com.google.gson.JsonArray;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;

/** Particles and a quiet sound near a sculpture. Chances are per block, each time the game picks it to animate. */
public record Effect(String particle, float particleChance, String sound, float soundChance, float volume) {
    static Effect read(JsonArray json) {
        return new Effect(json.get(0).getAsString(), json.get(1).getAsFloat(), json.get(2).getAsString(),
                json.get(3).getAsFloat(), json.get(4).getAsFloat());
    }

    void play(Level level, BlockPos pos, RandomSource random) {
        double x = pos.getX() + random.nextDouble();
        double y = pos.getY() + random.nextDouble();
        double z = pos.getZ() + random.nextDouble();
        if (random.nextFloat() < particleChance
                && BuiltInRegistries.PARTICLE_TYPE.get(ResourceLocation.parse(particle)) instanceof SimpleParticleType type) {
            level.addParticle(type, x, y, z, 0, 0.02, 0);
        }
        if (!sound.isEmpty() && random.nextFloat() < soundChance) {
            SoundEvent event = BuiltInRegistries.SOUND_EVENT.get(ResourceLocation.parse(sound));
            if (event != null) {
                level.playLocalSound(x, y, z, event, SoundSource.AMBIENT, volume, 0.8F + random.nextFloat() * 0.3F, false);
            }
        }
    }
}
