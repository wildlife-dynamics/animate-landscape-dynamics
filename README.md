# Animate Landscape Dynamics Workflow

## Introduction

This workflow helps you to watch how a landscape changes over time: vegetation greening and drying,
rain, fire, temperature, tree cover, or forest being cleared. It turns satellite imagery of an
EarthRanger area into an animated 3D map that plays period by period over satellite imagery draped on
real terrain, and can also export the animation as an MP4 video.

**What this workflow does:**
- Loads the outline of your area (a spatial feature group) from **EarthRanger**
- Downloads one image per period of the chosen dataset from **Google Earth Engine**, clipped to the area
  and coloured on one scale for the whole animation
- Drapes the images over 3D terrain and a basemap, with the area's boundaries, a legend and playback
  controls
- Creates an interactive animated map on a dashboard, and an MP4 video when you ask for one

![Forest cover and loss over a made-up forest in 2016: green is forest still standing, red forest lost since 2005, and the chart the share of the area lost so far (synthetic data)](docs/assets/forest-map.png)

## Prerequisites

Before using this workflow, you need:

1. **Ecoscope Desktop** installed on your computer
   - If you haven't installed it yet, please follow the installation instructions for Ecoscope Desktop

2. **EarthRanger Data Source** and **Google Earth Engine Data Source** configured in Ecoscope
   - You must have already set up a connection to your EarthRanger server, and one to a Google Earth
     Engine account (a service account with Earth Engine access)
   - Your data sources should be configured with proper authentication credentials
   - You'll need to know the names of your configured data sources (e.g., "Example EarthRanger" and
     "Example Earth Engine")

3. **A spatial feature group** in EarthRanger
   - The group whose features outline the area to animate (one feature or several; the imagery covers
     all of them)
   - Spatial feature groups are listed in EarthRanger's admin site under **Mapping → Spatial Feature
     Group Profiles**

## Installation

These steps are for Ecoscope Desktop.

1. Select "Workflow Templates" tab
2. Click "+ Add Template"
3. Copy and paste this URL https://github.com/wildlife-dynamics/animate-landscape-dynamics and wait for the workflow template to be downloaded and initialized
4. The template will now appear in your available template list

## Configuration Guide

### Basic Configuration

#### 1. Workflow Details
Names the run, as shown at the top of the dashboard.

- **Workflow Name** (required): The dashboard's title
  - Example: `Animate Landscape Dynamics - form defaults`
- **Workflow Description** (optional): Shown under the title
  - Default: empty

#### 2. Connect to EarthRanger
The EarthRanger site whose spatial feature groups are listed in **Region of Interest**.

- **Data Source** (required): One of your configured EarthRanger connections
  - Example: `Example EarthRanger`

#### 3. Connect to Google Earth Engine
The Earth Engine account the imagery is read with.

- **Data Source** (required): One of your configured Google Earth Engine connections
  - Example: `Example Earth Engine`

#### 4. Time Range
The period to animate. The animation starts at the first period with images and ends at the last.

- **Since** (required): The start of the period
  - Example: `2025-01-01T00:00:00`
- **Until** (required): The end of the period
  - Example: `2025-12-31T23:59:59`
- **Timezone** (optional): The time zone of the dates above and of the dashboard
  - Example: `Africa/Nairobi (UTC+03:00)`

#### 5. Region of Interest
The area to animate. The imagery is clipped to it and its boundaries are drawn on the map.

- **Spatial Feature Group** (required): The EarthRanger spatial feature group that outlines the area,
  picked from the chosen data source's groups
  - Example: `Synthetic Reserve`

#### 6. Imagery
What the animated imagery shows.

- **Dataset** (optional): What the imagery shows. Each dataset has its own period (16 days, a month or
  a year); over a long time range the period is lengthened so the map holds at most 120 images.
  - Default: `Vegetation (NDVI, MODIS 16-day)`
  - Options: Vegetation (NDVI, MODIS 16-day), Vegetation (EVI, MODIS 16-day), Burn ratio (NBR, MODIS
    daily), Burn severity (dNBR, MODIS daily), Rainfall (CHIRPS daily), Soil temperature (ERA5-Land,
    0-7 cm), Land surface temperature (MODIS 8-day), Woody cover (MODIS tree cover, yearly), Forest
    cover and loss (Hansen, yearly)
  - For **Forest cover and loss (Hansen, yearly)** only:
    - **Tree cover threshold (%)** (optional): Tree cover in 2000 at which a pixel counts as forest.
      Leave it empty for 60 %, as the Hansen deforestation workflow uses; lower it for open woodland.
      Between 0 and 100.
