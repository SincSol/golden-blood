// Test-only producer. One outstanding thread, joined before reuse.
#include <stdint.h>
#ifdef _WIN32
#include <windows.h>
#else
#include <pthread.h>
#include <unistd.h>
#endif

extern uint64_t blood_ui_post_event(uint64_t, uint64_t, uint64_t, int64_t, int64_t);

static uint64_t target;
static int32_t accepted;
static void post(void) {
    accepted = (int32_t)blood_ui_post_event(target, 60003, 0, 0, 0);
}

#ifdef _WIN32
static HANDLE worker;
static DWORD WINAPI produce(void *unused) { (void)unused; post(); return 0; }
int32_t gb_probe_start(uint64_t handle) {
    target = handle;
    worker = CreateThread(NULL, 0, produce, NULL, 0, NULL);
    return worker != NULL;
}
int32_t gb_probe_join(void) {
    DWORD status = WaitForSingleObject(worker, INFINITE);
    CloseHandle(worker);
    return status == WAIT_OBJECT_0 ? accepted : -2;
}
// Windows has no descriptor watch. Expect a rejected registration.
int32_t gb_probe_descriptor(void) { return 0; }
int32_t gb_probe_signal(void) { return -1; }
void gb_probe_dispose(void) {}
#else
static pthread_t worker;
static void *produce(void *unused) { (void)unused; post(); return NULL; }
int32_t gb_probe_start(uint64_t handle) {
    target = handle;
    return pthread_create(&worker, NULL, produce, NULL) == 0;
}
int32_t gb_probe_join(void) {
    return pthread_join(worker, NULL) == 0 ? accepted : -2;
}
static int descriptors[2];
int32_t gb_probe_descriptor(void) {
    return pipe(descriptors) == 0 ? descriptors[0] : -1;
}
int32_t gb_probe_signal(void) {
    return write(descriptors[1], "x", 1) == 1;
}
void gb_probe_dispose(void) {
    close(descriptors[0]);
    close(descriptors[1]);
}
#endif
