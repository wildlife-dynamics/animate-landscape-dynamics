# Animate Landscape Dynamics

Turns Google Earth Engine imagery of an EarthRanger area into an animated 3D map: vegetation, rainfall,
burn scars, temperature, tree cover or forest loss change period by period over satellite imagery draped
on real terrain, with a camera you design in the map's Camera panel. The same animation can optionally be
exported as an MP4 video.

## What it does

| Step | What it does |
|---|---|
| **Workflow Details** | Names the run on the dashboard. |
| **Connect to EarthRanger** | The EarthRanger site whose spatial feature groups are listed. |
| **Connect to Google Earth Engine** | The Earth Engine account the imagery is read with. |
| **Time Range** | The period to animate. |
| **Region of Interest** | Loads the chosen spatial feature group: the imagery is clipped to it and its boundaries are drawn. |
| **Imagery** | One Earth Engine image per period of the chosen dataset (16 days, a month or a year), coloured on one scale for the whole animation. |
| **Terrain** | 3D terrain with a basemap draped over it, under the imagery. |
| **Map Zoom & Extent** | The tilt and rotation the map and the video look from. The map always opens framed on the whole area. |
| **Animation** | Playback controls, how long the animation plays, and the camera. |
| **Draw Animation** | Builds the interactive map and saves it as `animated_map.html`. |
| **Video Export** | Off by default. When on, records the map as `animation.mp4` with the same camera. |
| **Dashboard** | The map as the *Landscape over time* widget, and a Files section with the map and the video. |

## Requirements

- An **EarthRanger** connection, for the area's spatial feature group.
- A **Google Earth Engine** connection (a service account with Earth Engine access).

---

## 1. Load the Workflow

In the workflow runner, add a new template using this repository's URL. Once added, select
**Animate Landscape Dynamics** from the available templates list to load it.

---

## 2. Configure the Workflow

Fields marked *advanced* are under each card's **Advanced Configurations**.

### Workflow Details, Connect to EarthRanger, Connect to Google Earth Engine, Time Range

The standard cards: a name for the run, the two connections, and the period (Since, Until, Timezone).

### Region of Interest

| Field | Description | Default |
|---|---|---|
| Spatial Feature Group *(required)* | The EarthRanger spatial feature group that outlines the area, picked from the chosen data source's groups. | — |

### Imagery

| Field | Description | Default |
|---|---|---|
| Dataset | What the imagery shows: NDVI or EVI (MODIS, 16-day), burn ratio (NBR) or burn severity (dNBR), rainfall (CHIRPS, monthly), soil or land surface temperature (monthly), woody cover (yearly), or forest cover and loss (Hansen, yearly: forest in green, what of it was lost since the first year in red). Over a long time range the period is lengthened so the map holds at most 120 images. | Vegetation (NDVI, MODIS 16-day) |
| Mask water | Leave lakes, rivers and ocean out of the images and the colour range. | on |
| Colour range (low, high) *(advanced)* | Values at the palette's two ends, the same for every period. Leave empty to take them from the dataset or the data (2nd to 98th percentile). | from the data |
| Opacity *(advanced)* | 0 (invisible) to 1 (solid). Empty = the dataset's own (0.75; forest cover and loss 0.85). | dataset's own |
| Cross-fade *(advanced)* | Share of each period spent fading into the next. 0 = change at once. | 0.25 |

### Terrain

| Field | Description | Default |
|---|---|---|
| Exaggeration *(advanced)* | How strongly hills and valleys are raised. | 1.0 |
| Basemap | Satellite, Terrain, Roadmap or USGS Hillshade, draped over the terrain. | Satellite |
| Place names | Place names and boundaries over the basemap. | off |

### Map Zoom & Extent

| Field | Description | Default |
|---|---|---|
| Pitch *(advanced)* | Tilt in degrees: 0 looks straight down. The video uses it too. | 45 |
| Bearing *(advanced)* | Rotation in degrees clockwise from north. The video uses it too. | 0 |

### Animation

| Field | Description | Default |
|---|---|---|
| Clock position, Position, Show Camera *(advanced)* | Where the date and the playback bar sit, and whether the Camera panel is shown. | top-right, bottom, on |
| Duration *(advanced)* | Seconds the animation takes from the first period to the last. | 30 |
| Camera *(advanced)* | Settings copied from the map's Camera panel (or the path of its downloaded file). Run once, design a camera in the panel, paste its settings here and re-run. | a fixed view of the whole area |

### Video Export

| Field | Description | Default |
|---|---|---|
| Export video | Also render the animation as an MP4. Makes the run take longer. | off |
| Duration | *Auto* uses the animation's own length; otherwise set the seconds. | auto |
| Resolution *(advanced)* | 720p, 1080p, 4K, vertical 9:16, square 1:1 or custom. | 720p |
| Overlays | Clock, legend, north arrow, scale bar, title and labels drawn on the video. | all on |

---

## Developing

```bash
# recompile spec.yaml (first time: --install; after that: --update, which bumps VERSION.yaml)
./dev/recompile.sh --update

# run the test cases in test-cases.yaml (the wildlife-dynamics cases need EarthRanger and Earth Engine
# connections named "Wildlife Dynamics" and "Wildlife Dynamics Google Earth Engine")
./dev/pytest-cli.sh animate-landscape-dynamics --case wildlife-dynamics --skip-setup
```

Documentation: [docs/index.html](docs/index.html).