- **Playback** (optional): By period: the animation steps one image at a time (16 days, a month or a
  year), each getting the same time on screen, and the clock shows the period (e.g. `Mar 2024`); the
  time slider moves image by image. Continuous: the clock runs smoothly through the time range, so
  longer periods stay on screen longer. The video follows the same playback.
  - Default: `By period`
  - Options: By period, Continuous
- **Show chart** (optional): A chart of the dataset's value over the area for each period, synced to
  the animation. On the map it opens from the chart button (📈) on the playback bar; in the video it is
  always shown. Adds one Earth Engine calculation to the run.
  - Default: `true`
  - With **Show chart** on only:
    - **Chart style** (optional): Moving marker: the whole series, with a dashed line at the current
      period. Draw as it plays: the line grows period by period with the imagery. Leave it empty for
      Moving marker.
      - Options: Moving marker, Draw as it plays

#### 7. Terrain
How the 3D terrain and the basemap under the imagery look.

- **Basemap** (optional): Map imagery draped over the terrain in the interactive map and the video
  - Default: `Satellite`
  - Options: Satellite, Terrain, Roadmap, USGS Hillshade
- **Place names** (optional): Show place names and boundaries over the basemap, draped on the terrain
  (Esri World Boundaries and Places)
  - Default: `false`

#### 8. Map Zoom & Extent
The angle the map and the video look at the area from. The map is always framed on the whole area. All
settings here sit under Advanced Configurations — see below.

#### 9. Animation
How the imagery plays on the map. All settings here sit under Advanced Configurations — see below.

#### 10. Video Export
Export the animation as an MP4 video. Video export is off by default, so only the interactive map is
produced.

- **Export video** (optional): Turn on to also render the animation as an MP4 video. Exporting a video
  makes the workflow take longer to run.
  - Default: `false`
- When **Export video** is on, **Video Settings** apply:
  - **Auto** (optional): The video runs as long as the animation (**Duration** under Animation)
    - Default: `true`
  - **Duration (seconds)** (optional): The video's length when **Auto** is off
    - Default: `30`
  - **Clock**, **Legend**, **North Arrow**, **Scale Bar**, **Title**, **Labels**, **Chart** (optional):
    What the video shows over the map (**Chart**: the imagery's chart, when **Show chart** is on)
    - Default: `true` for each
  - **Clock Position** (optional): Where the date sits in the video
    - Default: `top-right`
    - Options: top-left, top-right, bottom-left, bottom-right

### Advanced Configuration

These optional settings provide additional control over your workflow. In the app they sit under the
"Advanced Configurations" accordion of their card.

#### Chart position (Imagery)
Shown only with **Show chart** on.

- **Chart position**: Corner of the map for the chart. Leave it empty for bottom right, above the legend
  - Options: bottom-right, bottom-left, top-right, top-left

#### Exaggeration (Terrain)
How strongly hills and valleys are raised on the 3D terrain.

- **Exaggeration**: Increase it to make relief easier to see in flat landscapes
  - Default: `1.0`

#### View Angle (Map Zoom & Extent)
The angle of the map. The video uses it too.

- **Pitch**: Tilt of the map in degrees. 0 looks straight down; higher values tilt the view towards the
  horizon for a 3D look at the terrain.
  - Default: `45`
- **Bearing**: Rotation of the map in degrees clockwise from north. 0 keeps north at the top, 90 puts
  east at the top, and negative values rotate counter-clockwise.
  - Default: `0`

#### Playback Control (Animation)
Which playback controls appear on the interactive map, and where.

- **Clock position**: Where the date sits on the map
  - Default: `top-right`
  - Options: top-right, top-left, bottom-right, bottom-left
- **Position**: Where the playback bar sits
  - Default: `bottom`
  - Options: bottom, top
- **Show Camera**: Show the Camera panel button, for designing a camera
  - Default: `true`

#### Playback Length & Smoothness (Animation)
- **Duration**: Seconds the animation takes to play from the first period to the last
  - Default: `30`

#### Camera (Animation)
How the camera moves while the imagery plays. The interactive map follows this camera, and so does the
video when **Export video** is on.

- **Camera**: Camera designed in the interactive map's Camera panel: run the workflow once, design a
  camera in the map's Camera panel, paste the copied settings here (or give the path of the downloaded
  settings file), then re-run
  - Default: a fixed view of the whole area

