package dev.aleksey.prestige;

import java.util.Map;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.boss.wither.WitherBoss;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.ItemAttributeModifierEvent;
import net.neoforged.neoforge.event.entity.EntityAttributeModificationEvent;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;

/**
 * Tougher Wither and Ender Dragon, and more health in the two endgame suits. The Chaos Guardian's own numbers are in
 * config/brandon3055/DraconicEvolution.cfg, and what the MekaSuit absorbs from it is in kubejs/data/mekanism/.
 * See docs/BOSSES.md.
 */
public final class Bosses {
    static final double WITHER_HEALTH = 450;    // 300 in the base game
    static final double DRAGON_HEALTH = 400;    // 200 in the base game
    private static final float DAMAGE = 1.25f;  // both hit players this much harder
    /** A new Wither heals this much while it charges up. */
    private static final float WITHER_CHARGE = 220;

    /** Health each worn piece adds, 2 to a heart. */
    private static final Map<ResourceLocation, Double> SUIT_HEALTH = Map.of(
            mek("helmet"), 2.0, mek("bodyarmor"), 2.0, mek("pants"), 2.0, mek("boots"), 2.0,
            chestpiece("wyvern"), 4.0, chestpiece("draconic"), 10.0, chestpiece("chaotic"), 20.0);

    private Bosses() {}

    private static ResourceLocation mek(String piece) {
        return ResourceLocation.fromNamespaceAndPath("mekanism", "mekasuit_" + piece);
    }

    private static ResourceLocation chestpiece(String tier) {
        return ResourceLocation.fromNamespaceAndPath("draconicevolution", tier + "_chestpiece");
    }

    @EventBusSubscriber(modid = AlekseysPrestige.MODID, bus = EventBusSubscriber.Bus.MOD)
    static final class Setup {
        @SubscribeEvent
        static void onAttributes(EntityAttributeModificationEvent event) {
            event.add(EntityType.WITHER, Attributes.MAX_HEALTH, WITHER_HEALTH);
            event.add(EntityType.ENDER_DRAGON, Attributes.MAX_HEALTH, DRAGON_HEALTH);
        }
    }

    @EventBusSubscriber(modid = AlekseysPrestige.MODID)
    static final class Play {
        /** The charge heals a fixed amount, so without this a bigger Wither would start the fight hurt. */
        @SubscribeEvent
        static void onJoin(EntityJoinLevelEvent event) {
            if (event.getLevel().isClientSide || event.loadedFromDisk()) return;
            if (event.getEntity().getType() == EntityType.WITHER && event.getEntity() instanceof WitherBoss wither
                    && wither.getInvulnerableTicks() > 0) {
                wither.setHealth(wither.getMaxHealth() - WITHER_CHARGE);
            }
        }

        @SubscribeEvent(priority = EventPriority.HIGHEST)
        static void onHit(LivingIncomingDamageEvent event) {
            if (!(event.getEntity() instanceof Player)) return;
            Entity by = event.getSource().getEntity();
            if (by != null && (by.getType() == EntityType.WITHER || by.getType() == EntityType.ENDER_DRAGON)) {
                event.setAmount(event.getAmount() * DAMAGE);
            }
        }

        @SubscribeEvent
        static void onItemAttributes(ItemAttributeModifierEvent event) {
            ResourceLocation id = BuiltInRegistries.ITEM.getKey(event.getItemStack().getItem());
            Double health = SUIT_HEALTH.get(id);
            if (health == null) return;
            EquipmentSlotGroup slot = switch (id.getPath()) {
                case "mekasuit_helmet" -> EquipmentSlotGroup.HEAD;
                case "mekasuit_pants" -> EquipmentSlotGroup.LEGS;
                case "mekasuit_boots" -> EquipmentSlotGroup.FEET;
                default -> EquipmentSlotGroup.CHEST;
            };
            // One id per piece: modifiers with the same id replace each other.
            event.addModifier(Attributes.MAX_HEALTH, new AttributeModifier(AlekseysPrestige.id("suit_health/" + id.getPath()),
                    health, AttributeModifier.Operation.ADD_VALUE), slot);
        }
    }
}
