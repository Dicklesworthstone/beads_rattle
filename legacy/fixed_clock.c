/* Makes a program believe that it is always $FIXED_CLOCK: seconds since 1970, and perhaps a dot and up to nine digits. Only the
 * wall clock: the monotonic one goes on, so that timeouts still work.
 *
 *     cc -shared -fPIC -O2 -o legacy/fixed_clock.so legacy/fixed_clock.c -ldl
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
#include <sys/time.h>
#include <time.h>

static struct timespec fixed(void) {
    struct timespec it = {0, 0};
    const char *text = getenv("FIXED_CLOCK");
    char *rest;
    if (!text) return it;
    it.tv_sec = (time_t)strtoll(text, &rest, 10);
    if (*rest == '.')
        for (long unit = 100000000; unit && rest[1] >= '0' && rest[1] <= '9'; unit /= 10) it.tv_nsec += (*++rest - '0') * unit;
    return it;
}

int clock_gettime(clockid_t id, struct timespec *ts) {
    static int (*real)(clockid_t, struct timespec *);
    if (id == CLOCK_REALTIME || id == CLOCK_REALTIME_COARSE) {
        *ts = fixed();
        return 0;
    }
    if (!real) real = (int (*)(clockid_t, struct timespec *))dlsym(RTLD_NEXT, "clock_gettime");
    return real(id, ts);
}

int gettimeofday(struct timeval *restrict tv, void *restrict tz) {
    (void)tz;
    tv->tv_sec = fixed().tv_sec;
    tv->tv_usec = fixed().tv_nsec / 1000;
    return 0;
}

time_t time(time_t *out) {
    time_t t = fixed().tv_sec;
    if (out) *out = t;
    return t;
}
