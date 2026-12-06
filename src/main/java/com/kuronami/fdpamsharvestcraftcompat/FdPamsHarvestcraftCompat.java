package com.kuronami.fdpamsharvestcraftcompat;

import com.mojang.logging.LogUtils;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;

import org.slf4j.Logger;

/**
 * Farmer's Delight &amp; Pam's HarvestCraft 2 Compat
 *
 * Data-only addon: every bridge lives in {@code data/c/tags/item/} tag files.
 * The files add Pam's HarvestCraft 2 ingredients to the {@code c:} tags that
 * Farmer's Delight recipes read, and Farmer's Delight ingredients to the
 * {@code c:} tags that Pam's HarvestCraft 2 recipes read. Each tag value that
 * names a Pam's tag carries {@code "required": false}, so a game with only
 * Pam's Food Core still loads.
 */
@Mod(FdPamsHarvestcraftCompat.MODID)
public final class FdPamsHarvestcraftCompat {

    public static final String MODID = "fd_pams_harvestcraft_compat";
    public static final Logger LOGGER = LogUtils.getLogger();

    public FdPamsHarvestcraftCompat(IEventBus modEventBus, ModContainer modContainer) {
        LOGGER.info("Farmer's Delight & Pam's HarvestCraft 2 Compat loaded: tag bridges are data-driven");
    }
}
