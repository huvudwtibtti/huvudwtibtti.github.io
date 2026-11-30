// Scrollytelling engine shared by every project page.
// Each page sets window.STORY (data, layers, legend, popup) and marks up
// <section class="step" data-center="lon,lat" data-zoom="9" data-layers="a,b">.
window.PORTFOLIO.getStyle().then(function (basemap) {
  const { reducedMotion } = window.PORTFOLIO;
  const cfg = window.STORY;
  const steps = Array.from(document.querySelectorAll(".step"));
  const first = readStep(steps[0]);

  const map = new maplibregl.Map({
    container: "story-map",
    style: basemap,
    center: first.center,
    zoom: first.zoom,
    pitch: first.pitch,
    bearing: first.bearing,
    attributionControl: { compact: true },
    // Page scroll drives the story, so the map only zooms with Ctrl/Cmd + scroll or two fingers.
    cooperativeGestures: true,
  });
  map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), "bottom-right");
  map.addControl(new maplibregl.ScaleControl({ unit: "imperial" }), "bottom-left");

  function readStep(el) {
    const n = (k, d) => (el.dataset[k] !== undefined ? Number(el.dataset[k]) : d);
    return {
      center: el.dataset.center.split(",").map(Number),
      zoom: n("zoom", 9),
      pitch: n("pitch", 0),
      bearing: n("bearing", 0),
      layers: (el.dataset.layers || "").split(",").map((s) => s.trim()).filter(Boolean),
    };
  }

  // Phones have little map space, so start with the legend and layers folded away.
  if (window.matchMedia("(max-width: 800px)").matches) document.getElementById("map-ui").open = false;

  // ---- Layer toggles and legend ----
  const toggles = document.getElementById("layer-toggles");
  const boxes = {};
  cfg.layers.forEach((l) => {
    const label = document.createElement("label");
    const box = document.createElement("input");
    box.type = "checkbox";
    box.addEventListener("change", () => setVisible(l.id, box.checked));
    label.append(box, document.createTextNode(l.label));
    toggles.appendChild(label);
    boxes[l.id] = box;
  });

  const legend = document.getElementById("legend");
  legend.innerHTML = "<h3></h3>";
  legend.querySelector("h3").textContent = cfg.legend.title;
  cfg.legend.items.forEach((it) => {
    const row = document.createElement("div");
    row.className = "legend-row";
    row.innerHTML = "<span class='swatch'></span><span></span>";
    row.firstChild.style.background = it.color;
    if (it.round) row.firstChild.style.borderRadius = "50%";
    row.lastChild.textContent = it.label;
    legend.appendChild(row);
  });
  if (cfg.legend.note) {
    const p = document.createElement("p");
    p.className = "legend-note";
    p.textContent = cfg.legend.note;
    legend.appendChild(p);
  }

  function setVisible(id, on) {
    boxes[id].checked = on;
    if (map.getLayer(id)) map.setLayoutProperty(id, "visibility", on ? "visible" : "none");
  }

  // ---- Steps ----
  let active = -1;
  function activate(i) {
    if (i === active) return;
    active = i;
    steps.forEach((s, j) => s.classList.toggle("is-active", j === i));
    const s = readStep(steps[i]);
    cfg.layers.forEach((l) => setVisible(l.id, s.layers.includes(l.id)));
    const view = { center: s.center, zoom: s.zoom, pitch: s.pitch, bearing: s.bearing };
    if (reducedMotion) map.jumpTo(view);
    else map.flyTo({ ...view, speed: 0.7, curve: 1.3, essential: false });
    const status = document.getElementById("map-status");
    if (status) status.textContent = "Map updated: " + steps[i].querySelector("h2").textContent;
  }

  map.on("load", () => {
    map.addSource("story", { type: "geojson", data: cfg.data });
    cfg.layers.forEach((l) => map.addLayer({ ...l.layer, id: l.id, source: "story", layout: { ...(l.layer.layout || {}), visibility: "none" } }));

    // Click a feature to read its value, so color is never the only way to get it.
    const popupLayers = cfg.layers.filter((l) => l.popup).map((l) => l.id);
    map.on("click", (e) => {
      const f = map.queryRenderedFeatures(e.point, { layers: popupLayers.filter((id) => boxes[id].checked) })[0];
      if (!f) return;
      new maplibregl.Popup({ maxWidth: "260px" }).setLngLat(e.lngLat).setHTML(cfg.popup(f.properties)).addTo(map);
    });
    popupLayers.forEach((id) => {
      map.on("mouseenter", id, () => (map.getCanvas().style.cursor = "pointer"));
      map.on("mouseleave", id, () => (map.getCanvas().style.cursor = ""));
    });

    const io = new IntersectionObserver(
      (entries) => entries.forEach((en) => en.isIntersecting && activate(steps.indexOf(en.target))),
      // On phones the map covers the top 55%, so a step activates lower on the screen.
      { rootMargin: window.matchMedia("(max-width: 800px)").matches ? "-62% 0px -25% 0px" : "-45% 0px -45% 0px" }
    );
    steps.forEach((s) => io.observe(s));
    activate(0);
  });
});
