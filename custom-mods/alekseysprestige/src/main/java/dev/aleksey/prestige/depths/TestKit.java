package dev.aleksey.prestige.depths;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.energy.IEnergyStorage;
import net.neoforged.neoforge.items.ItemHandlerHelper;

/**
 * /testkit &lt;tier&gt;: gear that should beat a dungeon's guardian, and the trip there. The kits are a guess from
 * the guardians' health and damage. Nothing the player has is replaced.
 * /testkit bosses, dragon and guardian do the same for the Wither, the Ender Dragon and the Chaos Guardian.
 */
public final class TestKit {
    private enum Kit { DIAMOND, NETHERITE }

    private TestKit() {}

    private static Kit kitFor(Dungeon dungeon) {
        return switch (dungeon) {
            // Gate I opens after The Refinery, where diamonds and enchanting are long available, so no kit is below enchanted diamond.
            case MANGROVE_HUT, PYROMANCER_TOWER, EVOKER_FORT, ICE_SPIDER_DEN -> Kit.DIAMOND;  // 50 to 60 health, spells, crowds
            case CATACOMBS, ANCIENT_FACTORY, FROSTED_PRISON, ACROPOLIS, CITADEL -> Kit.NETHERITE;  // 390 to 1000 health
        };
    }

    public static void use(ServerPlayer player, int tier) {
        Dungeon dungeon = Dungeon.ofTier(tier).orElseThrow();
        give(player, kit(player, dungeon));
        Depths.visitForTest(player, dungeon);
    }

    /** Both endgame suits, charged, and what else a boss fight takes. */
    public static void bosses(ServerPlayer player) {
        List<ItemStack> kit = new ArrayList<>();
        for (String piece : new String[] {"helmet", "bodyarmor", "pants", "boots"}) kit.add(charged(modded("mekanism", "mekasuit_" + piece)));
        kit.add(draconicChestpiece(player));    // goes to the inventory, the MekaSuit is on
        // Draconic Evolution has no other armor pieces, so these go with its chestpiece.
        armor(player, kit, 4, Items.NETHERITE_HELMET, Items.NETHERITE_LEGGINGS, Items.NETHERITE_BOOTS);
        kit.add(with(player, Items.NETHERITE_SWORD, Map.of(Enchantments.SHARPNESS, 5)));
        kit.add(with(player, Items.BOW, Map.of(Enchantments.POWER, 5, Enchantments.INFINITY, 1)));
        kit.add(new ItemStack(Items.ARROW));
        kit.add(new ItemStack(Items.ENCHANTED_GOLDEN_APPLE, 8));
        kit.add(new ItemStack(Items.COOKED_BEEF, 64));
        kit.add(new ItemStack(Items.SOUL_SAND, 4));
        kit.add(new ItemStack(Items.WITHER_SKELETON_SKULL, 3));
        give(player, kit);
    }

    /** Ready to fight. The chestpiece stores no power without energy modules, and its shield needs power. */
    private static ItemStack draconicChestpiece(ServerPlayer player) {
        ItemStack chestpiece = modded("draconicevolution", "draconic_chestpiece");
        DraconicModules.install(player, chestpiece,
                modded("draconicevolution", "item_draconic_large_shield_capacity"),
                modded("draconicevolution", "item_draconic_shield_control"),
                modded("draconicevolution", "item_draconic_shield_capacity").copyWithCount(2),
                modded("draconicevolution", "item_draconic_flight"),
                modded("draconicevolution", "item_draconic_energy").copyWithCount(4));
        return charged(chestpiece);
    }

    /** Beside the middle of the End, where the dragon fight starts by itself. */
    public static void toDragon(ServerPlayer player) {
        toEnd(player, new BlockPos(60, 70, 0));
    }

    /** Short of the chaos island Draconic Evolution puts 10,000 blocks east of the middle. */
    public static void toGuardian(ServerPlayer player) {
        toEnd(player, new BlockPos(9850, 130, 0));
    }

    private static void toEnd(ServerPlayer player, BlockPos stand) {
        ServerLevel end = player.server.getLevel(Level.END);
        for (BlockPos pos : BlockPos.betweenClosed(stand.offset(-3, -1, -3), stand.offset(3, -1, 3))) {
            end.setBlockAndUpdate(pos, Blocks.OBSIDIAN.defaultBlockState());
        }
        player.teleportTo(end, stand.getX() + 0.5, stand.getY(), stand.getZ() + 0.5, stand.getX() > 1000 ? -90 : 90, 0);
    }

    /** Worn where the slot is free, or else in the inventory. */
    private static void give(ServerPlayer player, List<ItemStack> kit) {
        for (ItemStack stack : kit) {
            EquipmentSlot slot = player.getEquipmentSlotForItem(stack);
            if (slot != EquipmentSlot.MAINHAND && player.getItemBySlot(slot).isEmpty()) player.setItemSlot(slot, stack);
            else ItemHandlerHelper.giveItemToPlayer(player, stack);
        }
    }

    private static ItemStack charged(ItemStack stack) {
        IEnergyStorage energy = stack.getCapability(Capabilities.EnergyStorage.ITEM);
        if (energy == null) throw new IllegalStateException("No energy storage on " + stack);
        // Each call takes at most the item's transfer rate.
        for (int i = 0; i < 100_000 && energy.receiveEnergy(Integer.MAX_VALUE, false) > 0; i++) {}
        return stack;
    }

    private static List<ItemStack> kit(ServerPlayer player, Dungeon dungeon) {
        List<ItemStack> kit = new ArrayList<>();
        Kit level = kitFor(dungeon);
        if (level == Kit.DIAMOND) {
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

    /** Fails the command on a wrong id, rather than giving nothing. */
    private static ItemStack modded(String mod, String item) {
        ResourceLocation id = ResourceLocation.fromNamespaceAndPath(mod, item);
        return new ItemStack(BuiltInRegistries.ITEM.getOptional(id).orElseThrow(() -> new IllegalStateException("No item " + id)));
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
