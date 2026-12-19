"""Lightweight process monitoring for Linux systems."""

import os
import time
from typing import Callable, Iterable, Optional


SUSPICIOUS_NAMES = {
    "nc",
    "ncat",
    "netcat",
    "socat",
    "cryptominer",
    "xmrig",
}

SUSPICIOUS_PATTERNS = (
    "netcat",
    "ncat",
    "/dev/tcp/",
    "reverse_shell",
)


def read_processes(proc_root="/proc") -> list:
    """Read basic process information from Linux procfs.

    Returns an empty list on unsupported systems or if procfs is unavailable.
    """
    if not os.path.isdir(proc_root):
        return []

    processes = []
    try:
        entries = os.listdir(proc_root)
    except OSError:
        return []

    for entry in entries:
        if not entry.isdigit():
            continue

        pid = int(entry)
        process_dir = os.path.join(proc_root, entry)
        name = ""
        cmdline = ""

        try:
            with open(os.path.join(process_dir, "comm"), "r", encoding="utf-8") as comm:
                name = comm.read().strip()
            with open(os.path.join(process_dir, "cmdline"), "rb") as cmdline_file:
                cmdline = cmdline_file.read().replace(b"\x00", b" ").decode(
                    "utf-8", errors="replace"
                ).strip()
        except OSError:
            continue

        processes.append({"pid": pid, "name": name, "cmdline": cmdline})

    return sorted(processes, key=lambda process: process["pid"])


def get_running_processes(proc_root="/proc") -> list:
    """Return the currently running processes."""
    return read_processes(proc_root)


def is_suspicious_process(process) -> bool:
    """Return whether a process matches a known suspicious name or pattern."""
    if isinstance(process, dict):
        name = str(process.get("name", "")).lower()
        cmdline = str(process.get("cmdline", "")).lower()
    else:
        name = str(getattr(process, "name", "")).lower()
        cmdline = str(getattr(process, "cmdline", "")).lower()

    if name in SUSPICIOUS_NAMES:
        return True
    return any(pattern in name or pattern in cmdline for pattern in SUSPICIOUS_PATTERNS)


def detect_anomalies(processes: Optional[Iterable] = None, proc_root="/proc") -> list:
    """Return processes that look suspicious."""
    if processes is None:
        processes = read_processes(proc_root)
    return [process for process in processes if is_suspicious_process(process)]


def scan_processes(proc_root="/proc") -> list:
    """Compatibility alias for one process-scan pass."""
    return detect_anomalies(proc_root=proc_root)


def monitor_processes(
    interval=5,
    proc_root="/proc",
    callback: Optional[Callable[[dict], None]] = None,
):
    """Monitor processes and call callback once for each suspicious process."""
    if interval < 0:
        raise ValueError("interval must be non-negative")

    try:
        while True:
            for process in detect_anomalies(proc_root=proc_root):
                if callback is not None:
                    callback(process)
            time.sleep(interval)
    except KeyboardInterrupt:
        return


def main():
    return monitor_processes()


if __name__ == "__main__":
    main()