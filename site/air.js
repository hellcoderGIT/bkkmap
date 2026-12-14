/* Air mode: PM2.5 now (Air4Thai stations) + daily history since 2011 (PCD open data).
   Data: data/air/daily.json + data/air/live.json, built by scripts/air_nightly.py. Uses window.FixMap. */
(() => {
  const FM = window.FixMap; if (!FM) return;
  const map = FM.map, esc = FM.esc;
  const STD = 37.5, WHO = 15;   // Thai 24-h standard (since Jun 2023) and WHO 24-h guideline, µg/m³
  // Thai PM2.5 bands (PCD, 2023)
  const BANDS = [
    { max: 15, c: "#2f9fd8", en: "Very good", th: "ดีมาก" },
    { max: 25, c: "#3fae5a", en: "Good", th: "ดี" },
    { max: 37.5, c: "#e2b93b", en: "Moderate", th: "ปานกลาง" },
    { max: 75, c: "#ec8135", en: "Starting to affect health", th: "เริ่มมีผลกระทบต่อสุขภาพ" },
    { max: Infinity, c: "#d9443b", en: "Unhealthy", th: "มีผลกระทบต่อสุขภาพ" },
  ];
  const band = (v) => BANDS.find((b) => v <= b.max);
  const STN = {
    "54T": ["Din Daeng (roadside)", "ดินแดง (ริมถนน)"], "61T": ["Bodindecha School, Wang Thonglang", "โรงเรียนบดินทรเดชา วังทองหลาง"],
    "59T": ["Public Relations Dept, Phaya Thai", "กรมประชาสัมพันธ์ พญาไท"], "05T": ["Meteorological Dept, Bang Na", "กรมอุตุนิยมวิทยา บางนา"],
    "52T": ["Thonburi substation (roadside)", "การไฟฟ้าย่อยธนบุรี (ริมถนน)"], "50T": ["Chulalongkorn Hospital (roadside)", "โรงพยาบาลจุฬาลงกรณ์ (ริมถนน)"],
    "53T": ["Chokchai police, Lat Phrao (roadside)", "สน.โชคชัย ลาดพร้าว (ริมถนน)"], "03T": ["Kanchanaphisek Rd, Bang Khun Thian", "ถนนกาญจนาภิเษก บางขุนเทียน"],
    "10T": ["Khlong Chan, Bang Kapi", "การเคหะชุมชนคลองจั่น บางกะปิ"], "11T": ["Huai Khwang housing", "การเคหะชุมชนห้วยขวาง"],
    "02T": ["Bansomdej University, Thon Buri", "ม.ราชภัฏบ้านสมเด็จเจ้าพระยา ธนบุรี"], "12T": ["Nonsi Witthaya School, Yan Nawa", "โรงเรียนนนทรีวิทยา ยานนาวา"],
  };
  const MON = { en: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
                th: ["ม.ค.", "ก.พ.", "มี.ค.", "เม.ย.", "พ.ค.", "มิ.ย.", "ก.ค.", "ส.ค.", "ก.ย.", "ต.ค.", "พ.ย.", "ธ.ค."] };
  const T = {
    en: { now: "Right now", unit: "µg/m³", median: "median of", stations: "stations", over: (n, m) => `${n} of ${m} stations above the Thai standard`,
          at: "Measured", live: "live", snap: "nightly snapshot", usual: (p) => p > 0 ? `${p}% worse than usual for this week` : p < 0 ? `${-p}% better than usual for this week` : "about usual for this week",
          season: "When does the haze come?", seasonSub: (a, b) => `Share of days above the Thai standard, typical year (${a}–${b})`,
          seasonTxt: (m) => m.length ? `Haze season: usually ${m}.` : "",
          cal: "Every week since 2011", calSub: "Weekly average PM2.5, one row per year", trend: "Getting worse or better?",
          tOver: "Days above standard", tMean: "Yearly average", partial: "incomplete year", series: "Data",
          city: "Bangkok average (all stations reporting)", cityNote: "Before 2019 only 1–7 stations reported, mostly roadside Din Daeng, which reads higher. Pick one station for a like-for-like trend.",
          std: "Thai standard 37.5", who: "WHO guideline 15", annStd: "Thai annual standard 15", whoAnn: "WHO annual 5",
          src: "Sources: Pollution Control Department daily data 2011–2025 (data.go.th), Air4Thai since then; gaps filled from the OpenAQ archive. Recent months are provisional.",
          history: "Show this station's history ↓", noData: "no reading", days: "days", hist: "History available" },
    th: { now: "ตอนนี้", unit: "มคก./ลบ.ม.", median: "ค่ากลางจาก", stations: "สถานี", over: (n, m) => `${n} จาก ${m} สถานีเกินมาตรฐานของไทย`,
          at: "ตรวจวัดเมื่อ", live: "สด", snap: "ข้อมูลรายคืน", usual: (p) => p > 0 ? `แย่กว่าปกติของสัปดาห์นี้ ${p}%` : p < 0 ? `ดีกว่าปกติของสัปดาห์นี้ ${-p}%` : "ใกล้เคียงปกติของสัปดาห์นี้",
          season: "ฝุ่นมาช่วงไหน?", seasonSub: (a, b) => `สัดส่วนวันที่เกินมาตรฐาน ปีโดยเฉลี่ย (${a + 543}–${b + 543})`,
          seasonTxt: (m) => m.length ? `ฤดูฝุ่น: โดยปกติช่วง ${m}` : "",
          cal: "ทุกสัปดาห์ตั้งแต่ปี 2554", calSub: "ค่าเฉลี่ย PM2.5 รายสัปดาห์ แถวละหนึ่งปี", trend: "แย่ลงหรือดีขึ้น?",
          tOver: "จำนวนวันที่เกินมาตรฐาน", tMean: "ค่าเฉลี่ยทั้งปี", partial: "ข้อมูลไม่ครบปี", series: "ข้อมูล",
          city: "ค่าเฉลี่ยกรุงเทพฯ (ทุกสถานีที่มีข้อมูล)", cityNote: "ก่อนปี 2562 มีเพียง 1–7 สถานี ส่วนใหญ่เป็นสถานีริมถนนดินแดงซึ่งค่าสูงกว่า เลือกสถานีเดียวเพื่อเปรียบเทียบแนวโน้มอย่างเท่าเทียม",
          std: "มาตรฐานไทย 37.5", who: "เกณฑ์ WHO 15", annStd: "มาตรฐานรายปีของไทย 15", whoAnn: "WHO รายปี 5",
          src: "แหล่งข้อมูล: กรมควบคุมมลพิษ ข้อมูลรายวัน 2554–2568 (data.go.th) และ Air4Thai หลังจากนั้น เติมช่วงที่ขาดจาก OpenAQ ข้อมูลเดือนล่าสุดยังไม่เป็นทางการ",
          history: "ดูข้อมูลย้อนหลังของสถานีนี้ ↓", noData: "ไม่มีข้อมูล", days: "วัน", hist: "มีข้อมูลย้อนหลัง" },
  };
  const t = () => T[FM.lang], L = () => FM.lang;
  const yr = (y) => (L() === "th" ? y + 543 : y);
  let daily = null, live = null, liveSrc = "", sel = "city", metric = "over", loading = null, pop = null;

  // ---------- data ----------
  function load() {
    if (loading) return loading;
    const direct = Promise.race([
      fetch("https://air4thai.net/forweb/getAQI_JSON.php").then((r) => r.json()).then((d) => ({
        stations: d.stations.filter((s) => (s.areaTH || "").includes("กรุงเทพ")).map((s) => {
          const pm = (s.AQILast || {}).PM25 || {}, v = parseFloat(pm.value);
          return { id: s.stationID, en: s.nameEN, th: s.nameTH, aen: s.areaEN, ath: s.areaTH, lat: +s.lat, lon: +s.long, pm: v >= 0 ? v : null, t: `${s.AQILast.date} ${s.AQILast.time}` };
        }) })),
      new Promise((_, rej) => setTimeout(() => rej(new Error("timeout")), 6000)),
    ]).then((d) => { liveSrc = "live"; return d; });
    const snap = () => fetch("data/air/live.json", { cache: "no-cache" }).then((r) => r.json()).then((d) => { liveSrc = "snap"; return d; });
    loading = Promise.all([
      fetch("data/air/daily.json", { cache: "no-cache" }).then((r) => r.json()),
      direct.catch(snap).catch(() => ({ stations: [] })),
    ]).then(([d, l]) => { daily = prep(d); live = l; });
    return loading;
  }
  function prep(d) {
    const codes = Object.keys(d.series), n = d.days, s0 = Date.parse(d.start + "T00:00:00Z");
    const city = new Array(n).fill(null);
    for (let i = 0; i < n; i++) {
      let sum = 0, k = 0;
      for (const c of codes) { const v = d.series[c][i]; if (v != null) { sum += v; k++; } }
      if (k) city[i] = sum / k;
    }
    const date = (i) => new Date(s0 + i * 864e5);
    return { ...d, codes, city, date };
  }
  const series = () => (sel === "city" ? daily.city : daily.series[sel]);

  // ---------- stats ----------
  function byYear(arr) {
    const Y = {};
    arr.forEach((v, i) => {
      if (v == null) return;
      const y = daily.date(i).getUTCFullYear();
      const o = (Y[y] = Y[y] || { n: 0, sum: 0, over: 0, overWho: 0 });
      o.n++; o.sum += v; if (v > STD) o.over++; if (v > WHO) o.overWho++;
    });
    return Y;
  }
  function typicalMonths(arr, y0, y1) {
    const m = Array.from({ length: 12 }, () => ({ n: 0, over: 0, sum: 0 }));
    arr.forEach((v, i) => {
      if (v == null) return;
      const d = daily.date(i), y = d.getUTCFullYear(); if (y < y0 || y > y1) return;
      const o = m[d.getUTCMonth()]; o.n++; o.sum += v; if (v > STD) o.over++;
    });
    return m.map((o) => ({ share: o.n ? o.over / o.n : null, mean: o.n ? o.sum / o.n : null }));
  }
  function weekly(arr) {
    const W = {};
    arr.forEach((v, i) => {
      if (v == null) return;
      const d = daily.date(i), y = d.getUTCFullYear();
      const doy = Math.floor((d - Date.UTC(y, 0, 1)) / 864e5), w = Math.min(51, Math.floor(doy / 7));
      const row = (W[y] = W[y] || Array.from({ length: 52 }, () => [0, 0]));
      row[w][0] += v; row[w][1]++;
    });
    return W;
  }
  function vsUsual(arr) {   // last 7 days with data vs the same calendar window in 2019-2025
    let end = arr.length - 1; while (end > 0 && arr[end] == null) end--;
    const win = (e) => { let s = 0, k = 0; for (let i = e - 6; i <= e; i++) if (i >= 0 && arr[i] != null) { s += arr[i]; k++; } return k >= 4 ? s / k : null; };
    const now = win(end); if (now == null) return null;
    const dEnd = daily.date(end), past = [];
    for (let y = 2019; y <= 2025; y++) {
      if (y === dEnd.getUTCFullYear()) continue;
      const e = Math.round((Date.UTC(y, dEnd.getUTCMonth(), dEnd.getUTCDate()) - Date.parse(daily.start + "T00:00:00Z")) / 864e5);
      const v = win(e); if (v != null) past.push(v);
    }
    if (past.length < 3) return null;
    const usual = past.reduce((a, b) => a + b, 0) / past.length;
    return Math.round(((now - usual) / usual) * 100 / 5) * 5;
  }

  // ---------- panel ----------
  function section() {
    let sec = document.getElementById("air");
    if (!sec) {
      sec = document.createElement("section"); sec.id = "air"; sec.className = "ctl air-only";
      document.querySelector("#panel .lede").after(sec);
      sec.addEventListener("change", (e) => {
        if (e.target.id === "air-sel") { sel = e.target.value; render(); window.track("air_series", { series: sel }); }
      });
      sec.addEventListener("click", (e) => {
        const b = e.target.closest("[data-metric]"); if (b) { metric = b.dataset.metric; render(); }
      });
    }
    return sec;
  }
  function render() {
    if (FM.mode !== "air" || !daily) return;
    const tt = t(), sec = section(), arr = series();
    // now
    const vals = (live.stations || []).map((s) => s.pm).filter((v) => v != null).sort((a, b) => a - b);
    const med = vals.length ? vals[Math.floor(vals.length / 2)] : null;
    const latest = (live.stations || []).map((s) => s.t).sort().pop() || "";
    const b = med != null ? band(med) : null, usual = vsUsual(daily.city);
    const now = med == null ? "" : `
      <div class="air-now" style="--c:${b.c}">
        <div class="big"><b>${Math.round(med)}</b><span>${tt.unit}</span></div>
        <div class="txt"><b>${esc(b[L()])}</b>
          <small>${tt.median} ${vals.length} ${tt.stations} · ${tt.over(vals.filter((v) => v > STD).length, vals.length)}</small>
          <small>${tt.at} ${esc(latest.slice(5))} (${liveSrc === "live" ? tt.live : tt.snap})${usual != null ? ` · ${tt.usual(usual)}` : ""}</small></div>
      </div>`;
    // series picker
    const opts = [`<option value="city"${sel === "city" ? " selected" : ""}>${tt.city}</option>`]
      .concat(daily.codes.map((c) => `<option value="${c}"${sel === c ? " selected" : ""}>${c} · ${esc(STN[c] ? STN[c][L() === "th" ? 1 : 0] : c)}</option>`)).join("");
    // typical year
    const tm = typicalMonths(arr, 2019, 2025), curM = new Date().getMonth();
    const peak = tm.map((m, i) => [i, m.share]).filter(([, s]) => s != null && s >= 0.25).map(([i]) => MON[L()][i]);
    const maxS = Math.max(0.05, ...tm.map((m) => m.share || 0));
    const months = tm.map((m, i) => {
      const h = m.share == null ? 0 : Math.max(2, (m.share / maxS) * 100);
      return `<div class="am${i === curM ? " cur" : ""}" title="${MON[L()][i]}: ${m.share == null ? "–" : Math.round(m.share * 100) + "%"}${m.mean != null ? ` · ⌀ ${Math.round(m.mean)} ${tt.unit}` : ""}">
        <span class="pct">${m.share == null ? "" : Math.round(m.share * 100) + "%"}</span><i style="height:${h * 0.85}%;background:${m.mean != null ? band(m.mean).c : "var(--line)"}"></i><span class="ml">${MON[L()][i]}</span></div>`;
    }).join("");
    // calendar heatmap (svg)
    const W = weekly(arr), years = Object.keys(W).map(Number).sort((a, b2) => a - b2);
    const cw = 6, ch = 9, gap = 1, x0 = 34, y0 = 14, width = x0 + 52 * (cw + gap), height = y0 + years.length * (ch + gap);
    let cells = "";
    years.forEach((y, r) => W[y].forEach(([s, k], w) => {
      if (!k) return;
      const v = s / k, x = x0 + w * (cw + gap), yy = y0 + r * (ch + gap);
      const d0 = new Date(Date.UTC(y, 0, 1 + w * 7));
      cells += `<rect x="${x}" y="${yy}" width="${cw}" height="${ch}" rx="1.5" fill="${band(v).c}"><title>${d0.getUTCDate()} ${MON[L()][d0.getUTCMonth()]} ${yr(y)}: ${Math.round(v)} ${tt.unit}</title></rect>`;
    }));
    const rowsLbl = years.map((y, r) => `<text x="${x0 - 5}" y="${y0 + r * (ch + gap) + ch - 1}" text-anchor="end">${yr(y)}</text>`).join("");
    const monLbl = MON[L()].map((m, i) => `<text x="${x0 + Math.round(i * 4.345) * (cw + gap)}" y="10">${m}</text>`).join("");
    const legend = BANDS.map((bb, i) => `<span><i style="background:${bb.c}"></i>${i === 0 ? "≤15" : i === 4 ? ">75" : `${BANDS[i - 1].max}–${bb.max}`}</span>`).join("");
    // yearly trend
    const Y = byYear(arr), ys = Object.keys(Y).map(Number).sort((a, b2) => a - b2);
    const val = (o) => (metric === "over" ? o.over : o.sum / o.n);
    const maxV = Math.max(...ys.map((y) => val(Y[y])), metric === "over" ? 1 : WHO);
    const bars = ys.map((y) => {
      const o = Y[y], v = val(o), part = o.n < 300 || y === new Date().getFullYear();
      return `<div class="ay${part ? " part" : ""}" title="${yr(y)}: ${metric === "over" ? `${o.over} ${tt.days} > 37.5 (${o.n} ${tt.days})` : `${(o.sum / o.n).toFixed(1)} ${tt.unit}`}${part ? ` · ${tt.partial}` : ""}">
        <span class="v">${metric === "over" ? v : v.toFixed(0)}${part ? "*" : ""}</span><i style="height:${(v / maxV) * 85}%"></i><span class="yl">${String(yr(y)).slice(2)}</span></div>`;
    }).join("");
    const refLine = metric === "mean" ? `<div class="ref" style="bottom:${(WHO / maxV) * 85}%"><span>${tt.annStd}</span></div>` : "";
    sec.innerHTML = `${now}
      <label class="air-pick">${tt.series} <select id="air-sel">${opts}</select></label>
      ${sel === "city" ? `<p class="air-note">${tt.cityNote}</p>` : ""}
      <h2>${tt.season}</h2><p class="air-sub">${tt.seasonSub(2019, 2025)}</p>
      <div class="air-months">${months}</div>
      <p class="air-sub strong">${tt.seasonTxt(peak.join(", "))}</p>
      <h2>${tt.cal}</h2><p class="air-sub">${tt.calSub}</p>
      <svg class="air-cal" viewBox="0 0 ${width} ${height}" width="100%">${monLbl}${rowsLbl}${cells}</svg>
      <div class="air-leg">${legend}<span class="u">${tt.unit}</span></div>
      <h2>${tt.trend}</h2>
      <div class="seg air-metric"><button data-metric="over" class="${metric === "over" ? "on" : ""}">${tt.tOver}</button><button data-metric="mean" class="${metric === "mean" ? "on" : ""}">${tt.tMean}</button></div>
      <div class="air-years">${refLine}${bars}</div>
      <p class="air-sub">* ${tt.partial} · ${metric === "over" ? tt.std : tt.annStd + " · " + tt.whoAnn} ${tt.unit}</p>
      <p class="air-src">${tt.src}</p>`;
  }

  // ---------- map ----------
  function geo() {
    return { type: "FeatureCollection", features: (live.stations || []).map((s) => ({ type: "Feature", geometry: { type: "Point", coordinates: [s.lon, s.lat] },
      properties: { id: s.id, pm: s.pm, v: s.pm == null ? "" : String(Math.round(s.pm)), c: s.pm == null ? "#9a9a9a" : band(s.pm).c, dark: s.pm != null && s.pm > 25 && s.pm <= 37.5 } })) };
  }
  function addLayers() {
    if (map.getSource("air") || !live) return;
    const casing = FM.theme === "light" ? "#ffffff" : "#111111";
    map.addSource("air", { type: "geojson", data: geo() });
    map.addLayer({ id: "air-st", type: "circle", source: "air",
      paint: { "circle-radius": ["interpolate", ["linear"], ["zoom"], 9, 7, 12, 12, 15, 15], "circle-color": ["get", "c"],
               "circle-opacity": ["case", ["==", ["get", "v"], ""], 0.25, 0.92], "circle-stroke-color": casing, "circle-stroke-width": 2 } });
    map.addLayer({ id: "air-v", type: "symbol", source: "air", minzoom: 9.6,
      layout: { "text-field": ["get", "v"], "text-font": ["Noto Sans Bold"], "text-size": ["interpolate", ["linear"], ["zoom"], 10, 10, 14, 12.5], "text-allow-overlap": true },
      paint: { "text-color": ["case", ["get", "dark"], "#2b2b2b", "#ffffff"] } });
  }
  function removeLayers() { for (const l of ["air-v", "air-st"]) if (map.getLayer(l)) map.removeLayer(l); if (map.getSource("air")) map.removeSource("air"); }
  let bound = false;
  function bind() {
    if (bound) return; bound = true;
    map.on("mouseenter", "air-st", () => (map.getCanvas().style.cursor = "pointer"));
    map.on("mouseleave", "air-st", () => (map.getCanvas().style.cursor = ""));
    map.on("click", "air-st", (e) => {
      const id = e.features[0].properties.id, s = live.stations.find((x) => x.id === id); if (!s) return;
      const code = id.toUpperCase(), hasHist = daily && daily.series[code], bb = s.pm != null ? band(s.pm) : null;
      if (pop) pop.remove();
      pop = new maplibregl.Popup({ maxWidth: "290px", offset: 10 }).setLngLat(e.lngLat).setHTML(`<div class="card pcard"><div class="body">
        <div class="ptitle">${esc(L() === "th" ? s.th : s.en)}</div><div class="psub">${esc(L() === "th" ? s.ath : s.aen)}</div>
        <div class="air-pv" style="--c:${bb ? bb.c : "#9a9a9a"}"><b>${s.pm == null ? "–" : Math.round(s.pm)}</b> ${t().unit} · ${bb ? esc(bb[L()]) : t().noData}</div>
        <div class="psub">${t().at} ${esc(s.t)}</div>
        ${hasHist ? `<button class="zoom" data-hist="${code}">${t().history}</button>` : ""}</div></div>`).addTo(map);
      const hb = pop.getElement().querySelector("[data-hist]");
      if (hb) hb.onclick = () => { sel = code; render(); pop.remove(); document.querySelector("#air .air-pick").scrollIntoView({ behavior: "smooth" }); window.track("air_station", { station: code }); };
    });
  }

  // ---------- mode ----------
  function enter() {
    FM.setReportsVisible(false);
    load().then(() => {
      if (FM.mode !== "air") return;
      addLayers(); bind(); render();
      map.fitBounds([[100.33, 13.56], [100.93, 13.96]], { padding: innerWidth > 640 ? 40 : { left: 16, right: 16, top: 30, bottom: innerHeight * 0.45 }, duration: 800 });
    });
  }
  function leave() { removeLayers(); if (pop) pop.remove(); const s = document.getElementById("air"); if (s) s.innerHTML = ""; }
  FM.hooks.mode.push((m) => (m === "air" ? enter() : leave()));
  FM.hooks.style.push(() => { if (FM.mode === "air" && live) { removeLayers(); addLayers(); } });
  FM.hooks.lang.push(() => render());
})();
