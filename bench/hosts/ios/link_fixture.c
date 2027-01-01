// Link-only placeholders. Supply a main only when the embedding app owns it.
#include <stdint.h>

#ifdef EMBEDDED_CONTROLLER
int main(void) { return 0; }
#else
int32_t zrowui_app_main(void) { return 0; }
int32_t zapp_thread_enter(void) { return 0; }
void zapp_thread_leave(void) {}
#endif
