package dev.aleksey.prestige;

import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.*;
import net.minecraft.network.*;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.resources.*;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.world.damagesource.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.boss.wither.WitherBoss;
import net.minecraft.world.item.*;
import net.minecraft.world.level.GameType;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.registration.NetworkRegistry;
import org.slf4j.*;

/** Throwaway. Never merged. */
@EventBusSubscriber(modid = AlekseysPrestige.MODID)
public final class BossTest {
    private static final Logger LOG = LoggerFactory.getLogger("BOSSTEST");
    private static int tick; private static ServerPlayer p; private static WitherBoss w;
    private static void log(String s) { LOG.info(" BT {}", s); }
    private static ItemStack item(String id) { return new ItemStack(BuiltInRegistries.ITEM.get(ResourceLocation.parse(id))); }
    private static float hit(String type, Entity by, float amount) {
        p.setHealth(p.getMaxHealth()); p.invulnerableTime = 0; p.removeAllEffects(); p.setAbsorptionAmount(0);
        var h = p.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(ResourceKey.create(Registries.DAMAGE_TYPE, ResourceLocation.parse(type)));
        p.hurt(new DamageSource(h, by), amount);
        return p.getMaxHealth() - p.getHealth();
    }
    private static LivingEntity make(MinecraftServer s, String id) { return (LivingEntity) BuiltInRegistries.ENTITY_TYPE.get(ResourceLocation.parse(id)).create(s.overworld()); }
    private static void hits(String who, Entity wither) {
        log(who + " max health " + p.getMaxHealth());
        for (String t : new String[] {"guardian", "guardian_projectile", "guardian_laser"}) log(who + " 100 of " + t + " takes " + hit("draconicevolution:" + t, null, 100));
        log(who + " 100 sonic boom takes " + hit("minecraft:sonic_boom", null, 100) + ", wither skull 8 takes " + hit("minecraft:wither_skull", wither, 8) + ", generic 8 takes " + hit("minecraft:mob_attack", null, 8));
    }
    @SubscribeEvent public static void onTick(ServerTickEvent.Post e) {
        MinecraftServer s = e.getServer(); tick++;
        try {
            if (tick == 40) {
                GameProfile g = new GameProfile(UUID.nameUUIDFromBytes("Anna".getBytes()), "Anna");
                p = new ServerPlayer(s, s.overworld(), g, ClientInformation.createDefault());
                Connection c = new Connection(PacketFlow.SERVERBOUND) { @Override public void send(net.minecraft.network.protocol.Packet<?> q, PacketSendListener l, boolean f) {} };
                new EmbeddedChannel(c);
                NetworkRegistry.class.getMethod("configureMockConnection", Connection.class).invoke(null, c);
                s.getPlayerList().placeNewPlayer(c, p, CommonListenerCookie.createInitial(g, false));
                p.setGameMode(GameType.SURVIVAL);
            }
            if (tick == 60) { // out of the hub, where nobody can be hurt
                p.setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY);
                for (int x = -2; x <= 2; x++) for (int z = -2; z <= 2; z++) s.overworld().setBlockAndUpdate(new BlockPos(3000 + x, 99, 3000 + z), net.minecraft.world.level.block.Blocks.OBSIDIAN.defaultBlockState());
                p.teleportTo(s.overworld(), 3000.5, 100, 3000.5, 0, 0);
            }
            if (p != null) { p.serverLevel().getChunkSource().move(p); p.doTick(); }
            if (tick == 140) {
                log("at " + p.position() + " in " + p.level().dimension().location());
                p.setHealth(20);
                for (String id : new String[] {"minecraft:wither", "minecraft:ender_dragon", "draconicevolution:guardian_wither", "draconicevolution:draconic_guardian"}) {
                    try { log(id + " max health " + make(s, id).getMaxHealth()); } catch (Throwable t) { log(id + " " + t); } }
                Class<?> c = Class.forName("com.brandon3055.draconicevolution.DEConfig");
                for (String f : new String[] {"guardianHealth", "guardianShield", "guardianCrystalShield", "guardianCrystalUnstableWindow", "chaosIslandVoidMode"}) log("DEConfig." + f + " = " + c.getField(f).get(null));
                Class<?> q = Class.forName("com.brandon3055.draconicevolution.init.EquipCfg");
                log("EquipCfg.energyShieldChg = " + q.getField("energyShieldChg").get(null));
                BlockPos at = p.blockPosition().above(20);
                w = EntityType.WITHER.create(s.overworld()); w.moveTo(at.getX(), at.getY(), at.getZ()); w.makeInvulnerable(); w.setNoAi(false); s.overworld().addFreshEntity(w);
                log("wither spawned at " + w.getHealth() + " of " + w.getMaxHealth());
                for (String chest : new String[] {"wyvern", "draconic", "chaotic"}) {
                    p.setItemSlot(EquipmentSlot.CHEST, item("draconicevolution:" + chest + "_chestpiece"));
                    p.getAttributes().getInstance(Attributes.MAX_HEALTH).removeModifiers(); }
                p.setItemSlot(EquipmentSlot.CHEST, ItemStack.EMPTY);
            }
            if (tick > 140 && tick < 400 && p != null) p.setHealth(p.getMaxHealth());
            String[] chests = {"wyvern", "draconic", "chaotic"};
            for (int i = 0; i < 3; i++) {
                if (tick == 150 + i * 10) p.setItemSlot(EquipmentSlot.CHEST, item("draconicevolution:" + chests[i] + "_chestpiece"));
                if (tick == 155 + i * 10) log(chests[i] + " chest: max health " + p.getMaxHealth());
            }
            if (tick == 180) { p.setItemSlot(EquipmentSlot.CHEST, ItemStack.EMPTY); }
            if (tick == 184) log("spot " + p.position());
            if (tick == 185) { p.getAttribute(Attributes.MAX_HEALTH).setBaseValue(1000); hits("bare", w); }
            if (tick == 190) for (var x : new Object[][] {{EquipmentSlot.HEAD, "helmet"}, {EquipmentSlot.CHEST, "bodyarmor"}, {EquipmentSlot.LEGS, "pants"}, {EquipmentSlot.FEET, "boots"}}) {
                ItemStack st = item("mekanism:mekasuit_" + x[1]); var en = st.getCapability(Capabilities.EnergyStorage.ITEM);
                if (en != null) { for (int i = 0; i < 100000 && en.receiveEnergy(Integer.MAX_VALUE, false) > 0; i++); log(x[1] + " energy " + en.getEnergyStored()); }
                p.setItemSlot((EquipmentSlot) x[0], st);
            }
            if (tick == 195) hits("mekasuit", w);
            if (tick == 196) { p.getAttribute(Attributes.MAX_HEALTH).setBaseValue(20); log("mekasuit on a normal player: max health " + p.getMaxHealth() + ", a 151 fireball takes " + hit("draconicevolution:guardian_projectile", null, 151) + ", the 150 charge takes " + hit("draconicevolution:guardian", null, 150));
                for (EquipmentSlot e2 : new EquipmentSlot[] {EquipmentSlot.HEAD, EquipmentSlot.CHEST}) log(e2 + " energy left " + p.getItemBySlot(e2).getCapability(Capabilities.EnergyStorage.ITEM).getEnergyStored()); }
            if (tick == 372) log("wither after charging: " + w.getHealth() + " of " + w.getMaxHealth() + " charging " + w.getInvulnerableTicks());
            if (tick == 375) { w.discard();
                var rm = s.getRecipeManager();
                for (var r : rm.getRecipes()) { String out; try { out = BuiltInRegistries.ITEM.getKey(r.value().getResultItem(s.registryAccess()).getItem()).toString(); } catch (Throwable t) { continue; }
                    if (out.matches("mekanism:mekasuit_.*|draconicevolution:(wyvern|draconic|chaotic)_chestpiece|draconicevolution:(wyvern_core|awakened_core|draconic_energy_core)|mekanism:(elite_induction_cell|block_refined_obsidian)"))
                        log("recipe " + r.id() + " -> " + out + " from " + r.value().getIngredients().stream().map(i -> i.getItems().length == 0 ? "NOTHING" : BuiltInRegistries.ITEM.getKey(i.getItems()[0].getItem()).toString()).toList()); }
                log("DONE"); }
        } catch (Throwable t) { LOG.error(" BT FAIL", t); log("DONE after error"); tick = 100000; }
    }
}
