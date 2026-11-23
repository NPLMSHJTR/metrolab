# metrolab

**中文简介** — 亚像素几何测量：合成靶标（圆心、直径、矩形尺寸全部已知）→ Otsu 阈值 → 连通域 → 前景强度加权质心，再把测到的值与真值逐项比对。9 个形状 × 4 个随机种子 × 3 档噪声：全部检出，圆心平均误差 **0.208 px**，尺寸平均误差 **0.23 px（0.0117 mm）**。

**English** — Sub-pixel geometric measurement against known geometry. Synthetic targets are drawn from a list of circles and rectangles, then measured with Otsu thresholding, connected components, and intensity-weighted centroids. Across nine shapes, four seeds, and three noise levels: everything detected, mean centre error **0.208 px**, mean size error **0.23 px (0.0117 mm)**.

```console
$ python -m metrolab
  noise 0: centre 0.208px  size 0.240px (0.0120 mm)  detected 36/36
  noise 2: centre 0.209px  size 0.234px (0.0117 mm)  detected 36/36
  noise 5: centre 0.209px  size 0.227px (0.0114 mm)  detected 36/36
```

## Results

| Noise (grey levels) | Detected | Centre mean (px) | Centre p95 | Centre max | Size mean (px) | Size mean (mm) |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 36/36 | 0.208 | 0.335 | 0.456 | 0.240 | 0.0120 |
| 2 | 36/36 | 0.209 | 0.336 | 0.466 | 0.234 | 0.0117 |
| 5 | 36/36 | 0.209 | 0.336 | 0.469 | 0.227 | 0.0114 |

Scale: 0.05 mm per pixel. A centre error of 0.208 px is about 10 µm on this
target — measured, not claimed.

## How the measurement works

1. Render the target at 4× and box-filter down, so edges are properly anti-aliased.
2. Otsu threshold on the 0–1 image.
3. Label connected components; discard tiny specks.
4. Centroid weighted by `max(image − threshold, 0)` over a one-pixel dilation.
5. Circles: diameter from area (`2√(A/π)`); rectangles: size from the bounding box.
6. Match detections to truth by nearest centre; report centre and size error.

## Two bugs that the ground truth caught

- **Weighting by raw grey level** let the background gradient pull every centroid
  toward the bright side. Weighting by the excess over the threshold removed the
  bias.
- **Half-pixel offset**: pixel *i* covers `[i, i+1)`, so an index-based centroid
  sits 0.5 px below the continuous coordinate used to draw the shape. Adding 0.5
  moved the mean error from 0.525 px to 0.208 px.

Neither bug would be visible by looking at the overlay; only the known truth
exposes them.

## Quick start

```bash
pip install numpy scipy pillow
python -m metrolab --workdir metrolab-run
```

Outputs: `report.md`, `results.json`, `report.html`, and `media/overlay.png` with
detected centres marked.

## Limits

- **Synthetic targets only.** Real parts have specular highlights, shadows, and
  lens distortion; none of those are modelled.
- **Global Otsu.** Uneven illumination would need local thresholding.
- **No calibration model.** The 0.05 mm/px scale is supplied, not estimated from a
  calibration grid.
- **Round shapes and axis-aligned rectangles.** Rotated rectangles report their
  bounding box, which overstates the size.

## Repository layout

```
python/src/metrolab/target.py    supersampled target and known truth
python/src/metrolab/measure.py   Otsu, components, weighted centroid, matching
python/src/metrolab/harness.py   noise sweep, statistics, overlay
src/report.ts                    HTML report
```

## Development

```bash
PYTHONPATH=python/src python -m unittest discover -s python/tests -t python/tests -v
cd python && pip install -e ".[dev]" && ruff check . && mypy
```

## License

MIT. See [LICENSE](LICENSE).
