"""Toy CPU-bound target script for testing external Python profilers.

Run this script in one terminal, copy the PID it prints, and attach
Tachyon (``profiling.sampling``) or ``py-spy`` from a second terminal.
"""

import os
import time


def slow_leaf():
    """Spend CPU cycles in a generator expression so profilers capture leaf work."""
    sum(i * i for i in range(20000))


def busy():
    """Call ``slow_leaf`` to create a multi-frame call stack."""
    slow_leaf()


# Print the PID immediately (flush=True disables output buffering) for attaching.
print(os.getpid(), flush=True)

# Keep the process alive and busy for 120 seconds so profilers have time to sample it.
end = time.time() + 120
while time.time() < end:
    busy()
