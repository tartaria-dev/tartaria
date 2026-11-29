# SPDX-License-Identifier: GPL-3.0-only

import shlex


class CommandError(Exception):
    def __init__(self, args, returncode=None, stderr=""):
        self.args_list, self.returncode, self.stderr = list(args), returncode, stderr
        command = shlex.join(str(a) for a in args)
        super().__init__(f"{command!r} failed ({returncode}): {stderr}".strip())


class OperationRefusedError(Exception):
    pass


class ShutdownRequested(Exception):
    pass
