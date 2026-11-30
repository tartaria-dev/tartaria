# SPDX-License-Identifier: GPL-3.0-only

import hashlib
import logging
import signal
import subprocess
import threading
from _collections_abc import Callable, Sequence
from pathlib import Path
from types import FrameType

from shared.classes import CommandError, ShutdownRequested

shutdown = threading.Event()


def logging_config() -> None:
    logging.basicConfig(
        level=logging.INFO, format="[%(levelname).4s] %(name)s: %(message)s"
    )


def notify(*args: str) -> None:
    try:
        run(["systemd-notify", *args], check=False, timeout=5)
    except (CommandError, OSError):
        pass


def usr_calchash(user: str) -> str:
    machine_id = Path("/etc/machine-id").read_text().strip()
    return hashlib.sha256((machine_id + user).encode()).hexdigest()


def run(
    args: Sequence[str | Path],
    *,
    timeout: float = 60,
    check: bool = True,
    capture: bool = True,
    input: str | None = None,
) -> subprocess.CompletedProcess[str]:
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


def check_shutdown_state() -> None:
    if shutdown.is_set():
        raise ShutdownRequested("shutdown requested by manager")


def install_shutdown_handler(
    event: threading.Event, on_shutdown: Callable[[], None] | None = None
) -> None:
    def handler(signum: int, frame: FrameType | None) -> None:
        event.set()
        if on_shutdown:
            on_shutdown()

    signal.signal(signal.SIGTERM, handler)
