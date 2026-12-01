# Sample animation test

Sample animation test

## What it does

| Step | What it does |
|---|---|
| **Time Range** | Choose the period of time to analyze. |
| **Google Earth Engine** |  |
| **Workflow Details** | Add information that will help to differentiate this workflow from another. |
| **Data Source** |  |
| **Set Groupers** |  |
| **Region of Interest** |  |
| **Create Elevation Decoder** | Build an RGB->elevation decoder with vertical exaggeration baked in. |
| **Maybe Skip File** | Return the output filename, or a skip sentinel when video export is disabled. |
| **NDVI Range** | Calculate NDVI values over an ROI using Earth Engine Image Collections. |
| **EE Raster Series** | Earth Engine imagery for each period (NDVI, EVI, burn ratio or burn severity every 16 days, monthly rainfall or soil temperature, yearly woody cover or forest loss, or any collection and band), as a raster series for draw_animated_map's tile_layers. |
| **Create Geojson Layer** | Creates a GeoJSON layer definition based on the provided configuration. |
| **Create Terrain Layer** | Creates a terrain layer definition from elevation tiles (+ optional texture, draped place names). |
| **Compute Fitted View State** | Compute a `ViewState` fitted to `geo_layers`, corrected for rendering inside a smaller-than-full-window map widget (see `_ASSUMED_VIEWPORT_WIDTH_PX`). |
| **Draw Animated Map** | Like draw_map, but animates layers over time from one shared clock. |
| **Fit Map To Data** | Make a draw_map map zoom to fit its data at whatever size it is shown. |
| **Persist Animated NDVI** | Persist text to a file or cloud storage object. |
| **Animated Widget Single View** | Create a map widget with a single view. |
| **Merge NDVI Map** | Merge widgets with the same `title` and `widget_type`. |
| **Gather Dashboard** |  |

## Requirements

- Access to a **EarthRanger** data source, set up as a connection
- Access to a **Google Earth Engine** data source, set up as a connection

---

## 1. Load the Workflow

In the workflow runner, add a new template using this repository's URL. Once added, select
**Sample animation test** from the available templates list to load it.

---

## 2. Configure the Workflow

You'll be prompted to fill in the following parameters before running.

### Time Range

| Field | Description | Default |
|---|---|---|
| Since *(required)* | The start time | — |
| Until *(required)* | The end time | — |
| Timezone |  | — |

### Google Earth Engine

| Field | Description | Default |
|---|---|---|
| Data source *(required)* | Select one of your configured data sources. | — |

### Workflow Details

| Field | Description | Default |
|---|---|---|
| Workflow Name *(required)* |  | — |

### Data Source

| Field | Description | Default |
|---|---|---|
| Data source *(required)* | Select one of your configured data sources. | — |

### Region of Interest

| Field | Description | Default |
|---|---|---|
| Spatial Features Group Name *(required)* | The name of the group to fetch | — |

### EE Raster Series

| Field | Description | Default |
|---|---|---|
| Dataset | What the images show: a preset, or any Earth Engine collection and band (Custom). | `Vegetation (NDVI, MODIS 16-day)` |
| Colour range (low, high) | Values at the palette's two ends, the same for every period: set it to compare maps on one scale. Leave an end empty to take it from the dataset (a Custom dataset's own colour range if it has one; for forest loss, the first to the last year shown; for burn severity, -0.25 to 0.66, the USGS classes) or else from the data (2nd to 98th percentile across all periods). Set here, it overrides a Custom dataset's own range. Not used for a dataset of classes (land cover), which is always drawn in its classes' colours. | — |

### Create Terrain Layer

| Field | Description | Default |
|---|---|---|
| Place names | Show place names and boundaries over the basemap, draped on the terrain (Esri World Boundaries and Places). | `false` |

---

## Developing

```bash
# recompile spec.yaml (first time: --install; after that: --update, which bumps VERSION.yaml)
./dev/recompile.sh --update

# run the test cases in test-cases.yaml
pixi run --manifest-path pixi.toml -e default bash dev/pytest-cli.sh sample_animation_test --all
```

Documentation: [docs/index.html](docs/index.html).
