# SPDX-License-Identifier: GPL-3.0-only

import logging
import os
from pathlib import Path

from shared.utils import CommandError, run

from .main_constants import RO_LIB_DIR, child_dirs, parent_dirs
from .mount_cmds import mount_erofs, mount_idbind_fuse, mount_idbind_norm, mount_overlay
from .mount_utils import dir_isactive

logger = logging.getLogger("filesystemd(rootfs_steps)")


def mount_step_base(user_dir: Path, suid_start: int, sgid_start: int, *_: int) -> None:
    logger.info("(1/3) Preparing base rootfs directories.")

    if user_dir.is_dir():
        for directory in parent_dirs:
            run(["umount", user_dir / directory], check=False)

        if dir_isactive(user_dir):
            raise RuntimeError("mounts present")

        run(["rm", "--one-file-system", "-rf", *user_dir.glob("*")], timeout=600)

    dir_tree = (
        ["rootfs"]
        + [
            f"overlay/{p}/{s}"
            for p in ("base", "data", "work")
            for s in ("rfs", *child_dirs)
        ]
        + [
            f"overlay/base/rfs/{s}"
            for s in ("home", "root", *child_dirs, "tmp", "run", "sys", "dev", "proc")
        ]
    )

    for directory in dir_tree:
        (user_dir / directory).mkdir(parents=True, exist_ok=True)

    os.chown(user_dir, suid_start, sgid_start)
    os.chmod(user_dir, 0o700)

    for path in user_dir.rglob("*"):
        os.chown(path, suid_start, sgid_start, follow_symlinks=False)

    base_dir = user_dir / "overlay/base"

    run(["mount", "--bind", base_dir, base_dir])
    run(["mount", "-o", "remount,bind,ro", base_dir])


def mount_step_lower(
    user_dir: Path, suid_start: int, sgid_start: int, suid_range: int, sgid_range: int
) -> None:
    logger.info("(2/3) Mounting lower rootfs directories.")

    mount_overlay(
        user_dir / "overlay/base/rfs",
        user_dir / "overlay/data/rfs",
        user_dir / "overlay/work/rfs",
        user_dir / "rootfs",
    )

    for directory in ("etc", "var"):
        mount_erofs(
            RO_LIB_DIR / "segments" / f"{directory}.dsk",
            user_dir / "overlay/base" / directory,
            suid_start=suid_start,
            suid_range=suid_range,
            sgid_start=sgid_start,
            sgid_range=sgid_range,
        )

    for directory in ("srv", "opt"):
        mount_idbind_norm(
            Path("/var") / directory,
            user_dir / "overlay/base" / directory,
            suid_start=suid_start,
            suid_range=suid_range,
            sgid_start=sgid_start,
            sgid_range=sgid_range,
        )

    mount_idbind_fuse(
        Path("/usr"),
        user_dir / "overlay/base/usr",
        suid_start=suid_start,
        sgid_start=sgid_start,
    )

    for directory in ("lib", "lib64"):
        mount_idbind_fuse(
            Path("/usr/lib"),
            user_dir / "overlay/base" / directory,
            suid_start=suid_start,
            sgid_start=sgid_start,
        )

    for directory in ("bin", "sbin"):
        mount_idbind_fuse(
            Path("/usr/bin"),
            user_dir / "overlay/base" / directory,
            suid_start=suid_start,
            sgid_start=sgid_start,
        )


def mount_step_upper(user_dir: Path, *_: int) -> None:
    logger.info("(3/3) Mounting upper rootfs directories.")

    for directory in ("etc", "var", "srv", "opt", "usr", "lib", "lib64", "bin", "sbin"):
        mount_overlay(
            user_dir / "overlay/base" / directory,
            user_dir / "overlay/data" / directory,
            user_dir / "overlay/work" / directory,
            user_dir / "rootfs" / directory,
        )


def unmount_step_recurse(user_dir: Path, *_: str) -> None:
    logger.info("(1/2) Unmounting rootfs directories.")

    for directory in parent_dirs:
        try:
            run(["umount", user_dir / directory], check=False, timeout=15)
        except (CommandError, OSError) as err:
            logger.warning("Failed to unmount directory %s.", err)


def unmount_step_clean(user_dir: Path, *_: str) -> None:
    logger.info("(2/2) Cleaning rootfs directories.")

    if dir_isactive(user_dir):
        raise RuntimeError("unhandled mounts present in rootfs")
    else:
        run(["rm", "--one-file-system", "-rf", *user_dir.glob("*")], timeout=600)
