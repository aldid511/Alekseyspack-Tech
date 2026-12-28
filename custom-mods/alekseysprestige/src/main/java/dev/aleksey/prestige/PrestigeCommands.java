package dev.aleksey.prestige;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.LongArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import dev.aleksey.prestige.data.PrestigeData;
import dev.aleksey.prestige.depths.Dungeon;
import dev.aleksey.prestige.depths.TestKit;
import dev.aleksey.prestige.data.TeamPrestige;
import dev.aleksey.prestige.hub.Hub;
import dev.aleksey.prestige.lab.Lab;
import dev.aleksey.prestige.lab.LabPlayer;
import dev.aleksey.prestige.net.OpenScreenPayload;
import java.io.IOException;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.network.PacketDistributor;

/**
 * For players: /hub, /lab, /prestige, which opens the prestige window, and /prestige epilogue. For quests and operators:
 * /prestige award &lt;points&gt; [quest id], essence &lt;hub EMC&gt; [quest id], reach &lt;quest&gt;, finale &lt;returned|replaced&gt;, closeshop, reset, resetlab and
 * rebuildhub. /testkit &lt;tier&gt; is for trying out the dungeons, and /testkit bosses,
 * dragon and guardian for the three bosses outside them.
 */
@EventBusSubscriber(modid = AlekseysPrestige.MODID)
public final class PrestigeCommands {
    private PrestigeCommands() {}

