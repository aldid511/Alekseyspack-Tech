package dev.aleksey.prestige.orrery;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.Catalogue;
import dev.aleksey.prestige.PrestigeActions;
import dev.aleksey.prestige.Teams;
import dev.aleksey.prestige.hub.Hub;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

/**
 * The Orrery of Worlds in the hub. Each world the team made with RFTools Dimensions gets a sphere on a pedestal, and
 * a right click on it travels there. The orrery itself opens the full list. Finished islands and endings stand there
 * as trophies.
 */
@EventBusSubscriber(modid = AlekseysPrestige.MODID)
public final class Orrery {
    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(AlekseysPrestige.MODID);
    private static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES =
            DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, AlekseysPrestige.MODID);

    public static final DeferredBlock<StandBlock> STAND = BLOCKS.registerBlock("world_stand", StandBlock::new,
            BlockBehaviour.Properties.of().strength(-1.0F, 3600000.0F).noLootTable().noOcclusion().noCollission());
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<StandBlockEntity>> STAND_ENTITY =
            BLOCK_ENTITIES.register("world_stand", () -> BlockEntityType.Builder.of(StandBlockEntity::new, STAND.get()).build(null));

    /** Ticks between looks at the team's worlds while a player is in the hub. */
    private static final int REFRESH = 40;
    private static final Map<UUID, OrreryPayload> SENT = new HashMap<>();

    private Orrery() {}

    public static void register(IEventBus modBus) {
        BLOCKS.register(modBus);
        BLOCK_ENTITIES.register(modBus);
    }

    private static void tell(ServerPlayer player, String key, Object... args) {
        player.displayClientMessage(Component.translatable("msg.alekseysprestige." + key, args), false);
    }

    // ---- what the team has ----

    private static List<Worlds.World> worldsOf(ServerPlayer player) {
        return Teams.of(player).map(mine -> Worlds.madeBy(player.server, mine.team().getMembers())).orElse(List.of());
    }

    private static OrreryPayload look(ServerPlayer player, boolean open) {
        List<OrreryPayload.Sphere> worlds = worldsOf(player).stream()
                .map(w -> new OrreryPayload.Sphere(w.id().toString(), w.name(), w.power())).toList();
        List<String> islands = Teams.of(player).map(mine -> {
            if (mine.data().finishedIslands.isEmpty()) return List.<String>of();
            Catalogue catalogue = Catalogue.load(player.server);
            return mine.data().finishedIslands.stream()
                    .map(id -> catalogue.island(id).map(Catalogue.Island::name).orElseGet(() -> Worlds.title(id))).toList();
        }).orElse(List.of());
        List<String> endings = Teams.of(player).map(mine -> List.copyOf(mine.data().endings)).orElse(List.of());
        return new OrreryPayload(worlds, islands, endings, open);
    }

    @SubscribeEvent
    public static void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.tickCount % REFRESH != 0 || !Hub.contains(player)) return;
        OrreryPayload now = look(player, false);
        if (!now.equals(SENT.put(player.getUUID(), now))) PacketDistributor.sendToPlayer(player, now);
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        SENT.remove(event.getEntity().getUUID());
    }

    // ---- using it ----

    /** Runs before HubEvents, which stops the use of every block in the hub that it doesn't know. */
    @SubscribeEvent(priority = EventPriority.HIGH)
    public static void onUseBlock(PlayerInteractEvent.RightClickBlock event) {
        BlockPos pos = event.getPos();
        BlockState state = event.getLevel().getBlockState(pos);
        ResourceLocation block = BuiltInRegistries.BLOCK.getKey(state.getBlock());
        if (!block.getNamespace().equals(AlekseysPrestige.MODID)) return;
        String name = block.getPath();
        if (name.equals("world_pedestal")) {
            state = event.getLevel().getBlockState(pos.above());
            if (!state.is(STAND.get())) return;
            name = "world_stand";
        }
        if (!name.equals("world_stand") && !name.equals("orrery") && !name.equals("way_stone")) return;
        if (event.getEntity() instanceof ServerPlayer player && event.getHand() == InteractionHand.MAIN_HAND) {
            switch (name) {
                case "way_stone" -> PrestigeActions.toHub(player, false);
                case "orrery" -> PacketDistributor.sendToPlayer(player, look(player, true));
                default -> useStand(player, state.getValue(StandBlock.INDEX));
            }
        }
        event.setCancellationResult(InteractionResult.SUCCESS);
        event.setCanceled(true);
    }

    private static void useStand(ServerPlayer player, int index) {
        if (index >= StandBlock.ENDINGS) {
            String ending = StandBlock.ENDING_ORDER.get(index - StandBlock.ENDINGS);
            boolean reached = Teams.of(player).map(mine -> mine.data().endings.contains(ending)).orElse(false);
            tell(player, reached ? "orrery_ending_" + ending : "orrery_no_ending");
            return;
        }
        if (index >= StandBlock.ISLANDS) {
            List<String> islands = look(player, false).islands();
            int i = index - StandBlock.ISLANDS;
            if (i < islands.size()) tell(player, "orrery_island", islands.get(i));
            else tell(player, "orrery_no_island");
            return;
        }
        List<Worlds.World> worlds = worldsOf(player);
        if (index < worlds.size()) travel(player, worlds.get(index));
        else tell(player, "orrery_no_world");
    }

    static void travel(ServerPlayer player, String id) {
        if (!Hub.contains(player)) return;
        worldsOf(player).stream().filter(w -> w.id().toString().equals(id)).findFirst().ifPresent(w -> travel(player, w));
    }

    private static void travel(ServerPlayer player, Worlds.World world) {
        if (world.power() < 1) {
            tell(player, "orrery_dark", world.name());      // without power the world would kill them
            return;
        }
        ServerLevel level = player.server.getLevel(ResourceKey.create(Registries.DIMENSION, world.id()));
        if (level == null) {
            tell(player, "orrery_lost", world.name());
            return;
        }
        BlockPos spot = Arrival.prepare(level);
        player.stopRiding();
        player.teleportTo(level, spot.getX() + 0.5, spot.getY(), spot.getZ() + 0.5, player.getYRot(), 0f);
        player.resetFallDistance();
        tell(player, world.power() < 10 ? "orrery_arrived_low" : "orrery_arrived", world.name(), world.power());
    }
}
