// Compile in place of the plain host translation unit only in the paired APKs.
#include "AndroidApp.h"
#include <android/log.h>
extern uint64_t gb_step(uint64_t, uint64_t);

static uint32_t timed_event(uint64_t handle, uint32_t kind, uint32_t mods,
                            int32_t a, int32_t b, uint64_t now, bool reduced,
                            const uint8_t *text, size_t length) {
    static unsigned tick;
    static uint64_t previous, frames[12], calls[12];
    uint32_t reply = blood_android_event(handle, kind, mods, a, b, now, reduced, text, length);
    if (kind != BLOOD_ANDROID_EV_TICK || tick > 12) return reply;
    if (tick) frames[tick - 1] = now - previous;
    previous = now;
    if (tick < 12) {
        calls[tick] = gb_step(handle, tick + 1);
        if (calls[tick++] == UINT64_MAX) {
            __android_log_print(ANDROID_LOG_ERROR, "GBPair", "Counter mismatch");
            tick = 13;
            return reply;
        }
        return reply | BLOOD_ANDROID_REQ_WANTS_FRAME;
    }
    ++tick;
    for (unsigned i = 0; i < 12; ++i)
        __android_log_print(ANDROID_LOG_INFO, "GBPair", "%u %llu %llu", i,
                            (unsigned long long)frames[i], (unsigned long long)calls[i]);
    return reply;
}

#define blood_android_event timed_event
#include "android/host/native_activity.c"
