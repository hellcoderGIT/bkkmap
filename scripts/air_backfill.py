#!/usr/bin/env python3
"""One-off backfill of daily PM2.5 for Bangkok's long-running PCD stations -> data/air/archive.json.

Sources (see research/air-quality.md):
  * PCD open-data catalog, daily 24-h means per station, 2011-2025 (official, validated)
  * OpenAQ S3 archive (keyless), hourly Air4Thai relay -> daily means, for gaps
    (2023-07..12 missing from PCD's file, and 2026 until Air4Thai's own history window)
The nightly job (air_nightly.py) extends the archive from Air4Thai.
"""
import csv, gzip, io, json, ssl, sys, time, urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta

CORE = ["54T", "61T", "59T", "05T", "52T", "50T", "53T", "03T", "10T", "11T", "02T", "12T"]
OPENAQ = {"02T": 225612, "03T": 225686, "10T": 225580, "11T": 225685, "53T": 225653, "54T": 225673, "59T": 225650}
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE   # PCD serves a broken chain
UA = {"User-Agent": "bkkmap-air-backfill (+https://bangkok.cityinsiderguides.com)"}

def get(url, tries=3):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90, context=CTX) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (403, 404): return None
            time.sleep(2 + 3 * i)
        except Exception:
            time.sleep(2 + 3 * i)
    return None

daily = defaultdict(dict)   # code -> {iso date: value}
src = defaultdict(dict)     # code -> {iso: "pcd"|"openaq"}

# ---------- PCD yearly files ----------
meta = json.loads(get("https://pcd.gdcatalog.go.th/api/3/action/package_show?id=12_02_aaq_pm2-5_bkk_metro"))
for res in meta["result"]["resources"]:
    url = res["url"]
    if not url.lower().endswith(".csv"): continue
    raw = get(url)
    if not raw: print("skip", url, file=sys.stderr); continue
    for enc in ("utf-8-sig", "cp874"):
        try: text = raw.decode(enc); break
        except UnicodeDecodeError: continue
    rows = list(csv.reader(io.StringIO(text)))
    head = [h.strip() for h in rows[0]]
    n = 0
    if "observation_date" in head:                       # 2025+ long format
        ix = {h: i for i, h in enumerate(head)}
        for r in rows[1:]:
            if len(r) < len(head): continue
            code = r[ix["station_code"]].strip().upper()
            if code not in CORE or r[ix["data_status"]].strip() != "Valid": continue
            try: v = float(r[ix["measured_value"]])
            except ValueError: continue
            d = r[ix["observation_date"]].strip()[:10]
            daily[code][d] = v; src[code][d] = "pcd"; n += 1
    else:                                                # wide: Date, 02T, 05T, ...
        cols = {i: h.split("(")[0].strip().upper() for i, h in enumerate(head) if i}
        dates = [r[0].strip() for r in rows[1:] if r and r[0].count("/") == 2]
        dm = any(int(x.split("/")[0]) > 12 for x in dates)     # D/M/YYYY from 2024 on
        for r in rows[1:]:
            if not r or r[0].count("/") != 2: continue
            a, b, y = (int(x) for x in r[0].strip().split("/"))
            if y > 2400: y -= 543
            d = date(y, b, a) if dm else date(y, a, b)
            for i, code in cols.items():
                if code not in CORE or i >= len(r): continue
                try: v = float(r[i])
                except ValueError: continue
                if code in daily and d.isoformat() in daily[code] and "(" in head[i]: continue   # 72T(old/new) style dupes
                daily[code][d.isoformat()] = v; src[code][d.isoformat()] = "pcd"; n += 1
    print(res.get("name") or url.rsplit("/", 1)[-1], n, "values", file=sys.stderr)

# ---------- OpenAQ hourly -> daily, only where PCD has nothing ----------
def openaq_days(code, start, end):
    loc = OPENAQ[code]; d = start; added = 0
    while d <= end:
        iso = d.isoformat()
        if iso not in daily[code]:
            raw = get(f"https://openaq-data-archive.s3.amazonaws.com/records/csv.gz/locationid={loc}/year={d.year}/month={d.month:02d}/location-{loc}-{d:%Y%m%d}.csv.gz")
            if raw:
                hours = []
                for r in csv.DictReader(io.StringIO(gzip.decompress(raw).decode())):
                    if r["parameter"] != "pm25": continue
                    try: v = float(r["value"])
                    except ValueError: continue
                    if 0 <= v < 1000: hours.append(v)
                if len(hours) >= 18:
                    daily[code][iso] = round(sum(hours) / len(hours), 1); src[code][iso] = "openaq"; added += 1
            time.sleep(0.05)
        d += timedelta(days=1)
    return added
for code in OPENAQ:
    a = openaq_days(code, date(2023, 7, 1), date(2023, 12, 31))
    b = openaq_days(code, date(2026, 1, 1), date(2026, 9, 30))
    print("openaq", code, a, b, file=sys.stderr)

out = {"stations": CORE, "values": {c: dict(sorted(daily[c].items())) for c in CORE},
       "source": {c: {k: v for k, v in sorted(src[c].items()) if v != "pcd"} for c in CORE},
       "built": datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ")}
json.dump(out, open("data/air/archive.json", "w"), separators=(",", ":"))
print({c: len(daily[c]) for c in CORE}, file=sys.stderr)
