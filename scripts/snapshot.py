#!/usr/bin/env python3
"""Pull recent Bangkok Traffy Fondue tickets from the public API and write a
compact, CDN-friendly snapshot (site/data/tickets.json). Stdlib only."""
import json, os, re, sys, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

API = "https://publicapi.traffy.in.th/share/teamchadchart/search"
DAYS = int(os.environ.get("DAYS", "30"))
OUT = sys.argv[1] if len(sys.argv) > 1 else "site/data/tickets.json"

# Public API no longer returns a category, so classify from the description.
# Order matters: first match wins.
CATS = [
    ("flood",    r"น้ำท่วม|น้ำขัง|ท่วมขัง|น้ำรอระบาย"),
    ("drain",    r"ท่อระบาย|ท่อตัน|ฝาท่อ|บ่อพัก|ระบายน้ำ|ท่อน้ำทิ้ง|น้ำเน่า"),
    ("light",    r"ไฟฟ้าส่องสว่าง|ไฟส่องสว่าง|ไฟทาง|ไฟถนน|เสาไฟ|ไฟดับ|ไฟไม่ติด|ไฟเสีย|มืด|ดับ\b|หลอดไฟ"),
    ("wires",    r"สายไฟ|สายสื่อสาร|สายเคเบิล|สายอินเตอร์เน็ต|สายห้อย|สายระโยง|สายโทรศัพท์"),
    ("sidewalk", r"ทางเท้า|ฟุตบาท|ฟุตปาธ|บาทวิถี|ทางเดินเท้า|ขายของบนทาง|หาบเร่|แผงลอย|กีดขวาง|ขวางทาง|ขวางถนน"),
    ("road",     r"ถนน(?:ชำรุด|พัง|เป็นหลุม|ทรุด|แตก)|หลุม|ผิวจราจร|ยางมะตอย|ทรุดตัว|ลูกระนาด|เป็นบ่อ"),
    ("parking",  r"จอด|ซากรถ"),
    ("traffic",  r"จราจร|รถติด|สัญญาณไฟ|ไฟจราจร|ทางม้าลาย|ป้ายจราจร|ย้อนศร|ขับรถ|มอเตอร์ไซค์|มอไซ|วิน|รถเมล์|รถประจำทาง|กระจกโค้ง|กระจกมุม|แท็กซี่"),
    ("trash",    r"ขยะ|เศษวัสดุ|ทิ้งของ|สกปรก|ความสะอาด|กลิ่นเหม็น|ส้วม|ห้องน้ำ"),
    ("tree",     r"ต้นไม้|ต้นไ|กิ่งไม้|ตัดแต่ง|ไม้ล้ม|รากไม้|หญ้า|วัชพืช"),
    ("noise",    r"เสียงดัง|เสียง|ดนตรี|ลำโพง|ก่อสร้าง.*กลางคืน"),
    ("pollution",r"ฝุ่น|ควัน|PM2|เผา|มลพิษ|กลิ่น"),
    ("canal",    r"คลอง|ผักตบ|แม่น้ำ|ท่าเรือ"),
    ("animal",   r"สุนัข|หมา|แมว|งู|สัตว์|ยุง|หนู"),
    ("bridge",   r"สะพาน"),
    ("safety",   r"อันตราย|ปลอดภัย|ยาเสพติด|มั่วสุม|ลักขโมย|ขโมย|คนเร่ร่อน|ไร้บ้าน|กล้องวงจรปิด|CCTV"),
    ("building", r"ก่อสร้าง|อาคาร|ต่อเติม|รุกล้ำ|บุกรุก|ป้ายโฆษณา"),
]
CATS_RE = [(k, re.compile(p, re.I)) for k, p in CATS]

