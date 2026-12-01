# GIS Portfolio

A portfolio that is itself a map. Every project is a glowing pin on a dark basemap. Clicking a pin flies the map there and opens a card that links to that project's scroll-driven story, with a live map and a process section covering data sources, validation and limits.

Plain HTML, CSS and JavaScript with [MapLibre GL JS](https://maplibre.org/) 4.7.1. No build step, no API keys, free to host.

> **Status: first draft.** Text and data marked **PLACEHOLDER** on the site are invented examples. Replace them before sharing the site.

## Structure

```
index.html                     Homepage map with one pin per project
projects/coachella-valley.html Story page: vegetation change (placeholder)
projects/nyc-flood.html        Story page: flood exposure (placeholder)
projects/chicago-transit.html  Story page: transit access (placeholder example)
projects/oregon-wildfire.html  Story page: wildfire burn severity (placeholder example)
data/projects.json             The list of pins: title, place, center, zoom, summary, url
data/*.geojson                 Map data for each story (currently synthetic)
css/style.css                  All styles
js/config.js                   Basemap URL, reduced motion check, fallback basemap
js/home.js                     Homepage pins, fly-to and project card
js/story.js                    Scrollytelling engine shared by every story page
tools/make_placeholder_data.py Generates the synthetic GeoJSON
tools/export_for_web.py        Converts an analysis layer (GeoPackage, shapefile, geodatabase) to small web GeoJSON
tools/check_contrast.py        Checks map colors against the basemap (WCAG 1.4.11)
.nojekyll                      Tells GitHub Pages to serve files as they are
```

## Run it locally

The pages load JSON with `fetch`, so open them through a small web server rather than double-clicking the file:

```
python3 -m http.server 8000
```

Then visit http://localhost:8000.

## Deploy to GitHub Pages

1. Create a public repository named `jacobazthompson.github.io` (so the site lives at the root URL) and push these files to the `main` branch.
2. In the repository, open **Settings → Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**, then `main` and `/ (root)`, and save.
4. After a minute the site is live at `https://jacobazthompson.github.io/`. (Any other repository name works too; it is then served at `https://jacobazthompson.github.io/<repo-name>/`.)

All links are relative, so the site works in a subfolder like this without changes. Cloudflare Pages works the same way: connect the repository, leave the build command empty, and set the output directory to `/`.

## Add a project

1. Add an entry to `data/projects.json` (the pin). Add `"draft": true` to keep it off the live map while you work on it; preview drafts with `index.html?drafts`.
2. Export your result into `data/` with `python tools/export_for_web.py <your file> data/<name>.geojson --layer <layer> --keep <fields>`. It reprojects to WGS84, simplifies and rounds so the file stays small. Over about 5 MB, consider PMTiles instead.
3. Copy one of the pages in `projects/` and edit:
   - each `<section class="step">`: `data-center="lon,lat"`, `data-zoom`, optional `data-pitch` and `data-bearing`, and `data-layers` (the layer ids shown at that step)
   - the `window.STORY` block: data path, layers (MapLibre layer specs), legend and popup text
   - the Process section: data sources, method, validation, limits

## Accessibility choices

- **Color ramps.** Vegetation change uses ColorBrewer BrBG, a diverging brown to teal scheme. Flood exposure uses the upper part of viridis, transit access uses cividis, and burn severity uses the upper part of inferno. All four stay distinguishable for the common types of color vision deficiency. Lightness rises with magnitude, so the important values stand out on a dark map.
- **Contrast.** `python3 tools/check_contrast.py` shows that every meaningful map color reaches at least 3:1 against the basemap land color, and the text and UI colors reach well over 4.5:1.
- **Not color alone.** Legends have text labels, strong values are also outlined, and every feature's value can be read by clicking it.
- **Keyboard and screen readers.** Pins are real buttons with names, the project list duplicates the pins, skip links jump past the maps, and the story announces map changes through a live region.
- **Motion.** If the system asks for reduced motion, fly-to animations become instant jumps and the pin pulse stops.
- **Scrolling.** Story maps need Ctrl/⌘ + scroll or two fingers to zoom, so page scrolling never gets trapped in the map.

## Credits

Basemap © [CARTO](https://carto.com/attributions), map data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors. Mapping library: MapLibre GL JS (BSD-3-Clause).
