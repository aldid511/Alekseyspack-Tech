package dev.aleksey.prestige.hub;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.aleksey.prestige.AlekseysPrestige;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;

/**
 * The hub's sculpted blocks, moving pieces and people. scripts/islands/sculpt.py draws the sculptures and writes
 * sculptures.json, which lists each block's light, boxes, effects and movement, so a new sculpture needs no Java.
 */
public final class Sculptures {
    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(AlekseysPrestige.MODID);
    private static final DeferredRegister<BlockEntityType<?>> BLOCK_ENTITIES =
            DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, AlekseysPrestige.MODID);
    private static final DeferredRegister<EntityType<?>> ENTITIES =
            DeferredRegister.create(Registries.ENTITY_TYPE, AlekseysPrestige.MODID);
    private static final List<DeferredBlock<MoverBlock>> MOVERS = new ArrayList<>();
    private static final Map<String, DeferredBlock<SculptureBlock>> SCULPTURES = new HashMap<>();

    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<MoverBlockEntity>> MOVER =
            BLOCK_ENTITIES.register("hub_mover", () -> BlockEntityType.Builder.of(MoverBlockEntity::new,
                    MOVERS.stream().map(DeferredBlock::get).toArray(Block[]::new)).build(null));

    public static final DeferredHolder<EntityType<?>, EntityType<HubNpc>> NPC =
            ENTITIES.register("hub_npc", () -> EntityType.Builder.of(HubNpc::new, MobCategory.MISC)
                    .sized(0.6F, 1.8F).eyeHeight(1.62F).clientTrackingRange(8).fireImmune().build("hub_npc"));

    private Sculptures() {
    }

    public static void register(IEventBus modBus) {
        for (Map.Entry<String, JsonElement> entry : read().entrySet()) {
            String name = entry.getKey();
            JsonObject sculpture = entry.getValue().getAsJsonObject();
            int light = sculpture.get("light").getAsInt();
            JsonArray boxes = sculpture.getAsJsonArray("shapes");
            boolean turns = sculpture.get("turns").getAsBoolean();
            Effect effect = sculpture.has("effect") ? Effect.read(sculpture.getAsJsonArray("effect")) : null;
            // No item and no drop: they only stand where the hub places them.
            DeferredBlock<SculptureBlock> block = BLOCKS.registerBlock(name,
                    p -> SculptureBlock.create(p, boxes, turns, effect),
                    scenery().lightLevel(state -> light));
            SCULPTURES.put(name, block);
            if (sculpture.has("mover")) {
                Mover mover = Mover.read(block, sculpture.getAsJsonObject("mover"));
                MOVERS.add(BLOCKS.registerBlock(name + "_mover", p -> new MoverBlock(p, mover), scenery().noCollission()));
            }
        }
        BLOCKS.register(modBus);
        BLOCK_ENTITIES.register(modBus);
        ENTITIES.register(modBus);
        modBus.addListener(EntityAttributeCreationEvent.class,
                event -> event.put(NPC.get(), HubNpc.createAttributes().build()));
    }

    /** A sculpture by its name in sculpt.py. */
    public static SculptureBlock get(String name) {
        return SCULPTURES.get(name).get();
    }

    private static BlockBehaviour.Properties scenery() {
        return BlockBehaviour.Properties.of().strength(-1.0F, 3600000.0F).noLootTable().noOcclusion();
    }

    private static JsonObject read() {
        try (InputStreamReader in = new InputStreamReader(
                Objects.requireNonNull(Sculptures.class.getResourceAsStream("/sculptures.json"), "sculptures.json"),
                StandardCharsets.UTF_8)) {
            return JsonParser.parseReader(in).getAsJsonObject();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
