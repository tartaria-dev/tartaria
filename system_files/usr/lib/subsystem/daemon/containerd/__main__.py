# SPDX-License-Identifier: GPL-3.0-only

import logging
import os
import sys

from shared.classes import ShutdownRequested
from shared.utils import install_shutdown_handler, logging_config, notify, shutdown

from .main_mgmt import container_start, container_stop
from .main_monitor import container_monitor

logger = logging.getLogger("containerd(main)")


def attempt_shutdown(exit_code: int = 0) -> None:
    notify("--status", "Stopping...")
    logger.info("=== Shutting down... ===")

    try:
        container_stop()
    except Exception:
        logger.exception("Shutdown failed, manual intervention is required.")
        exit_code = 1

    notify("--status", "Stopped.")
    logger.info("=== Shutted down. ===")

    sys.exit(exit_code)


def main() -> None:
    logging_config()

    if os.geteuid() == 0:
        logger.critical("Please do not run this as an administrator.")
        raise SystemExit(77)

    if not os.environ.get("INVOCATION_ID"):
        logger.critical("This cannot be run outside of systemd.")
        raise SystemExit(78)

    install_shutdown_handler(shutdown)

    notify("--status", "Starting...")
    logger.info("=== Starting up... ===")

    try:
        container_start()
    except ShutdownRequested:
        logger.info("Received SIGTERM, shutting down.")
        attempt_shutdown()
    except Exception:
        logger.exception("Startup failed, exiting.")
        attempt_shutdown(1)

    notify("--ready", "--status", "Subsystem is running.")
    logger.info("=== Started up. ===")

    try:
        container_monitor()
    except ShutdownRequested:
        logger.info("Received SIGTERM, shutting down.")
    except Exception:
        logger.exception("Subsystem failed unexpectedly, shutting down.")
        attempt_shutdown(1)

    attempt_shutdown()


if __name__ == "__main__":
    main()
