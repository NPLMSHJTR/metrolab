"""Measure the measurement error.

Four seeds at three noise levels; every detected shape is matched to its known
counterpart, and the centre and size errors are reported in pixels and millimetres.
"""

from __future__ import annotations

import statistics
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from .measure import match, measure
from .target import make_target

NOISE_LEVELS = (0.0, 2.0, 5.0)
SEEDS = (1, 2, 3, 4)


def _overlay(image: np.ndarray, measured: list[dict[str, float | str]], path: Path) -> None:
    canvas = Image.fromarray((np.clip(image, 0, 1) * 255).astype(np.uint8)).convert("RGB")
    draw = ImageDraw.Draw(canvas)
    for item in measured:
        x, y = float(item["cx"]), float(item["cy"])
        draw.line([(x - 6, y), (x + 6, y)], fill=(255, 80, 80), width=1)
        draw.line([(x, y - 6), (x, y + 6)], fill=(255, 80, 80), width=1)
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)


def run(workdir: Path) -> dict[str, Any]:
    rows = []
    for noise in NOISE_LEVELS:
        center_errors: list[float] = []
        size_errors: list[float] = []
        detected = 0
        expected = 0
        for seed in SEEDS:
            image, truth, scale = make_target(size=512, seed=seed, noise=noise)
            measured = measure(image, scale)
            errors = match(measured, truth)
            center_errors.extend(item["center_px"] for item in errors)
            size_errors.extend(item["size_px"] for item in errors)
            detected += len(measured)
            expected += len(truth)
            if noise == 0.0 and seed == SEEDS[0]:
                _overlay(image, measured, workdir / "media" / "overlay.png")
        rows.append(
            {
                "noise": noise,
                "expected": expected,
                "detected": detected,
                "center_mean_px": round(statistics.mean(center_errors), 3),
                "center_p95_px": round(float(np.percentile(center_errors, 95)), 3),
                "center_max_px": round(max(center_errors), 3),
                "size_mean_px": round(statistics.mean(size_errors), 3),
                "size_max_px": round(max(size_errors), 3),
                "size_mean_mm": round(statistics.mean(size_errors) * 0.05, 4),
            }
        )
    return {
        "scale_mm_per_px": 0.05,
        "rows": rows,
        "checks": {
            "all_shapes_detected": all(row["detected"] == row["expected"] for row in rows),
            "subpixel_at_low_noise": rows[0]["center_mean_px"] < 0.5 and rows[1]["center_mean_px"] < 0.5,
        },
    }


def write_report(result: dict[str, Any], workdir: Path) -> Path:
    lines = [
        "# metrolab report",
        "",
        "| noise (grey levels) | detected | centre mean (px) | centre p95 | centre max | size mean (px) | size mean (mm) |",  # noqa: E501
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in result["rows"]:
        lines.append(
            f"| {row['noise']:.0f} | {row['detected']}/{row['expected']} | "
            f"{row['center_mean_px']:.3f} | {row['center_p95_px']:.3f} | {row['center_max_px']:.3f} | "
            f"{row['size_mean_px']:.3f} | {row['size_mean_mm']:.4f} |"
        )
    path = workdir / "report.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return path
