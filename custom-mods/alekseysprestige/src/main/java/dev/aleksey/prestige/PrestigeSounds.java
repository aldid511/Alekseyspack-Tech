package dev.aleksey.prestige;

import net.minecraft.core.registries.Registries;
import net.minecraft.sounds.SoundEvent;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/** The mod's own sounds. scripts/sounds/gen_sounds.py makes the files and sounds.json. */
public final class PrestigeSounds {
    private static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(Registries.SOUND_EVENT, AlekseysPrestige.MODID);

    public static final DeferredHolder<SoundEvent, SoundEvent> FALL = sound("judgement.fall");
    public static final DeferredHolder<SoundEvent, SoundEvent> DRONE = sound("judgement.drone");
    public static final DeferredHolder<SoundEvent, SoundEvent> VOICE_1 = sound("judgement.voice1");
    public static final DeferredHolder<SoundEvent, SoundEvent> VOICE_2 = sound("judgement.voice2");
    public static final DeferredHolder<SoundEvent, SoundEvent> VOICE_3 = sound("judgement.voice3");
    public static final DeferredHolder<SoundEvent, SoundEvent> VERDICT = sound("judgement.verdict");
    public static final DeferredHolder<SoundEvent, SoundEvent> ENVOY = sound("ending.envoy");
    public static final DeferredHolder<SoundEvent, SoundEvent> RETURNED = sound("ending.returned");
    public static final DeferredHolder<SoundEvent, SoundEvent> REPLACED = sound("ending.replaced");
    public static final DeferredHolder<SoundEvent, SoundEvent> GATE_TRAVEL = sound("gate.travel");
    /** Hub blocks name these two in scripts/islands/sculpt.py. */
    public static final DeferredHolder<SoundEvent, SoundEvent> GATE_HUM = sound("gate.hum");
    public static final DeferredHolder<SoundEvent, SoundEvent> FORGE_RUMBLE = sound("forge.rumble");
    public static final DeferredHolder<SoundEvent, SoundEvent> FORGE_STRIKE = sound("forge.strike");
    public static final DeferredHolder<SoundEvent, SoundEvent> KEY = sound("shop.key");
    public static final DeferredHolder<SoundEvent, SoundEvent> SHOP_CLOSED = sound("shop.closed");
    public static final DeferredHolder<SoundEvent, SoundEvent> POINTS = sound("points.earned");

    private PrestigeSounds() {}

    private static DeferredHolder<SoundEvent, SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(AlekseysPrestige.id(name)));
    }

    static void register(IEventBus modBus) {
        SOUNDS.register(modBus);
    }
}
