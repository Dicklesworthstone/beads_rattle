//! `shell/src/host.rt` for macOS on Apple silicon: the same names, with this system's numbers and calls. `macos/build.sh` puts it
//! in that file's place. No verdict is about it: it is Rust, compiled by rustc, and tested against `br`'s own macOS program.

use std::ffi::{CString, c_char, c_int, c_ulong};
use std::fs::File;
use std::io::{self, Error, ErrorKind};
use std::os::fd::{AsFd, AsRawFd};
use std::os::unix::ffi::OsStrExt;
use std::path::Path;
use std::process::{Command, Stdio};
use std::sync::{Mutex, MutexGuard, PoisonError};

/// The target that `br version` names: `br`'s own, for this system.
pub const TARGET: &[u8] = b"aarch64-apple-darwin";

/// `O_NONBLOCK`, from <sys/fcntl.h>.
pub const NO_WAIT: i32 = 0x0000_0004;

/// `O_NOFOLLOW`, from <sys/fcntl.h>.
pub const NO_FOLLOW: i32 = 0x0000_0100;

/// From <sys/fcntl.h> and <sys/unistd.h>.
const AT_FDCWD: c_int = -2;
const AT_EACCESS: c_int = 0x0010;
const W_OK: c_int = 1 << 1;
const X_OK: c_int = 1 << 0;

unsafe extern "C" {
    safe fn geteuid() -> u32;
    fn faccessat(fd: c_int, path: *const c_char, mode: c_int, flag: c_int) -> c_int;
    fn ioctl(fd: c_int, request: c_ulong, ...) -> c_int;
    fn fcntl(fd: c_int, command: c_int, ...) -> c_int;
}

/// `TIOCGWINSZ`, from <sys/ttycom.h>, which asks a terminal for its size.
const ASK_SIZE: c_ulong = 0x4008_7468;

/// How many columns the terminal says it has: the one that this process belongs to, or without one what it writes to
/// (`window_size` of crossterm 0.29). It may say 0. `None` where there is no terminal.
pub fn columns() -> Option<u64> {
    match File::open("/dev/tty") {
        Ok(file) => columns_of(&file),
        Err(_) => columns_of(&io::stdout()),
    }
}

/// Four numbers of 16 bits: rows, columns, and the size in dots.
fn columns_of<T: AsFd>(it: &T) -> Option<u64> {
    let mut size = [0u16; 4];
    // SAFETY: the descriptor is open as long as `it` is borrowed, and the call writes a `struct winsize`, four numbers of 16 bits.
    let answer = unsafe { ioctl(it.as_fd().as_raw_fd(), ASK_SIZE, size.as_mut_ptr()) };
    (answer == 0).then_some(u64::from(size[1]))
}

/// The value of a `static`, for as long as the guard lives. Nothing that holds one panics, so there is no poison to mind.
pub fn taken<T>(it: &Mutex<T>) -> MutexGuard<'_, T> {
    it.lock().unwrap_or_else(PoisonError::into_inner)
}

/// The user that this process runs as. Linux asks `/proc/self` for it, which macOS doesn't have.
pub fn user() -> Option<u32> {
    Some(geteuid())
}

/// When the window of git's `--since="HOURS hours ago"` begins, or None if nothing is in it. Apple's git (2.50.1) multiplies in 64 bits,
/// where the usual one of Linux wraps at 32, and takes a time before 1970 for one far ahead, as that does. But a year before 1900 is to
/// it none at all, and it puts this year there, or the last one for a month that is still to come (`update_tm` in its `date.c`). It
/// reckons in local time and this in UTC, which only those windows of more than 126 years can show.
pub fn git_since(now: i64, hours: u64) -> Option<i64> {
    let start = now.saturating_sub(i64::try_from(hours).unwrap_or(i64::MAX).saturating_mul(3600));
    let (year, month, day) = civil(start.div_euclid(86_400));
    if year >= 1900 {
        return (start >= 0).then_some(start);
    }
    let (this_year, this_month, _) = civil(now.div_euclid(86_400));
    let year = if month > this_month { this_year - 1 } else { this_year };
    Some(days_to(year, month, day) * 86_400 + start.rem_euclid(86_400))
}

