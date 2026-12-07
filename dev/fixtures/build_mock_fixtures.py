"""Build the synthetic mock-IO fixtures for the test cases that run with `mock_io: true`.

    cd ecoscope-workflows-animate-landscape-dynamics-workflow
    pixi run python ../dev/fixtures/build_mock_fixtures.py

Writes, into dev/mock-io/:

- get-spatial-features-group.example-return.parquet: the region of interest that
  get_spatial_features_group would load from EarthRanger. Two made-up features ("Synthetic Reserve",
  an outline; "Synthetic Forest", a block inside it), with the columns of ecoscope's own fixture.
- create-ee-raster-series.example-return.json: the raster series create_ee_raster_series would make from
  Earth Engine: 12 monthly frames over 2025, an NDVI-like field (a fixed pattern of green patches plus a
  seasonal cycle: dry around August, green around April and November) coloured with the NDVI preset's
  palette and transparent outside the area, with its legend. Set up as the form's defaults make it: playback
  By period, and a chart of each month's mean NDVI over the area (Moving marker, bottom right).
- create-ee-raster-series.forest.example-return.json: a Forest cover and loss series, 2005-2025: forest
  (the "Synthetic Forest" block and a few patches) in green, clearings widening from its edges in red.
  The forest-and-options case uses it (mock_io_overrides in test-cases.yaml). Set up as that case's options
  make it: playback Continuous, and a chart of the % of the area lost since 2005 (Draw as it plays, top left).

Everything is generated (seeded, so a re-run writes the same files): no EarthRanger or Earth Engine data.
dev/pytest-cli.sh points the two tasks at these files for every mock_io case. Re-run this script rather than
editing the files.
"""

from __future__ import annotations

import base64
import io
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import geopandas as gpd
import numpy as np
from PIL import Image, ImageDraw
from shapely.geometry import MultiPolygon, Polygon

OUT = Path(__file__).resolve().parent.parent / "mock-io"
SEED = 20261202
# A made-up area (about 40 x 30 km) in the Kenyan Rift highlands: places only, no data from there.
CENTRE = (35.70, -0.55)
HALF_SIZE = (0.18, 0.14)  # degrees of longitude, latitude
NDVI_PALETTE = ["#A0522D", "#C4A882", "#D4CC6A", "#8FBC6B", "#5A8C4A", "#2E5E2E"]  # the NDVI preset's
LO, HI = 0.1, 0.8  # colour range of the frames, as NDVI
FRAME_PX = 256  # longest side of each frame


def _blob(cx, cy, rx, ry, n=48, wobble=0.0, rng=None):
    """An irregular closed outline around (cx, cy)."""
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        r = 1 + (wobble * rng.standard_normal() if rng is not None else 0)
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    return Polygon(pts).buffer(0)


def build_region(rng) -> gpd.GeoDataFrame:
    template = gpd.read_parquet(_ecoscope_fixture())
    cx, cy = CENTRE
    reserve = _blob(cx, cy, HALF_SIZE[0], HALF_SIZE[1], wobble=0.04, rng=rng).simplify(0.002)
    forest = _blob(cx + 0.06, cy - 0.03, 0.06, 0.04, wobble=0.06, rng=rng).intersection(reserve)
    rows = []
    for name, short, shape in (("Synthetic Reserve", "SR", reserve), ("Synthetic Forest", "SF", forest)):
        row = {col: None for col in template.columns if col != "geometry"}
        row.update(name=name, short_name=short, feature_type="Synthetic boundary")
        row["geometry"] = MultiPolygon([shape]) if isinstance(shape, Polygon) else shape
        rows.append(row)
    gdf = gpd.GeoDataFrame(rows, geometry="geometry", crs="EPSG:4326")
    return gdf[list(template.columns)]


def _ecoscope_fixture() -> Path:
    """ecoscope's own get_spatial_features_group fixture, whose columns the synthetic one copies."""
    import ecoscope.platform.tasks.io as io_tasks

    return Path(io_tasks.__file__).parent / "get-spatial-features-group.example-return.parquet"


def _mercator_y(lat):
    s = math.sin(math.radians(lat))
    return 0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)


def _palette(values: np.ndarray) -> np.ndarray:
    """values in [0, 1] -> RGB, linearly between the palette's colours (as Earth Engine colours them)."""
    rgb = np.array([[int(c[i : i + 2], 16) for i in (1, 3, 5)] for c in NDVI_PALETTE], dtype=float)
    pos = np.clip(values, 0, 1) * (len(rgb) - 1)
    lo = np.floor(pos).astype(int)
    hi = np.minimum(lo + 1, len(rgb) - 1)
    t = (pos - lo)[..., None]
    return rgb[lo] * (1 - t) + rgb[hi] * t


