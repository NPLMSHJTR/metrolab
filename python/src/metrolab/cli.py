"""Command-line interface for metrolab."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from . import __version__
from .harness import run, write_report

ROOT = Path(__file__).resolve().parents[3]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="metrolab", description="Measure synthetic targets and quantify the error."
    )
    parser.add_argument("--version", action="version", version=f"metrolab {__version__}")
    parser.add_argument("--workdir", default="metrolab-run")
    args = parser.parse_args(argv)
    workdir = Path(args.workdir)
    result = run(workdir)
    (workdir / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    report = write_report(result, workdir)
    subprocess.run(
        [
            "node",
            "--experimental-strip-types",
            str(ROOT / "src" / "report.ts"),
            "--result",
            str(workdir / "results.json"),
            "--out",
            str(workdir / "report.html"),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    print(f"metrolab {__version__}  scale 0.05 mm/px")
    for row in result["rows"]:
        print(
            f"  noise {row['noise']:.0f}: centre {row['center_mean_px']:.3f}px  "
            f"size {row['size_mean_px']:.3f}px ({row['size_mean_mm']:.4f} mm)  "
            f"detected {row['detected']}/{row['expected']}"
        )
    print(f"checks: {result['checks']}")
    print(f"report: {report}")
    return 0 if all(result["checks"].values()) else 2


if __name__ == "__main__":
    sys.exit(main())
