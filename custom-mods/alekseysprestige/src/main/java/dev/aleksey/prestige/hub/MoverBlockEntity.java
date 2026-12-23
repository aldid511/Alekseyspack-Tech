package dev.aleksey.prestige.hub;

import dev.aleksey.prestige.PrestigeSounds;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

public class MoverBlockEntity extends BlockEntity {
    public MoverBlockEntity(BlockPos pos, BlockState state) {
        super(Sculptures.MOVER.get(), pos, state);
    }

    public Mover mover() {
        return ((MoverBlock) getBlockState().getBlock()).mover;
    }

    /** Sparks and a deep ring when the hammer lands. Client only. */
    static void strikeTick(Level level, BlockPos pos, BlockState state, MoverBlockEntity entity) {
        Mover mover = entity.mover();
        if (level.getGameTime() % mover.every() != Mover.LANDS) {
            return;
        }
        double x = pos.getX() + 0.5;
        double y = pos.getY() - 1.9 - mover.strike();
        double z = pos.getZ() + 0.5;
        level.playLocalSound(x, y, z, PrestigeSounds.FORGE_STRIKE.get(), SoundSource.AMBIENT, 1.0F, 0.95F + level.random.nextFloat() * 0.1F, false);
        for (int i = 0; i < 40; i++) {
            double a = level.random.nextDouble() * Math.PI * 2;
            double v = 0.15 + level.random.nextDouble() * 0.35;
            level.addParticle(i % 3 == 0 ? ParticleTypes.END_ROD : ParticleTypes.WITCH, true,
                    x + Math.cos(a) * 2, y, z + Math.sin(a) * 2, Math.cos(a) * v, 0.05 + level.random.nextDouble() * 0.2, Math.sin(a) * v);
        }
    }
}
