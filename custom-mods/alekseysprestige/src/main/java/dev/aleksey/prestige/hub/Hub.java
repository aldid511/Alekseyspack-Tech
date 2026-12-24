package dev.aleksey.prestige.hub;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.Catalogue;
import dev.aleksey.prestige.data.PrestigeData;
import java.io.IOException;
import java.io.InputStream;
import java.util.List;
import java.util.zip.CRC32;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Vec3i;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.decoration.Painting;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.minecraft.world.phys.AABB;

/**
 * Where the hub stands and how it gets there. The mod places data/alekseysprestige/structure/hub.nbt in the
 * overworld the first time someone needs it, and again when a new version of the mod brings a changed hub.
 */
public final class Hub {
    /** Corner of the structure. Far from the islands, which Skyblock Builder and this mod keep near z 0 and above. */
    public static final BlockPos ORIGIN = new BlockPos(-64, 100, -20000);

    // Spots inside hub.nbt, from scripts/islands/hub.py: its coordinates plus (64, 30, 66).
    private static final BlockPos ARRIVAL = ORIGIN.offset(64, 31, 110);
    private static final BlockPos TRIBUNAL = ORIGIN.offset(64, 31, 24);
    /** The standing ring behind the arrival spot. */
    private static final AABB RING = new AABB(-7, 31, 119, 8, 46, 124).move(ORIGIN.getX() + 64, ORIGIN.getY(), ORIGIN.getZ());

    /** Protected space around the structure. */
    private static final int MARGIN = 48;
    private static final int SIZE = 135;

    /** Raise this to have every world build its hub again, even if hub.nbt is the same. */
    private static final int LAYOUT = 2;
    private static final String MARK = "alekseysprestige_hub";
    /** Checksum of the hub being placed right now, 0 otherwise. */
    private static long placing;

    private Hub() {}

    public static boolean contains(Level level, double x, double z) {
        return level.dimension() == Level.OVERWORLD
                && x >= ORIGIN.getX() - MARGIN && x < ORIGIN.getX() + SIZE + MARGIN
                && z >= ORIGIN.getZ() - MARGIN && z < ORIGIN.getZ() + SIZE + MARGIN;
    }

    public static boolean contains(Entity entity) {
        return contains(entity.level(), entity.getX(), entity.getZ());
    }

    public static boolean isReturnRing(BlockPos pos) {
        return RING.contains(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5);
    }

    public static void toArrival(ServerPlayer player) throws IOException {
        send(player, ARRIVAL);
    }

    public static void toTribunal(ServerPlayer player) throws IOException {
        send(player, TRIBUNAL);
    }

    /** Facing north, towards the forge or the thrones. */
    private static void send(ServerPlayer player, BlockPos spot) throws IOException {
        ServerLevel level = player.server.overworld();
        ensurePlaced(level);
        BlockPos feet = clearSpot(level, spot);
        player.stopRiding();
        player.teleportTo(level, feet.getX() + 0.5, feet.getY(), feet.getZ() + 0.5, 180f, 0f);
        player.resetFallDistance();
    }

    /** The spot itself, or a little above it if something is in the way. */
    public static BlockPos clearSpot(ServerLevel level, BlockPos spot) {
        BlockPos.MutableBlockPos feet = spot.mutable();
        for (int i = 0; i < 8 && !(isFree(level, feet) && isFree(level, feet.above())); i++) feet.move(0, 1, 0);
        return feet.immutable();
    }

    private static boolean isFree(ServerLevel level, BlockPos pos) {
        return level.getBlockState(pos).getCollisionShape(level, pos).isEmpty();
    }

    public static void ensurePlaced(ServerLevel level) throws IOException {
        PrestigeData data = PrestigeData.get(level.getServer());
        long checksum = checksum();
        if (data.hubChecksum == checksum) return;
        StructureTemplate template = level.getStructureManager().get(AlekseysPrestige.id("hub"))
                .orElseThrow(() -> new IOException("The hub structure is missing"));
        if (data.hubChecksum != 0) clear(level);
        data.hubChecksum = checksum;
        data.setDirty();
        placing = checksum;
        try {
            if (!template.placeInWorld(level, ORIGIN, ORIGIN, new StructurePlaceSettings(), level.getRandom(), 2)) {
                data.hubChecksum = -1;
                throw new IOException("Could not place the hub");
            }
        } finally {
            placing = 0;
        }
    }

    static boolean isPlacing() {
        return placing != 0;
    }

    static void mark(Entity entity) {
        entity.getPersistentData().putLong(MARK, placing);
    }

    /** True for people, paintings and labels of a hub that has been replaced. Pets and dropped items are left alone. */
    static boolean isLeftover(ServerLevel level, Entity entity) {
        boolean scenery = entity instanceof HubNpc || entity instanceof Painting || entity instanceof Display;
        return scenery && entity.getPersistentData().getLong(MARK) != PrestigeData.get(level.getServer()).hubChecksum;
    }

