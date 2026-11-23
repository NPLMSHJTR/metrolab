"""Threshold, label, and measure shapes with sub-pixel centroids."""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy import ndimage

from .target import Shape


def otsu(image: np.ndarray) -> float:
    histogram, edges = np.histogram(image, bins=256, range=(0, 1))
    total = histogram.sum()
    values = (edges[:-1] + edges[1:]) / 2
    weight_background = np.cumsum(histogram)
    weight_foreground = total - weight_background
    cumulative_mean = np.cumsum(histogram * values)
    total_mean = cumulative_mean[-1]
    with np.errstate(divide="ignore", invalid="ignore"):
        between = (total_mean * weight_background - cumulative_mean * total) ** 2 / (
            weight_background * weight_foreground
        )
    between = np.nan_to_num(between)
    return float(values[int(np.argmax(between))])


def measure(image: np.ndarray, scale_mm: float) -> list[dict[str, float | str]]:
    threshold = otsu(image)
    mask = image > threshold
    labels, count = ndimage.label(mask)
    results: list[dict[str, float | str]] = []
    for label in range(1, count + 1):
        component = labels == label
        area = float(component.sum())
        if area < 200:
            continue
        rows, columns = np.nonzero(component)
        # Intensity-weighted centroid over a one-pixel dilated mask gives sub-pixel
        # centres; the binary centroid alone quantises to half a pixel.
        dilated = ndimage.binary_dilation(component, iterations=1)
        # Weight by the excess over the threshold, not the raw grey level: the
        # background gradient would otherwise pull the centroid toward the bright
        # side of the image.
        weights = np.where(dilated, np.clip(image - threshold, 0, None), 0.0)
        total = float(weights.sum())
        # Pixel i covers [i, i+1), so its index-based centroid is half a pixel
        # below the continuous coordinate used to draw the target.
        cy = float((weights.sum(axis=1) * np.arange(image.shape[0])).sum() / total) + 0.5
        cx = float((weights.sum(axis=0) * np.arange(image.shape[1])).sum() / total) + 0.5
        top, bottom = rows.min(), rows.max()
        left, right = columns.min(), columns.max()
        bbox_area = float((bottom - top + 1) * (right - left + 1))
        extent = area / bbox_area
        if extent > 0.92:
            kind = "rect"
            a = float(right - left + 1)
            b = float(bottom - top + 1)
            center_x, center_y = cx, cy
        else:
            kind = "circle"
            a = b = 2 * float(np.sqrt(area / np.pi))
            center_x, center_y = cx, cy
        results.append(
            {
                "kind": kind,
                "cx": round(center_x, 4),
                "cy": round(center_y, 4),
                "a": round(a, 4),
                "b": round(b, 4),
                "a_mm": round(a * scale_mm, 4),
                "b_mm": round(b * scale_mm, 4),
            }
        )
    return results


def match(measured: list[dict[str, float | str]], truth: list[Shape]) -> list[dict[str, Any]]:
    errors: list[dict[str, Any]] = []
    used: set[int] = set()
    for shape in truth:
        best_index = None
        best_distance = float("inf")
        for index, item in enumerate(measured):
            if index in used:
                continue
            distance = (float(item["cx"]) - shape.cx) ** 2 + (float(item["cy"]) - shape.cy) ** 2
            if distance < best_distance:
                best_distance = distance
                best_index = index
        if best_index is None:
            continue
        used.add(best_index)
        item = measured[best_index]
        center_error = float(np.hypot(float(item["cx"]) - shape.cx, float(item["cy"]) - shape.cy))
        if shape.kind == "circle":
            size_error = abs(float(item["a"]) - 2 * shape.a)
        else:
            size_error = max(abs(float(item["a"]) - shape.a), abs(float(item["b"]) - shape.b))
        errors.append(
            {
                "kind": shape.kind,
                "center_px": center_error,
                "size_px": size_error,
                "center_mm": center_error * 0.05,
                "size_mm": size_error * 0.05,
            }
        )
    return errors
