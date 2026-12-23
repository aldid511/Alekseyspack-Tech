package dev.aleksey.prestige.hub;

import dev.aleksey.prestige.AlekseysPrestige;
import dev.aleksey.prestige.data.PrestigeData;
import java.io.IOException;
import java.io.InputStream;
import java.util.zip.CRC32;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Vec3i;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.decoration.Painting;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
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
        BlockPos.MutableBlockPos feet = spot.mutable();
        for (int i = 0; i < 8 && !(isFree(level, feet) && isFree(level, feet.above())); i++) feet.move(0, 1, 0);
        player.stopRiding();
        player.teleportTo(level, feet.getX() + 0.5, feet.getY(), feet.getZ() + 0.5, 180f, 0f);
        player.resetFallDistance();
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
        if (x >= 11) return z < -4 ? "lone_tree" : z <= 4 ? "pond" : "old_school";
        return z < 0 ? "classic" : "sapling";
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