STATES = {  # thai -> bucket
    "รอรับเรื่อง": "new", "ส่งต่อ(ใหม่)": "new",
    "รับเรื่อง": "progress", "กำลังดำเนินการ": "progress", "ติดตามเรื่อง": "progress",
    "ศึกษาปัญหา": "progress", "ขั้นตอนทางกฎหมาย": "progress", "ของบประมาณ": "progress",
    "จัดซื้อจัดจ้าง": "progress", "จัดทำนโยบาย": "progress",
    "เสร็จสิ้น": "done", "ส่งต่อ": "forwarded", "ไม่เกี่ยวข้อง": "rejected",
}
# the 50 official Bangkok districts (+ common misspellings)
DISTRICTS = {d: d for d in """พระนคร ดุสิต หนองจอก บางรัก บางเขน บางกะปิ ปทุมวัน ป้อมปราบศัตรูพ่าย พระโขนง มีนบุรี
ลาดกระบัง ยานนาวา สัมพันธวงศ์ พญาไท ธนบุรี บางกอกใหญ่ ห้วยขวาง คลองสาน ตลิ่งชัน บางกอกน้อย บางขุนเทียน
ภาษีเจริญ หนองแขม ราษฎร์บูรณะ บางพลัด ดินแดง บึงกุ่ม สาทร บางซื่อ จตุจักร บางคอแหลม ประเวศ คลองเตย สวนหลวง
จอมทอง ดอนเมือง ราชเทวี ลาดพร้าว วัฒนา บางแค หลักสี่ สายไหม คันนายาว สะพานสูง วังทองหลาง คลองสามวา บางนา
ทวีวัฒนา ทุ่งครุ บางบอน""".split()}
DISTRICTS["ยานาวา"] = "ยานนาวา"
assert len(set(DISTRICTS.values())) == 50
PHOTO_PREFIX = "https://storage.googleapis.com/traffy_public_bucket/attachment/"


def get(params, tries=4):
    url = API + "?" + urllib.parse.urlencode(params)
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "bkk-fixmap/1.0 (open-data viewer)"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception as e:  # noqa
            print(f"retry {i+1}: {e}", file=sys.stderr)
            time.sleep(5 * (i + 1))
    raise SystemExit("API failed")


def classify(text):
    for k, rx in CATS_RE:
        if rx.search(text):
            return k
    return "other"


def short_photo(u):
    if not u:
        return ""
    return u[len(PHOTO_PREFIX):] if u.startswith(PHOTO_PREFIX) else u


def epoch_min(ts):
    return int(datetime.fromisoformat(ts.replace("+00", "+00:00")).timestamp() // 60)


def main():
    start = (datetime.now(timezone.utc) - timedelta(days=DAYS)).strftime("%Y-%m-%d")
    rows, seen, offset, full = [], set(), 0, {}
    total = None
    while True:
        d = get({"start": start, "limit": 1000, "offset": offset})
        res = d.get("results") or []
        total = d.get("total", total)
        for t in res:
            tid = t.get("ticket_id")
            if not tid or tid in seen or not t.get("coords"):
                continue
            seen.add(tid)
            try:
                lon, lat = float(t["coords"][0]), float(t["coords"][1])
            except (TypeError, ValueError):
                continue
            if not (99.5 < lon < 101.5 and 13.0 < lat < 14.5):
                continue
            desc = (t.get("description") or "").strip()
            full[tid] = desc[:600]
            addr = t.get("address") or ""
            m = re.search(r"เขต\s*([^\s,\u200b]+)", addr)
            rows.append([
                tid, round(lon, 5), round(lat, 5),
                epoch_min(t["timestamp"]), epoch_min(t.get("last_activity") or t["timestamp"]),
                STATES.get(t.get("state"), "other"), t.get("state") or "",
                classify(desc), DISTRICTS.get(m.group(1), "") if m else "",
                desc[:160], short_photo(t.get("photo_url")), short_photo(t.get("after_photo")),
                t.get("star") or 0, int(t.get("count_reopen") or 0), t.get("org") or "",
            ])
        print(f"offset {offset}: +{len(res)} (kept {len(rows)}/{total})", file=sys.stderr)
        if len(res) < 1000:
            break
        offset += 1000
        time.sleep(0.5)  # be polite
    out = {
        "generated": int(time.time()), "days": DAYS, "source": API,
        "photoPrefix": PHOTO_PREFIX,
        "fields": ["id", "lon", "lat", "created", "updated", "bucket", "state", "cat",
                   "district", "desc", "photo", "after", "star", "reopen", "org"],
        "rows": rows,
        "_full": full,  # consumed (and removed) by translate.py
    }
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    tmp = OUT + ".tmp"
    with open(tmp, "w") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(tmp, OUT)
    print(f"wrote {len(rows)} tickets -> {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
