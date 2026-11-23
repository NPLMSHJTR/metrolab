"""metrolab: sub-pixel measurement against synthetic ground truth."""

from __future__ import annotations

__version__ = "0.1.0"

from .measure import match, measure, otsu  # noqa: E402
from .target import make_target  # noqa: E402

__all__ = ["__version__", "make_target", "match", "measure", "otsu"]
