"""Tests for thresholding and measurement on a known shape."""

from __future__ import annotations

import unittest

import numpy as np

from metrolab.measure import measure, otsu
from metrolab.target import make_target


class MeasurementTests(unittest.TestCase):
    def test_otsu_separates_a_bimodal_image(self) -> None:
        image = np.concatenate([np.zeros(500), np.ones(500) * 0.9])
        threshold = otsu(image)
        self.assertLess(threshold, 0.5)
        self.assertEqual(int((image > threshold).sum()), 500)

    def test_single_circle_is_measured(self) -> None:
        image = np.zeros((200, 200))
        yy, xx = np.mgrid[0:200, 0:200]
        image[(xx - 100) ** 2 + (yy - 80) ** 2 <= 25**2] = 1.0
        results = measure(image, scale_mm=0.1)
        self.assertEqual(len(results), 1)
        item = results[0]
        self.assertAlmostEqual(float(item["cx"]), 100, delta=0.6)
        self.assertAlmostEqual(float(item["cy"]), 80, delta=0.6)
        self.assertAlmostEqual(float(item["a"]), 50, delta=1.2)

    def test_target_has_nine_shapes(self) -> None:
        _, truth, _ = make_target(size=512, seed=2)
        self.assertEqual(len(truth), 9)


if __name__ == "__main__":
    unittest.main()
