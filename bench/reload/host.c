// Test-only POSIX host. The owner thread is the only caller of image code.
#include <dlfcn.h>
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef uint64_t (*render_fn)(uint64_t);
static const unsigned host_revision = 1;

struct Pending {
    pthread_mutex_t lock;
    pthread_cond_t changed;
    int started, released;
    unsigned ticket;
};

static void *completion(void *arg) {
    struct Pending *p = arg;
    pthread_mutex_lock(&p->lock);
    p->started = 1;
    pthread_cond_signal(&p->changed);
    while (!p->released) pthread_cond_wait(&p->changed, &p->lock);
    pthread_mutex_unlock(&p->lock);
    return NULL;
}

static int dispatch(unsigned ticket, unsigned active, render_fn fn,
                    uint64_t counter, uint64_t *result) {
    if (ticket != active || !fn) return 0;
    *result = fn(counter);
    return 1;
}

int32_t fixture_serve(void) {
    unsigned generation = 0;
    uint64_t counter = 6;
    void *image = NULL;
    render_fn current = NULL;
    char path[4096];
    while (fgets(path, sizeof path, stdin)) {
        path[strcspn(path, "\n")] = 0;
        if (image) {
            struct Pending p = {PTHREAD_MUTEX_INITIALIZER, PTHREAD_COND_INITIALIZER,
                                0, 0, generation};
            pthread_t worker;
            if (pthread_create(&worker, NULL, completion, &p)) return 11;
            pthread_mutex_lock(&p.lock);
            while (!p.started) pthread_cond_wait(&p.changed, &p.lock);
            ++generation;
            p.released = 1;
            pthread_cond_signal(&p.changed);
            pthread_mutex_unlock(&p.lock);
            if (pthread_join(worker, NULL)) return 12;
            pthread_cond_destroy(&p.changed);
            pthread_mutex_destroy(&p.lock);
            uint64_t ignored = 0;
            if (dispatch(p.ticket, generation, current, counter, &ignored)) return 13;
            current = NULL;
            if (dlclose(image)) return 14;
        } else {
            ++counter;
            ++generation;
        }
        image = dlopen(path, RTLD_NOW | RTLD_LOCAL);
        if (!image) { fprintf(stderr, "%s\n", dlerror()); return 15; }
        current = (render_fn)dlsym(image, "fixture_value");
        uint64_t value = 0;
        if (!dispatch(generation, generation, current, counter, &value)) return 16;
        printf("%u %u %llu %llu\n", host_revision, generation,
               (unsigned long long)counter, (unsigned long long)value);
        fflush(stdout);
    }
    return image && dlclose(image) == 0 ? 0 : 17;
}
