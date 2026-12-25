package dev.aleksey.prestige.mixin;

import dev.aleksey.prestige.client.BookReturn;
import dev.ftb.mods.ftblibrary.ui.BaseScreen;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** FTB Library closes the open menu with every one of its screens. The quest book leaves it open: see BookReturn. */
@Mixin(value = BaseScreen.class, remap = false)
abstract class BaseScreenMixin {
    @Redirect(method = "closeGui", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/client/player/LocalPlayer;closeContainer()V"))
    private void alekseysprestige$keepMenuOpen(LocalPlayer player) {
        if (BookReturn.keepsMenuOpen()) {
            Minecraft.getInstance().setScreen(null);
        } else {
            player.closeContainer();
        }
    }
}