    @SubscribeEvent
    public static void register(RegisterCommandsEvent event) {
        event.getDispatcher().register(Commands.literal("hub").executes(ctx -> {
            PrestigeActions.callHub(ctx.getSource().getPlayerOrException());
            return 1;
        }));
        event.getDispatcher().register(Commands.literal("sethome").executes(ctx -> {
            PrestigeActions.setHome(ctx.getSource().getPlayerOrException());
            return 1;
        }));
        event.getDispatcher().register(Commands.literal("lab").executes(ctx -> {
            Lab.open(ctx.getSource().getPlayerOrException());
            return 1;
        }));
        event.getDispatcher().register(Commands.literal("testkit").requires(s -> s.hasPermission(2))
                .then(Commands.literal("bosses").executes(ctx -> {
                    TestKit.bosses(ctx.getSource().getPlayerOrException());
                    return 1;
                }))
                .then(Commands.literal("dragon").executes(ctx -> {
                    TestKit.toDragon(ctx.getSource().getPlayerOrException());
                    return 1;
                }))
                .then(Commands.literal("guardian").executes(ctx -> {
                    TestKit.toGuardian(ctx.getSource().getPlayerOrException());
                    return 1;
                }))
                .then(Commands.argument("tier", IntegerArgumentType.integer(1, Dungeon.values().length)).executes(ctx -> {
                    TestKit.use(ctx.getSource().getPlayerOrException(), IntegerArgumentType.getInteger(ctx, "tier"));
                    return 1;
                })));
        event.getDispatcher().register(Commands.literal("prestige")
                .executes(ctx -> {
                    PacketDistributor.sendToPlayer(ctx.getSource().getPlayerOrException(), new OpenScreenPayload(OpenScreenPayload.PRESTIGE, ""));
                    return 1;
                })
                .then(Commands.literal("award").requires(s -> s.hasPermission(2))
                        .then(Commands.argument("points", LongArgumentType.longArg(1))
                                .executes(ctx -> award(ctx, null))
                                .then(Commands.argument("quest", StringArgumentType.word())
                                        .executes(ctx -> award(ctx, StringArgumentType.getString(ctx, "quest"))))))
                .then(Commands.literal("essence").requires(s -> s.hasPermission(2))
                        .then(Commands.argument("amount", LongArgumentType.longArg(1))
                                .executes(ctx -> essence(ctx, null))
                                .then(Commands.argument("quest", StringArgumentType.word())
                                        .executes(ctx -> essence(ctx, StringArgumentType.getString(ctx, "quest"))))))
                .then(Commands.literal("reach").requires(s -> s.hasPermission(2))
                        .then(Commands.argument("quest", StringArgumentType.word()).executes(ctx -> {
                            Lab.reach(ctx.getSource().getPlayerOrException(), StringArgumentType.getString(ctx, "quest"));
                            return 1;
                        })))
                .then(Commands.literal("resetlab").requires(s -> s.hasPermission(2))
                        .executes(ctx -> {
                            ServerPlayer player = ctx.getSource().getPlayerOrException();
                            LabPlayer lab = PrestigeData.get(player.server).lab(player.getUUID());
                            lab.balance = 0;
                            lab.recipes.clear();
                            lab.known.clear();
                            lab.paid.clear();
                            Teams.of(player).ifPresent(PrestigeActions::changed);
                            return done(ctx, "Your Quintessence and lab recipes are reset.");
                        }))
                .then(Commands.literal("finale").requires(s -> s.hasPermission(2))
                        .then(Commands.literal(Finale.RETURNED).executes(ctx -> finale(ctx, Finale.RETURNED)))
                        .then(Commands.literal(Finale.REPLACED).executes(ctx -> finale(ctx, Finale.REPLACED))))
                .then(Commands.literal("epilogue").executes(ctx -> {
                    Finale.replay(ctx.getSource().getPlayerOrException());
                    return 1;
                }))
                // Prestige XP is gone. Quests from before that still call this, so it stays and does nothing.
                .then(Commands.literal("addxp").requires(s -> s.hasPermission(2))
                        .then(Commands.argument("amount", LongArgumentType.longArg(1)).executes(ctx -> 1)))
                .then(Commands.literal("closeshop").requires(s -> s.hasPermission(2))
                        .executes(ctx -> {
                            Teams.of(ctx.getSource().getPlayerOrException()).ifPresent(mine -> {
                                mine.data().shopOpen = false;
                                PrestigeActions.changed(mine);
                            });
                            return done(ctx, "Key shop closed for your team.");
                        }))
                .then(Commands.literal("reset").requires(s -> s.hasPermission(2))
                        .executes(ctx -> {
                            ServerPlayer player = ctx.getSource().getPlayerOrException();
                            Teams.of(player).ifPresent(mine -> {
                                PrestigeData data = PrestigeData.get(player.server);
                                TeamPrestige fresh = new TeamPrestige();
                                fresh.island = mine.data().island;
                                fresh.home = mine.data().home;
                                fresh.homeYaw = mine.data().homeYaw;
                                data.teams.put(mine.team().getId(), fresh);
                                Teams.of(player).ifPresent(PrestigeActions::changed);
                            });
                            return done(ctx, "Points, keys, islands and prestige count reset for your team.");
                        }))
                .then(Commands.literal("rebuildhub").requires(s -> s.hasPermission(2))
                        .executes(ctx -> {
                            PrestigeData data = PrestigeData.get(ctx.getSource().getServer());
                            if (data.hubChecksum != 0) data.hubChecksum = -1;
                            try {
                                Hub.ensurePlaced(ctx.getSource().getServer().overworld());
                            } catch (IOException e) {
                                ctx.getSource().sendFailure(Component.literal(e.getMessage()));
                                return 0;
                            }
                            return done(ctx, "Hub rebuilt.");
                        })));
    }

    private static int finale(CommandContext<CommandSourceStack> ctx, String ending) throws CommandSyntaxException {
        Finale.play(ctx.getSource().getPlayerOrException(), ending);
        return 1;
    }

    private static int award(CommandContext<CommandSourceStack> ctx, String quest) throws CommandSyntaxException {
        long points = LongArgumentType.getLong(ctx, "points");
        if (!PrestigeActions.award(ctx.getSource().getPlayerOrException(), points, quest)) {
            ctx.getSource().sendFailure(Component.literal("Already paid in this run: " + quest));
            return 0;
        }
        return done(ctx, "Paid " + points + " prestige points to the team.");
    }

    private static int essence(CommandContext<CommandSourceStack> ctx, String quest) throws CommandSyntaxException {
        long amount = LongArgumentType.getLong(ctx, "amount");
        if (!Lab.pay(ctx.getSource().getPlayerOrException(), amount, quest)) {
            ctx.getSource().sendFailure(Component.literal("Already paid in this run: " + quest));
            return 0;
        }
        return done(ctx, "Paid " + amount + " Quintessence.");
    }

    private static int done(CommandContext<CommandSourceStack> ctx, String message) {
        ctx.getSource().sendSuccess(() -> Component.literal(message), false);
        return 1;
    }
}
