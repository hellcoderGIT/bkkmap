/* Bangkok Fix Map — static client. Data: data/tickets.json (snapshot of the
   Traffy Fondue public API), details refreshed live on click. */
(() => {
  const STATUS = {
    new:      { en: "Waiting",     th: "รอรับเรื่อง / ส่งต่อ", color: "#e24d8b", icon: "○" },
    progress: { en: "In progress", th: "กำลังดำเนินการ",      color: "#d28e05", icon: "◐" },
    done:     { en: "Fixed",       th: "เสร็จสิ้น",             color: "#338ced", icon: "✓" },
  };
  const CATS = {
    sidewalk: ["🚶", "Sidewalk & obstruction", "ทางเท้า"],
    trash:    ["🗑️", "Trash & cleanliness", "ความสะอาด"],
    light:    ["💡", "Street lights", "ไฟส่องสว่าง"],
    traffic:  ["🚦", "Traffic", "จราจร"],
    noise:    ["🔊", "Noise", "เสียงรบกวน"],
    flood:    ["🌊", "Flooding", "น้ำท่วม"],
    drain:    ["🕳️", "Drains & sewers", "ท่อระบายน้ำ"],
    road:     ["🛣️", "Road damage", "ถนน"],
    parking:  ["🚗", "Illegal parking", "จอดรถ"],
    animal:   ["🐕", "Animals & pests", "สัตว์"],
    tree:     ["🌳", "Trees", "ต้นไม้"],
    pollution:["🌫️", "Smoke, dust & smell", "มลพิษ"],
    safety:   ["🛡️", "Safety & crime", "ความปลอดภัย"],
    wires:    ["🔌", "Cables & wires", "สายไฟ"],
    canal:    ["🛶", "Canals & river", "คลอง"],
    building: ["🏗️", "Construction & encroachment", "ก่อสร้าง"],
    bridge:   ["🌉", "Bridges", "สะพาน"],
    other:    ["📌", "Other", "อื่นๆ"],
  };
  const API = "https://publicapi.traffy.in.th/share/teamchadchart/search";
  const $ = (s) => document.querySelector(s);
  const nf = new Intl.NumberFormat("en");

  const state = { days: 30, status: new Set(Object.keys(STATUS)), cats: new Set(Object.keys(CATS)), district: "", q: "" };
  let ALL = [], META = null, popup = null;

  // ---------- map ----------
  const map = new maplibregl.Map({
    container: "map",
    style: "https://tiles.openfreemap.org/styles/dark",
    center: [100.55, 13.76], zoom: 10.6, minZoom: 8, maxZoom: 19,
    maxBounds: [[99.6, 13.2], [101.5, 14.4]],
    attributionControl: { compact: true },
  });
  if (innerWidth <= 640) $("#panel").classList.add("collapsed");
  if (innerWidth > 640) map.setPadding({ left: 380, top: 0, right: 0, bottom: 0 });
  map.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");
  map.addControl(new maplibregl.GeolocateControl({ trackUserLocation: false }), "top-right");

  const mapReady = new Promise((r) => map.on("load", r));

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
        search: (r[F.id] + " " + r[F.desc] + " " + r[F.district]).toLowerCase(),
      })).filter((t) => STATUS[t.bucket]);
      const ago = Math.round((Date.now() / 1000 - d.generated) / 60);
      $("#updated").textContent = `Snapshot updated ${ago < 2 ? "just now" : ago < 90 ? ago + " min ago" : Math.round(ago / 60) + " h ago"} · ${nf.format(ALL.length)} reports`;
      const districts = [...new Set(ALL.map((t) => t.district).filter(Boolean))].sort((a, b) => a.localeCompare(b, "th"));
      $("#district").insertAdjacentHTML("beforeend", districts.map((x) => `<option>${esc(x)}</option>`).join(""));
      buildControls();
      await mapReady;
      addLayers();
      render();
      $("#loading").classList.add("gone");
      openFromHash();
    })
    .catch((e) => { $("#loading").textContent = "Could not load data: " + e.message; });

  function addLayers() {
    map.addSource("t", { type: "geojson", data: { type: "FeatureCollection", features: [] } });
    // soft glow under points at city zoom
    map.addLayer({
      id: "glow", type: "heatmap", source: "t", maxzoom: 14,
      filter: ["!=", ["get", "b"], "done"],
      paint: {
        "heatmap-weight": 0.35,
        "heatmap-radius": ["interpolate", ["linear"], ["zoom"], 9, 8, 13, 24],
        "heatmap-intensity": ["interpolate", ["linear"], ["zoom"], 9, 0.6, 13, 1.2],
        "heatmap-opacity": ["interpolate", ["linear"], ["zoom"], 9, 0.55, 13.5, 0.15, 14, 0],
        "heatmap-color": ["interpolate", ["linear"], ["heatmap-density"],
          0, "rgba(226,77,139,0)", 0.3, "rgba(226,77,139,0.18)", 0.7, "rgba(226,77,139,0.35)", 1, "rgba(255,160,200,0.5)"],
      },
    });
    map.addLayer({
      id: "pts", type: "circle", source: "t",
      layout: { "circle-sort-key": ["match", ["get", "b"], "done", 0, "progress", 1, 2] },
      paint: {
        "circle-color": ["match", ["get", "b"], "new", STATUS.new.color, "progress", STATUS.progress.color, STATUS.done.color],
        "circle-radius": ["interpolate", ["linear"], ["zoom"], 9, 1.6, 12, 3, 15, 6, 18, 10],
        "circle-opacity": ["match", ["get", "b"], "done", 0.55, 0.92],
        "circle-stroke-color": "#191919",
        "circle-stroke-width": ["interpolate", ["linear"], ["zoom"], 11, 0, 13, 1.5],
      },
    });
    map.on("mouseenter", "pts", () => (map.getCanvas().style.cursor = "pointer"));
    map.on("mouseleave", "pts", () => { map.getCanvas().style.cursor = ""; hideTip(); });
    map.on("mousemove", "pts", (e) => {
      const p = e.features[0].properties, t = byId.get(p.id);
      if (!t) return;
      showTip(e.originalEvent, `${CATS[t.cat][0]} <b>${CATS[t.cat][1]}</b><br><span style="color:${STATUS[t.bucket].color}">${STATUS[t.bucket].icon}</span> ${STATUS[t.bucket].en} · ${rel(t.created)}`);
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
    // KPIs
    const done = rows.filter((t) => t.bucket === "done");
    $("#k-total").textContent = nf.format(rows.length);
    $("#k-done").textContent = rows.length ? Math.round((done.length / rows.length) * 100) + "%" : "–";
    const fix = done.map((t) => t.updated - t.created).filter((x) => x > 0).sort((a, b) => a - b);
    $("#k-median").textContent = fix.length ? dur(fix[Math.floor(fix.length / 2)]) : "–";
    // status counts (ignoring status filter so toggles keep their numbers)
    const rs = filtered({ ignoreStatus: true }), sc = count(rs, "bucket"), smax = Math.max(1, ...Object.values(sc));
    for (const k in STATUS) {
      const el = document.querySelector(`.st[data-k="${k}"]`);
      el.querySelector(".n").textContent = nf.format(sc[k] || 0);
      el.querySelector(".bar i").style.width = ((sc[k] || 0) / smax) * 100 + "%";
      el.classList.toggle("off", !state.status.has(k));
    }
    const cc = count(filtered({ ignoreCat: true }), "cat");
    const chips = [...document.querySelectorAll(".chip")];
    chips.sort((a, b) => (cc[b.dataset.k] || 0) - (cc[a.dataset.k] || 0) || (a.dataset.k === "other") - (b.dataset.k === "other"));
    chips.forEach((c) => { c.querySelector(".n").textContent = nf.format(cc[c.dataset.k] || 0); c.classList.toggle("off", !state.cats.has(c.dataset.k)); $("#cats").appendChild(c); });
    if (chips[0] && $("#cats").lastChild.dataset.k !== "other") $("#cats").appendChild(chips.find((c) => c.dataset.k === "other"));
    hist(rows);
  }

  function hist(rows) {
    const days = state.days === 1 ? 24 : state.days, unit = state.days === 1 ? 36e5 : 864e5;
    const ref = META.generated * 1000;
    const end = state.days === 1 ? Math.ceil(ref / unit) * unit : bkkDayStart(ref) + unit;
    const bins = new Array(days).fill(0);
    for (const t of rows) { const i = days - 1 - Math.floor((end - 1 - t.created) / unit); if (i >= 0 && i < days) bins[i]++; }
    const max = Math.max(1, ...bins);
    const label = (i) => { const s = new Date(end - (days - i) * unit); return state.days === 1 ? fmtTime(s) : fmtDay(s); };
    $("#hist").innerHTML = bins.map((n, i) => `<div class="b" style="height:${(n / max) * 100}%" data-tip="${label(i)} · ${nf.format(n)} reports"></div>`).join("");
    let ax = $("#hist").nextElementSibling;
    if (!ax || !ax.classList.contains("hist-ax")) { ax = document.createElement("div"); ax.className = "hist-ax"; $("#hist").after(ax); }
    ax.innerHTML = `<span>${label(0)}</span><span>peak ${nf.format(max)}</span><span>${state.days === 1 ? fmtTime(new Date(ref)) : fmtDay(new Date(ref))}</span>`;
  }
  $("#hist").addEventListener("mousemove", (e) => { const b = e.target.closest(".b"); b ? showTip(e, b.dataset.tip) : hideTip(); });
  $("#hist").addEventListener("mouseleave", hideTip);

  // ---------- controls ----------
  function buildControls() {
    $("#status").innerHTML = Object.entries(STATUS).map(([k, s]) =>
      `<button class="st" data-k="${k}" aria-pressed="true" title="${s.th}"><span class="dot" style="background:${s.color}"></span><span class="ico">${s.icon}</span>${s.en}<span class="n"></span><span class="bar"><i style="background:${s.color}"></i></span></button>`).join("");
    $("#status").addEventListener("click", (e) => {
      const b = e.target.closest(".st"); if (!b) return;
      toggle(state.status, b.dataset.k, Object.keys(STATUS));
      b.setAttribute("aria-pressed", state.status.has(b.dataset.k)); render();
    });
    $("#cats").innerHTML = Object.entries(CATS).map(([k, [ico, en, th]]) =>
      `<button class="chip" data-k="${k}" title="${th}">${ico} ${en} <span class="n"></span></button>`).join("");
    let lastTap = { k: null, t: 0 };
    $("#cats").addEventListener("click", (e) => {
      const c = e.target.closest(".chip"); if (!c) return;
      const k = c.dataset.k, now = Date.now();
      if (lastTap.k === k && now - lastTap.t < 350) {           // double tap → solo / unsolo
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
  }
  // clicking the only active item re-enables all
  function toggle(set, k, all) {
    if (set.has(k)) { set.delete(k); if (!set.size) all.forEach((x) => set.add(x)); } else set.add(k);
  }

  // ---------- ticket card ----------
  function photoUrl(p) { return !p ? "" : p.startsWith("http") ? p : META.photoPrefix + p; }
  function full(p) { return photoUrl(p).replace("/thumb_", "/"); }

  function openTicket(t) {
    if (!t) return;
    history.replaceState(null, "", "#" + t.id);
    if (popup) popup.remove();
    popup = new maplibregl.Popup({ maxWidth: "none", offset: 10, focusAfterOpen: false })
      .setLngLat([t.lon, t.lat]).setHTML(card(t)).addTo(map);
    popup.on("close", () => history.replaceState(null, "", location.pathname));
    // refresh with live data (full text, current status)
    fetch(`${API}?keyword=${encodeURIComponent(t.id)}&limit=1`).then((r) => r.json()).then((d) => {
      const x = (d.results || []).find((r) => r.ticket_id === t.id); if (!x || !popup.isOpen()) return;
      const el = popup.getElement().querySelector(".desc"); if (el && x.description) el.textContent = x.description;
      if (x.state && x.state !== t.state) {
        const s = popup.getElement().querySelector(".thstate"); if (s) s.textContent = x.state + " (live)";
      }
      if (x.after_photo && !t.after) { t.after = x.after_photo; popup.setHTML(card(t)); }
    }).catch(() => {});
  }

  function card(t) {
    const s = STATUS[t.bucket], c = CATS[t.cat];
    const ph = t.photo ? `<a href="${esc(full(t.photo))}" target="_blank" rel="noopener"><img src="${esc(photoUrl(t.photo))}" alt="Reported photo" loading="lazy"><span class="lbl">Reported</span></a>` : "";
    const af = t.after ? `<a href="${esc(full(t.after))}" target="_blank" rel="noopener"><img src="${esc(photoUrl(t.after))}" alt="After fix" loading="lazy"><span class="lbl">After</span></a>` : "";
    const fixed = t.bucket === "done" ? ` · fixed in ${dur(t.updated - t.created)}` : "";
    return `<div class="card">${ph || af ? `<div class="photos">${ph}${af}</div>` : ""}
      <div class="body">
        <div class="meta"><span class="badge"><span class="dot" style="background:${s.color}"></span>${s.icon} ${s.en}</span>
          <span class="badge">${c[0]} ${c[1]}</span>${t.star ? `<span class="stars">${"★".repeat(t.star)}</span>` : ""}</div>
        <div class="meta"><span class="thstate">${esc(t.state)}</span> · ${esc(t.district ? "เขต" + t.district : "")}</div>
        <div class="meta">Reported ${rel(t.created)} (${fmtDay(new Date(t.created))})${fixed}${t.reopen ? ` · reopened ${t.reopen}×` : ""}</div>
        <div class="desc">${esc(t.desc)}</div>
        <div class="links">
          <a href="https://translate.google.com/?sl=th&tl=en&text=${encodeURIComponent(t.desc)}" target="_blank" rel="noopener">Translate</a>
          <a href="https://share.traffy.in.th/teamchadchart/${encodeURIComponent(t.id)}" target="_blank" rel="noopener">Open on Traffy ↗</a>
          <a href="#${t.id}" onclick="navigator.clipboard&&navigator.clipboard.writeText(location.href);return false">Copy link</a>
        </div>
      </div></div>`;
  }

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
  function dur(ms) { const h = ms / 36e5; return h < 1 ? Math.max(1, Math.round(ms / 6e4)) + " min" : h < 48 ? Math.round(h) + " h" : Math.round(h / 24) + " days"; }
  function rel(ts) { return dur(Date.now() - ts) + " ago"; }
  const TZ = "Asia/Bangkok";
  function fmtDay(d) { return d.toLocaleDateString("en-GB", { day: "numeric", month: "short", timeZone: TZ }); }
  function fmtTime(d) { return d.toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit", timeZone: TZ }); }
  function bkkDayStart(ms) { const o = 7 * 36e5; return Math.floor((ms + o) / 864e5) * 864e5 - o; }
})();
