/* Bangkok Fix Map — static client, Thai / English.
   Data: data/tickets.json (nightly snapshot of the Traffy Fondue public API,
   with machine English translations); details refreshed live on click. */
(() => {
  // status colours, validated per surface (dark: on #191919, light: on white)
  const PALETTE = {
    dark:  { new: "#e24d8b", progress: "#d28e05", done: "#338ced", ring: "#191919", glow: "226,77,139" },
    light: { new: "#d6336c", progress: "#c98500", done: "#1f6fd1", ring: "#ffffff", glow: "214,51,108" },
  };
  const STYLES = { dark: "https://tiles.openfreemap.org/styles/dark", light: "https://tiles.openfreemap.org/styles/liberty" };
  let THEME = localStorage.getItem("theme") || "light";
  const STATUS = {
    new:      { icon: "○", get color() { return PALETTE[THEME].new; } },
    progress: { icon: "◐", get color() { return PALETTE[THEME].progress; } },
    done:     { icon: "✓", get color() { return PALETTE[THEME].done; } },
  };
  const CATS = {
    sidewalk: ["🚶", "Sidewalk & obstruction", "ทางเท้า / กีดขวาง"],
    trash:    ["🗑️", "Trash & cleanliness", "ขยะ / ความสะอาด"],
    light:    ["💡", "Street lights", "ไฟส่องสว่าง"],
    traffic:  ["🚦", "Traffic", "จราจร"],
    noise:    ["🔊", "Noise", "เสียงรบกวน"],
    flood:    ["🌊", "Flooding", "น้ำท่วม"],
    drain:    ["🕳️", "Drains & sewers", "ท่อระบายน้ำ"],
    road:     ["🛣️", "Road damage", "ถนนชำรุด"],
    parking:  ["🚗", "Illegal parking", "จอดรถผิดที่"],
    animal:   ["🐕", "Animals & pests", "สัตว์"],
    tree:     ["🌳", "Trees", "ต้นไม้"],
    pollution:["🌫️", "Smoke, dust & smell", "ฝุ่น / ควัน / กลิ่น"],
    safety:   ["🛡️", "Safety & crime", "ความปลอดภัย"],
    wires:    ["🔌", "Cables & wires", "สายไฟ / สายสื่อสาร"],
    canal:    ["🛶", "Canals & river", "คลอง"],
    building: ["🏗️", "Construction & encroachment", "ก่อสร้าง / รุกล้ำ"],
    bridge:   ["🌉", "Bridges", "สะพาน"],
    other:    ["📌", "Other", "อื่นๆ"],
  };
  const DIST = {
    "พระนคร": "Phra Nakhon", "ดุสิต": "Dusit", "หนองจอก": "Nong Chok", "บางรัก": "Bang Rak", "บางเขน": "Bang Khen",
    "บางกะปิ": "Bang Kapi", "ปทุมวัน": "Pathum Wan", "ป้อมปราบศัตรูพ่าย": "Pom Prap Sattru Phai", "พระโขนง": "Phra Khanong",
    "มีนบุรี": "Min Buri", "ลาดกระบัง": "Lat Krabang", "ยานนาวา": "Yan Nawa", "สัมพันธวงศ์": "Samphanthawong",
    "พญาไท": "Phaya Thai", "ธนบุรี": "Thon Buri", "บางกอกใหญ่": "Bangkok Yai", "ห้วยขวาง": "Huai Khwang",
    "คลองสาน": "Khlong San", "ตลิ่งชัน": "Taling Chan", "บางกอกน้อย": "Bangkok Noi", "บางขุนเทียน": "Bang Khun Thian",
    "ภาษีเจริญ": "Phasi Charoen", "หนองแขม": "Nong Khaem", "ราษฎร์บูรณะ": "Rat Burana", "บางพลัด": "Bang Phlat",
    "ดินแดง": "Din Daeng", "บึงกุ่ม": "Bueng Kum", "สาทร": "Sathon", "บางซื่อ": "Bang Sue", "จตุจักร": "Chatuchak",
    "บางคอแหลม": "Bang Kho Laem", "ประเวศ": "Prawet", "คลองเตย": "Khlong Toei", "สวนหลวง": "Suan Luang",
    "จอมทอง": "Chom Thong", "ดอนเมือง": "Don Mueang", "ราชเทวี": "Ratchathewi", "ลาดพร้าว": "Lat Phrao",
    "วัฒนา": "Watthana", "บางแค": "Bang Khae", "หลักสี่": "Lak Si", "สายไหม": "Sai Mai", "คันนายาว": "Khan Na Yao",
    "สะพานสูง": "Saphan Sung", "วังทองหลาง": "Wang Thonglang", "คลองสามวา": "Khlong Sam Wa", "บางนา": "Bang Na",
    "ทวีวัฒนา": "Thawi Watthana", "ทุ่งครุ": "Thung Khru", "บางบอน": "Bang Bon",
  };
  const I18N = {
    en: {
      title: "Bangkok Fix Map", subtitle: "แผนที่ปัญหากรุงเทพฯ", m_fix: "🛠 Fix map", m_proj: "🏗 Projects", m_air: "🌫 Air",
      title_a: "Bangkok Air", subtitle_a: "ฝุ่น PM2.5 กรุงเทพฯ",
      lede_a: "Fine dust (PM2.5) right now from official monitoring stations, and 15 years of history: when the haze season comes and goes, and whether it is getting worse.",
      title_p: "Bangkok Projects", subtitle_p: "โครงการก่อสร้าง กทม.",
      lede_p: "Big public construction projects: what is being built, where, for how much, and how far along it is. Compiled from public sources; tap a project.",
      lede: 'What Bangkok residents reported via <a href="https://www.traffy.in.th/" target="_blank" rel="noopener">Traffy Fondue</a>, and whether it got fixed.',
      reports: "reports", fixed: "fixed", median: "median time to fix",
      r1: "24 h", r7: "7 days", r30: "30 days", status: "Status", what: "What", hint: "tap to filter · double-tap to solo",
      allDistricts: "All 50 districts", search: "Search text / ticket id", perDay: "Reports per day", perHour: "Reports per hour",
      s_new: "Waiting", s_progress: "In progress", s_done: "Fixed",
      footer: 'Data: <a href="https://publicapi.traffy.in.th/share/teamchadchart/search" target="_blank" rel="noopener">Traffy Fondue open API</a> (NECTEC / BMA). Map © <a href="https://openfreemap.org" target="_blank" rel="noopener">OpenFreeMap</a> © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OSM</a>. Reports are translated on demand by Google Translate; categories are guessed from the text.',
      updated: (a, n) => `Updated ${a} · ${n} reports`, justNow: "just now",
      loading: "Loading reports…", loadFail: "Could not load data: ",
      reported: "Reported", after: "After", reportedAgo: (a, d) => `Reported ${a} (${d})`, fixedIn: (d) => `fixed in ${d}`,
      reopened: (n) => `reopened ${n}×`, district: (d) => `${d} district`, live: "live",
      showTh: "Show original (Thai)", showEn: "Show English", openTraffy: "Open on Traffy ↗", copy: "Copy link", copied: "Copied ✓",
      translating: "Translating…", trFail: "Translation unavailable right now, showing the Thai original.", machine: "Machine translation (Google)", peak: "peak", nReports: (n) => `${n} reports`, ago: (d) => `${d} ago`,
      min: "min", h: "h", days: "days",
    },
    th: {
      title: "แผนที่ปัญหากรุงเทพฯ", subtitle: "Bangkok Fix Map", m_fix: "🛠 แจ้งปัญหา", m_proj: "🏗 โครงการ", m_air: "🌫 ฝุ่น",
      title_a: "ฝุ่น PM2.5 กรุงเทพฯ", subtitle_a: "Bangkok Air",
      lede_a: "ค่าฝุ่น PM2.5 ล่าสุดจากสถานีตรวจวัดของทางการ และข้อมูลย้อนหลัง 15 ปี: ฤดูฝุ่นมาและไปเมื่อไร และแย่ลงหรือไม่",
      title_p: "โครงการ กทม.", subtitle_p: "Bangkok Projects",
      lede_p: "โครงการก่อสร้างสาธารณะขนาดใหญ่ สร้างอะไร ที่ไหน งบเท่าไร และคืบหน้าแค่ไหน รวบรวมจากแหล่งข้อมูลสาธารณะ แตะที่โครงการเพื่อดูรายละเอียด",
      lede: 'ปัญหาที่ชาวกรุงเทพฯ แจ้งผ่าน <a href="https://www.traffy.in.th/" target="_blank" rel="noopener">Traffy Fondue</a> และสถานะการแก้ไข',
      reports: "เรื่องที่แจ้ง", fixed: "แก้ไขแล้ว", median: "เวลาแก้ไข (มัธยฐาน)",
      r1: "24 ชม.", r7: "7 วัน", r30: "30 วัน", status: "สถานะ", what: "ประเภท", hint: "แตะเพื่อกรอง · แตะสองครั้งเพื่อดูเฉพาะ",
      allDistricts: "ทุกเขต (50 เขต)", search: "ค้นหาข้อความ / เลขเรื่อง", perDay: "จำนวนเรื่องต่อวัน", perHour: "จำนวนเรื่องต่อชั่วโมง",
      s_new: "รอรับเรื่อง", s_progress: "กำลังดำเนินการ", s_done: "เสร็จสิ้น",
      footer: 'ข้อมูล: <a href="https://publicapi.traffy.in.th/share/teamchadchart/search" target="_blank" rel="noopener">Traffy Fondue open API</a> (NECTEC / กทม.) แผนที่ © <a href="https://openfreemap.org" target="_blank" rel="noopener">OpenFreeMap</a> © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OSM</a> คำแปลภาษาอังกฤษแปลอัตโนมัติเมื่อเปิดดู ประเภทจัดอัตโนมัติจากข้อความ',
      updated: (a, n) => `อัปเดต ${a} · ${n} เรื่อง`, justNow: "เมื่อสักครู่",
      loading: "กำลังโหลด…", loadFail: "โหลดข้อมูลไม่สำเร็จ: ",
      reported: "ก่อนแก้ไข", after: "หลังแก้ไข", reportedAgo: (a, d) => `แจ้งเมื่อ ${a} (${d})`, fixedIn: (d) => `แก้ไขใน ${d}`,
      reopened: (n) => `เปิดเรื่องใหม่ ${n} ครั้ง`, district: (d) => `เขต${d}`, live: "ล่าสุด",
      showTh: "แสดงต้นฉบับ (ไทย)", showEn: "แสดงภาษาอังกฤษ", openTraffy: "ดูใน Traffy ↗", copy: "คัดลอกลิงก์", copied: "คัดลอกแล้ว ✓",
      translating: "กำลังแปล…", trFail: "แปลไม่ได้ในขณะนี้ แสดงต้นฉบับภาษาไทย", machine: "แปลอัตโนมัติ (Google)", peak: "สูงสุด", nReports: (n) => `${n} เรื่อง`, ago: (d) => `${d}ที่แล้ว`,
      min: "นาที", h: "ชม.", days: "วัน",
    },
  };
  const API = "https://publicapi.traffy.in.th/share/teamchadchart/search";
  const $ = (s) => document.querySelector(s);
  const nf = new Intl.NumberFormat("en");

  let LANG = localStorage.getItem("lang") || (/^th\b/i.test(navigator.language || "") ? "th" : "en");
  const L = () => I18N[LANG];
  const catName = (k) => (LANG === "th" ? CATS[k][2] : CATS[k][1]);
  const distName = (d) => (LANG === "th" ? d : DIST[d] || d);
  const stName = (k) => L()["s_" + k];

  const state = { days: 30, status: new Set(Object.keys(STATUS)), cats: new Set(Object.keys(CATS)), district: "", q: "" };
  let ALL = [], META = null, popup = null, popupTicket = null;

  // ---------- map ----------
  const map = new maplibregl.Map({
    container: "map",
    style: STYLES[THEME],
    center: [100.55, 13.76], zoom: 10.6, minZoom: 8, maxZoom: 19,
    maxBounds: [[99.6, 13.2], [101.5, 14.4]],
    attributionControl: { compact: true },
  });
  if (innerWidth <= 640) $("#panel").classList.add("collapsed");
  if (innerWidth > 640) map.setPadding({ left: 380, top: 0, right: 0, bottom: 0 });
  map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
  map.addControl(new maplibregl.GeolocateControl({ trackUserLocation: false }), "top-right");
  const mapReady = new Promise((r) => map.once("load", r));
  // Liberty references a few POI icons its sprite doesn't have: fill with an empty image (silences console warnings)
  map.on("styleimagemissing", (e) => { if (!map.hasImage(e.id)) map.addImage(e.id, { width: 1, height: 1, data: new Uint8Array(4) }); });
  const hooks = { lang: [], style: [], data: [], mode: [] };
  // modes: "fix" (citizen reports), "projects" (construction projects), "air" (PM2.5)
  let MODE = /[?&]mode=air/.test(location.search) ? "air" : /[?&](mode=projects|project=)/.test(location.search) ? "projects" : "fix";
  window.FixMap = {
    map, hooks, esc: (x) => esc(x), dur: (x) => dur(x),
    get lang() { return LANG; }, get theme() { return THEME; },
    reports: () => ALL, catName: (k) => catName(k), CATS, STATUS,
    get mode() { return MODE; },
    setMode(m) { setMode(m); },
    setReportsVisible(on) {
      for (const l of ["pts", "glow"]) if (map.getLayer(l)) map.setLayoutProperty(l, "visibility", on ? "visible" : "none");
    },
    setReportsDimmed(on) {
      if (!map.getLayer("pts")) return;
      map.setPaintProperty("pts", "circle-opacity", on ? 0.14 : ["match", ["get", "b"], "done", THEME === "light" ? 0.7 : 0.55, 0.92]);
      map.setLayoutProperty("glow", "visibility", on || MODE !== "fix" ? "none" : "visible");
    },
  };
  // (re)apply our layers whenever the basemap style changes (theme switch)
  map.on("style.load", () => { baseLabels = null; if (META) { setMapLanguage(); addLayers(); render(); hooks.style.forEach((f) => f()); } });
  document.documentElement.dataset.theme = THEME;
  $("#theme").addEventListener("click", () => {
    THEME = THEME === "dark" ? "light" : "dark"; localStorage.setItem("theme", THEME); window.track("theme", { theme: THEME });
    document.documentElement.dataset.theme = THEME;
    themeButton();
    if (META) { buildStatusColors(); }
    map.setStyle(STYLES[THEME]);
    if (popup && popup.isOpen() && popupTicket) popup.setHTML(card(popupTicket));
  });
  function themeButton() { $("#theme").textContent = THEME === "dark" ? "☀️" : "🌙"; $("#theme").title = THEME === "dark" ? "Light map" : "Dark map"; }
  themeButton();
  function buildStatusColors() {
    document.querySelectorAll(".st").forEach((b) => {
      b.querySelector(".dot").style.background = STATUS[b.dataset.k].color;
      b.querySelector(".bar i").style.background = STATUS[b.dataset.k].color;
    });
  }

  // basemap place labels in the chosen language
  let baseLabels = null;
  function setMapLanguage() {
    const st = map.getStyle(); if (!st) return;
    if (!baseLabels) baseLabels = st.layers.filter((l) => l.type === "symbol" && l.layout && l.layout["text-field"] && l.source === "openmaptiles").map((l) => [l.id, l.layout["text-field"]]);
    const key = LANG === "th" ? "name:th" : "name:en";
    for (const [id, orig] of baseLabels) {
      const s = JSON.stringify(orig);
      if (!/name/.test(s)) continue;
      map.setLayoutProperty(id, "text-field", ["coalesce", ["get", key], ["get", "name:latin"], ["get", "name"]]);
    }
  }

  // ---------- mode switch ----------
  function setMode(m, initial) {
    MODE = m;
    document.body.dataset.mode = m;
    document.querySelectorAll("#mode button").forEach((b) => b.classList.toggle("on", b.dataset.m === m));
    if (map.getLayer("pts")) window.FixMap.setReportsVisible(m === "fix");
    if (m === "fix") window.FixMap.setReportsDimmed(false);
    if (popup && m !== "fix") popup.remove();
    if (!initial) {
      const q = new URLSearchParams(location.search);
      if (m !== "fix") q.set("mode", m); else q.delete("mode");
      if (m !== "projects") q.delete("project");
      history.replaceState(null, "", location.pathname + (q.toString() ? "?" + q : "") + location.hash);
    }
    applyStaticText();
    hooks.mode.forEach((f) => f(m));
    if (!initial) window.track("mode_switch", { mode: m });
  }
  document.body.dataset.mode = MODE;
  $("#mode").addEventListener("click", (e) => { const b = e.target.closest("button"); if (b && b.dataset.m !== MODE) setMode(b.dataset.m); });

  // ---------- static text ----------
  function applyStaticText() {
    document.documentElement.lang = LANG;
    const sfx = { projects: "_p", air: "_a" }[MODE] || "", k = (key) => (sfx && L()[key + sfx]) || L()[key];
    document.querySelectorAll("[data-i18n]").forEach((el) => (el.innerHTML = k(el.dataset.i18n)));
    document.querySelectorAll("[data-i18n-ph]").forEach((el) => (el.placeholder = L()[el.dataset.i18nPh]));
    document.querySelectorAll("#lang button").forEach((b) => b.classList.toggle("on", b.dataset.l === LANG));
    document.title = `${k("title")} · ${k("subtitle")}`;
  }
  applyStaticText();
  $("#loading-txt").textContent = L().loading;
  $("#lang").addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b || b.dataset.l === LANG) return;
    LANG = b.dataset.l; localStorage.setItem("lang", LANG); window.track("language", { lang: LANG });
    applyStaticText();
    if (META) { labelControls(); render(); setMapLanguage(); updatedLine(); }
    hooks.lang.forEach((f) => f());
    if (popup && popup.isOpen() && popupTicket) { popupTicket._showOrig = null; popup.setHTML(card(popupTicket)); ensureTranslation(popupTicket); }
  });

  // ---------- data ----------
  fetch("data/tickets.json", { cache: "no-cache" })
    .then((r) => r.json())
    .then(async (d) => {
      META = d;
      const F = Object.fromEntries(d.fields.map((f, i) => [f, i]));
      ALL = d.rows.map((r) => ({
        id: r[F.id], lon: r[F.lon], lat: r[F.lat], created: r[F.created] * 60000, updated: r[F.updated] * 60000,
        bucket: r[F.bucket], state: r[F.state], cat: CATS[r[F.cat]] ? r[F.cat] : "other", district: r[F.district],
        desc: r[F.desc], photo: r[F.photo], after: r[F.after], star: r[F.star], reopen: r[F.reopen],
      })).filter((t) => STATUS[t.bucket]);
      for (const t of ALL) t.search = [t.id, t.desc, t.district, DIST[t.district] || ""].join(" ").toLowerCase();
      buildControls();
      updatedLine();
      await mapReady;
      setMapLanguage();
      addLayers();
      render();
      $("#loading").classList.add("gone");
      hooks.style.forEach((f) => f()); hooks.data.forEach((f) => f());
      setMode(MODE, true);
      openFromHash();
    })
    .catch((e) => { $("#loading-txt").textContent = L().loadFail + e.message; });

  function updatedLine() {
    const m = Math.round((Date.now() / 1000 - META.generated) / 60);
    const a = m < 2 ? L().justNow : L().ago(dur(m * 6e4));
    $("#updated").textContent = L().updated(a, nf.format(ALL.length));
  }

  let handlersBound = false;
  function addLayers() {
    if (map.getSource("t")) return;
    const P = PALETTE[THEME];
    map.addSource("t", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
    map.addLayer({
      id: "glow", type: "heatmap", source: "t", maxzoom: 14,
      filter: ["!=", ["get", "b"], "done"],
      paint: {
        "heatmap-weight": 0.35,
        "heatmap-radius": ["interpolate", ["linear"], ["zoom"], 9, 8, 13, 24],
        "heatmap-intensity": ["interpolate", ["linear"], ["zoom"], 9, 0.6, 13, 1.2],
        "heatmap-opacity": ["interpolate", ["linear"], ["zoom"], 9, 0.55, 13.5, 0.15, 14, 0],
        "heatmap-color": ["interpolate", ["linear"], ["heatmap-density"],
          0, `rgba(${P.glow},0)`, 0.3, `rgba(${P.glow},0.16)`, 0.7, `rgba(${P.glow},0.3)`, 1, `rgba(${P.glow},0.45)`],
      },
    });
    map.addLayer({
      id: "pts", type: "circle", source: "t",
      layout: { "circle-sort-key": ["match", ["get", "b"], "done", 0, "progress", 1, 2] },
      paint: {
        "circle-color": ["match", ["get", "b"], "new", P.new, "progress", P.progress, P.done],
        "circle-radius": ["interpolate", ["linear"], ["zoom"], 9, 1.6, 12, 3, 15, 6, 18, 10],
        "circle-opacity": ["match", ["get", "b"], "done", THEME === "light" ? 0.7 : 0.55, 0.92],
        "circle-stroke-color": P.ring,
        "circle-stroke-width": ["interpolate", ["linear"], ["zoom"], 11, THEME === "light" ? 0.5 : 0, 13, 1.5],
      },
    });
    if (handlersBound) return;
    handlersBound = true;
    map.on("mouseenter", "pts", () => (map.getCanvas().style.cursor = "pointer"));
    map.on("mouseleave", "pts", () => { map.getCanvas().style.cursor = ""; hideTip(); });
    map.on("mousemove", "pts", (e) => {
      const t = byId.get(e.features[0].properties.id); if (!t) return;
      const text = LANG === "th" ? t.desc : (TR.get(t.id) || "");
      showTip(e.originalEvent, `${CATS[t.cat][0]} <b>${esc(catName(t.cat))}</b> · <span style="color:${STATUS[t.bucket].color}">${STATUS[t.bucket].icon}</span> ${stName(t.bucket)}${text ? `<br><span class="tip-sub">${esc(text.slice(0, 90))}${text.length > 90 ? "…" : ""}</span>` : ""}`);
    });
    map.on("click", "pts", (e) => { hideTip(); openTicket(byId.get(e.features[0].properties.id)); });
  }

  // ---------- filtering ----------
  let byId = new Map();
  function filtered({ ignoreStatus = false, ignoreCat = false } = {}) {
    const since = META.generated * 1000 - state.days * 864e5;
    const q = state.q.trim().toLowerCase();
    return ALL.filter((t) =>
      t.created >= since &&
      (ignoreStatus || state.status.has(t.bucket)) &&
      (ignoreCat || state.cats.has(t.cat)) &&
      (!state.district || t.district === state.district) &&
      (!q || t.search.includes(q)));
  }

  let raf = 0;
  function render() { cancelAnimationFrame(raf); raf = requestAnimationFrame(doRender); }
  function doRender() {
    const rows = filtered();
    byId = new Map(rows.map((t) => [t.id, t]));
    const src = map.getSource("t");
    if (src) src.setData({
      type: "FeatureCollection",
      features: rows.map((t) => ({ type: "Feature", geometry: { type: "Point", coordinates: [t.lon, t.lat] }, properties: { id: t.id, b: t.bucket } })),
    });
    const done = rows.filter((t) => t.bucket === "done");
    $("#k-total").textContent = nf.format(rows.length);
    $("#k-done").textContent = rows.length ? Math.round((done.length / rows.length) * 100) + "%" : "–";
    const fix = done.map((t) => t.updated - t.created).filter((x) => x > 0).sort((a, b) => a - b);
    $("#k-median").textContent = fix.length ? dur(fix[Math.floor(fix.length / 2)]) : "–";
    const sc = count(filtered({ ignoreStatus: true }), "bucket"), smax = Math.max(1, ...Object.values(sc));
    for (const k in STATUS) {
      const el = document.querySelector(`.st[data-k="${k}"]`);
      el.querySelector(".n").textContent = nf.format(sc[k] || 0);
      el.querySelector(".bar i").style.width = ((sc[k] || 0) / smax) * 100 + "%";
      el.classList.toggle("off", !state.status.has(k));
    }
    const cc = count(filtered({ ignoreCat: true }), "cat");
    const chips = [...document.querySelectorAll(".chip")];
    chips.sort((a, b) => (a.dataset.k === "other") - (b.dataset.k === "other") || (cc[b.dataset.k] || 0) - (cc[a.dataset.k] || 0));
    chips.forEach((c) => { c.querySelector(".n").textContent = nf.format(cc[c.dataset.k] || 0); c.classList.toggle("off", !state.cats.has(c.dataset.k)); $("#cats").appendChild(c); });
    hist(rows);
  }

  function hist(rows) {
    const hourly = state.days === 1, n = hourly ? 24 : state.days, unit = hourly ? 36e5 : 864e5;
    const ref = META.generated * 1000;
    const end = hourly ? Math.ceil(ref / unit) * unit : bkkDayStart(ref) + unit;
    const bins = new Array(n).fill(0);
    for (const t of rows) { const i = n - 1 - Math.floor((end - 1 - t.created) / unit); if (i >= 0 && i < n) bins[i]++; }
    const max = Math.max(1, ...bins);
    const label = (i) => { const s = new Date(end - (n - i) * unit); return hourly ? fmtTime(s) : fmtDay(s); };
    $("#hist-title").textContent = hourly ? L().perHour : L().perDay;
    $("#hist").innerHTML = bins.map((c, i) => `<div class="b" style="height:${(c / max) * 100}%" data-tip="${label(i)} · ${L().nReports(nf.format(c))}"></div>`).join("");
    let ax = $("#hist").nextElementSibling;
    if (!ax || !ax.classList.contains("hist-ax")) { ax = document.createElement("div"); ax.className = "hist-ax"; $("#hist").after(ax); }
    ax.innerHTML = `<span>${label(0)}</span><span>${L().peak} ${nf.format(max)}</span><span>${hourly ? fmtTime(new Date(ref)) : fmtDay(new Date(ref))}</span>`;
  }
  $("#hist").addEventListener("mousemove", (e) => { const b = e.target.closest(".b"); b ? showTip(e, b.dataset.tip) : hideTip(); });
  $("#hist").addEventListener("mouseleave", hideTip);

  // ---------- controls ----------
  function buildControls() {
    $("#status").innerHTML = Object.entries(STATUS).map(([k, s]) =>
      `<button class="st" data-k="${k}" aria-pressed="true"><span class="dot" style="background:${s.color}"></span><span class="ico">${s.icon}</span><span class="name"></span><span class="n"></span><span class="bar"><i style="background:${s.color}"></i></span></button>`).join("");
    $("#status").addEventListener("click", (e) => {
      const b = e.target.closest(".st"); if (!b) return;
      toggle(state.status, b.dataset.k, Object.keys(STATUS));
      b.setAttribute("aria-pressed", state.status.has(b.dataset.k)); render();
    });
    $("#cats").innerHTML = Object.entries(CATS).map(([k, [ico]]) =>
      `<button class="chip" data-k="${k}">${ico} <span class="name"></span> <span class="n"></span></button>`).join("");
    let lastTap = { k: null, t: 0 };
    $("#cats").addEventListener("click", (e) => {
      const c = e.target.closest(".chip"); if (!c) return;
      const k = c.dataset.k, now = Date.now();
      if (lastTap.k === k && now - lastTap.t < 350) {
        const solo = state.cats.size === 1 && state.cats.has(k);
        state.cats = solo ? new Set(Object.keys(CATS)) : new Set([k]);
        lastTap = { k: null, t: 0 };
      } else {
        toggle(state.cats, k, Object.keys(CATS));
        lastTap = { k, t: now };
      }
      render();
    });
    $("#range").addEventListener("click", (e) => {
      const b = e.target.closest("button"); if (!b) return;
      document.querySelectorAll("#range button").forEach((x) => x.classList.toggle("on", x === b));
      state.days = +b.dataset.d; render();
    });
    $("#district").addEventListener("change", (e) => {
      state.district = e.target.value; render();
      if (state.district) {
        const pts = ALL.filter((t) => t.district === state.district);
        const b = new maplibregl.LngLatBounds();
        pts.forEach((t) => b.extend([t.lon, t.lat]));
        if (pts.length) map.fitBounds(b, { padding: 60, maxZoom: 15 });
      }
    });
    let qt; $("#q").addEventListener("input", (e) => { clearTimeout(qt); qt = setTimeout(() => { state.q = e.target.value; render(); }, 200); });
    $("#collapse").addEventListener("click", () => $("#panel").classList.toggle("collapsed"));
    labelControls();
  }
  function labelControls() {
    document.querySelectorAll(".st").forEach((b) => (b.querySelector(".name").textContent = stName(b.dataset.k)));
    document.querySelectorAll(".chip").forEach((c) => {
      c.querySelector(".name").textContent = catName(c.dataset.k);
      c.title = LANG === "th" ? CATS[c.dataset.k][1] : CATS[c.dataset.k][2];
    });
    const ds = [...new Set(ALL.map((t) => t.district).filter((d) => DIST[d]))]
      .sort((a, b) => distName(a).localeCompare(distName(b), LANG));
    $("#district").innerHTML = `<option value="">${L().allDistricts}</option>` +
      ds.map((d) => `<option value="${esc(d)}"${d === state.district ? " selected" : ""}>${esc(LANG === "th" ? "เขต" + d : `${DIST[d]} · ${d}`)}</option>`).join("");
  }
  function toggle(set, k, all) {
    if (set.has(k)) { set.delete(k); if (!set.size) all.forEach((x) => set.add(x)); } else set.add(k);
  }

  // ---------- on-demand translation (runs in the visitor's browser, one report at a time) ----------
  const TR = new Map(), TR_PENDING = new Map(), TR_SRC = new Map();
  // 1st choice: Google Translate's free web endpoint
  function viaGoogle(text) {
    const url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=th&tl=en&dt=t&q=" + encodeURIComponent(text);
    return fetch(url).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); }).then((d) => {
      const en = (d[0] || []).map((x) => x && x[0]).filter(Boolean).join("").trim();
      if (!en) throw new Error("empty");
      return { text: en, src: "Google" };
    });
  }
  // fallback: MyMemory (free, max ~500 chars per request → translate in chunks)
  async function viaMyMemory(text) {
    const chunks = [], parts = text.split(/(?<=[\n.!?。])|(?<=\s)/);
    let cur = "";
    for (const p of parts) {
      if ((cur + p).length > 450 && cur) { chunks.push(cur); cur = ""; }
      cur += p.length > 450 ? p.slice(0, 450) : p;
    }
    if (cur.trim()) chunks.push(cur);
    const out = [];
    for (const c of chunks.slice(0, 4)) {
      const r = await fetch("https://api.mymemory.translated.net/get?langpair=th|en&q=" + encodeURIComponent(c));
      const d = await r.json();
      const en = d && d.responseStatus == 200 && d.responseData && d.responseData.translatedText;
      if (!en || /MYMEMORY WARNING|QUERY LENGTH LIMIT/i.test(en)) throw new Error("mymemory");
      out.push(en);
    }
    return { text: out.join(" ").replace(/\s+\n/g, "\n").trim(), src: "MyMemory" };
  }
  try { for (const [k, v] of JSON.parse(sessionStorage.getItem("tr") || "[]")) TR.set(k, v); } catch (e) {}
  function translate(t) {
    if (TR.has(t.id)) return Promise.resolve(TR.get(t.id));
    if (TR_PENDING.has(t.id)) return TR_PENDING.get(t.id);
    const text = (t.descFull || t.desc || "").slice(0, 1500);
    const p = viaGoogle(text).catch(() => viaMyMemory(text)).then((res) => {
      const en = res.text;
      TR.set(t.id, en); TR_SRC.set(t.id, res.src);
      try { sessionStorage.setItem("tr", JSON.stringify([...TR].slice(-300))); } catch (e) {}
      return en;
    }).finally(() => TR_PENDING.delete(t.id));
    TR_PENDING.set(t.id, p);
    return p;
  }
  function wantEnglish(t) { return t._showOrig == null ? LANG === "en" : !t._showOrig; }
  function ensureTranslation(t) {
    if (!wantEnglish(t) || TR.has(t.id) || t._trFail) return;
    window.track("translate_report");
    translate(t).catch(() => { t._trFail = true; }).finally(() => {
      if (popup && popup.isOpen() && popupTicket === t) { popup.setHTML(card(t)); fitPopup(); }
    });
  }

  // ---------- ticket card ----------
  function photoUrl(p) { return !p ? "" : p.startsWith("http") ? p : META.photoPrefix + p; }
  function fullPhoto(p) { return photoUrl(p).replace("/thumb_", "/"); }

  function openTicket(t) {
    if (!t) return;
    history.replaceState(null, "", "#" + t.id);
    window.track("open_report", { category: t.cat, status: t.bucket, district: DIST[t.district] || "" });
    if (popup) popup.remove();
    popupTicket = t;
    popup = new maplibregl.Popup({ maxWidth: "none", offset: 10, focusAfterOpen: false })
      .setLngLat([t.lon, t.lat]).setHTML(card(t)).addTo(map);
    fitPopup();
    ensureTranslation(t);
    popup.on("close", () => { history.replaceState(null, "", location.pathname); popupTicket = null; });
    // refresh with live data (full Thai text, current status, after photo)
    fetch(`${API}?keyword=${encodeURIComponent(t.id)}&limit=1`).then((r) => r.json()).then((d) => {
      const x = (d.results || []).find((r) => r.ticket_id === t.id); if (!x) return;
      if (x.description && x.description !== t.desc && x.description.length > (t.desc || "").length) {
        t.descFull = x.description;
        if (TR.has(t.id) && (t.desc || "").length >= 160) { TR.delete(t.id); ensureTranslation(t); }  // snapshot text was truncated
      }
      if (x.state && x.state !== t.state) t.liveState = x.state;
      if (x.after_photo && !t.after) t.after = x.after_photo;
      if (popup.isOpen() && popupTicket === t) { popup.setHTML(card(t)); fitPopup(); }
    }).catch(() => {});
  }

  // pan the map so the whole card is visible
  function fitPopup() {
    requestAnimationFrame(() => {
      if (!popup || !popup.isOpen()) return;
      const r = popup.getElement().getBoundingClientRect(), m = 12;
      const left = innerWidth > 640 ? 384 : m, bottom = innerWidth > 640 ? innerHeight - m : innerHeight * 0.45;
      let dx = 0, dy = 0;
      if (r.bottom > bottom) dy = r.bottom - bottom; else if (r.top < m) dy = r.top - m;
      if (r.right > innerWidth - m - 50) dx = r.right - innerWidth + m + 50; else if (r.left < left) dx = r.left - left;
      if (dx || dy) map.panBy([dx, dy], { duration: 300 });
    });
  }

  function card(t) {
    const s = STATUS[t.bucket], c = CATS[t.cat], l = L();
    const ph = t.photo ? `<a href="${esc(fullPhoto(t.photo))}" target="_blank" rel="noopener"><img src="${esc(photoUrl(t.photo))}" alt="" loading="lazy"><span class="lbl">${l.reported}</span></a>` : "";
    const af = t.after ? `<a href="${esc(fullPhoto(t.after))}" target="_blank" rel="noopener"><img src="${esc(photoUrl(t.after))}" alt="" loading="lazy"><span class="lbl">${l.after}</span></a>` : "";
    const en = wantEnglish(t);
    const th = t.descFull || t.desc;
    const tr = TR.get(t.id);
    const text = !en ? th : tr || (t._trFail ? th : "");
    const status = en && !tr ? (t._trFail ? `<div class="tr-note">${l.trFail}</div>` : `<div class="tr-note">${l.translating}</div>`) : "";
    const extra = [];
    if (t.bucket === "done") extra.push(l.fixedIn(dur(t.updated - t.created)));
    if (t.reopen) extra.push(l.reopened(t.reopen));
    const dist = t.district ? l.district(distName(t.district)) : "";
    const toggleLbl = en && tr ? l.showTh : en && !t._trFail ? "" : l.showEn;
    return `<div class="card">${ph || af ? `<div class="photos">${ph}${af}</div>` : ""}
      <div class="body">
        <div class="meta"><span class="badge"><span class="dot" style="background:${s.color}"></span>${s.icon} ${stName(t.bucket)}</span>
          <span class="badge">${c[0]} ${esc(catName(t.cat))}</span>${t.star ? `<span class="stars" title="${t.star}/5">${"★".repeat(t.star)}</span>` : ""}</div>
        <div class="meta">${[LANG === "th" || t.liveState ? esc(t.liveState || t.state) + (t.liveState ? ` <span class="live">${l.live}</span>` : "") : "", esc(dist)].filter(Boolean).join(" · ")}</div>
        <div class="meta">${l.reportedAgo(l.ago(dur(Date.now() - t.created)), fmtDay(new Date(t.created)))}${extra.length ? " · " + extra.join(" · ") : ""}</div>
        ${status}<div class="desc" lang="${en && tr ? "en" : "th"}">${esc(text)}</div>${en && tr ? `<div class="tr-note">${l.machine.replace("Google", TR_SRC.get(t.id) || "Google")}</div>` : ""}
        <div class="links">
          ${toggleLbl ? `<a href="#" data-act="lang">${toggleLbl}</a>` : ""}
          <a href="https://share.traffy.in.th/teamchadchart/${encodeURIComponent(t.id)}" target="_blank" rel="noopener">${l.openTraffy}</a>
          <a href="#" data-act="copy">${l.copy}</a>
        </div>
      </div></div>`;
  }
  document.addEventListener("click", (e) => {
    const a = e.target.closest(".card a[data-act]"); if (!a || !popupTicket) return;
    e.preventDefault();
    if (a.dataset.act === "lang") {
      const t = popupTicket;
      if (wantEnglish(t) && !TR.has(t.id)) t._showOrig = false;   // failed before: retry
      else t._showOrig = wantEnglish(t);
      t._trFail = false; popup.setHTML(card(t)); ensureTranslation(t); fitPopup();
    } else if (a.dataset.act === "copy") {
      navigator.clipboard && navigator.clipboard.writeText(location.href);
      a.textContent = L().copied;
    }
  });

  function openFromHash() {
    const id = decodeURIComponent(location.hash.slice(1)); if (!id) return;
    const t = ALL.find((x) => x.id === id); if (!t) return;
    map.jumpTo({ center: [t.lon, t.lat], zoom: 16 });
    openTicket(t);
  }

  // ---------- utils ----------
  const tip = $("#tip");
  function showTip(e, html) { tip.innerHTML = html; tip.style.display = "block"; const x = Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8); tip.style.left = x + "px"; tip.style.top = e.clientY + 14 + "px"; }
  function hideTip() { tip.style.display = "none"; }
  function count(rows, k) { const o = {}; for (const r of rows) o[r[k]] = (o[r[k]] || 0) + 1; return o; }
  function esc(s) { return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])); }
  function dur(ms) {
    const h = ms / 36e5, l = L(), sp = LANG === "th" ? " " : " ";
    return h < 1 ? Math.max(1, Math.round(ms / 6e4)) + sp + l.min : h < 48 ? Math.round(h) + sp + l.h : Math.round(h / 24) + sp + l.days;
  }
  const TZ = "Asia/Bangkok";
  const loc = () => (LANG === "th" ? "th-TH" : "en-GB");
  function fmtDay(d) { return d.toLocaleDateString(loc(), { day: "numeric", month: "short", timeZone: TZ }); }
  function fmtTime(d) { return d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", timeZone: TZ }); }
  function bkkDayStart(ms) { const o = 7 * 36e5; return Math.floor((ms + o) / 864e5) * 864e5 - o; }
})();