def build_raster(region: gpd.GeoDataFrame, rng) -> dict:
    west, south, east, north = (float(v) for v in region.total_bounds)
    # Frame size in Web Mercator over the bounds (as deck.gl lays out a bitmap), longest side FRAME_PX.
    span_x, span_y = east - west, abs(_mercator_y(south) - _mercator_y(north)) * 360
    w, h = (FRAME_PX, max(1, round(FRAME_PX * span_y / span_x))) if span_x >= span_y else (
        max(1, round(FRAME_PX * span_x / span_y)), FRAME_PX)

    # Pixel centres in degrees.
    xs = west + (np.arange(w) + 0.5) / w * (east - west)
    ys_merc = _mercator_y(north) + (np.arange(h) + 0.5) / h * (_mercator_y(south) - _mercator_y(north))
    ys = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * ys_merc))))
    lon, lat = np.meshgrid(xs, ys)

    # A fixed pattern of greener patches (the forest block greenest) and a seasonal swing.
    base = np.full_like(lon, 0.35)
    for _ in range(9):
        px, py = rng.uniform(west, east), rng.uniform(south, north)
        sx, sy = rng.uniform(0.02, 0.06), rng.uniform(0.02, 0.05)
        base += rng.uniform(0.05, 0.18) * np.exp(-(((lon - px) / sx) ** 2 + ((lat - py) / sy) ** 2))
    forest = region.loc[region["name"] == "Synthetic Forest", "geometry"].iloc[0].centroid
    base += 0.25 * np.exp(-(((lon - forest.x) / 0.05) ** 2 + ((lat - forest.y) / 0.035) ** 2))
    noise = rng.normal(0, 0.015, size=lon.shape)

    # Outside the area: transparent (the real task clips the images to it).
    mask_img = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(mask_img)

    def to_px(x, y):
        return ((x - west) / (east - west) * w, (_mercator_y(y) - _mercator_y(north)) / (_mercator_y(south) - _mercator_y(north)) * h)

    for geom in region.geometry:
        for poly in getattr(geom, "geoms", [geom]):
            draw.polygon([to_px(x, y) for x, y in poly.exterior.coords], fill=255)
    alpha = np.asarray(mask_img)

    frames = []
    for month in range(1, 13):
        # Two rainy seasons (peaks around April and November), driest around August.
        season = 0.12 * math.cos(2 * math.pi * (month - 4) / 12) + 0.08 * math.cos(4 * math.pi * (month - 4) / 12)
        ndvi = np.clip(base + season + noise, LO, HI)
        rgb = _palette((ndvi - LO) / (HI - LO))
        rgba = np.dstack([rgb.astype(np.uint8), alpha])
        buf = io.BytesIO()
        Image.fromarray(rgba, "RGBA").save(buf, format="PNG", optimize=True)
        start = datetime(2025, month, 1, tzinfo=timezone.utc)
        end = datetime(2026, 1, 1, tzinfo=timezone.utc) if month == 12 else datetime(2025, month + 1, 1, tzinfo=timezone.utc)
        frames.append({"image": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(),
                       "start": start.isoformat(), "end": end.isoformat(),
                       "value": round(float(ndvi[alpha > 0].mean()), 4)})  # the chart: the area's mean

    marks = [LO + (HI - LO) * i / 4 for i in range(5)]
    legend_rgb = _palette(np.array([(m - LO) / (HI - LO) for m in marks]))
    legend = {"title": "NDVI (synthetic)",
              "values": [{"label": f"{m:.2f}", "color": "#" + "".join(f"{int(round(c)):02x}" for c in rgb)}
                         for m, rgb in zip(marks, legend_rgb)]}
    return {"frames": frames, "bounds": [west, south, east, north], "opacity": 0.8, "cross_fade": 0.3,
            "drape": True, "legend": legend, "playback": "By period",
            "chart": {"title": "", "style": "Moving marker", "position": "bottom-right"}}


FOREST, LOST = "#236F21", "#FF0000"  # the Forest cover and loss preset's colours


