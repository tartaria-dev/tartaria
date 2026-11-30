# SPDX-License-Identifier: GPL-3.0-only

import logging
import pwd
import socket
import socketserver
import struct

from shared.classes import OperationRefusedError, ShutdownRequested

from .rootfs_mgmt import operational_users, rootfs_mount, rootfs_unmount

logger = logging.getLogger("filesystemd(main_handler)")


class RequestHandler(socketserver.StreamRequestHandler):
    timeout = 120

    logger.info("Filesystem mount/unmount request handler initialized.")

    def handle(self) -> None:
        creds = self.request.getsockopt(
            socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i")
        )
        _pid, uid, _gid = struct.unpack("3i", creds)

        action = self.rfile.readline(200).decode(errors="replace").strip()

        try:
            user = pwd.getpwuid(uid).pw_name
        except KeyError:
            user = None

        if uid < 1000 or uid == 65534 or user is None:
            reply = "unknown_user"
        elif action not in ("mount", "unmount"):
            reply = "unknown_cmd"
        else:
            logger.info("Received request to %s rootfs for %s.", action, user)
            try:
                if action == "mount":
                    rootfs_mount(user)
                else:
                    rootfs_unmount(user)
            except OperationRefusedError as err:
                logger.warning(
                    "Request to %s rootfs for %s was refused: %s", action, user, err
                )

                active = user in operational_users

                if action == "mount":
                    reply = "mounted" if active else "refused"
                else:
                    reply = "refused" if active else "unmounted"
            except ShutdownRequested:
                logger.warning("Shutting down, request rejected.")
                reply = "shutting_down"
            except Exception:
                logger.exception("Failed to complete %s request for %s.", action, user)
                reply = "failed"
            else:
                active = user in operational_users

                if action == "mount":
                    reply = "mounted" if active else "failed"
                else:
                    reply = "failed" if active else "unmounted"

        self.wfile.write(f"{reply}\n".encode())
