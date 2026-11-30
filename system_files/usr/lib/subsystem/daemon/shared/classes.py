# SPDX-License-Identifier: GPL-3.0-only

import shlex
from _collections_abc import Sequence
from pathlib import Path


class CommandError(Exception):
    def __init__(
        self,
        args: Sequence[str | Path],
        returncode: int | None = None,
        stderr: str = "",
    ) -> None:
        self.args_list, self.returncode, self.stderr = list(args), returncode, stderr
        command = shlex.join(str(a) for a in args)

        super().__init__(f"{command!r} failed ({returncode}): {stderr}".strip())


class OperationRefusedError(Exception):
    pass


class ShutdownRequested(Exception):
    pass
