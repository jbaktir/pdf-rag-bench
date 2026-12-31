#!/usr/bin/env python3
"""One gate command: unit tests, then a 5-question dry run of the BM25 baseline. No network."""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))


def main():
    steps = [
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        [sys.executable, os.path.join("scripts", "baseline_bm25.py"), "--limit", "5"],
    ]
    for command in steps:
        print("$ " + " ".join(command), flush=True)
        code = subprocess.run(command, cwd=ROOT).returncode
        if code != 0:
            print("GATE FAILED (exit %d)" % code, file=sys.stderr)
            return code
    print("GATE PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
