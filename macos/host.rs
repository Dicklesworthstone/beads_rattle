//! `shell/src/host.rt` for macOS on Apple silicon: the same names, with this system's numbers and calls. `macos/build.sh` puts it
//! in that file's place. No verdict is about it: it is Rust, compiled by rustc, and tested against `br`'s own macOS program.

use std::ffi::{CString, c_char, c_int};
use std::io::{Error, ErrorKind};
use std::os::unix::ffi::OsStrExt;
use std::path::Path;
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
}

/// The value of a `static`, for as long as the guard lives. Nothing that holds one panics, so there is no poison to mind.
pub fn taken<T>(it: &Mutex<T>) -> MutexGuard<'_, T> {
    it.lock().unwrap_or_else(PoisonError::into_inner)
}

/// The user that this process runs as. Linux asks `/proc/self` for it, which macOS doesn't have.
pub fn user() -> Option<u32> {
    Some(geteuid())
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