#### Resolution (Video Export)
- **Resolution**: The video's size: a landscape preset (720p, 1080p, 4K), vertical 9:16 or square 1:1
  for social media, or a custom width and height
  - Default: `720p`

## Running the Workflow

Once you've configured all the settings:

1. **Review your configuration**
   - Double-check your time range, data source, and the spatial feature group and dataset

2. **Save and run**
   - Click the "Submit" and the workflow will show up in "My Workflows" table button in Ecoscope Desktop
   - Click on "Run" and the workflow will begin processing

3. **Monitor progress and wait for completion**
   - You'll see status updates as the workflow runs
   - Processing time depends on:
     - The size of your date range (the number of images)
     - The size of your area: in testing, an area of about 150 x 290 km took 30 seconds to 2.5 minutes per
       dataset
     - Whether **Export video** is on (an 8-second 720p video added about half a minute in testing)
   - The workflow completes with status "Success" or "Failed"

## Understanding Your Results

After the workflow completes successfully, open the run to view its dashboard.

### Data Outputs

The dashboard's Files section holds the run's files:

#### Animated map
- **File formats**: HTML (`animated_map.html`)
- **Opens in**: any web browser
- **Contents**: the same interactive map as the dashboard, to keep or share

#### Animation video
- **File formats**: MP4, H.264 (`animation.mp4`), only when **Export video** is on
- **Opens in**: any video player
- **Contents**: the animation, filmed with the same camera, basemap and legend as the map

### Visual Outputs (Dashboard)

The workflow creates an interactive dashboard with 1 main visualization:

#### Landscape over time
- **Format**: Interactive map
- **Features**:
  - Layers: the dataset's images over the area, one per period, cross-fading into each other; the
    area's boundaries; the basemap draped on 3D terrain
  - Legend: the dataset's colour scale (low to high values) and the boundaries
  - Playback bar: play/pause, restart, a time slider and speed buttons (0.5x to 4x); the current
    image's period (By period, e.g. `Apr 2025`) or date (Continuous) sits in the corner
  - Chart (with **Show chart** on): the chart button (📈) on the playback bar opens a chart of the
    dataset's value over the area for each period, with the current period marked; its ✕ closes it
  - Map buttons: zoom, compass and reset view; drag to pan, and hold right-click (or Ctrl) and drag to
    tilt and rotate
  - Camera panel: design a camera move (fly around, follow a path) and copy its settings for **Camera**

![The Landscape over time map: NDVI-like imagery over a made-up reserve and forest block, April 2025, with the chart open (synthetic data)](docs/assets/ndvi-map.png)

### How the Results Are Calculated

#### One image per period
Each dataset has its own period: 16 days for NDVI, EVI, burn ratio and burn severity; a month for
rainfall, soil temperature and land surface temperature; a year for woody cover and forest cover and
loss. Over a long time range the period is lengthened (16 days → month → quarter → year) so the map
holds at most 120 images. A period's images are combined into one: averaged for NDVI, EVI and the
temperatures, the median for burn ratio, and summed for rainfall (so a month shows its total in mm). A
period whose image has no data over the area yet (Earth Engine lists the newest MODIS composites a week
or two before their data is in) is left out, and the map keeps showing the period before.

#### One colour scale for the whole animation
All periods share one colour range, so a colour means the same value in every frame. It runs from the
2nd to the 98th percentile of all the periods' values over the area; burn severity uses the USGS burn
severity classes (-0.25 to 0.66), and forest cover and loss its two colours. Lakes, rivers and the ocean
are left out of the images and of the colour range.

#### The chart
With **Show chart** on, each period's image is reduced to one value for the whole area: the average
for NDVI, EVI, burn ratio, burn severity and the temperatures; the average of each pixel's period total
for rainfall (mm); the average tree cover (%) for woody cover; and for forest cover and loss, the share
of the area (%) lost from the first year shown up to that year. A period with no data over the area is a
gap in the line. If Earth Engine can't make the values, the map is drawn without a chart.

#### Burn severity (dNBR)
Each period's burn ratio (NBR, from MODIS nadir-adjusted reflectance) is compared with the period
before: where it dropped, the ground burnt in that period. Changes smaller than 0.1 are left transparent,
so a frame shows only that period's burns. The legend names the USGS classes (regrowth, low, moderate,
high).

