# SPDX-License-Identifier: GPL-3.0-only

from pathlib import Path


def dir_isactive(directory: Path) -> bool:
    with open("/proc/self/mountinfo") as file:
        for line in file:
            fields = line.split()

            if fields[4].startswith(str(directory) + "/"):
                return True

    return False


def usr_get_subids(user: str, file: Path) -> tuple[int, int] | None:
    with open(file) as f:
        for line in f:
            if not line.strip():
                continue

            name, start, count = line.strip().split(":")

            if name == user:
                return int(start), int(count)

    return None
