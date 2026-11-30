# SPDX-License-Identifier: GPL-3.0-only

import logging
import os
import socketserver
import threading
from pathlib import Path

from shared.utils import install_shutdown_handler, logging_config, notify, shutdown

from .main_handler import RequestHandler
from .rootfs_mgmt import rootfs_clean_all, rootfs_unmount_all

logger = logging.getLogger("filesystemd(main)")


def main() -> None:
    logging_config()

    if os.geteuid() != 0:
        logger.critical("Please run this as an administrator.")
        raise SystemExit(77)

    runtime_dir = os.environ.get("RUNTIME_DIRECTORY")
    if not runtime_dir:
        logger.critical("This cannot be run outside of systemd.")
        raise SystemExit(78)

    socket_path = Path(runtime_dir) / "fsrequests.sock"

    notify("--status", "Starting...")
    logger.info("=== Starting up... ===")

    try:
        rootfs_clean_all()
    except Exception:
        logger.exception(
            "Failed to clean rootfs directories, errors may occur in the future."
        )

    socket_path.unlink(missing_ok=True)
    server = socketserver.UnixStreamServer(str(socket_path), RequestHandler)
    os.chmod(socket_path, 0o666)

    notify("--ready", "--status", "Monitoring for requests.")
    logger.info("=== Started up. ===")

    def stop_server() -> None:
        threading.Thread(target=server.shutdown).start()

    install_shutdown_handler(shutdown, stop_server)

    try:
        with server:
            server.serve_forever()
    finally:
        notify("--status", "Stopping...")
        logger.info("=== Shutting down... ===")

        socket_path.unlink(missing_ok=True)

        try:
            rootfs_unmount_all()
        except Exception:
            logger.exception(
                "Failed to unmount rootfs directories, errors may occur in the future."
            )

        try:
            rootfs_clean_all()
        except Exception:
            logger.exception(
                "Failed to clean rootfs directories, errors may occur in the future."
            )

        notify("--status", "Stopped.")
        logger.info("=== Shutted down. ===")


if __name__ == "__main__":
    main()