#### Forest cover and loss
Forest is where the tree cover in 2000 (Hansen Global Forest Change) is at least **Tree cover threshold
(%)**; it is green. Forest lost from the first year shown up to each frame's year is red, so the loss
builds up year by year. Forest lost before the first year is left out, so the first frame shows the
forest standing then. Each image pixel is decided by the 30 m pixels inside it: shown when at least half
of it was forest, red once at least half of that forest is lost.

## Common Use Cases & Examples

Here are some typical scenarios and how to configure the workflow for each:

### Example 1: The workflow's default setup
**Goal**: Watch a year of vegetation change over an area, with every setting at its default.

**Configuration**:
- **Workflow Details**: Workflow Name: `Animate Landscape Dynamics - form defaults`
- **Connect to EarthRanger**: Data Source: `Example EarthRanger`
- **Connect to Google Earth Engine**: Data Source: `Example Earth Engine`
- **Time Range**:
  - Since: `2025-01-01T00:00:00`
  - Until: `2025-12-31T23:59:59`
  - Timezone: `Africa/Nairobi (UTC+03:00)`
- **Region of Interest**: Spatial Feature Group: `Synthetic Reserve`
- **Imagery**: Dataset: `Vegetation (NDVI, MODIS 16-day)`; Playback: `By period`; Show chart: `true`
- **Terrain**: Basemap: `Satellite`; Place names: `false`
- **Video Export**: Export video: `false`

**Result**:
- The **Landscape over time** map plays the year's NDVI, one image per 16 days, over the area on
  satellite imagery tilted at 45°, in 30 seconds, each image the same time on screen with its period in
  the corner. The chart button on the playback bar opens the area's NDVI per period. The Files section
  holds `animated_map.html`.

## Troubleshooting

### Common Issues and Solutions

#### The animation ends before the end of the time range
**Problem**: The last image is from weeks or months before **Until**.

**Solutions**:
- This is expected: each dataset reaches only as far as its newest data. MODIS composites lag by a few
  weeks, CHIRPS rainfall by about two months, and the Hansen forest data ends in 2025. Periods with no
  data yet are left out rather than drawn blank.

#### The run fails with "has no images over the area in the time range"
**Problem**: The dataset has no data for the chosen period and area.

**Solutions**:
- Move the time range back from today, or widen it
- For **Forest cover and loss** and **Woody cover**, pick a range of whole years that the data covers
  (forest: 2001 to 2025)

#### The playback bar has no chart button
**Problem**: **Show chart** was off, or Earth Engine could not work out the values for the chart; the
run then draws the map without one, and its log says "couldn't work out … value per period over the
area … no chart" (or "has no values over the area to chart").

**Solutions**:
- Turn **Show chart** on
- If it was on, re-run; for a very large area or a long time range, try a smaller area or a shorter range

#### Forest cover and loss shows almost no forest
**Problem**: The area is open woodland or savanna, and little of it reaches 60 % tree cover.

**Solutions**:
- Lower **Tree cover threshold (%)** (e.g. to 30)

#### The Spatial Feature Group list is empty
**Problem**: No groups to pick under **Region of Interest**.

**Solutions**:
- Choose the **Data Source** under **Connect to EarthRanger** first: the list comes from that site
- Check that the site has a spatial feature group with your area in it

#### A large area or long range is slow, or fails with an Earth Engine error
**Problem**: The run takes minutes, or stops with a Google Earth Engine error such as "Service
Unavailable".

**Solutions**:
- Run it again: Earth Engine sometimes refuses work when it is busy, and the workflow already retries
  each image twice
- Use a smaller area or a shorter time range

More detail: [User guide](https://wildlife-dynamics.github.io/animate-landscape-dynamics/user-guide.html) ·
[Technical guide](https://wildlife-dynamics.github.io/animate-landscape-dynamics/technical-guide.html) ·
[Troubleshooting](https://wildlife-dynamics.github.io/animate-landscape-dynamics/troubleshooting.html)

## Developing

```bash
# recompile spec.yaml (first time: --install; after that: --update, which bumps VERSION.yaml)
./dev/recompile.sh --update

# the mock test cases (synthetic data, no connections), as CI runs them
./dev/pytest-cli.sh animate-landscape-dynamics --all --mock-only

# a live case: needs the "Wildlife Dynamics" and "Wildlife Dynamics Google Earth Engine" connections
./dev/pytest-cli.sh animate-landscape-dynamics --case wildlife-dynamics --skip-setup

# rebuild the synthetic mock data in dev/mock-io
cd ecoscope-workflows-animate-landscape-dynamics-workflow && pixi run python ../dev/fixtures/build_mock_fixtures.py
```
