# SPDX-License-Identifier: GPL-3.0-only

import getpass
import os
import socket

from shared.utils import check_shutdown_state, run, shutdown


def container_cmd(user_hash: str) -> None:
    if (
        run(
            ["podman", "container", "exists", f"subsystem-{user_hash}"], check=False
        ).returncode
        == 0
    ):
        run(["podman", "container", "rm", "-if", f"subsystem-{user_hash}"])

    uid = os.getuid()
    gid = os.getgid()
    home = os.environ["HOME"]
    user = getpass.getuser()
    name = f"subsystem-{user_hash}"
    urun = f"/run/user/{uid}"

    run(
        [
            "podman",
            "container",
            "run",
            "--init",
            "--detach",
            "--hostname",
            socket.gethostname(),
            "--name",
            name,
            "--privileged",
            "--security-opt",
            "label=disable",
            "--security-opt",
            "apparmor=unconfined",
            "--pids-limit=-1",
            "--user",
            "root:root",
            "--ipc",
            "host",
            "--network",
            "host",
            "--log-driver",
            "journald",
            "--label",
            "manager=distrobox",
            "--label",
            "distrobox.unshare_groups=1",
            "--env",
            "SHELL=fish",
            "--env",
            f"HOME={home}",
            "--env",
            f"LANG={os.environ.get('LANG', '')}",
            "--env",
            "container=podman",
            "--env",
            "TERMINFO_DIRS=/usr/share/terminfo:/run/host/usr/share/terminfo",
            "--env",
            f"DBUS_SESSION_BUS_ADDRESS=unix:path={urun}/bus",
            "--env",
            f"CONTAINER_ID={name}",
            "--volume",
            "/tmp:/tmp:rslave",
            "--volume",
            "/usr/bin/distrobox-init:/usr/bin/entrypoint:ro",
            "--volume",
            "/usr/lib/subsystem/bin/host-spawn:/usr/local/bin/host-spawn:ro",
            "--volume",
            "/usr/lib/subsystem/bin/synergy:/usr/local/bin/synergy:ro",
            "--volume",
            "/usr/lib/subsystem/bin/subsys:/usr/local/bin/subsys:ro",
            "--volume",
            f"{urun}:{urun}:rslave",
            "--volume",
            f"{home}:{home}:rslave",
            "--volume",
            "/:/run/host/:rslave",
            "--volume",
            "/dev:/dev:rslave",
            "--volume",
            "/sys:/sys:rslave",
            "--volume",
            "/var/log/journal",
            "--volume",
            "/etc/hosts:/etc/hosts:ro",
            "--volume",
            "/etc/resolv.conf:/etc/resolv.conf:ro",
            "--volume",
            "/etc/hostname:/etc/hostname:ro",
            "--volume",
            "/dev/null:/run/.distrobox.rootless:ro",
            "--volume",
            "/dev/null:/.containersetupdone:ro",
            "--runtime=crun",
            "--annotation",
            "run.oci.keep_original_groups=1",
            "--ulimit",
            "host",
            "--userns",
            "keep-id:size=65536",
            "--entrypoint",
            "/usr/bin/entrypoint",
            "--rootfs",
            f"/var/lib/subsystem/{user_hash}/rootfs",
            "--name",
            user,
            "--user",
            str(uid),
            "--group",
            str(gid),
            "--home",
            home,
            "--init",
            "0",
            "--nvidia",
            "0",
            "--pre-init-hooks",
            "",
            "--additional-packages",
            "",
            "--",
            "/usr/lib/subsystem/bin/ignition",
        ]
    )

    while True:
        check_shutdown_state()

        podlogs = run(["podman", "logs", f"subsystem-{user_hash}"]).stdout

        if any(
            line.startswith("container_setup_done") for line in podlogs.splitlines()
        ):
            break
        elif (
            str(
                run(
                    [
                        "podman",
                        "container",
                        "inspect",
                        "-f",
                        "{{.State.Running}}",
                        f"subsystem-{user_hash}",
                    ]
                ).stdout.strip()
            )
            != "true"
        ):
            raise RuntimeError("container exited prematurely")

        shutdown.wait(1)
