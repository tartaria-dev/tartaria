# SPDX-License-Identifier: GPL-3.0-only

import hashlib
import signal
import subprocess
import threading
from pathlib import Path

from shared.classes import CommandError, ShutdownRequested

shutdown = threading.Event()


def notify(*args):
    try:
        run(["systemd-notify", *args], check=False, timeout=5)
    except (CommandError, OSError):
        pass


def usr_calchash(user):
    machine_id = Path("/etc/machine-id").read_text().strip()
    return hashlib.sha256((machine_id + user).encode()).hexdigest()


def run(args, *, timeout=60, check=True, capture=True, input=None):
    try:
        return subprocess.run(
            args,
            timeout=timeout,
            check=check,
            input=input,
            capture_output=capture,
            text=True,
        )
    except subprocess.CalledProcessError as err:
        raise CommandError(args, err.returncode, (err.stderr or "").strip()) from err
    except subprocess.TimeoutExpired as err:
        raise CommandError(args, None, f"timed out after {timeout}s") from err


def check_shutdown_state():
    if shutdown.is_set():
        raise ShutdownRequested("shutdown requested by manager")


def install_shutdown_handler(event, on_shutdown=None):
    def handler(signum, frame):
        event.set()
        if on_shutdown:
            on_shutdown()

    signal.signal(signal.SIGTERM, handler)
