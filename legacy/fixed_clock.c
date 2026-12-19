/* Makes a program believe that it is always the second $FIXED_CLOCK. Only the wall clock: the
 * monotonic one goes on, so that timeouts still work.
 *
 *     cc -shared -fPIC -O2 -o legacy/fixed_clock.so legacy/fixed_clock.c -ldl
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
#include <sys/time.h>
#include <time.h>

static time_t fixed(void) {
    const char *text = getenv("FIXED_CLOCK");
    return text ? (time_t)atoll(text) : 0;
}

int clock_gettime(clockid_t id, struct timespec *ts) {
    static int (*real)(clockid_t, struct timespec *);
    if (id == CLOCK_REALTIME || id == CLOCK_REALTIME_COARSE) {
        ts->tv_sec = fixed();
        ts->tv_nsec = 0;
        return 0;
    }
    if (!real) real = (int (*)(clockid_t, struct timespec *))dlsym(RTLD_NEXT, "clock_gettime");
    return real(id, ts);
}

int gettimeofday(struct timeval *restrict tv, void *restrict tz) {
    (void)tz;
    tv->tv_sec = fixed();
    tv->tv_usec = 0;
    return 0;
}

time_t time(time_t *out) {
    time_t t = fixed();
    if (out) *out = t;
    return t;
}
