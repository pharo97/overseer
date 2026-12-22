// read_page.js: read the design and the flow of a rendered page. Run it in a browser console, or
// through a browser tool, on the owner's own site. It only reads; it sends nothing anywhere.
// Returns the record shape design_read.py compares, plus what a flow review needs.
// Merge several pages into one record by adding the counts and joining `pages`.
(() => {
  const SKIP = new Set(["SCRIPT", "STYLE", "NOSCRIPT", "TEMPLATE", "HEAD", "META", "LINK", "TITLE"]);
  const GENERIC = /^(serif|sans-serif|monospace|system-ui|ui-[\w-]+|-apple-system|blinkmacsystemfont|cursive|fantasy)$/i;
  const ctx = Object.assign(document.createElement("canvas"), { width: 1, height: 1 }).getContext("2d", { willReadFrequently: true });
  const cache = new Map();
  const hex = (value) => {
    if (cache.has(value)) return cache.get(value);
    ctx.clearRect(0, 0, 1, 1);
    ctx.fillStyle = value;
    ctx.fillRect(0, 0, 1, 1);
    const [r, g, b, a] = ctx.getImageData(0, 0, 1, 1).data;
    const out = a < 8 ? null : "#" + [r, g, b].map((n) => n.toString(16).padStart(2, "0")).join("");
    cache.set(value, out);
    return out;
  };
  const tally = {};
  const add = (kind, value) => {
    if (!value) return;
    (tally[kind] ??= new Map()).set(value, (tally[kind].get(value) ?? 0) + 1);
  };
  const seconds = (value) => value.split(",").map((s) => s.trim()).filter((s) => parseFloat(s) > 0);
  const visible = (el) => el.checkVisibility?.() ?? el.getClientRects().length > 0;

  for (const el of [document.documentElement, document.body, ...document.body.querySelectorAll("*")]) {
    if (SKIP.has(el.tagName) || !visible(el)) continue;
    const s = getComputedStyle(el);
    if ([...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) {
      add("colors", hex(s.color));
      add("sizes", s.fontSize);
      const family = s.fontFamily.split(",")[0].trim().replace(/^["']|["']$/g, "");
      if (!GENERIC.test(family)) add("fonts", family);
    }
    add("colors", hex(s.backgroundColor));
    if (parseFloat(s.borderTopWidth) > 0 && s.borderTopStyle !== "none") add("colors", hex(s.borderTopColor));
    if (s.borderTopLeftRadius !== "0px") add("radii", s.borderTopLeftRadius);
    if (s.boxShadow !== "none") add("shadows", s.boxShadow);
    seconds(s.transitionDuration).forEach((t) => add("timings", t));
  }

  const counts = (kind) => Object.fromEntries([...(tally[kind] ?? [])].sort((a, b) => b[1] - a[1]));
  const words = (el) => (el.getAttribute("aria-label") || el.innerText || el.value || "").trim().replace(/\s+/g, " ").slice(0, 80);
  const list = (selector, max) => [...document.querySelectorAll(selector)].filter(visible).map(words).filter(Boolean).slice(0, max);
  const width = document.documentElement.clientWidth;
  return {
    source: "rendered",
    files: 1,
    ...Object.fromEntries(["colors", "fonts", "sizes", "radii", "shadows", "timings"].map((k) => [k, counts(k)])),
    breakpoints: {},
    tokens: {},
    near_duplicates: [],
    pages: [location.pathname],
    flow: {
      viewport: [width, window.innerHeight],
      title: document.title,
      headings: [...document.querySelectorAll("h1, h2, h3")].filter(visible).map((h) => `${h.tagName} ${words(h)}`).slice(0, 40),
      navigation: list("nav a, header a", 30),
      actions: list("main button, main a[class*=btn], main a[class*=button], form button, input[type=submit]", 30),
      fields: document.querySelectorAll("input:not([type=hidden]), select, textarea").length,
      sidewaysScroll: Math.max(0, document.documentElement.scrollWidth - width),
      noAlt: document.querySelectorAll("img:not([alt])").length,
    },
  };
})();
