package dev.aleksey.prestige.depths;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.Enchantments;
import net.neoforged.neoforge.items.ItemHandlerHelper;

/**
 * /testkit &lt;tier&gt;: the least gear that should beat a dungeon's guardian, and the trip there. The kits are a guess from
 * the guardians' health and damage. Nothing the player has is replaced.
 */
public final class TestKit {
    private enum Kit { IRON, DIAMOND, NETHERITE }

    private TestKit() {}

    private static Kit kitFor(Dungeon dungeon) {
        return switch (dungeon) {
            case MANGROVE_HUT, PYROMANCER_TOWER -> Kit.IRON;            // 60 health, 3 damage and spells
            case EVOKER_FORT, ICE_SPIDER_DEN -> Kit.DIAMOND;            // 50 to 60 health, up to 10 damage, several at once
            case CATACOMBS, ANCIENT_FACTORY, FROSTED_PRISON, ACROPOLIS, CITADEL -> Kit.NETHERITE;  // 390 to 1000 health
        };
    }

    public static void use(ServerPlayer player, int tier) {
        Dungeon dungeon = Dungeon.ofTier(tier).orElseThrow();
        for (ItemStack stack : kit(player, dungeon)) {
            EquipmentSlot slot = player.getEquipmentSlotForItem(stack);
            if (slot != EquipmentSlot.MAINHAND && player.getItemBySlot(slot).isEmpty()) player.setItemSlot(slot, stack);
            else ItemHandlerHelper.giveItemToPlayer(player, stack);
        }
        Depths.visitForTest(player, dungeon);
    }

    private static List<ItemStack> kit(ServerPlayer player, Dungeon dungeon) {
        List<ItemStack> kit = new ArrayList<>();
        Kit level = kitFor(dungeon);
        if (level == Kit.IRON) {
            armor(player, kit, 0, Items.IRON_HELMET, Items.IRON_CHESTPLATE, Items.IRON_LEGGINGS, Items.IRON_BOOTS);
            kit.add(with(player, Items.IRON_SWORD, Map.of()));
            kit.add(with(player, Items.BOW, Map.of()));
        } else if (level == Kit.DIAMOND) {
            armor(player, kit, 2, Items.DIAMOND_HELMET, Items.DIAMOND_CHESTPLATE, Items.DIAMOND_LEGGINGS, Items.DIAMOND_BOOTS);
            kit.add(with(player, Items.DIAMOND_SWORD, Map.of(Enchantments.SHARPNESS, 3)));
            kit.add(with(player, Items.BOW, Map.of(Enchantments.POWER, 3)));
            kit.add(new ItemStack(Items.GOLDEN_APPLE, 2));
        } else {
            armor(player, kit, 4, Items.NETHERITE_HELMET, Items.NETHERITE_CHESTPLATE, Items.NETHERITE_LEGGINGS, Items.NETHERITE_BOOTS);
            kit.add(with(player, Items.NETHERITE_SWORD, Map.of(Enchantments.SHARPNESS, 5)));
            kit.add(with(player, Items.BOW, Map.of(Enchantments.POWER, 5)));
            kit.add(new ItemStack(Items.GOLDEN_APPLE, 8));
        }
        kit.add(new ItemStack(Items.SHIELD));
        kit.add(new ItemStack(Items.ARROW, 64));
        kit.add(new ItemStack(Items.COOKED_BEEF, 32));
        switch (dungeon) {      // what it takes to get to the guardian, or to wake it
            case ANCIENT_FACTORY -> kit.add(new ItemStack(Items.NETHER_STAR));
            case FROSTED_PRISON -> kit.add(modded("cataclysm", "strange_key"));
            case CITADEL -> kit.add(modded("irons_spellbooks", "cinderous_soulcaller"));
            default -> {}
        }
        return kit;
    }

    private static ItemStack modded(String mod, String item) {
        return new ItemStack(BuiltInRegistries.ITEM.get(ResourceLocation.fromNamespaceAndPath(mod, item)));
    }

    private static void armor(ServerPlayer player, List<ItemStack> kit, int protection, Item... pieces) {
        for (Item piece : pieces) kit.add(with(player, piece, protection == 0 ? Map.of() : Map.of(Enchantments.PROTECTION, protection)));
    }

    private static ItemStack with(ServerPlayer player, Item item, Map<ResourceKey<Enchantment>, Integer> enchantments) {
        ItemStack stack = new ItemStack(item);
        enchantments.forEach((key, level) -> {
            Holder<Enchantment> enchantment = player.registryAccess().registryOrThrow(Registries.ENCHANTMENT).getHolderOrThrow(key);
            stack.enchant(enchantment, level);
        });
        return stack;
    }
}
