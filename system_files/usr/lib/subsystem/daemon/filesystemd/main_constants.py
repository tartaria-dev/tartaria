# SPDX-License-Identifier: GPL-3.0-only

from pathlib import Path
from typing import Final

RW_LIB_DIR: Final = Path("/var/lib/subsystem")
RO_LIB_DIR: Final = Path("/usr/lib/subsystem")

child_dirs: Final = ("bin", "sbin", "lib", "lib64", "etc", "var", "srv", "opt", "usr")
parent_dirs: Final = tuple(
    f"{base}/{sub}" for base in ("rootfs", "overlay/base") for sub in child_dirs
) + ("rootfs", "overlay/base")
