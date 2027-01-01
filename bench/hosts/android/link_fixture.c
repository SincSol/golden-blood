// Link-only application boundaries. No renderer, production runtime or installation.
#ifdef NATIVE_ACTIVITY
#include "AndroidApp.h"

uint64_t blood_android_open(const uint8_t *snapshot, size_t size) { return 0; }
bool blood_android_close(uint64_t handle) { return false; }
uint32_t blood_android_event(uint64_t handle, uint32_t kind, uint32_t mods,
                             int32_t a, int32_t b, uint64_t now, bool reduced,
                             const uint8_t *text, size_t length) { return 0; }
uint64_t blood_android_snapshot(uint64_t handle, uint8_t *out, size_t cap) { return 0; }
int32_t blood_last_trap_code(void) { return 0; }
const char *blood_last_trap_msg(void) { return "link fixture"; }
#else
#include <stdint.h>

int32_t zrowui_app_main(void) { return 0; }
int32_t zapp_thread_enter(void) { return 0; }
void zapp_thread_leave(void) {}
#endif