/// Year, month and day of a day counted from 1970-01-01, in the Gregorian calendar also before there was one.
fn civil(days: i64) -> (i64, i64, i64) {
    let days = days + 719_468;
    let era = days.div_euclid(146_097);
    let of_era = days.rem_euclid(146_097);
    let year = (of_era - of_era / 1460 + of_era / 36_524 - of_era / 146_096) / 365;
    let of_year = of_era - (365 * year + year / 4 - year / 100);
    let month = (5 * of_year + 2) / 153;
    let day = of_year - (153 * month + 2) / 5 + 1;
    let month = if month < 10 { month + 3 } else { month - 9 };
    (year + era * 400 + i64::from(month <= 2), month, day)
}

/// The day counted from 1970-01-01. The 29th of February of a year that has none is the 1st of March, as for `mktime`.
fn days_to(year: i64, month: i64, day: i64) -> i64 {
    let year = if month <= 2 { year - 1 } else { year };
    let of_era = year.rem_euclid(400);
    let of_year = (153 * (if month > 2 { month - 3 } else { month + 9 }) + 2) / 5 + day - 1;
    year.div_euclid(400) * 146_097 + of_era * 365 + of_era / 4 - of_era / 100 + of_year - 719_468
}

/// What the system says of a file name that it can't have: on APFS every name is UTF-8.
pub fn name_refused(path: &Path) -> Option<&'static [u8]> {
    match path.to_str() {
        Some(_) => None,
        None => Some(b"Illegal byte sequence (os error 92)"),
    }
}

/// Whether this program can start another one here.
pub const CAN_START: bool = true;

/// What another program answered: its exit status, unless a signal ended it, and what it wrote.
pub struct Ran {
    pub code: Option<i32>,
    pub out: Vec<u8>,
    pub err: Vec<u8>,
}

/// Runs PROGRAM, found as a shell finds it, with these words and nothing to read. `None` if it can't be started.
pub fn ran(program: &str, words: &[String]) -> Option<Ran> {
    let done = Command::new(program).args(words).stdin(Stdio::null()).output().ok()?;
    Some(Ran { code: done.status.code(), out: done.stdout, err: done.stderr })
}

/// What `range_lock` asks for: to give the range back, to have it with others, or to have it alone.
#[derive(Clone, Copy, PartialEq)]
pub enum Range {
    Free,
    Share,
    Own,
}

/// `F_OFD_SETLK`, from <sys/fcntl.h>, and its `struct flock`.
const F_OFD_SETLK: c_int = 90;

#[repr(C)]
struct Flock {
    start: i64,
    length: i64,
    process: c_int,
    kind: i16,
    whence: i16,
}

/// Asks for a lock on LENGTH bytes of FILE from START on, and waits for nobody. `Some(false)` where another one has it, and `None`
/// where there are no such locks. SQLite's locks are of this kind, but belong to a process, which loses them as it closes any of its
/// handles of the file. These belong to FILE alone, until it is closed, and the two kinds see each other.
pub fn range_lock(file: &File, how: Range, start: u32, length: u32) -> Option<bool> {
    let kind = match how {
        Range::Share => 1,
        Range::Free => 2,
        Range::Own => 3,
    };
    let ask = Flock { start: i64::from(start), length: i64::from(length), process: 0, kind, whence: 0 };
    // SAFETY: the descriptor is open as long as `file` is borrowed, and the call reads one `struct flock`.
    if unsafe { fcntl(file.as_raw_fd(), F_OFD_SETLK, &raw const ask) } == 0 {
        return Some(true);
    }
    match Error::last_os_error().raw_os_error() {
        // `EAGAIN`, or `EACCES`
        Some(35 | 13) => Some(false),
        _ => None,
    }
}

/// Whether this process can't make files in the folder at `path`. Linux asks for a file without a name (`O_TMPFILE`), which macOS
/// doesn't have, so this asks for the right to write there, as the effective user. It leaves nothing behind either.
pub fn is_folder_shut(path: &Path) -> bool {
    let Ok(name) = CString::new(path.as_os_str().as_bytes()) else {
        return false;
    };
    // SAFETY: `name` ends with a NUL and lives through the call, which only reads it.
    if unsafe { faccessat(AT_FDCWD, name.as_ptr(), W_OK | X_OK, AT_EACCESS) } == 0 {
        return false;
    }
    let kind = Error::last_os_error().kind();
    kind == ErrorKind::PermissionDenied || kind == ErrorKind::ReadOnlyFilesystem
}
