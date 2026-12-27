/* legacy/fixed_clock.c for macOS: makes a program believe that it is always $FIXED_CLOCK, seconds since 1970 and perhaps a dot and
 * up to nine digits. Only the wall clock: the monotonic one goes on, so that timeouts still work.
 *
 *     cc -dynamiclib -O2 -arch arm64 -o build/macos/fixed_clock.dylib macos/fixed_clock.c
 *
 * On Linux LD_PRELOAD puts a function before the C library's. On macOS each library names the one it calls its functions in, so
 * DYLD_INSERT_LIBRARIES alone changes nothing: the pairs in the section __interpose do. dyld takes neither for a program of the
 * system's or one with the hardened runtime. `br`'s is signed ad hoc, without it. A library's own calls aren't interposed, so the
 * functions below reach the real clock.
 */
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

static int my_clock_gettime(clockid_t id, struct timespec *ts) {
    if (id != CLOCK_REALTIME) return clock_gettime(id, ts);
    *ts = fixed();
    return 0;
}

static int my_gettimeofday(struct timeval *restrict tv, void *restrict tz) {
    struct timespec now = fixed();
    (void)tz;
    tv->tv_sec = now.tv_sec;
    tv->tv_usec = (suseconds_t)(now.tv_nsec / 1000);
    return 0;
}

static time_t my_time(time_t *out) {
    time_t t = fixed().tv_sec;
    if (out) *out = t;
    return t;
}

#define INTERPOSE(mine, theirs)                                            \
    __attribute__((used, section("__DATA,__interpose"))) static struct {   \
        const void *mine_, *theirs_;                                       \
    } pair_##theirs = {(const void *)mine, (const void *)theirs}

INTERPOSE(my_clock_gettime, clock_gettime);
INTERPOSE(my_gettimeofday, gettimeofday);
INTERPOSE(my_time, time);
