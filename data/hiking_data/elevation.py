"""Copernicus GLO-30 balandligi (DSM: daraxt va bino usti ham kiradi)."""

from math import floor
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import from_bounds

from .osm import distance

STEP_M = 20
MIN_CLIMB_M = 10


def tile_url(bbox) -> str:
    name = f"Copernicus_DSM_COG_10_N{floor(bbox[1]):02d}_00_E{floor(bbox[0]):03d}_00_DEM"
    return f"https://copernicus-dem-30m.s3.amazonaws.com/{name}/{name}.tif"


def download(bbox, cache: Path, refresh=False) -> Path:
    """Hudud parchasini yuklaydi. Hudud bitta 1x1 gradus varaq ichida bo'lishi kerak."""
    if cache.exists() and not refresh:
        return cache
    margin = 0.002
    bounds = (bbox[0] - margin, bbox[1] - margin, bbox[2] + margin, bbox[3] + margin)
    if floor(bounds[0]) != floor(bounds[2]) or floor(bounds[1]) != floor(bounds[3]):
        raise SystemExit("Hudud bir nechta Copernicus varag'iga tushadi, bu hali qo'llanmaydi.")
    options = {
        "GDAL_HTTP_TIMEOUT": "60",
        "GDAL_HTTP_MAX_RETRY": "3",
        "GDAL_HTTP_RETRY_DELAY": "3",
        "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR",
    }
    try:
        with rasterio.Env(**options), rasterio.open(tile_url(bbox)) as source:
            window = from_bounds(*bounds, source.transform).round_offsets().round_lengths()
            array = source.read(1, window=window)
            profile = {
                "driver": "GTiff", "count": 1, "dtype": array.dtype, "crs": source.crs,
                "height": array.shape[0], "width": array.shape[1],
                "transform": source.window_transform(window),
            }
    except rasterio.errors.RasterioError as error:
        raise SystemExit(f"Copernicus balandligi yuklanmadi: {error}")
    cache.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(cache, "w", **profile) as target:
        target.write(array, 1)
    return cache


class Elevation:
    def __init__(self, path: Path):
        with rasterio.open(path) as source:
            self.grid = source.read(1).astype(float)
            self.inverse = ~source.transform

    def at(self, point) -> float:
        """To'rt qo'shni katak orasida bilinear qiymat, metr."""
        col, row = self.inverse @ (point[0], point[1])
        col, row = col - 0.5, row - 0.5
        c, r = floor(col), floor(row)
        if not (0 <= r < self.grid.shape[0] - 1 and 0 <= c < self.grid.shape[1] - 1):
            raise ValueError("Nuqta balandlik xaritasidan tashqarida")
        x, y = col - c, row - r
        weights = np.array([[(1 - y) * (1 - x), (1 - y) * x], [y * (1 - x), y * x]])
        return round(float((self.grid[r : r + 2, c : c + 2] * weights).sum()), 1)

    def add(self, coords):
        return [(p[0], p[1], self.at(p)) for p in coords]

    def climb(self, coords) -> tuple[int, int]:
        """Ko'tarilish va tushish, metr. 10 m dan kichik tebranish hisobga olinmaydi."""
        heights = [self.at(coords[0])]
        for a, b in zip(coords, coords[1:]):
            steps = max(1, round(distance(a, b) / STEP_M))
            for i in range(1, steps + 1):
                t = i / steps
                heights.append(self.at((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)))
        # Burilish nuqtalari: teskari tomonga kamida MIN_CLIMB_M o'zgargan joylar
        turns = [heights[0]]
        for h in heights[1:]:
            if len(turns) > 1 and (h - turns[-1]) * (turns[-1] - turns[-2]) >= 0:
                turns[-1] = h
            elif abs(h - turns[-1]) >= MIN_CLIMB_M:
                turns.append(h)
        steps = [b - a for a, b in zip(turns, turns[1:])]
        return round(sum(s for s in steps if s > 0)), round(-sum(s for s in steps if s < 0))
