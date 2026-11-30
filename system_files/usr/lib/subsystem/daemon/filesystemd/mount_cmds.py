# SPDX-License-Identifier: GPL-3.0-only

from pathlib import Path

from shared.utils import run


def mount_erofs(
    src: Path,
    dst: Path,
    *,
    suid_start: int,
    suid_range: int,
    sgid_start: int,
    sgid_range: int,
) -> None:
    run(
        [
            "mount",
            "--map-users",
            f"0:{suid_start}:{suid_range}",
            "--map-groups",
            f"0:{sgid_start}:{sgid_range}",
            "-o",
            "ro,acl,loop,user_xattr",
            "-t",
            "erofs",
            src,
            dst,
        ]
    )


def mount_overlay(lowerdir: Path, upperdir: Path, workdir: Path, dst: Path) -> None:
    run(
        [
            "mount",
            "-t",
            "overlay",
            "overlay",
            "-o",
            (f"index=off,lowerdir={lowerdir},upperdir={upperdir},workdir={workdir}"),
            dst,
        ]
    )


def mount_idbind_norm(
    src: Path,
    dst: Path,
    *,
    suid_start: int,
    suid_range: int,
    sgid_start: int,
    sgid_range: int,
) -> None:
    run(
        [
            "mount",
            "--bind",
            "--map-users",
            f"0:{suid_start}:{suid_range}",
            "--map-groups",
            f"0:{sgid_start}:{sgid_range}",
            "-o",
            "ro",
            src,
            dst,
        ]
    )


def mount_idbind_fuse(
    src: Path, dst: Path, *, suid_start: int, sgid_start: int
) -> None:
    run(
        [
            "bindfs",
            f"--uid-offset={suid_start}",
            f"--gid-offset={sgid_start}",
            "-o",
            "ro",
            src,
            dst,
        ]
    )
