package dev.aleksey.prestige.lab;

import moze_intel.projecte.api.ItemInfo;
import moze_intel.projecte.api.components.DataComponentProcessor;
import moze_intel.projecte.api.components.IDataComponentProcessor;
import moze_intel.projecte.api.proxy.IEMCProxy;
import net.minecraft.world.item.ItemStack;

/** Found and used by ProjectE itself: an item made in the lab is worth nothing. Only loaded when ProjectE is there. */
@DataComponentProcessor
public class LabMarkProcessor implements IDataComponentProcessor {
    @Override
    public String getName() {
        return "Transmutation Lab";
    }

    @Override
    public String getTranslationKey() {
        return "projecte.processor.alekseysprestige.made_in_lab";
    }

    @Override
    public String getDescription() {
        return "Items made in the hub's Transmutation Lab have no EMC value.";
    }

    @Override
    public long recalculateEMC(ItemInfo info, long currentEMC) {
        return info.getOrNull(LabMark.MADE_IN_LAB.get()) == null ? currentEMC : 0;
    }

    static long valueOf(ItemStack stack) {
        return IEMCProxy.INSTANCE.getValue(stack);
    }
}
