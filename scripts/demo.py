#!/usr/bin/env python3
"""Run metrolab: synthetic targets, measurement, error statistics."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(ROOT / "python" / "src")
    subprocess.run([sys.executable, "-m", "metrolab", "--workdir", "metrolab-run"],
                   cwd=ROOT, check=True, env=env)
    print(f"report: {ROOT / 'metrolab-run' / 'report.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