def build_forest(region: gpd.GeoDataFrame, rng) -> dict:
    """A Forest cover and loss series, as the preset draws it: one frame per year 2005-2025, forest green and
    the forest lost since 2005 red, building up. Forest: the "Synthetic Forest" block and a few smaller patches;
    loss: clearings that start at the block's edges and widen year by year."""
    west, south, east, north = (float(v) for v in region.total_bounds)
    span_x, span_y = east - west, abs(_mercator_y(south) - _mercator_y(north)) * 360
    w, h = (FRAME_PX, max(1, round(FRAME_PX * span_y / span_x))) if span_x >= span_y else (
        max(1, round(FRAME_PX * span_x / span_y)), FRAME_PX)
    xs = west + (np.arange(w) + 0.5) / w * (east - west)
    ys_merc = _mercator_y(north) + (np.arange(h) + 0.5) / h * (_mercator_y(south) - _mercator_y(north))
    ys = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * ys_merc))))
    lon, lat = np.meshgrid(xs, ys)

    # Tree cover: high in the forest block and a few patches, with some texture.
    block = region.loc[region["name"] == "Synthetic Forest", "geometry"].iloc[0].centroid
    cover = 1.2 * np.exp(-(((lon - block.x) / 0.07) ** 2 + ((lat - block.y) / 0.05) ** 2))
    for _ in range(6):
        px, py = rng.uniform(west, east), rng.uniform(south, north)
        cover += rng.uniform(0.6, 1.0) * np.exp(-(((lon - px) / 0.02) ** 2 + ((lat - py) / 0.015) ** 2))
    cover += rng.normal(0, 0.08, size=lon.shape)
    forest = cover > 0.6

    # Year each forest pixel is lost (or never): clearings growing from a few starting points.
    year_lost = np.full(lon.shape, 9999)
    for _ in range(5):
        sx, sy = block.x + rng.uniform(-0.07, 0.07), block.y + rng.uniform(-0.05, 0.05)
        start, speed = rng.integers(2005, 2016), rng.uniform(0.0015, 0.0035)  # degrees a year
        dist = np.hypot((lon - sx) / 1.3, lat - sy) + rng.normal(0, 0.002, size=lon.shape)
        reached = start + np.floor(dist / speed).astype(int)
        year_lost = np.minimum(year_lost, np.where(dist < 0.03, reached, 9999))

    inside = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(inside)

    def to_px(x, y):
        return ((x - west) / (east - west) * w, (_mercator_y(y) - _mercator_y(north)) / (_mercator_y(south) - _mercator_y(north)) * h)

    for geom in region.geometry:
        for poly in getattr(geom, "geoms", [geom]):
            draw.polygon([to_px(x, y) for x, y in poly.exterior.coords], fill=255)
    inside = np.asarray(inside) > 0

    green = np.array([int(FOREST[i : i + 2], 16) for i in (1, 3, 5)], dtype=np.uint8)
    red = np.array([int(LOST[i : i + 2], 16) for i in (1, 3, 5)], dtype=np.uint8)
    frames = []
    for year in range(2005, 2026):
        lost = forest & (year_lost <= year)
        rgba = np.zeros((h, w, 4), dtype=np.uint8)
        rgba[forest & ~lost, :3] = green
        rgba[lost, :3] = red
        rgba[..., 3] = np.where(forest & inside, 255, 0)
        buf = io.BytesIO()
        Image.fromarray(rgba, "RGBA").save(buf, format="PNG", optimize=True)
        frames.append({"image": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(),
                       "start": datetime(year, 1, 1, tzinfo=timezone.utc).isoformat(),
                       "end": datetime(year + 1, 1, 1, tzinfo=timezone.utc).isoformat(),
                       # the chart: the share of the area lost since the first year shown, in %
                       "value": round(100 * float((lost & inside).sum()) / float(inside.sum()), 3)})
    legend = {"title": "Forest change (synthetic)",
              "values": [{"label": "Forest", "color": FOREST.lower()}, {"label": "Forest lost", "color": LOST.lower()}]}
    return {"frames": frames, "bounds": [west, south, east, north], "opacity": 0.85, "cross_fade": 0.3,
            "drape": True, "legend": legend, "playback": "Continuous",
            "chart": {"title": "Forest lost (% of area)", "style": "Draw as it plays", "position": "top-left"}}


def main():
    rng = np.random.default_rng(SEED)
    OUT.mkdir(parents=True, exist_ok=True)
    region = build_region(rng)
    region.to_parquet(OUT / "get-spatial-features-group.example-return.parquet", index=False)
    raster = build_raster(region, rng)
    (OUT / "create-ee-raster-series.example-return.json").write_text(json.dumps(raster) + "\n")
    forest = build_forest(region, rng)
    (OUT / "create-ee-raster-series.forest.example-return.json").write_text(json.dumps(forest) + "\n")
    print(f"wrote {OUT}: {len(region)} features, {len(raster['frames'])} NDVI-like frames, "
          f"{len(forest['frames'])} forest frames, bounds {[round(v, 3) for v in raster['bounds']]}")


if __name__ == "__main__":
    main()
