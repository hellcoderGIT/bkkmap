/* Project overlays (e.g. the eastern Bangkok canal flood walls).
   Data: data/projects/<id>.json, see README. Uses window.FixMap from app.js. */
(() => {
  const FM = window.FixMap; if (!FM) return;
  const map = FM.map, esc = FM.esc;
  const PROJECTS = ["east-flood", "saen-saep", "chao-phraya", "rail", "malls"];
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
  // malls: colour = status (validated palette), circle area = floor area
  const MALLC = { light: { done: "#0d9488", building: "#d97706", planned: "#7c3aed", reference: "#9ca3af", existing: "#8f8f8f" },
                  dark:  { done: "#119c88", building: "#cf8a12", planned: "#9170ee", reference: "#8a8f98", existing: "#8a8a8a" } };
  const IS_EXIST = ["==", ["get", "kind"], "existing"];
  const IS_MALL = ["==", ["get", "kind"], "mall"];
  const mallColor = (th, other) => ["match", ["get", "status"], "done", MALLC[th].done, "building", MALLC[th].building,
    "planned", MALLC[th].planned, "reference", MALLC[th].reference, "existing", MALLC[th].existing, other];
  const SQ = ["sqrt", ["coalesce", ["get", "size"], 20000]];
  const mallR = (k = 0) => ["interpolate", ["linear"], ["zoom"], 9, ["+", k, ["max", 3, ["*", 0.009, SQ]]], 13, ["+", k, ["max", 6, ["*", 0.03, SQ]]], 16, ["+", k, ["max", 9, ["*", 0.07, SQ]]]];
  const MALL_R = mallR();
  const cmp = { metric: "gfa_m2", filter: null, existing: localStorage.getItem("mallsExisting") !== "0" };
  const mallFilter = () => {
    const ok = [...(cmp.filter ? [cmp.filter] : ["done", "building", "planned"]), ...(cmp.existing ? ["reference"] : [])];
    return ["all", IS_MALL, ["in", ["get", "status"], ["literal", ok]]];
  };
  const POLY = ["==", ["geometry-type"], "Polygon"];
  const existOn = () => cmp.existing && active === "malls";
  const areaFilter = () => (existOn() ? POLY : ["all", POLY, ["!", IS_EXIST]]);
  const T = {
    en: { projects: "Projects", show: "Details", hide: "Close", teaser: (n) => `${n} construction project${n > 1 ? "s" : ""} on the map`, open: "Open Projects →", all: "All projects", reports: "Show reports too", sources: "Sources",
          done: "Completed / open", building: "Under construction", planned: "Planned / approved", unknown: "Status unclear", shelved: "Shelved / halted",
          near: (n, k) => `${n} flooding & drain reports within ${k} m in the last 30 days`, legend: "Line style = status",
          related: "Related project (thinner)", close: "Close", len: "Length", budget: "Budget", zoom: "Zoom to project", asOf: "Information as of",
          invest: "Investment", gfa: "Floor area", retail: "Retail space", opens: "Opens", approx: "approx. location", compare: "Compare",
          mGfa: "Floor area", mRetail: "Retail space", mInvest: "Investment", mOpen: "Opening", nofig: "No figure", exist: (n) => `Existing malls (${n})`, shown: "Shown", hidden: "Hidden",
          cmpHint: "Tap a number to filter · tap a row to find it on the map", landmark: "landmark", m2: "m²" },
    th: { projects: "โครงการ", show: "รายละเอียด", hide: "ปิด", teaser: (n) => `โครงการก่อสร้าง ${n} โครงการบนแผนที่`, open: "ดูโครงการ →", all: "ทุกโครงการ", reports: "แสดงเรื่องร้องเรียนด้วย", sources: "แหล่งข้อมูล",
          done: "แล้วเสร็จ / เปิดใช้", building: "กำลังก่อสร้าง", planned: "อยู่ในแผน / อนุมัติแล้ว", unknown: "ไม่ทราบสถานะ", shelved: "ระงับ / ยกเลิก",
          near: (n, k) => `เรื่องน้ำท่วม/ท่อระบายน้ำ ${n} เรื่อง ในระยะ ${k} ม. ช่วง 30 วันที่ผ่านมา`, legend: "รูปแบบเส้น = สถานะ",
          related: "โครงการที่เกี่ยวข้อง (เส้นบาง)", close: "ปิด", len: "ความยาว", budget: "งบประมาณ", zoom: "ซูมไปที่โครงการ", asOf: "ข้อมูล ณ",
          invest: "มูลค่าลงทุน", gfa: "พื้นที่รวม", retail: "พื้นที่ค้าปลีก", opens: "กำหนดเปิด", approx: "ตำแหน่งโดยประมาณ", compare: "เปรียบเทียบ",
          mGfa: "พื้นที่รวม", mRetail: "พื้นที่ค้าปลีก", mInvest: "มูลค่าลงทุน", mOpen: "กำหนดเปิด", nofig: "ไม่มีตัวเลข", exist: (n) => `ห้างที่เปิดอยู่แล้ว (${n})`, shown: "แสดง", hidden: "ซ่อน",
          cmpHint: "แตะตัวเลขเพื่อกรอง · แตะแถวเพื่อดูบนแผนที่", landmark: "ห้างเดิม", m2: "ตร.ม." },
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
    if (FM.mode === "air") { sec.innerHTML = ""; return; }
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
    map.setPaintProperty("proj-mall", "circle-opacity", EMPH(["case", ["==", ["get", "status"], "reference"], 0.06, ["has", "size"], 0.45, 0.12], 0.08));
    map.setPaintProperty("proj-mall", "circle-stroke-opacity", EMPH(1, 0.25));
    map.setPaintProperty("proj-area", "fill-opacity", EMPH(["match", ["get", "kind"], "footprint", 0.3, "existing", 0.22, 0.1], 0.05));
    map.setPaintProperty("proj-area-line", "line-opacity", EMPH(0.7, 0.15));
    applyMallFilter();
  }
  function addLayers() {
    const C = COLORS[FM.theme];
    if (map.getSource("proj")) return;
    map.addSource("proj", { type: "geojson", data: allFeatures() });
    const before = map.getLayer("glow") ? "glow" : undefined;
    map.addLayer({ id: "proj-area", type: "fill", source: "proj", filter: areaFilter(),
      paint: { "fill-color": mallColor(FM.theme, C.area), "fill-opacity": EMPH(["match", ["get", "kind"], "footprint", 0.3, "existing", 0.22, 0.1], 0.05) } }, before);
    map.addLayer({ id: "proj-area-line", type: "line", source: "proj", filter: areaFilter(),
      paint: { "line-color": mallColor(FM.theme, C.area), "line-width": ["case", IS_EXIST, 1.2, 1.5], "line-dasharray": [3, 2], "line-opacity": EMPH(0.7, 0.15) } }, before);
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
    map.addLayer({ id: "proj-exist", type: "circle", source: "proj", filter: ["all", ["==", ["geometry-type"], "Point"], IS_EXIST],
      layout: { visibility: existOn() ? "visible" : "none" },
      paint: { "circle-radius": ["interpolate", ["linear"], ["zoom"], 9, 2.5, 13, 4, 16, 6], "circle-color": MALLC[FM.theme].existing,
               "circle-stroke-color": C.casing, "circle-stroke-width": 1 } });
    map.addLayer({ id: "proj-exist-label", type: "symbol", source: "proj", minzoom: 13.5, filter: ["all", ["==", ["geometry-type"], "Point"], IS_EXIST],
      layout: { visibility: existOn() ? "visible" : "none", "text-field": ["get", `name_${FM.lang}`], "text-font": ["Noto Sans Regular"], "text-size": 11,
                "text-variable-anchor": ["top", "bottom", "right", "left"], "text-radial-offset": 0.7, "text-max-width": 8 },
      paint: { "text-color": FM.theme === "light" ? "#6b6b6b" : "#a0a0a0", "text-halo-color": C.casing, "text-halo-width": 1.5 } });
    map.addLayer({ id: "proj-mall", type: "circle", source: "proj", filter: mallFilter(),
      layout: { "circle-sort-key": ["-", 0, ["coalesce", ["get", "size"], 0]] },
      paint: { "circle-radius": MALL_R, "circle-color": mallColor(FM.theme, C.pt),
               "circle-opacity": EMPH(["case", ["==", ["get", "status"], "reference"], 0.06, ["has", "size"], 0.45, 0.12], 0.08),
               "circle-stroke-color": mallColor(FM.theme, C.pt), "circle-stroke-width": ["case", ["has", "size"], 2, 1.5],
               "circle-stroke-opacity": EMPH(1, 0.25) } });
    map.addLayer({ id: "proj-mall-hl", type: "circle", source: "proj", filter: ["all", IS_MALL, ["==", ["get", "mid"], ""]],
      paint: { "circle-radius": mallR(4), "circle-color": "rgba(0,0,0,0)", "circle-stroke-color": C.text, "circle-stroke-width": 3 } });
    map.addLayer({ id: "proj-pts", type: "circle", source: "proj", filter: ["all", ["==", ["geometry-type"], "Point"], ["!", IS_MALL], ["!", IS_EXIST]],
      paint: { "circle-radius": ["interpolate", ["linear"], ["zoom"], 10, 5, 15, 9], "circle-color": C.casing,
               "circle-stroke-color": C.pt, "circle-stroke-width": 3, "circle-opacity": EMPH(1, 0.3), "circle-stroke-opacity": EMPH(1, 0.3) } });
    map.addLayer({ id: "proj-pts-label", type: "symbol", source: "proj", minzoom: 11.5, filter: ["all", ["==", ["geometry-type"], "Point"], ["!", IS_EXIST], ["any", ["!", IS_MALL], mallFilter()]],
      layout: { "text-field": ["get", `name_${FM.lang}`], "text-font": ["Noto Sans Bold"], "text-size": 12,
                "text-offset": [0, 1.3], "text-anchor": "top", "text-optional": true },
      paint: { "text-color": ["case", IS_MALL, C.text, C.pt], "text-halo-color": C.casing, "text-halo-width": 2, "text-opacity": EMPH(1, 0) } });
  }
  function applyMallFilter() {
    if (!map.getLayer("proj-mall")) return;
    map.setFilter("proj-mall", mallFilter());
    map.setFilter("proj-area", areaFilter()); map.setFilter("proj-area-line", areaFilter());
    for (const l of ["proj-exist", "proj-exist-label"]) map.setLayoutProperty(l, "visibility", existOn() ? "visible" : "none");
    map.setFilter("proj-pts-label", ["all", ["==", ["geometry-type"], "Point"], ["!", IS_EXIST], ["any", ["!", IS_MALL], mallFilter()]]);
  }
  function removeLayers() {
    for (const l of ["proj-pts-label", "proj-pts", "proj-mall-hl", "proj-mall", "proj-exist-label", "proj-exist", "proj-label", ...Object.keys(STATUS_DASH).map((s) => `proj-line-${s}`), "proj-casing", "proj-area-line", "proj-area"])
      if (map.getLayer(l)) map.removeLayer(l);
    if (map.getSource("proj")) map.removeSource("proj");
  }
  const LINE_LAYERS = Object.keys(STATUS_DASH).map((s) => `proj-line-${s}`).concat("proj-casing", "proj-pts", "proj-mall", "proj-exist", "proj-area");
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
      showPopup(e.lngLat, f.properties);
    });
  }
  function showPopup(lngLat, props) {
      if (pop) pop.remove();
      pop = new maplibregl.Popup({ maxWidth: "320px", offset: 8 }).setLngLat(lngLat).setHTML(featureCard(props)).addTo(map);
      requestAnimationFrame(() => {   // keep the popup clear of the side panel and the info drawer
        const r = pop.getElement().getBoundingClientRect(), dr = document.getElementById("proj-panel");
        const right = dr && dr.classList.contains("open") && innerWidth > 640 ? dr.getBoundingClientRect().left - 12 : innerWidth - 12;
        const left = innerWidth > 640 ? 384 : 12;
        let dx = 0, dy = 0;
        if (r.right > right) dx = r.right - right; else if (r.left < left) dx = r.left - left;
        if (r.top < 12) dy = r.top - 12; else if (r.bottom > innerHeight - 12) dy = r.bottom - innerHeight + 12;
        if (dx || dy) map.panBy([dx, dy], { duration: 300 });
      });
  }
  function featureCard(p) {
    const rows = [];
    const sl = data[p.pid] && data[p.pid].statusLabels && data[p.pid].statusLabels[p.status];
    if (p.status) rows.push(`<span class="badge">${p.kind === "mall" || p.kind === "footprint" || p.kind === "existing" ? `<i class="dot" style="background:${MALLC[FM.theme][p.status]}"></i>` : statusIcon(p.status)} ${sl ? esc(tx(sl)) : t()[p.status] || p.status}</span>`);
    if (p.open_en) rows.push(`<span class="badge">${t().opens}: ${esc(prop(p, "open"))}</span>`);
    if (p.gfa_m2) rows.push(`<span class="badge">${t().gfa}: ${fmtM2(p.gfa_m2, true)}</span>`);
    if (p.retail_m2) rows.push(`<span class="badge">${t().retail}: ${fmtM2(p.retail_m2, true)}</span>`);
    if (p.invest_thb) rows.push(`<span class="badge">${t().invest}: ${fmtTHB(p.invest_thb)}</span>`);
    if (p.approx) rows.push(`<span class="badge">📍 ${t().approx}</span>`);
    if (p.length_m) rows.push(`<span class="badge">${t().len}: ${fmtLen(p.length_m)}</span>`);
    if (p.budget_thb) rows.push(`<span class="badge">${t().budget}: ${fmtTHB(p.budget_thb)}</span>`);
    const src = p.source ? `<div class="links"><a href="${esc(p.source)}" target="_blank" rel="noopener">${t().sources} ↗</a></div>` : "";
    return `<div class="card pcard"><div class="body">
      <div class="ptitle">${esc(prop(p, "name"))}</div>${p.dev ? `<div class="psub">${esc(p.dev)} · ${esc(prop(p, "where"))}</div>` : ""}
      <div class="meta">${rows.join(" ")}</div>
      <div class="desc">${esc(prop(p, "detail"))}</div>${src}</div></div>`;
  }

  // ---------- info drawer ----------
  function drawer(id) {
    const d = data[id];
    let el = document.getElementById("proj-panel");
    if (!el) { el = document.createElement("aside"); el.id = "proj-panel"; document.body.appendChild(el); }
    const near = nearCache[id], keepScroll = el.classList.contains("open") && el.dataset.pid === id ? el.scrollTop : 0;
    el.dataset.pid = id;
    const facts = (d.facts || []).map((f) => `<div class="fact"><span class="v">${esc(tx(f.value))}</span><span class="l">${esc(tx(f.label))}</span></div>`).join("");
    const tl = (d.timeline || []).map((x) => `<li><b>${esc(x.date)}</b> ${esc(tx(x))}</li>`).join("");
    const legend = d.compare ? "" : Object.keys(STATUS_DASH).filter((s) => d.features.features.some((f) => f.properties.status === s))
      .map((s) => `<span class="lg"><svg width="34" height="8"><line x1="2" y1="4" x2="32" y2="4" stroke="${GREY.includes(s) ? "#8a8a8a" : "currentColor"}" stroke-width="4" ${STATUS_DASH[s] ? `stroke-dasharray="${STATUS_DASH[s].map((x) => x * 4).join(" ")}"` : 'stroke-linecap="round"'}/></svg>${t()[s]}</span>`).join("")
      + (d.features.features.some((f) => f.properties.tier === "related") ? `<span class="lg"><svg width="34" height="8"><line x1="2" y1="4" x2="32" y2="4" stroke="currentColor" stroke-width="2.5" opacity=".6"/></svg>${esc(tx(d.relatedLabel) || t().related)}</span>` : "");
    el.innerHTML = `
      <header><span class="proj-ico">${d.icon || "🏗️"}</span><div><h2>${esc(tx(d.title))}</h2><small>${esc(tx(d.tagline))}</small></div>
        <button class="icon-btn" id="proj-close" aria-label="${t().close}">✕</button></header>
      ${d.image ? `<img class="hero" src="${esc(d.image)}" alt="">` : ""}
      ${d.compare ? compareHTML(id) : ""}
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
    if (d.compare) bindCompare(el, id);
    el.classList.add("open"); el.scrollTop = keepScroll;
  }

  // ---------- mall comparison ----------
  function compareHTML(id) {
    const d = data[id], L = d.statusLabels || {}, C = MALLC[FM.theme], tt = t();
    const malls = d.features.features.filter((f) => f.properties.kind === "mall").map((f) => f.properties);
    const counts = ["done", "building", "planned"].map((s) =>
      `<button class="cnt${cmp.filter === s ? " on" : ""}${cmp.filter && cmp.filter !== s ? " dim" : ""}" data-cf="${s}" style="--c:${C[s]}">
         <b>${malls.filter((m) => m.status === s).length}</b><span>${esc(tx(L[s]))}</span></button>`).join("");
    const M = [["gfa_m2", tt.mGfa], ["retail_m2", tt.mRetail], ["invest_thb", tt.mInvest], ["opens", tt.mOpen]];
    const tabs = M.map(([k, lab]) => `<button class="${cmp.metric === k ? "on" : ""}" data-metric="${k}">${lab}</button>`).join("");
    const isOpen = cmp.metric === "opens";
    let rows = malls.filter((m) => (!cmp.filter || m.status === cmp.filter || m.status === "reference") && (cmp.existing || m.status !== "reference"));
    if (isOpen) rows = rows.filter((m) => m.status !== "reference");
    const has = rows.filter((m) => m[cmp.metric] != null), none = rows.filter((m) => m[cmp.metric] == null);
    has.sort((a, b) => isOpen ? a.opens - b.opens : b[cmp.metric] - a[cmp.metric]);
    const max = Math.max(...has.map((m) => m[cmp.metric]), 1);
    const nm = (m) => esc(prop(m, "name").replace(/\s*\([^)]*\)\s*$/, ""));   // full name stays in the popup
    const bars = has.map((m) => {
      const v = m[cmp.metric], ref = m.status === "reference";
      const val = isOpen ? esc(prop(m, "open")) : cmp.metric === "invest_thb" ? fmtTHB(v, true) : fmtM2(v);
      const w = isOpen ? 0 : Math.max(1.5, (v / max) * 100);
      return `<button class="crow${ref ? " ref" : ""}" data-mid="${m.mid}"><span class="cn"><i class="dot" style="background:${C[m.status]}"></i>${nm(m)}${ref ? ` <em>${tt.landmark}</em>` : ""}</span>
        ${isOpen ? "" : `<span class="cb"><i style="width:${w}%;background:${C[m.status]}"></i></span>`}<span class="cv">${val}</span></button>`;
    }).join("");
    const missing = none.length ? `<p class="cnone">${tt.nofig}: ${none.map((m) => `<a href="#" data-mid="${m.mid}">${nm(m)}</a>`).join(", ")}</p>` : "";
    return `<div class="mcounts">${counts}</div>
      <button class="extoggle${cmp.existing ? " on" : ""}" id="cmp-exist" style="--c:${C.existing}"><i class="dot"></i>${tt.exist(d.existingCount || 0)}<b>${cmp.existing ? tt.shown : tt.hidden}</b></button>
      <p class="chint">${tt.cmpHint}</p>
      <div class="cmp"><div class="seg ctabs">${tabs}</div>
        <div class="crows${isOpen ? " open" : ""}">${bars}</div>${missing}
</div>`;
  }
  function bindCompare(el, id) {
    el.querySelectorAll("[data-cf]").forEach((b) => b.onclick = () => {
      cmp.filter = cmp.filter === b.dataset.cf ? null : b.dataset.cf; applyMallFilter(); drawer(id);
      window.track("mall_filter", { status: cmp.filter || "all" });
    });
    el.querySelectorAll("[data-metric]").forEach((b) => b.onclick = () => { cmp.metric = b.dataset.metric; drawer(id); window.track("mall_compare", { metric: cmp.metric }); });
    el.querySelector("#cmp-exist").onclick = () => {
      cmp.existing = !cmp.existing; localStorage.setItem("mallsExisting", cmp.existing ? "1" : "0");
      applyMallFilter(); drawer(id); window.track("mall_existing", { shown: cmp.existing });
    };
    el.querySelectorAll(".crow, .cnone a").forEach((r) => {
      r.onclick = (e) => { e.preventDefault(); focusMall(id, r.dataset.mid); };
      r.onmouseenter = () => highlight(r.dataset.mid); r.onmouseleave = () => highlight("");
    });
  }
  function highlight(mid) { if (map.getLayer("proj-mall-hl")) map.setFilter("proj-mall-hl", ["all", IS_MALL, ["==", ["get", "mid"], mid]]); }
  function focusMall(id, mid) {
    const f = data[id].features.features.find((x) => x.properties.kind === "mall" && x.properties.mid === mid); if (!f) return;
    const c = f.geometry.coordinates;
    map.flyTo({ center: c, zoom: Math.max(map.getZoom(), 14), padding: fitPadding(), duration: 900 });
    map.once("moveend", () => { showPopup({ lng: c[0], lat: c[1] }, { ...f.properties, pid: id }); highlight(mid); });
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
    if (id !== "malls" && cmp.filter) { cmp.filter = null; applyMallFilter(); }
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
  function fitPadding() {
    if (innerWidth > 640) return { left: leftEdge() + 24, right: 420, top: 60, bottom: 60 };
    // mobile: the strip between the info drawer (top) and the bottom sheet
    const dr = document.getElementById("proj-panel"), pn = document.getElementById("panel");
    const top = dr && dr.classList.contains("open") ? dr.getBoundingClientRect().bottom + 16 : 40;
    const bottom = pn ? innerHeight - pn.getBoundingClientRect().top + 16 : 60;
    return { left: 16, right: 16, top, bottom };
  }
  function fit(id) {
    const b = new maplibregl.LngLatBounds();
    const walk = (c) => (typeof c[0] === "number" ? b.extend(c) : c.forEach(walk));
    const fs = data[id].features.features, core = fs.filter((f) => f.properties.tier !== "related");
    (core.length ? core : fs).forEach((f) => walk(f.geometry.coordinates));
    map.fitBounds(b, { padding: fitPadding(), maxZoom: 14.5, duration: innerWidth > 640 ? 1500 : 800 });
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
  function fmtM2(v, full) { const th = FM.lang === "th", u = th ? " ตร.ม." : " m²";
    if (full) return new Intl.NumberFormat("en").format(v) + u;
    return (v >= 1e6 ? (v / 1e6).toFixed(1) + (th ? " ล้าน" : "M") : Math.round(v / 1000) + "k") + u; }
  function fmtTHB(v, short) { const th = FM.lang === "th";
    if (short && v >= 1e9) return th ? new Intl.NumberFormat("en").format(Math.round(v / 1e6)) + " ล้าน" : (v / 1e9).toFixed(v >= 1e10 ? 0 : 1) + " bn ฿"; return v >= 1e9 ? (v / 1e9).toFixed(2) + (th ? " พันล้านบาท" : " bn THB") : v >= 1e6 ? Math.round(v / 1e6) + (th ? " ล้านบาท" : " M THB") : new Intl.NumberFormat("en").format(v) + (th ? " บาท" : " THB"); }
})();
