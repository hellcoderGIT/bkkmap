/* Project overlays (e.g. the eastern Bangkok canal flood walls).
   Data: data/projects/<id>.json, see README. Uses window.FixMap from app.js. */
(() => {
  const FM = window.FixMap; if (!FM) return;
  const map = FM.map, esc = FM.esc;
  const PROJECTS = ["east-flood", "saen-saep", "chao-phraya", "rail"];
  const COLORS = { light: { line: "#0f766e", casing: "#ffffff", area: "#14b8a6", pt: "#0f766e", unknown: "#8a8a8a", text: "#1f2937" },
                   dark:  { line: "#2dd4bf", casing: "#0b0b0b", area: "#2dd4bf", pt: "#2dd4bf", unknown: "#9c9c9c", text: "#f3f4f6" } };
  const REL = ["==", ["get", "tier"], "related"];
  const W = (core, rel) => ["case", REL, rel, core];
  const STATUS_DASH = { done: null, building: [2.2, 1.2], planned: [0.6, 1.4], unknown: [0.6, 1.4], shelved: [0.3, 1.8] };
  const GREY = ["unknown", "shelved"];
  const LINES = ["in", ["geometry-type"], ["literal", ["LineString", "MultiLineString"]]];
  const lineColor = (C) => ["case", ["in", ["get", "status"], ["literal", GREY]], C.unknown, ["has", "color"], ["get", "color"], C.line];
  // features of the selected project stay strong, everything else fades
  const EMPH = (on, off) => (active ? ["case", ["==", ["get", "pid"], active], on, off] : on);
  const T = {
    en: { projects: "Projects", show: "Details", hide: "Close", teaser: (n) => `${n} construction project${n > 1 ? "s" : ""} on the map`, open: "Open Projects →", all: "All projects", reports: "Show reports too", sources: "Sources",
          done: "Completed / open", building: "Under construction", planned: "Planned / approved", unknown: "Status unclear", shelved: "Shelved / halted",
          near: (n, k) => `${n} flooding & drain reports within ${k} m in the last 30 days`, legend: "Line style = status",
          related: "Related project (thinner)", close: "Close", len: "Length", budget: "Budget", zoom: "Zoom to project", asOf: "Information as of" },
    th: { projects: "โครงการ", show: "รายละเอียด", hide: "ปิด", teaser: (n) => `โครงการก่อสร้าง ${n} โครงการบนแผนที่`, open: "ดูโครงการ →", all: "ทุกโครงการ", reports: "แสดงเรื่องร้องเรียนด้วย", sources: "แหล่งข้อมูล",
          done: "แล้วเสร็จ / เปิดใช้", building: "กำลังก่อสร้าง", planned: "อยู่ในแผน / อนุมัติแล้ว", unknown: "ไม่ทราบสถานะ", shelved: "ระงับ / ยกเลิก",
          near: (n, k) => `เรื่องน้ำท่วม/ท่อระบายน้ำ ${n} เรื่อง ในระยะ ${k} ม. ช่วง 30 วันที่ผ่านมา`, legend: "รูปแบบเส้น = สถานะ",
          related: "โครงการที่เกี่ยวข้อง (เส้นบาง)", close: "ปิด", len: "ความยาว", budget: "งบประมาณ", zoom: "ซูมไปที่โครงการ", asOf: "ข้อมูล ณ" },
  };
  const t = () => T[FM.lang];
  const tx = (o) => (o == null ? "" : typeof o === "string" ? o : o[FM.lang] || o.en || o.th || "");
  const prop = (p, k) => p[`${k}_${FM.lang}`] || p[`${k}_en`] || p[`${k}_th`] || "";

  const data = {}; let active = null, showReports = false, pop = null, nearCache = {};

  // ---------- load ----------
  Promise.all(PROJECTS.map((id) => fetch(`data/projects/${id}.json`, { cache: "no-cache" }).then((r) => r.ok ? r.json() : null).catch(() => null)))
    .then((list) => {
      list.forEach((d, i) => { if (d) data[PROJECTS[i]] = d; });
      if (!Object.keys(data).length) return;
      buildSection();
      const h = location.search.match(/[?&]project=([\w-]+)/);
      FM.hooks.data.push(() => { if (h && data[h[1]]) select(h[1], true); });
    });

  // ---------- panel section ----------
  function buildSection() {
    const sec = document.createElement("section");
    sec.className = "ctl"; sec.id = "projects";
    document.querySelector("#range").parentElement.before(sec);   // right under the headline numbers
    renderSection();
    sec.addEventListener("click", (e) => {
      if (e.target.closest("[data-open]")) { FM.setMode("projects"); return; }
      const b = e.target.closest("[data-proj]"); if (!b) return;
      active === b.dataset.proj ? deselect() : select(b.dataset.proj, true);
    });
  }
  function renderSection() {
    const sec = document.getElementById("projects"); if (!sec) return;
    if (FM.mode === "fix") {
      const n = Object.keys(data).length;
      sec.innerHTML = `<button class="proj-card teaser" data-open="1"><span class="proj-ico">🏗️</span>
        <span class="proj-txt"><b>${t().teaser(n)}</b><small>${Object.values(data).map((d) => esc(tx(d.title))).join(" · ")}</small></span>
        <span class="proj-go">${t().open}</span></button>`;
      return;
    }
    sec.innerHTML = `<h2>${t().projects}</h2>` + Object.entries(data).map(([id, d]) =>
      `<button class="proj-card${active === id ? " on" : ""}" data-proj="${id}">
         <span class="proj-ico">${d.icon || "🏗️"}</span>
         <span class="proj-txt"><b>${esc(tx(d.title))}</b><small>${esc(tx(d.tagline))}</small></span>
         <span class="proj-go">${active === id ? t().hide : t().show}</span>
       </button>`).join("");
  }

  // ---------- map layers ----------
  function allFeatures() {
    return { type: "FeatureCollection", features: Object.entries(data).flatMap(([pid, d]) =>
      d.features.features.map((f) => ({ ...f, properties: { ...f.properties, pid } }))) };
  }
  function emphasize() {
    if (!map.getLayer("proj-casing")) return;
    const C = COLORS[FM.theme];
    for (const st of Object.keys(STATUS_DASH)) map.setPaintProperty(`proj-line-${st}`, "line-opacity", EMPH(W(1, 0.6), 0.18));
    map.setPaintProperty("proj-casing", "line-opacity", EMPH(W(0.9, 0.6), 0.1));
    map.setPaintProperty("proj-label", "text-opacity", EMPH(W(1, 0.75), 0));
    map.setPaintProperty("proj-pts", "circle-opacity", EMPH(1, 0.3)); map.setPaintProperty("proj-pts", "circle-stroke-opacity", EMPH(1, 0.3));
    map.setPaintProperty("proj-pts-label", "text-opacity", EMPH(1, 0));
  }
  function addLayers() {
    const C = COLORS[FM.theme];
    if (map.getSource("proj")) return;
    map.addSource("proj", { type: "geojson", data: allFeatures() });
    const before = map.getLayer("glow") ? "glow" : undefined;
    map.addLayer({ id: "proj-area", type: "fill", source: "proj", filter: ["==", ["geometry-type"], "Polygon"],
      paint: { "fill-color": C.area, "fill-opacity": 0.1 } }, before);
    map.addLayer({ id: "proj-area-line", type: "line", source: "proj", filter: ["==", ["geometry-type"], "Polygon"],
      paint: { "line-color": C.area, "line-width": 1.5, "line-dasharray": [3, 2], "line-opacity": 0.7 } }, before);
    map.addLayer({ id: "proj-casing", type: "line", source: "proj", filter: LINES,
      layout: { "line-cap": "round", "line-join": "round" },
      paint: { "line-color": C.casing, "line-width": ["interpolate", ["linear"], ["zoom"], 10, W(5, 3.5), 14, W(11, 7), 17, W(18, 11)], "line-opacity": EMPH(W(0.9, 0.6), 0.1) } }, before);
    for (const st of Object.keys(STATUS_DASH)) {
      map.addLayer({ id: `proj-line-${st}`, type: "line", source: "proj",
        filter: ["all", LINES, ["==", ["get", "status"], st]],
        layout: { "line-cap": STATUS_DASH[st] ? "butt" : "round", "line-join": "round" },
        paint: { "line-color": lineColor(C), "line-opacity": EMPH(W(1, 0.6), 0.18),
                 "line-width": ["interpolate", ["linear"], ["zoom"], 10, W(3, 2), 14, W(7, 4), 17, W(12, 7)],
                 ...(STATUS_DASH[st] ? { "line-dasharray": STATUS_DASH[st] } : {}) } }, before);
    }
    map.addLayer({ id: "proj-label", type: "symbol", source: "proj", minzoom: 12, filter: LINES,
      layout: { "symbol-placement": "line", "text-field": ["get", `label_${FM.lang}`], "text-font": ["Noto Sans Bold"],
                "text-size": 12.5, "symbol-spacing": 420, "text-max-angle": 30 },
      paint: { "text-color": ["case", ["in", ["get", "status"], ["literal", GREY]], C.unknown, ["has", "color"], C.text, C.line], "text-halo-color": C.casing, "text-halo-width": 2, "text-opacity": EMPH(W(1, 0.75), 0) } });
    map.addLayer({ id: "proj-pts", type: "circle", source: "proj", filter: ["==", ["geometry-type"], "Point"],
      paint: { "circle-radius": ["interpolate", ["linear"], ["zoom"], 10, 5, 15, 9], "circle-color": C.casing,
               "circle-stroke-color": C.pt, "circle-stroke-width": 3, "circle-opacity": EMPH(1, 0.3), "circle-stroke-opacity": EMPH(1, 0.3) } });
    map.addLayer({ id: "proj-pts-label", type: "symbol", source: "proj", minzoom: 11.5, filter: ["==", ["geometry-type"], "Point"],
      layout: { "text-field": ["get", `name_${FM.lang}`], "text-font": ["Noto Sans Bold"], "text-size": 12,
                "text-offset": [0, 1.3], "text-anchor": "top", "text-optional": true },
      paint: { "text-color": C.pt, "text-halo-color": C.casing, "text-halo-width": 2, "text-opacity": EMPH(1, 0) } });
  }
  function removeLayers() {
    for (const l of ["proj-pts-label", "proj-pts", "proj-label", ...Object.keys(STATUS_DASH).map((s) => `proj-line-${s}`), "proj-casing", "proj-area-line", "proj-area"])
      if (map.getLayer(l)) map.removeLayer(l);
    if (map.getSource("proj")) map.removeSource("proj");
  }
  const LINE_LAYERS = Object.keys(STATUS_DASH).map((s) => `proj-line-${s}`).concat("proj-casing", "proj-pts");
  let bound = false;
  function bindEvents() {
    if (bound) return; bound = true;
    for (const l of LINE_LAYERS) {
      map.on("mouseenter", l, () => (map.getCanvas().style.cursor = "pointer"));
      map.on("mouseleave", l, () => (map.getCanvas().style.cursor = ""));
    }
    map.on("click", (e) => {
      if (FM.mode !== "projects") return;
      const layers = LINE_LAYERS.filter((l) => map.getLayer(l));
      const f = map.queryRenderedFeatures(e.point, { layers })[0]; if (!f) return;
      if (map.getLayer("pts") && map.queryRenderedFeatures(e.point, { layers: ["pts"] }).length && f.geometry.type !== "Point") return;
      if (pop) pop.remove();
      if (f.properties.pid && f.properties.pid !== active) select(f.properties.pid, false);
      pop = new maplibregl.Popup({ maxWidth: "320px", offset: 8 }).setLngLat(e.lngLat).setHTML(featureCard(f.properties)).addTo(map);
      requestAnimationFrame(() => {   // keep the popup clear of the side panel and the info drawer
        const r = pop.getElement().getBoundingClientRect(), dr = document.getElementById("proj-panel");
        const right = dr && dr.classList.contains("open") && innerWidth > 640 ? dr.getBoundingClientRect().left - 12 : innerWidth - 12;
        const left = innerWidth > 640 ? 384 : 12;
        let dx = 0, dy = 0;
        if (r.right > right) dx = r.right - right; else if (r.left < left) dx = r.left - left;
        if (r.top < 12) dy = r.top - 12; else if (r.bottom > innerHeight - 12) dy = r.bottom - innerHeight + 12;
        if (dx || dy) map.panBy([dx, dy], { duration: 300 });
      });
    });
  }
  function featureCard(p) {
    const rows = [];
    if (p.status) rows.push(`<span class="badge">${statusIcon(p.status)} ${t()[p.status] || p.status}</span>`);
    if (p.length_m) rows.push(`<span class="badge">${t().len}: ${fmtLen(p.length_m)}</span>`);
    if (p.budget_thb) rows.push(`<span class="badge">${t().budget}: ${fmtTHB(p.budget_thb)}</span>`);
    const src = p.source ? `<div class="links"><a href="${esc(p.source)}" target="_blank" rel="noopener">${t().sources} ↗</a></div>` : "";
    return `<div class="card pcard"><div class="body">
      <div class="ptitle">${esc(prop(p, "name"))}</div>
      <div class="meta">${rows.join(" ")}</div>
      <div class="desc">${esc(prop(p, "detail"))}</div>${src}</div></div>`;
  }

  // ---------- info drawer ----------
  function drawer(id) {
    const d = data[id];
    let el = document.getElementById("proj-panel");
    if (!el) { el = document.createElement("aside"); el.id = "proj-panel"; document.body.appendChild(el); }
    const near = nearCache[id];
    const facts = (d.facts || []).map((f) => `<div class="fact"><span class="v">${esc(tx(f.value))}</span><span class="l">${esc(tx(f.label))}</span></div>`).join("");
    const tl = (d.timeline || []).map((x) => `<li><b>${esc(x.date)}</b> ${esc(tx(x))}</li>`).join("");
    const legend = Object.keys(STATUS_DASH).filter((s) => d.features.features.some((f) => f.properties.status === s))
      .map((s) => `<span class="lg"><svg width="34" height="8"><line x1="2" y1="4" x2="32" y2="4" stroke="${GREY.includes(s) ? "#8a8a8a" : "currentColor"}" stroke-width="4" ${STATUS_DASH[s] ? `stroke-dasharray="${STATUS_DASH[s].map((x) => x * 4).join(" ")}"` : 'stroke-linecap="round"'}/></svg>${t()[s]}</span>`).join("")
      + (d.features.features.some((f) => f.properties.tier === "related") ? `<span class="lg"><svg width="34" height="8"><line x1="2" y1="4" x2="32" y2="4" stroke="currentColor" stroke-width="2.5" opacity=".6"/></svg>${esc(tx(d.relatedLabel) || t().related)}</span>` : "");
    el.innerHTML = `
      <header><span class="proj-ico">${d.icon || "🏗️"}</span><div><h2>${esc(tx(d.title))}</h2><small>${esc(tx(d.tagline))}</small></div>
        <button class="icon-btn" id="proj-close" aria-label="${t().close}">✕</button></header>
      ${d.image ? `<img class="hero" src="${esc(d.image)}" alt="">` : ""}
      <div class="facts">${facts}</div>
      <p class="sum">${esc(tx(d.summary)).replace(/\n\n/g, "</p><p class=sum>")}</p>
      ${legend ? `<div class="legend"><small>${t().legend}</small>${legend}</div>` : ""}
      ${near != null ? `<p class="near">🌊 ${t().near(FM.esc(new Intl.NumberFormat("en").format(near)), d.nearMeters ?? 500)}</p>` : ""}
      ${tl ? `<ol class="tl">${tl}</ol>` : ""}
      ${d.note ? `<p class="note">${esc(tx(d.note))}</p>` : ""}
      <label class="chk"><input type="checkbox" id="proj-reports" ${showReports ? "checked" : ""}> ${t().reports}</label>
      <button class="zoom" id="proj-zoom">${t().zoom}</button>
      <details><summary>${t().sources} (${(d.sources || []).length})</summary><ul class="src">${(d.sources || []).map((s) => `<li><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.title)}</a></li>`).join("")}</ul></details>
      ${d.asOf ? `<p class="note">${t().asOf} ${esc(d.asOf)}</p>` : ""}`;
    el.querySelector("#proj-close").onclick = deselect;
    el.querySelector("#proj-zoom").onclick = () => fit(id);
    el.querySelector("#proj-reports").onchange = (e) => { showReports = e.target.checked; applyReports(); };
    el.classList.add("open");
  }

  // ---------- selection / mode ----------
  function applyReports() {
    if (FM.mode !== "projects") return;
    FM.setReportsDimmed(showReports); FM.setReportsVisible(showReports);
  }
  function enterProjects() {
    addLayers(); bindEvents(); applyReports(); renderSection();
    if (!active) fitAll();
  }
  function leaveProjects() {
    removeLayers(); if (pop) pop.remove();
    const el = document.getElementById("proj-panel"); if (el) el.classList.remove("open");
    active = null; renderSection();
  }
  function select(id, zoom) {
    if (FM.mode !== "projects") FM.setMode("projects");
    active = id;
    window.track("open_project", { project: id });
    computeNear(id);
    drawer(id); renderSection(); emphasize();
    if (zoom) fit(id);
    const q = new URLSearchParams(location.search); q.set("mode", "projects"); q.set("project", id);
    history.replaceState(null, "", `?${q}${location.hash}`);
  }
  function deselect() {
    if (pop) pop.remove();
    const el = document.getElementById("proj-panel"); if (el) el.classList.remove("open");
    active = null; renderSection(); emphasize();
    const q = new URLSearchParams(location.search); q.delete("project");
    history.replaceState(null, "", `?${q}${location.hash}`);
  }
  // right edge of the left control panel (desktop), so fitted projects are not hidden under it
  function leftEdge() { const pn = document.getElementById("panel"); return pn && innerWidth > 640 ? Math.max(16, pn.getBoundingClientRect().right) : 16; }
  function fitAll() {
    const b = new maplibregl.LngLatBounds();
    const walk = (c) => (typeof c[0] === "number" ? b.extend(c) : c.forEach(walk));
    Object.values(data).forEach((d) => d.features.features.filter((f) => f.properties.tier !== "related").forEach((f) => walk(f.geometry.coordinates)));
    if (!b.isEmpty()) map.fitBounds(b, { padding: innerWidth > 640 ? { left: leftEdge() + 24, right: 60, top: 60, bottom: 60 } : { top: 40, left: 16, right: 16, bottom: innerHeight * 0.45 }, maxZoom: 13 });
  }
  function fit(id) {
    const b = new maplibregl.LngLatBounds();
    const walk = (c) => (typeof c[0] === "number" ? b.extend(c) : c.forEach(walk));
    const fs = data[id].features.features, core = fs.filter((f) => f.properties.tier !== "related");
    (core.length ? core : fs).forEach((f) => walk(f.geometry.coordinates));
    const wide = innerWidth > 640;
    let pad = { left: leftEdge() + 24, right: 420, top: 60, bottom: 60 };
    if (!wide) {   // fit into the strip between the info drawer (top) and the bottom sheet
      const dr = document.getElementById("proj-panel"), pn = document.getElementById("panel");
      const top = dr && dr.classList.contains("open") ? dr.getBoundingClientRect().bottom + 16 : 40;
      const bottom = pn ? innerHeight - pn.getBoundingClientRect().top + 16 : 60;
      pad = { left: 16, right: 16, top, bottom };
    }
    map.fitBounds(b, { padding: pad, maxZoom: 14.5, duration: wide ? 1500 : 800 });
  }

  // reports (flooding / drains) within N m of the project's lines
  function computeNear(id) {
    if (nearCache[id] != null) return;
    const d = data[id], R = d.nearMeters ?? 500;
    if (!R) return;
    const cats = new Set(d.nearCats || ["flood", "drain"]);
    const segs = [];
    d.features.features.filter((f) => f.geometry.type === "LineString" && f.properties.tier !== "related").forEach((f) => {
      const c = f.geometry.coordinates; for (let i = 1; i < c.length; i++) segs.push([c[i - 1], c[i]]);
    });
    if (!segs.length) return;
    const kx = 111320 * Math.cos((13.72 * Math.PI) / 180), ky = 110574;
    let n = 0;
    for (const r of FM.reports()) {
      if (!cats.has(r.cat)) continue;
      for (const [a, b] of segs) {
        const ax = (a[0] - r.lon) * kx, ay = (a[1] - r.lat) * ky, bx = (b[0] - r.lon) * kx, by = (b[1] - r.lat) * ky;
        const dx = bx - ax, dy = by - ay, L2 = dx * dx + dy * dy;
        const tt = L2 ? Math.max(0, Math.min(1, -(ax * dx + ay * dy) / L2)) : 0;
        const px = ax + tt * dx, py = ay + tt * dy;
        if (px * px + py * py <= R * R) { n++; break; }
      }
    }
    nearCache[id] = n;
  }

  // ---------- hooks ----------
  FM.hooks.style.push(() => { if (FM.mode === "projects") { removeLayers(); addLayers(); applyReports(); } });
  FM.hooks.mode.push((m) => (m === "projects" ? enterProjects() : leaveProjects()));
  FM.hooks.lang.push(() => {
    renderSection();
    if (active) drawer(active);
    if (map.getLayer("proj-label")) { map.setLayoutProperty("proj-label", "text-field", ["get", `label_${FM.lang}`]); map.setLayoutProperty("proj-pts-label", "text-field", ["get", `name_${FM.lang}`]); }
  });

  // ---------- utils ----------
  function statusIcon(s) { return { done: "✓", building: "🚧", planned: "📐", unknown: "?", shelved: "⛔" }[s] || ""; }
  function fmtLen(m) { return m >= 1000 ? (m / 1000).toFixed(m >= 10000 ? 0 : 1) + " km" : Math.round(m) + " m"; }
  function fmtTHB(v) { const th = FM.lang === "th"; return v >= 1e9 ? (v / 1e9).toFixed(2) + (th ? " พันล้านบาท" : " bn THB") : v >= 1e6 ? Math.round(v / 1e6) + (th ? " ล้านบาท" : " M THB") : new Intl.NumberFormat("en").format(v) + (th ? " บาท" : " THB"); }
})();
