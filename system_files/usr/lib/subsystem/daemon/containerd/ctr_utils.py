# SPDX-License-Identifier: GPL-3.0-only

import os
import pwd
import socket

from shared.utils import run, usr_calchash

user_hash = usr_calchash(pwd.getpwuid(os.getuid()).pw_name)


def get_filesystemd_state() -> str:
    return run(
        ["systemctl", "is-failed", "subsystem-filesystemd"], check=False, timeout=10
    ).stdout.strip()


def filesystemd_call(action: str, timeout: float = 120) -> str:
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        sock.connect("/run/subsystem-filesystemd/fsrequests.sock")
        sock.sendall(f"{action}\n".encode())

        with sock.makefile("r") as reply:
            return reply.readline().strip()
