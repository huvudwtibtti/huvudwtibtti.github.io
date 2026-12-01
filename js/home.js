// Homepage: one glowing pin per project, fly-to on click, then a card that links to the story.
window.PORTFOLIO.getStyle().then(function (basemap) {
  const { reducedMotion } = window.PORTFOLIO;
  const HOME = { center: [-96, 38.5], zoom: 3.2 };

  const map = new maplibregl.Map({
    container: "map",
    style: basemap,
    center: HOME.center,
    zoom: HOME.zoom,
    attributionControl: { compact: true },
  });
  map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), "bottom-right");

  // Keep pins and fly-to targets clear of the side panel on wide screens.
  const panel = document.querySelector(".home-panel");
  function fitPadding() {
    const wide = window.innerWidth > 800;
    map.setPadding(wide ? { left: panel.offsetWidth + 16, top: 0, right: 0, bottom: 0 } : { left: 0, top: 0, right: 0, bottom: 0 });
  }
  fitPadding();
  window.addEventListener("resize", fitPadding);

  const list = document.getElementById("project-list");
  const card = document.getElementById("project-card");
  const pins = {};
  const listButtons = {};

  function moveTo(view) {
    // Respect reduced motion: jump instead of fly.
    if (reducedMotion) map.jumpTo(view);
    else map.flyTo({ ...view, speed: 0.9, curve: 1.5, essential: false });
  }

  function select(p) {
    Object.entries(pins).forEach(([id, el]) => el.setAttribute("aria-pressed", String(id === p.id)));
    Object.entries(listButtons).forEach(([id, b]) => b.setAttribute("aria-current", String(id === p.id)));
    moveTo({ center: p.center, zoom: p.zoom, pitch: 30 });
    document.getElementById("card-title").textContent = p.title;
    document.getElementById("card-summary").textContent = p.summary;
    const link = document.getElementById("card-link");
    link.href = p.url;
    link.setAttribute("aria-label", "Read the story: " + p.title);
    card.hidden = false;
    history.replaceState(null, "", "#" + p.id);
  }

  function reset() {
    Object.values(pins).forEach((el) => el.setAttribute("aria-pressed", "false"));
    Object.values(listButtons).forEach((b) => b.setAttribute("aria-current", "false"));
    card.hidden = true;
    moveTo({ ...HOME, pitch: 0 });
    history.replaceState(null, "", location.pathname);
  }
  document.getElementById("card-reset").addEventListener("click", reset);
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !card.hidden) reset(); });

  fetch("data/projects.json")
    .then((r) => r.json())
    .then((all) => {
      // Projects marked "draft": true in data/projects.json stay off the map until they're ready.
      // Add ?drafts to the URL to preview them.
      const showDrafts = new URLSearchParams(location.search).has("drafts");
      const projects = all.filter((p) => showDrafts || !p.draft);
      projects.forEach((p) => {
        const el = document.createElement("button");
        el.type = "button";
        el.className = "pin";
        el.setAttribute("aria-label", p.title + ", " + p.place);
        el.setAttribute("aria-pressed", "false");
        el.title = p.title;
        el.addEventListener("click", () => select(p));
        new maplibregl.Marker({ element: el }).setLngLat(p.center).addTo(map);
        // MapLibre sets a generic "Map marker" label, so name the pin after it is added.
        el.setAttribute("aria-label", p.title + ", " + p.place);
        pins[p.id] = el;

        const li = document.createElement("li");
        const b = document.createElement("button");
        b.type = "button";
        b.innerHTML = "<strong></strong><span class='place'></span>";
        b.querySelector("strong").textContent = p.title;
        b.querySelector(".place").textContent = p.place;
        b.addEventListener("click", () => select(p));
        li.appendChild(b);
        list.appendChild(li);
        listButtons[p.id] = b;
      });

      // Deep link: index.html#nyc-flood opens that project.
      const fromHash = projects.find((p) => "#" + p.id === location.hash);
      if (fromHash) map.once("load", () => select(fromHash));
    })
    .catch(() => {
      list.innerHTML = "<li>Projects could not be loaded. Open the site through a web server, not as a local file.</li>";
    });
});
