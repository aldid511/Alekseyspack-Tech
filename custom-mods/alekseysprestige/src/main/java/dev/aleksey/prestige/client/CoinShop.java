package dev.aleksey.prestige.client;

import dev.aleksey.prestige.AlekseysPrestige;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ScreenEvent;

/** Shows our shop window wherever Quest Shop would open its own. Kept apart so CoinShopScreen only loads with that mod. */
@EventBusSubscriber(modid = AlekseysPrestige.MODID, value = Dist.CLIENT)
public final class CoinShop {
    private CoinShop() {}

    @SubscribeEvent
    public static void onOpen(ScreenEvent.Opening event) {
        if (ModList.get().isLoaded("questshop")) CoinShopScreen.replace(event);
    }
}