    /** The island a gate is named after, or empty for the others. Same places as ISLAND_GATES in scripts/islands/hub.py. */
    static String gateIsland(BlockPos pos) {
        int x = pos.getX() - ORIGIN.getX() - 110;       // from the middle of the gate hall
        int z = pos.getZ() - ORIGIN.getZ() - 66;
        if (Math.hypot(x, z) > 22) return "";
        if (x >= 11 && Math.abs(z) < 12) return z < -4 ? "lone_tree" : z <= 4 ? "pond" : "old_school";
        if (x > 4) return z < 0 ? "classic" : "sapling";
        for (BoughtGate gate : BOUGHT_GATES) {
            if (Math.abs(x) <= 3 && Integer.signum(z) == Integer.signum(gate.z)) return gate.island;
        }
        return "";
    }

    // ---- gates that open when their island is bought ----

    /** A gate that hub.nbt has sealed. It stands in the middle of a side wall, z blocks from the middle of the hall. */
    private record BoughtGate(String island, int z) {
        Direction facing() {
            return z < 0 ? Direction.SOUTH : Direction.NORTH;
        }
    }

    private static final List<BoughtGate> BOUGHT_GATES = List.of(new BoughtGate("cold_athanor", 14), new BoughtGate("broken_ring", -14));
    private static final BlockPos HALL = ORIGIN.offset(110, 31, 66);
    /** On both side walls the gate at x 8 is always open and the one at x -8 always sealed, both this far from the middle. */
    private static final int NEIGHBOUR_X = 8;
    private static final int NEIGHBOUR_Z = 12;

    /** Opens or seals the gates of the islands that are for sale, by copying the gate next to them. Does nothing if they are right. */
    static void showGates(ServerLevel level) {
        for (BoughtGate gate : BOUGHT_GATES) {
            BlockPos at = HALL.offset(0, 0, gate.z);
            if (!level.isLoaded(at) || !level.areEntitiesLoaded(ChunkPos.asLong(at))) continue;    // its label is an entity
            boolean open = PrestigeData.get(level.getServer()).isBought(gate.island);
            Block now = level.getBlockState(at).getBlock();
            if (now != Sculptures.get(open ? "sealed_gate" : "island_gate")) continue;
            BlockPos from = HALL.offset(open ? NEIGHBOUR_X : -NEIGHBOUR_X, 0, NEIGHBOUR_Z * Integer.signum(gate.z));
            Direction back = gate.facing().getOpposite();
            for (int u = -3; u <= 3; u++) for (int y = 0; y < 10; y++) for (int deep = 0; deep < 2; deep++) {
                BlockState wanted = level.getBlockState(from.offset(u, y, 0).relative(back, deep));
                BlockPos to = at.offset(u, y, 0).relative(back, deep);
                if (wanted.getBlock() instanceof SculptureBlock || level.getBlockState(to).getBlock() instanceof SculptureBlock) {
                    level.setBlock(to, wanted, 2 | 16);
                }
            }
            String name = open ? Catalogue.load(level.getServer()).island(gate.island).map(Catalogue.Island::name).orElse("Island") : "Sealed Gate";
            AABB front = new AABB(at.relative(gate.facing(), 2)).inflate(2, 5, 2);
            for (Display.TextDisplay label : level.getEntitiesOfClass(Display.TextDisplay.class, front)) {
                relabel(label, name, open ? "Island gate" : "Not yet unlocked");
            }
        }
    }

    /** Same look as label() in scripts/islands/hub.py. The game only lets a label's text be set by loading it. */
    private static void relabel(Display.TextDisplay label, String title, String note) {
        Component text = Component.empty()
                .append(Component.literal(title).withStyle(s -> s.withColor(0xE6C65C).withBold(true)))
                .append(Component.literal("\n" + note).withStyle(s -> s.withColor(0xE0DCE6)));
        CompoundTag tag = label.saveWithoutId(new CompoundTag());
        tag.putString("text", Component.Serializer.toJson(text, label.registryAccess()));
        label.load(tag);
    }

    /** Empties the old hub's space, so a changed hub doesn't keep pieces of it. */
    private static void clear(ServerLevel level) {
        BlockPos end = ORIGIN.offset(new Vec3i(SIZE, 100, SIZE));
        for (BlockPos pos : BlockPos.betweenClosed(ORIGIN, end)) {
            if (!level.getBlockState(pos).isAir()) level.setBlock(pos, Blocks.AIR.defaultBlockState(), 2 | 16);
        }
        for (Entity entity : level.getEntitiesOfClass(Entity.class, AABB.encapsulatingFullBlocks(ORIGIN, end), e -> !(e instanceof Player))) {
            entity.discard();
        }
    }

    private static long checksum() throws IOException {
        try (InputStream in = Hub.class.getResourceAsStream("/data/alekseysprestige/structure/hub.nbt")) {
            if (in == null) throw new IOException("hub.nbt is missing from the mod");
            CRC32 crc = new CRC32();
            crc.update(in.readAllBytes());
            return crc.getValue() + LAYOUT;      // never 0, which means no hub
        }
    }
}
