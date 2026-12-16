"""Timing policy shared by Phaser launchers. Refinement has its own limits."""

from __future__ import annotations

import math
import os
import subprocess
import sys
from time import monotonic

LIMIT_SECONDS = 20 * 60
WARNING_SECONDS = (60, 600)


def phaser_limit(requested=None):
    if requested is None:
        return LIMIT_SECONDS
    if type(requested) not in (int, float) or not math.isfinite(requested) or requested <= 0:
        raise ValueError("The time limit must be positive and finite.")
    return min(requested, LIMIT_SECONDS)


def _duration(seconds):
    if seconds % 60:
        return f"{seconds:g} seconds"
    return "1 minute" if seconds == 60 else f"{seconds / 60:g} minutes"


class PhaserClock:
    def __init__(self, seconds, label):
        self.started = monotonic()
        self.limit = seconds
        self.label = label
        self.pending = [s for s in WARNING_SECONDS if s < seconds]

    def warn(self, _identity=None):
        elapsed = monotonic() - self.started
        while self.pending and elapsed >= self.pending[0]:
            after = self.pending.pop(0)
            print(f"Warning: {self.label} is still running after {_duration(after)}. "
                  f"Time limit {_duration(self.limit)}.", file=sys.stderr, flush=True)

    def wait(self, process):
        while True:
            deadline = self.pending[0] if self.pending else self.limit
            try:
                return process.wait(timeout=max(0, self.started + deadline - monotonic()))
            except subprocess.TimeoutExpired:
                if not self.pending:
                    raise
                self.warn()


def launch(command, *, cwd, environment, log_path, timeout, in_worker=False):
    """Keep a campaign's children in its monitored group. Own standalone jobs here."""
    from .cif_generation import _terminate_owned_group

    with log_path.open("xb") as output:
        options = dict(cwd=cwd, env=environment, stdin=subprocess.DEVNULL,
                       stdout=output, stderr=subprocess.STDOUT)
        if in_worker:
            # The foreground coordinator owns the stage clock, warnings and
            # process group. A private session here would orphan descendants.
            return subprocess.run(command, **options, check=False).returncode, False
        clock = PhaserClock(timeout, f"Phaser in {cwd.name}")
        try:
            process = subprocess.Popen(command, **options, start_new_session=os.name == "posix")
        except OSError as exc:
            output.write(f"Could not start Phaser: {exc}\n".encode())
            return 127, False
        try:
            return clock.wait(process), False
        except subprocess.TimeoutExpired:
            _terminate_owned_group(process)
            return process.returncode, True
        except BaseException:
            _terminate_owned_group(process)
            raise
