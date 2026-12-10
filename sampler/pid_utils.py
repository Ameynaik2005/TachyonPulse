"""Process ID validation helpers."""

import os


def validate_pid(pid: int) -> None:
    """Check that PID is positive and identifies a running process.

    Raises:
        ValueError: If PID is not positive.
        ProcessLookupError: If no process with that PID exists.
        PermissionError: If the process cannot be inspected.
    """
    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
        raise ValueError("PID must be a positive integer.")

    if os.name == "nt":
        # On Windows, do not use os.kill(pid, 0): os.kill has different
        # signal semantics there. OpenProcess checks whether the PID exists
        # and can be queried without sending a signal.
        import ctypes
        from ctypes import wintypes

        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        ERROR_ACCESS_DENIED = 5
        ERROR_INVALID_PARAMETER = 87
        ERROR_NOT_FOUND = 1168

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.OpenProcess.argtypes = (
            wintypes.DWORD,
            wintypes.BOOL,
            wintypes.DWORD,
        )
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
        kernel32.CloseHandle.restype = wintypes.BOOL

        handle = kernel32.OpenProcess(
            PROCESS_QUERY_LIMITED_INFORMATION, False, pid
        )
        if handle:
            kernel32.CloseHandle(handle)
            return

        error = ctypes.get_last_error()
        if error == ERROR_ACCESS_DENIED:
            raise PermissionError(f"Permission denied while checking PID {pid}.")
        if error in (ERROR_INVALID_PARAMETER, ERROR_NOT_FOUND):
            raise ProcessLookupError(f"No process found with PID {pid}.")
        raise OSError(error, f"Could not inspect PID {pid}.")

    # POSIX: signal 0 checks process existence without sending a real signal.
    os.kill(pid, 0)
