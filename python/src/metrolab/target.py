"""Synthetic measurement targets with known geometry.

Everything the tool measures is drawn from a list of known circles and rectangles,
so the error of every measurement can be computed instead of estimated. Rendering
is supersampled four times and box-filtered, which produces realistic anti-aliased
edges rather than the hard binary shapes that make thresholding look easy.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class Shape:
    kind: str
    cx: float
    cy: float
    a: float
    b: float


def make_target(size: int = 512, seed: int = 0, noise: float = 0.0) -> tuple[np.ndarray, list[Shape], float]:
    rng = np.random.default_rng(seed)
    scale = 4
    big = np.full((size * scale, size * scale), 0.16, dtype=np.float64)
    yy, xx = np.mgrid[0 : size * scale, 0 : size * scale] / (size * scale)
    big += 0.05 * xx

    shapes: list[Shape] = []
    attempts = 0
    while len(shapes) < 9 and attempts < 400:
        attempts += 1
        cx, cy = rng.uniform(60, size - 60, 2)
        if any((cx - s.cx) ** 2 + (cy - s.cy) ** 2 < (max(s.a, s.b) + 70) ** 2 for s in shapes):
            continue
        if len(shapes) % 3 == 2:
            width, height = rng.uniform(40, 90, 2)
            shapes.append(Shape("rect", float(cx), float(cy), float(width), float(height)))
            mask = (np.abs(xx * size - cx) <= width / 2) & (np.abs(yy * size - cy) <= height / 2)
        else:
            radius = rng.uniform(20, 46)
            shapes.append(Shape("circle", float(cx), float(cy), float(radius), float(radius)))
            mask = (xx * size - cx) ** 2 + (yy * size - cy) ** 2 <= radius**2
        big[mask] = rng.uniform(0.82, 0.98)

    small = big.reshape(size, scale, size, scale).mean(axis=(1, 3))
    if noise > 0:
        small = small + rng.normal(0, noise / 255.0, small.shape)
    return np.clip(small, 0, 1), shapes, 0.05  # millimetres per pixel
