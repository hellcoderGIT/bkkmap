#!/usr/bin/env python3
"""Nightly air-quality update (runs in GitHub Actions).
- extends data/air/archive.json (committed back to the repo) with daily means from Air4Thai's
  hourly history for the 12 long-running PCD stations; official PCD values are never overwritten
- writes site/data/air/{daily.json, live.json} for the website
Air4Thai serves an incomplete TLS chain, so certificate verification is disabled for it."""
import json, os, ssl, sys, time, urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone

BKK = timezone(timedelta(hours=7))
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
UA = {"User-Agent": "bkkmap-air-nightly (+https://bangkok.cityinsiderguides.com)"}
def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90, context=CTX) as r:
                return json.loads(r.read())
        except Exception as e:
            print("retry", url[:90], e, file=sys.stderr); time.sleep(3 + 5 * i)
    return None

arc = json.load(open("data/air/archive.json"))
CORE = arc["stations"]
today = datetime.now(BKK).date()
start = today - timedelta(days=75)

# ---- hourly history -> daily means (hour label 01..24 local = the day's 24-h window) ----
added = 0
for code in CORE:
    d = get(f"https://air4thai.com/forweb/getHistoryData.php?stationID={code.lower()}&param=PM25&type=hr"
            f"&sdate={start}&edate={today - timedelta(days=1)}&stime=00&etime=23")
    if not d: continue
    hours = defaultdict(list)
    for row in d["stations"][0].get("data", []):
        v = row.get("PM25")
        if v is None or not (0 <= v < 1000): continue
        t = datetime.strptime(row["DATETIMEDATA"], "%Y-%m-%d %H:%M:%S")
        day = (t - timedelta(hours=1)).date() if t.hour == 0 else t.date()
        hours[day.isoformat()].append(v)
    vals, src = arc["values"].setdefault(code, {}), arc["source"].setdefault(code, {})
    for day, hs in hours.items():
        if len(hs) < 18 or day >= today.isoformat(): continue
        if day in vals and day not in src: continue          # official PCD value: keep
        vals[day] = round(sum(hs) / len(hs), 1); src[day] = "air4thai"; added += 1
    arc["values"][code] = dict(sorted(vals.items())); arc["source"][code] = dict(sorted(src.items()))
    time.sleep(0.5)
arc["updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
json.dump(arc, open("data/air/archive.json", "w"), separators=(",", ":"))
print("air4thai daily values written:", added, file=sys.stderr)

# ---- compact daily series for the site: one array per station from a common start date ----
first = min(min(v) for v in arc["values"].values() if v)
d0 = date.fromisoformat(first); n = (today - d0).days
os.makedirs("site/data/air", exist_ok=True)
series = {}
for code in CORE:
    vals = arc["values"].get(code, {})
    series[code] = [None if (x := vals.get((d0 + timedelta(days=i)).isoformat())) is None else round(x) for i in range(n)]
prov = {code: sorted({k[:7] for k in arc["source"].get(code, {})}) for code in CORE}   # months not (yet) official
json.dump({"start": first, "days": n, "series": series, "provisionalMonths": prov, "updated": arc["updated"]},
          open("site/data/air/daily.json", "w"), separators=(",", ":"))

# ---- live snapshot (fallback for browsers that cannot fetch Air4Thai directly) ----
live = get("https://air4thai.net/forweb/getAQI_JSON.php") or get("https://air4thai.pcd.go.th/services/getNewAQI_JSON.php")
if live:
    out = []
    for s in live["stations"]:
        if "กรุงเทพ" not in s.get("areaTH", ""): continue
        pm = (s.get("AQILast") or {}).get("PM25") or {}
        try: v = float(pm.get("value"))
        except (TypeError, ValueError): v = None
        out.append({"id": s["stationID"], "en": s["nameEN"], "th": s["nameTH"], "aen": s["areaEN"], "ath": s["areaTH"],
                    "lat": float(s["lat"]), "lon": float(s["long"]), "pm": v if v is not None and v >= 0 else None,
                    "t": f'{s["AQILast"]["date"]} {s["AQILast"]["time"]}'})
    json.dump({"stations": out, "fetched": datetime.now(BKK).strftime("%Y-%m-%d %H:%M")},
              open("site/data/air/live.json", "w"), ensure_ascii=False, separators=(",", ":"))
    print("live stations:", len(out), file=sys.stderr)
