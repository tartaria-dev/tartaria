# SPDX-License-Identifier: GPL-3.0-only

import logging
import os
import socketserver
import threading
from pathlib import Path

from shared.utils import install_shutdown_handler, notify, shutdown

from .main_handler import RequestHandler
from .rootfs_mgmt import rootfs_clean_all, rootfs_unmount_all

logger = logging.getLogger("subsystem-filesystemd")


def main():
    logging.basicConfig(
        level=logging.INFO, format="[%(levelname).4s] %(name)s: %(message)s"
    )

    if os.geteuid() != 0:
        logger.critical("Please run this as an administrator.")
        raise SystemExit(77)

    runtime_dir = os.environ.get("RUNTIME_DIRECTORY")
    if not runtime_dir:
        logger.critical("This cannot be run outside of systemd.")
        raise SystemExit(78)

    socket_path = Path(runtime_dir) / "fsrequests.sock"

    notify("--status", "Starting...")
    logger.info("=== Starting up. ===")

    try:
        rootfs_clean_all()
    except Exception:
        logger.exception("Failed to clean rootfs directories, errors may occur.")

    socket_path.unlink(missing_ok=True)
    server = socketserver.UnixStreamServer(str(socket_path), RequestHandler)
    os.chmod(socket_path, 0o666)

    notify("--ready", "--status", "Monitoring for requests.")

    def stop_server():
        threading.Thread(target=server.shutdown).start()

    install_shutdown_handler(shutdown, stop_server)

    try:
        with server:
            server.serve_forever()
    finally:
        notify("--status", "Stopping...")
        logger.info("=== Shutting down. ===")

        socket_path.unlink(missing_ok=True)

        try:
            rootfs_unmount_all()
        except Exception:
            logger.exception(
                "Failed to unmount rootfs directories, manual intervention is required."
            )

        try:
            rootfs_clean_all()
        except Exception:
            logger.exception(
                "Failed to clean rootfs directories, manual intervention is required."
            )

        notify("--status", "Stopped.")


if __name__ == "__main__":
    main()
