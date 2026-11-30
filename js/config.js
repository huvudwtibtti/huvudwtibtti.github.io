// Shared settings. The CARTO Dark Matter style is free to use with attribution and needs no API key.
(function () {
  const BASEMAP = "https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json";
  // Used only if the basemap can't be reached, so the project data still draws.
  const FALLBACK = {
    version: 8,
    sources: {},
    layers: [{ id: "background", type: "background", paint: { "background-color": "#0e0e0e" } }],
  };

  window.PORTFOLIO = {
    reducedMotion: window.matchMedia("(prefers-reduced-motion: reduce)").matches,
    // Resolves to the basemap URL, or the plain dark fallback after 6 seconds without a response.
    getStyle() {
      const timeout = new Promise((resolve) => setTimeout(() => resolve(null), 6000));
      const check = fetch(BASEMAP).then((r) => (r.ok ? BASEMAP : null)).catch(() => null);
      return Promise.race([check, timeout]).then((s) => s || FALLBACK);
    },
  };
})();
