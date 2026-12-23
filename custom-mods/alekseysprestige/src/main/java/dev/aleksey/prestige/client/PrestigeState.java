package dev.aleksey.prestige.client;

import dev.aleksey.prestige.net.PrestigeSyncPayload;

/** Client copy of the team's prestige state. Plain data, safe to load on either side. */
public final class PrestigeState {
    private static volatile PrestigeSyncPayload current = PrestigeSyncPayload.EMPTY;

    private PrestigeState() {}

    public static void update(PrestigeSyncPayload payload) {
        current = payload;
    }

    public static PrestigeSyncPayload get() {
        return current;
    }

    public static void clear() {
        current = PrestigeSyncPayload.EMPTY;
    }
}
