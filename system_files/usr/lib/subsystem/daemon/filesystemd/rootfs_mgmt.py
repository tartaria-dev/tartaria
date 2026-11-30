# SPDX-License-Identifier: GPL-3.0-only

import logging
import pwd
from pathlib import Path

from shared.classes import OperationRefusedError
from shared.utils import (
    check_shutdown_state,
    run,
    usr_calchash,
)

from .main_constants import RW_LIB_DIR
from .mount_utils import dir_isactive, usr_get_subids
from .rootfs_steps import (
    mount_step_base,
    mount_step_lower,
    mount_step_upper,
    unmount_step_clean,
    unmount_step_recurse,
)

operational_users: set[str] = set()
logger = logging.getLogger("filesystemd(rootfs_mgmt)")


def rootfs_mount(user: str) -> None:
    user_hash = usr_calchash(user)
    user_dir = RW_LIB_DIR / user_hash

    if not user:
        raise ValueError("no target user given")
    elif (Path("/var/home") / user / ".config/subsystem/disable").exists():
        raise OperationRefusedError("target user has subsystem disabled")
    elif user in operational_users:
        raise OperationRefusedError("target user already has rootfs mounted")

    logger.info("Mounting rootfs for user %s...", user)

    suid = usr_get_subids(user, Path("/etc/subuid"))
    sgid = usr_get_subids(user, Path("/etc/subgid"))

    if suid is None or sgid is None:
        raise ValueError("target user has improper subuid/subgid config")

    suid_start, suid_range = suid
    sgid_start, sgid_range = sgid

    operational_users.add(user)

    try:
        for step in (mount_step_base, mount_step_lower, mount_step_upper):
            check_shutdown_state()
            step(user_dir, suid_start, sgid_start, suid_range, sgid_range)
    except Exception:
        logger.warning("Mount process failed, unmounting.")

        try:
            rootfs_unmount(user)
        except Exception:
            logger.exception("Unmount failed, manual intervention is required.")

        raise

    logger.info("Successfully mounted rootfs for user %s.", user)


def rootfs_unmount(user: str) -> None:
    user_hash = usr_calchash(user)
    user_dir = RW_LIB_DIR / user_hash

    if not user:
        raise ValueError("no target user given")
    elif not user_dir.is_dir():
        logger.warning("User %s does not have a rootfs, skipping unmount.", user)
        operational_users.discard(user)
        return
    elif user not in operational_users:
        raise OperationRefusedError("target user already has rootfs unmounted")

    logger.info("Unmounting rootfs for user %s...", user)

    for step in (unmount_step_recurse, unmount_step_clean):
        step(user_dir, user)

    operational_users.discard(user)

    logger.info("Successfully unmounted rootfs for user %s.", user)


def rootfs_clean_all() -> None:
    active_udirs = set()
    all_udirs = list(RW_LIB_DIR.glob("*"))

    logger.info("Cleaning root filesystems...")

    for entry in pwd.getpwall():
        if entry.pw_uid >= 1000 and entry.pw_uid != 65534:
            active_udirs.add(RW_LIB_DIR / usr_calchash(entry.pw_name))

    for directory in all_udirs:
        if directory not in active_udirs and not dir_isactive(directory):
            try:
                run(["rm", "--one-file-system", "-rf", directory], timeout=600)
            except Exception:
                logger.exception("Failed to clean %s.", directory)

    logger.info("Cleaned root filesystems.")


def rootfs_unmount_all() -> None:
    logger.info("Unmounting root filesystems...")
    
    for user in list(operational_users):
        try:
            rootfs_unmount(user)
        except Exception:
            logger.exception("Unmount operation failed for %s.", user)

    logger.info("Unmounted root filesystems.")
