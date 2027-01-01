// One controlled exchange in a disposable local test process.
#include <dlfcn.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

typedef uint64_t (*step_fn)(uint64_t);
static pthread_mutex_t owner = PTHREAD_MUTEX_INITIALIZER;
static void *image;
static step_fn step;
static unsigned generation = 1;
static unsigned calls;

// Both a real click and the held completion must pass the same generation gate.
static step_fn claim(unsigned ticket) {
    if (ticket != generation) return NULL;
    ++calls;
    return step;
}

static void *exchange(void *unused) {
    (void)unused;
    // The driver holds this completion until a replacement image exists.
    const unsigned pending_ticket = generation;
    puts("pending 1");
    if (getchar() != 's') return NULL;
    void *next = dlopen("./next.so", RTLD_LOCAL | RTLD_NOW);
    if (!next) { fprintf(stderr, "%s\n", dlerror()); exit(12); }
    step_fn replacement = (step_fn)dlsym(next, "fixture_value");
    if (!replacement) exit(13);

    // Taking this lock waits for any owner call to finish. Only the
    // worker can wait. The UI click handler uses trylock below.
    pthread_mutex_lock(&owner);
    if (calls != 1) exit(14);
    ++generation;
    if (claim(pending_ticket) != NULL) exit(15);
    void *old = image;
    image = next;
    step = replacement;
    pthread_mutex_unlock(&owner);
    if (dlclose(old)) exit(16);
    puts("retired 1 active 2");
    return NULL;
}

int32_t probe_ready(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    image = dlopen("./initial.so", RTLD_LOCAL | RTLD_NOW);
    if (!image) { fprintf(stderr, "%s\n", dlerror()); return 1; }
    step = (step_fn)dlsym(image, "fixture_value");
    if (!step) return 2;
    pthread_t worker;
    if (pthread_create(&worker, NULL, exchange, NULL)) return 3;
    return pthread_detach(worker);
}

uint64_t probe_click(uint64_t n) {
    if (pthread_mutex_trylock(&owner)) exit(17);
    uint64_t result = claim(generation)(n);
    printf("click %u %u %llu %llu\n", generation, calls, (unsigned long long)n,
           (unsigned long long)result);
    pthread_mutex_unlock(&owner);
    return result;
}
