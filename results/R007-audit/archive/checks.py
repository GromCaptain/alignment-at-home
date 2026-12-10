# SPDX-License-Identifier: Apache-2.0
"""Run the offline archive replay and exact checks with assertions enabled."""
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
RUNS = (
    "tables.py", "replay.py", "order_check.py", "transfer.py",
    "order.py", "order.py --reverse-proposer", "selective.py",
    "check_selective.py", "authority.py", "calibration.py",
    "calibration.py --test", "certify.py", "budget.py", "power.py",
    "crosscheck.py",
)


def main():
    start = time.monotonic()
    for command in RUNS:
        print(command, flush=True)
        subprocess.run([sys.executable, "-I", "-B", *command.split()],
                       cwd=HERE, stdout=subprocess.DEVNULL, check=True)
    print(f"{len(RUNS)} commands passed in {time.monotonic() - start:.1f}s")


if __name__ == "__main__":
    main()
