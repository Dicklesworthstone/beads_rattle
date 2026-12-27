/* For legacy/db_crash_check.py on macOS, where there is no strace: kills the program before its $STOP_AT-th change of a file's name,
 * a rename or an unlink, and says on stderr which one that was.
 *
 *     cc -dynamiclib -O2 -arch arm64 -o build/macos/stop_at.dylib macos/stop_at.c
 *
 * The section __interpose is explained in fixed_clock.c.
 */
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static void count(const char *call, const char *name) {
    static long done;
    const char *text = getenv("STOP_AT");
    if (!text || ++done != strtol(text, NULL, 10)) return;
    const char *last = strrchr(name, '/');
    dprintf(2, "stop_at: %s %s\n", call, last ? last + 1 : name);
    kill(getpid(), SIGKILL);
    for (;;) pause();
}

static int my_rename(const char *from, const char *to) {
    count("rename", from);
    return rename(from, to);
}

static int my_unlink(const char *name) {
    count("unlink", name);
    return unlink(name);
}

#define INTERPOSE(mine, theirs)                                            \
    __attribute__((used, section("__DATA,__interpose"))) static struct {   \
        const void *mine_, *theirs_;                                       \
    } pair_##theirs = {(const void *)mine, (const void *)theirs}

INTERPOSE(my_rename, rename);
INTERPOSE(my_unlink, unlink);
