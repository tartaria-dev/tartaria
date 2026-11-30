# SPDX-License-Identifier: GPL-3.0-only

import logging
import subprocess

from shared.utils import check_shutdown_state, run, shutdown

from .ctr_cmd import container_cmd
from .ctr_utils import user_hash

logger = logging.getLogger("containerd(main_monitor)")


def container_monitor() -> None:
    logger.info("Container process supervisor established.")
    
    while not shutdown.is_set():
        proc = subprocess.Popen(
            ["podman", "wait", f"subsystem-{user_hash}"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        try:
            while proc.poll() is None:
                if shutdown.wait(1):
                    proc.terminate()

                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()

                    break
        finally:
            if proc.poll() is None:
                proc.kill()
            proc.wait()

        check_shutdown_state()

        return_code = (
            run(
                [
                    "podman",
                    "container",
                    "inspect",
                    "--format",
                    "{{.State.ExitCode}}",
                    f"subsystem-{user_hash}",
                ],
                check=False,
            ).stdout.strip()
            or "unknown"
        )

        logger.info("Subsystem exited with code %s, restarting.", return_code)

        container_cmd(user_hash)
