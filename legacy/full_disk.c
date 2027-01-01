/* A disk that is soon full, for legacy/db_full_check.py: the files below $FULL_UNDER may grow by $FULL_AFTER bytes in this process, counted in
 * blocks of 4,096. What would make them grow further fails with ENOSPC. Bytes inside a file's size can still be written, as on a file system
 * that writes in place, and what is removed or cut off gives its blocks back. What failed is noted in $FULL_LOG, if that is set.
 *
 *     cc -shared -fPIC -O1 -o legacy/full_disk.so legacy/full_disk.c -ldl
 */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <sys/uio.h>
#include <unistd.h>

#define REAL(name, type) static __typeof__(type) real; if (!real) real = (__typeof__(type))dlsym(RTLD_NEXT, name)

static long long grown;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;

static long long blocks(long long size) { return (size + 4095) / 4096 * 4096; }

static void freed(long long size) {
    pthread_mutex_lock(&lock);
    grown -= size;
    pthread_mutex_unlock(&lock);
}

static void note(const char *what, const char *name) {
    const char *log = getenv("FULL_LOG");
    char line[PATH_MAX + 64];
    if (!log) return;
    int out = (int)syscall(SYS_openat, AT_FDCWD, log, O_WRONLY | O_CREAT | O_APPEND | O_CLOEXEC, 0644);
    if (out < 0) return;
    int size = snprintf(line, sizeof line, "%s %s\n", what, name);
    syscall(SYS_write, out, line, (size_t)size);
    syscall(SYS_close, out);
}

/* 0 if `fd` may have its end at `end`, else -1 with errno. */
static int may_end(int fd, long long end, const char *what) {
    const char *under = getenv("FULL_UNDER"), *after = getenv("FULL_AFTER");
    char link[64], path[PATH_MAX];
    struct stat now;
    if (!under || !after || fstat(fd, &now) != 0 || !S_ISREG(now.st_mode)) return 0;
    snprintf(link, sizeof link, "/proc/self/fd/%d", fd);
    ssize_t length = readlink(link, path, sizeof path - 1);
    if (length <= 0) return 0;
    path[length] = 0;
    long long more = blocks(end) - blocks(now.st_size);
    if (strncmp(path, under, strlen(under)) != 0 || more <= 0) return 0;
    pthread_mutex_lock(&lock);
    int is_refused = grown + more > atoll(after);
    if (!is_refused) grown += more;
    pthread_mutex_unlock(&lock);
    if (!is_refused) return 0;
    note(what, path + strlen(under));
    errno = ENOSPC;
    return -1;
}

static long long end_after(int fd, long long more) {
    struct stat now;
    int flags = fcntl(fd, F_GETFL);
    if (flags >= 0 && (flags & O_APPEND) && fstat(fd, &now) == 0) return now.st_size + more;
    off_t at = lseek(fd, 0, SEEK_CUR);
    return at < 0 ? more : at + more;
}

static long long size_of(const struct iovec *parts, int count) {
    long long size = 0;
    for (int i = 0; i < count; i++) size += parts[i].iov_len;
    return size;
}

ssize_t write(int fd, const void *data, size_t size) {
    REAL("write", ssize_t (*)(int, const void *, size_t));
    return may_end(fd, end_after(fd, size), "write") ? -1 : real(fd, data, size);
}
ssize_t writev(int fd, const struct iovec *parts, int count) {
    REAL("writev", ssize_t (*)(int, const struct iovec *, int));
    return may_end(fd, end_after(fd, size_of(parts, count)), "writev") ? -1 : real(fd, parts, count);
}
ssize_t pwrite(int fd, const void *data, size_t size, off_t at) {
    REAL("pwrite", ssize_t (*)(int, const void *, size_t, off_t));
    return may_end(fd, at + (long long)size, "pwrite") ? -1 : real(fd, data, size, at);
}
ssize_t pwrite64(int fd, const void *data, size_t size, off64_t at) {
    REAL("pwrite64", ssize_t (*)(int, const void *, size_t, off64_t));
    return may_end(fd, at + (long long)size, "pwrite64") ? -1 : real(fd, data, size, at);
}
ssize_t pwritev(int fd, const struct iovec *parts, int count, off_t at) {
    REAL("pwritev", ssize_t (*)(int, const struct iovec *, int, off_t));
    return may_end(fd, at + size_of(parts, count), "pwritev") ? -1 : real(fd, parts, count, at);
}
ssize_t pwritev64(int fd, const struct iovec *parts, int count, off64_t at) {
    REAL("pwritev64", ssize_t (*)(int, const struct iovec *, int, off64_t));
    return may_end(fd, at + size_of(parts, count), "pwritev64") ? -1 : real(fd, parts, count, at);
}
int posix_fallocate(int fd, off_t at, off_t size) {
    REAL("posix_fallocate", int (*)(int, off_t, off_t));
    return may_end(fd, at + size, "posix_fallocate") ? ENOSPC : real(fd, at, size);
}
int fallocate(int fd, int mode, off_t at, off_t size) {
    REAL("fallocate", int (*)(int, int, off_t, off_t));
    return may_end(fd, at + size, "fallocate") ? -1 : real(fd, mode, at, size);
}

/* A file that is cut off. Made longer it takes no blocks, until somebody writes there: that isn't counted. */
static int cut(int fd, off_t to, int (*real)(int, off_t)) {
    struct stat now;
    int is_known = getenv("FULL_UNDER") && fstat(fd, &now) == 0;
    int done = real(fd, to);
    if (done == 0 && is_known && blocks(to) < blocks(now.st_size)) freed(blocks(now.st_size) - blocks(to));
    return done;
}
int ftruncate(int fd, off_t to) {
    REAL("ftruncate", int (*)(int, off_t));
    return cut(fd, to, real);
}
int ftruncate64(int fd, off64_t to) {
    REAL("ftruncate64", int (*)(int, off_t));
    return cut(fd, to, real);
}

/* What goes with the last name of a file. Somebody may still have it open, and keep its blocks on a real disk; here it doesn't. */
static long long held_by(const char *path) {
    const char *under = getenv("FULL_UNDER");
    char whole[PATH_MAX];
    struct stat now;
    if (!under || lstat(path, &now) != 0 || !S_ISREG(now.st_mode) || now.st_nlink != 1 || !realpath(path, whole)) return 0;
    return strncmp(whole, under, strlen(under)) == 0 ? blocks(now.st_size) : 0;
}
int rename(const char *from, const char *to) {
    REAL("rename", int (*)(const char *, const char *));
    long long size = held_by(to);
    int done = real(from, to);
    if (done == 0) freed(size);
    return done;
}
int unlink(const char *path) {
    REAL("unlink", int (*)(const char *));
    long long size = held_by(path);
    int done = real(path);
    if (done == 0) freed(size);
    return done;
}

/* Copies inside the system would go past the counting. The callers then read and write. */
ssize_t copy_file_range(int from, off64_t *a, int to, off64_t *b, size_t size, unsigned flags) { errno = ENOSYS; return -1; }
ssize_t sendfile(int to, int from, off_t *at, size_t size) { errno = EINVAL; return -1; }
ssize_t sendfile64(int to, int from, off64_t *at, size_t size) { errno = EINVAL; return -1; }
