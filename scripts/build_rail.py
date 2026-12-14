#!/usr/bin/env python3
"""Build site/data/projects/rail.json: Bangkok rail lines under construction, with the open
network as thin context. Geometry: research/rail-osm.geojson (OSM lines grouped by name) and, for
the Light Red extension (no construction geometry in OSM), the existing SRT tracks from
cache/cp.geojson routed between stations. Facts: research/rail-lines.md."""
import heapq, json
from shapely.geometry import LineString, MultiLineString, shape, mapping
from shapely.ops import linemerge, unary_union

R = json.load(open("research/rail-osm.geojson"))["features"]
def grp(pred):
    gs = [shape(f["geometry"]) for f in R if pred(f["properties"])]
    return unary_union(gs)

# --- Light Red extension: shortest path over OSM railway=rail ---
cp = json.load(open("cache/cp.geojson"))["features"]
G = {}
def node(c): return (round(c[0], 6), round(c[1], 6))
for f in cp:
    if f["properties"].get("railway") != "rail" or f["geometry"]["type"] != "LineString": continue
    cs = [node(c) for c in f["geometry"]["coordinates"]]
    for a, b in zip(cs, cs[1:]):
        w = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
        G.setdefault(a, []).append((b, w)); G.setdefault(b, []).append((a, w))
def nearest(lon, lat): return min(G, key=lambda n: (n[0] - lon) ** 2 + (n[1] - lat) ** 2)
def path(a, b):
    s, t = nearest(*a), nearest(*b); dist = {s: 0}; prev = {}; q = [(0, s)]
    while q:
        d, u = heapq.heappop(q)
        if u == t: break
        if d > dist[u]: continue
        for v, w in G[u]:
            if d + w < dist.get(v, 1e9): dist[v] = d + w; prev[v] = u; heapq.heappush(q, (d + w, v))
    out = [t]
    while out[-1] != s: out.append(prev[out[-1]])
    return LineString(out[::-1])
TALING_CHAN, SALAYA, THONBURI = (100.440083, 13.789269), (100.3243341, 13.8025019), (100.4787743, 13.7606966)
light_red_ext = MultiLineString([path(TALING_CHAN, SALAYA), path(TALING_CHAN, THONBURI)])

KX, KY = 111320 * 0.9716, 110574
def coords(g):
    parts = list(getattr(g, "geoms", [g]))
    return [[[round(x, 5), round(y, 5)] for x, y in p.simplify(0.00003).coords] for p in parts if p.length > 0]

SRC = {
    "mrta": "https://www.mrta.co.th/th/news-release/41806",
    "orange_e": "https://www.nationthailand.com/news/general/40074320",
    "orange_w": "https://www.posttoday.com/smart-city/745111",
    "purple_s": "https://www.nationthailand.com/news/general/40072481",
    "red_ext": "https://www.khaosodenglish.com/news/2026/05/22/thailand-signs-contracts-for-red-line-extensions-to-thammasat-salaya/",
    "red_ntp": "https://www.dailynews.co.th/news/6053238/",
    "pink": "https://www.nationthailand.com/news/general/40051358",
    "yellow": "https://mgronline.com/business/detail/9660000088502",
}

def F(geom, status, tier, color, name_en, name_th, label_en, label_th, det_en, det_th, src, length_m=None, budget=None):
    p = {"status": status, "tier": tier, "color": color, "name_en": name_en, "name_th": name_th,
         "label_en": label_en, "label_th": label_th, "detail_en": det_en, "detail_th": det_th}
    if src: p["source"] = src
    if length_m: p["length_m"] = length_m
    if budget: p["budget_thb"] = budget
    return {"type": "Feature", "properties": p, "geometry": {"type": "MultiLineString", "coordinates": coords(geom)}}

C = {"orange": "#f07c1b", "purple": "#7b3fa0", "pink": "#e0619d", "yellow": "#e6b800", "blue": "#1f4e9c",
     "sukhumvit": "#6aaa1e", "silom": "#00805e", "gold": "#b8952e", "darkred": "#8e1b2c", "lightred": "#d9535f", "arl": "#9a4a6a"}

name = lambda n: (lambda p: p["name"] == n)
nameth = lambda n: (lambda p: p["name_th"] == n)
feats = [
 F(grp(lambda p: p["railway"] == "construction" and p["name_th"] == "รถไฟฟ้ามหานคร สายสีส้ม"), "building", "core", C["orange"],
   "MRT Orange Line East: Thailand Cultural Centre → Yaek Rom Klao", "สายสีส้มตะวันออก ศูนย์วัฒนธรรมฯ → แยกร่มเกล้า",
   "Orange Line East · opens 2027–28", "สายสีส้มตะวันออก · เปิด 2570–71",
   "22.5 km, 17 stations (10 underground, 7 elevated), linking the Blue, Yellow and Pink lines. Civil works are complete; overall progress 76.56% (end Oct 2026). The first Siemens train shipped from Turkey in Nov 2026. Plan: free public trial Dec 2027, paid service Jan 2028.",
   "ระยะทาง 22.5 กม. 17 สถานี (ใต้ดิน 10 ยกระดับ 7) เชื่อมสายสีน้ำเงิน เหลือง และชมพู งานโยธาแล้วเสร็จ ความก้าวหน้ารวม 76.56% (ต.ค. 2569) รถขบวนแรกจาก Siemens ออกจากตุรกี พ.ย. 2569 แผน: ทดลองให้บริการฟรี ธ.ค. 2570 เก็บค่าโดยสาร ม.ค. 2571",
   SRC["orange_e"], 22_500, 82_900_000_000),
 F(grp(nameth("รถไฟฟ้าสายสีส้มตะวันตก ช่วงศูนย์วัฒนธรรมฯ-บางขุนนนท์")), "building", "core", C["orange"],
   "MRT Orange Line West: Bang Khun Non → Thailand Cultural Centre", "สายสีส้มตะวันตก บางขุนนนท์ → ศูนย์วัฒนธรรมฯ",
   "Orange Line West · 2030", "สายสีส้มตะวันตก · 2573",
   "13.4 km, fully underground, 11 stations including Siriraj, Sanam Luang and Democracy Monument, passing under the Chao Phraya. Built and run by BEM (PPP), civil works by Ch. Karnchang. 38.5% complete (end Oct 2026); tunnel boring planned from about Mar 2027. Target opening Jul 2030.",
   "ใต้ดินตลอดสาย 13.4 กม. 11 สถานี เช่น ศิริราช สนามหลวง อนุสาวรีย์ประชาธิปไตย ลอดใต้แม่น้ำเจ้าพระยา BEM ก่อสร้างและเดินรถ (PPP) งานโยธาโดย ช.การช่าง ความก้าวหน้า 38.5% (ต.ค. 2569) เริ่มเจาะอุโมงค์ราว มี.ค. 2570 เป้าหมายเปิด ก.ค. 2573",
   SRC["mrta"], 13_400),
 F(grp(lambda p: p["railway"] == "construction" and "สายสีม่วงใต้" in p["name_th"]), "building", "core", C["purple"],
   "MRT Purple Line South: Tao Poon → Khru Nai", "สายสีม่วงใต้ เตาปูน → ครุใน",
   "Purple Line South · 2029–30", "สายสีม่วงใต้ · 2572–73",
   "23.6 km, 17 stations (10 underground) through the old city and under the Chao Phraya to Rat Burana and Khru Nai. Civil works 79.35% (end Sep 2026); the operations and trains contract has not been tendered yet. Plan: Tao Poon → National Library in 2029, full line Nov 2030.",
   "ระยะทาง 23.6 กม. 17 สถานี (ใต้ดิน 10) ผ่านเกาะรัตนโกสินทร์ ลอดแม่น้ำเจ้าพระยา ถึงราษฎร์บูรณะและครุใน งานโยธา 79.35% (ก.ย. 2569) ยังไม่ได้ประมูลสัญญาเดินรถและจัดหาขบวนรถ แผน: เตาปูน – หอสมุดแห่งชาติ ปี 2572 ตลอดสาย พ.ย. 2573",
   SRC["purple_s"], 23_600),
 F(grp(lambda p: p["railway"] == "construction" and "รังสิต - มหาวิทยาลัยธรรมศาสตร์" in p["name_th"]), "building", "core", C["darkred"],
   "SRT Dark Red extension: Rangsit → Thammasat (Rangsit)", "สายสีแดงเข้ม ส่วนต่อขยาย รังสิต → ธรรมศาสตร์ ศูนย์รังสิต",
   "Dark Red ext. · 2029", "สายสีแดงเข้ม ส่วนต่อขยาย · 2572",
   "8.84 km, 4 new stations: Khlong Nueng, Bangkok University, Chiang Rak and Thammasat. Contract signed 19 May 2026 (Unique Engineering, THB 6.06 bn), construction started Jul 2026. Planned opening Jul 2029.",
   "ระยะทาง 8.84 กม. เพิ่ม 4 สถานี คลองหนึ่ง มหาวิทยาลัยกรุงเทพ เชียงราก ธรรมศาสตร์ ลงนามสัญญา 19 พ.ค. 2569 (ยูนิค เอ็นจิเนียริ่ง 6,057 ล้านบาท) เริ่มก่อสร้าง ก.ค. 2569 แผนเปิด ก.ค. 2572",
   SRC["red_ext"], 8_840, 6_057_000_000),
 F(light_red_ext, "building", "core", C["lightred"],
   "SRT Light Red extensions: Taling Chan → Salaya and → Siriraj", "สายสีแดงอ่อน ส่วนต่อขยาย ตลิ่งชัน → ศาลายา และ → ศิริราช",
   "Light Red ext. · 2029", "สายสีแดงอ่อน ส่วนต่อขยาย · 2572",
   "About 20.5 km in two directions from Taling Chan: west to Salaya and east to Siriraj Hospital (link to the Orange Line), plus infill stations. Contract signed 19 May 2026 (UT JV, THB 14.72 bn), construction started Jul 2026. Planned opening Jul 2029. Drawn along the existing SRT tracks; the station list is still unclear between sources.",
   "ราว 20.5 กม. สองทิศทางจากตลิ่งชัน ไปศาลายา และไปโรงพยาบาลศิริราช (เชื่อมสายสีส้ม) พร้อมสถานีเพิ่มเติม ลงนามสัญญา 19 พ.ค. 2569 (กิจการร่วมค้ายูที 14,720 ล้านบาท) เริ่มก่อสร้าง ก.ค. 2569 แผนเปิด ก.ค. 2572 เส้นลากตามทางรถไฟเดิม รายชื่อสถานียังไม่ตรงกันระหว่างแหล่งข้อมูล",
   SRC["red_ext"], 20_500, 14_720_000_000),
]
# open network as thin context
OPEN = [
 (name("BTS Sukhumvit Line"), "sukhumvit", "BTS Sukhumvit Line", "บีทีเอส สายสุขุมวิท"),
 (lambda p: p["name"] in ("BTS Silom Line", "รถไฟฟ้าบีทีเอส สายสีลม"), "silom", "BTS Silom Line", "บีทีเอส สายสีลม"),
 (name("MRT Blue Line"), "blue", "MRT Blue Line", "สายสีน้ำเงิน"),
 (name("MRT Purple Line"), "purple", "MRT Purple Line", "สายสีม่วง"),
 (lambda p: p["name"] == "MRT Yellow Line" and p["railway"] == "monorail" and not p["construction"], "yellow", "MRT Yellow Line (monorail)", "สายสีเหลือง (โมโนเรล)"),
 (lambda p: p["name"].startswith("MRT Pink Line"), "pink", "MRT Pink Line (monorail)", "สายสีชมพู (โมโนเรล)"),
 (name("Gold Line"), "gold", "Gold Line", "สายสีทอง"),
 (name("Dark Red Line"), "darkred", "SRT Dark Red Line", "สายสีแดงเข้ม"),
 (name("Light Red Line"), "lightred", "SRT Light Red Line", "สายสีแดงอ่อน"),
]
for pred, col, en, th in OPEN:
    feats.append(F(grp(pred), "done", "related", C[col], en, th, "", "",
                   "Open line, shown for context.", "เส้นทางที่เปิดให้บริการแล้ว แสดงเพื่อประกอบ", None))
pink = next(f for f in feats if f["properties"]["name_en"].startswith("MRT Pink"))
pink["properties"].update(detail_en="Monorail, about 34.5 km, Nonthaburi Civic Center → Min Buri, open since 2023–24. The 2-station Muang Thong Thani branch opened 17 Jun 2025. No further extension is approved.",
                          detail_th="โมโนเรล ราว 34.5 กม. ศูนย์ราชการนนทบุรี → มีนบุรี เปิดปี 2566–67 ส่วนต่อขยายเมืองทองธานี 2 สถานี เปิด 17 มิ.ย. 2568 ยังไม่มีส่วนต่อขยายอื่นที่อนุมัติ", source=SRC["pink"])
yel = next(f for f in feats if f["properties"]["name_en"].startswith("MRT Yellow"))
yel["properties"].update(detail_en="Monorail, about 30 km Lat Phrao → Samrong, open since Jul 2023. The short extension to Ratchayothin has lapsed.",
                         detail_th="โมโนเรล ราว 30 กม. ลาดพร้าว → สำโรง เปิด ก.ค. 2566 ส่วนต่อขยายไปรัชโยธินไม่ได้ดำเนินการต่อ", source=SRC["yellow"])

doc = {
 "id": "rail", "icon": "🚇", "asOf": "14 Dec 2026",
 "title": {"en": "New MRT, BTS & Red Line routes", "th": "รถไฟฟ้าสายใหม่"},
 "tagline": {"en": "≈ 89 km of rail under construction", "th": "รถไฟฟ้ากำลังก่อสร้างราว 89 กม."},
 "relatedLabel": {"en": "Open lines (thin)", "th": "สายที่เปิดแล้ว (เส้นบาง)"},
 "summary": {
  "en": "Five rail projects are being built in and around Bangkok, about 89 km in total. The eastern Orange Line (Thailand Cultural Centre → Min Buri) is the next to open: its tunnels and viaducts are finished and trains are on the way, with free trial rides planned for December 2027. The Purple Line is being extended south through the old city to Khru Nai (2029–30), the western Orange Line will run under the river to Bang Khun Non (2030), and the SRT Red Lines are being extended to Thammasat Rangsit, Salaya and Siriraj (2029).\n\nSeveral more lines are only plans: the Red Line \"Missing Link\" into central Bangkok (about 2035), the Brown, Grey and Silver lines, and Green Line extensions. They are not drawn because no route is fixed.",
  "th": "ขณะนี้มีโครงการรถไฟฟ้า 5 โครงการกำลังก่อสร้างในกรุงเทพฯ และปริมณฑล รวมราว 89 กม. สายสีส้มตะวันออก (ศูนย์วัฒนธรรมฯ – มีนบุรี) จะเปิดเป็นสายถัดไป งานอุโมงค์และทางยกระดับเสร็จแล้ว รถกำลังทยอยส่งมอบ มีแผนทดลองให้บริการฟรี ธ.ค. 2570 สายสีม่วงกำลังต่อขยายลงใต้ผ่านเกาะรัตนโกสินทร์ถึงครุใน (2572–73) สายสีส้มตะวันตกจะลอดแม่น้ำไปบางขุนนนท์ (2573) และรถไฟชานเมืองสายสีแดงกำลังต่อขยายไปธรรมศาสตร์ รังสิต ศาลายา และศิริราช (2572)\n\nอีกหลายสายยังเป็นเพียงแผน ได้แก่ สายสีแดง Missing Link เข้าใจกลางเมือง (ราว 2578) สายสีน้ำตาล สีเทา สีเงิน และส่วนต่อขยายสายสีเขียว จึงยังไม่แสดงบนแผนที่เพราะแนวเส้นทางยังไม่แน่นอน",
 },
 "facts": [
  {"value": {"en": "≈ 89 km", "th": "≈ 89 กม."}, "label": {"en": "of new rail line under construction", "th": "รถไฟฟ้าที่กำลังก่อสร้าง"}},
  {"value": {"en": "5", "th": "5"}, "label": {"en": "rail projects under construction", "th": "โครงการที่กำลังก่อสร้าง"}},
  {"value": {"en": "76.56%", "th": "76.56%"}, "label": {"en": "Orange Line East complete (Oct 2026)", "th": "ความก้าวหน้าสายสีส้มตะวันออก (ต.ค. 2569)"}},
  {"value": {"en": "Dec 2027", "th": "ธ.ค. 2570"}, "label": {"en": "next new line: Orange East free trial", "th": "สายใหม่ถัดไป: สีส้มตะวันออก ทดลองฟรี"}},
 ],
 "timeline": [
  {"date": "1 Jan 2027", "en": "17–45 baht per-trip fare cap starts on 8 lines (20-baht flat fare cancelled)", "th": "เพดานค่าโดยสาร 17–45 บาท 8 สาย (ยกเลิก 20 บาทตลอดสาย)"},
  {"date": "~Mar 2027", "en": "Orange West tunnel boring starts", "th": "เริ่มเจาะอุโมงค์สายสีส้มตะวันตก"},
  {"date": "Dec 2027", "en": "Orange East: free public trial", "th": "สายสีส้มตะวันออก ทดลองให้บริการฟรี"},
  {"date": "Jan 2028", "en": "Orange East: paid service", "th": "สายสีส้มตะวันออก เก็บค่าโดยสาร"},
  {"date": "2029", "en": "Purple South: Tao Poon → National Library", "th": "สายสีม่วงใต้ เตาปูน – หอสมุดแห่งชาติ"},
  {"date": "Jul 2029", "en": "Red Line extensions open", "th": "เปิดส่วนต่อขยายสายสีแดง"},
  {"date": "Jul 2030", "en": "Orange West: full Orange Line Bang Khun Non – Min Buri", "th": "สายสีส้มตะวันตก เปิดครบตลอดสาย"},
  {"date": "Nov 2030", "en": "Purple South full line to Khru Nai", "th": "สายสีม่วงใต้ตลอดสาย"},
  {"date": "~2033", "en": "Silver Line and Green Line Bang Wa – Taling Chan (plans)", "th": "สายสีเงิน และสายสีเขียว บางหว้า – ตลิ่งชัน (แผน)"},
  {"date": "~2035", "en": "Red Line Missing Link (plan)", "th": "สายสีแดง Missing Link (แผน)"},
 ],
 "note": {
  "en": "Lines come from OpenStreetMap, where both tracks are often mapped, and the Light Red extension is drawn along the existing SRT tracks. Lengths in the cards are official figures. Opening dates are agency targets and have slipped before.",
  "th": "เส้นทางจาก OpenStreetMap ซึ่งมักลากรางทั้งสองราง ส่วนต่อขยายสายสีแดงอ่อนลากตามทางรถไฟเดิม ความยาวในการ์ดเป็นตัวเลขทางการ วันเปิดเป็นเป้าหมายของหน่วยงาน ซึ่งเคยเลื่อนมาแล้ว",
 },
 "nearMeters": 0,
 "sources": [
  {"title": "MRTA news release, 11 Nov 2026: Orange East 76.56%, West 38.50% (TH)", "url": SRC["mrta"]},
  {"title": "The Nation, 6 Dec 2026: Orange East trial in 2027, stations", "url": SRC["orange_e"]},
  {"title": "Daily News, 16 Nov 2026: first Orange train shipped (TH)", "url": "https://www.dailynews.co.th/news/6362791/"},
  {"title": "InfoQuest, 19 Oct 2026: MRTA opening plan (TH)", "url": "https://www.infoquest.co.th/2026/665489"},
  {"title": "PostToday: Orange West progress, tunnel boring 2027 (TH)", "url": SRC["orange_w"]},
  {"title": "The Nation: Orange and Purple lines by 2030", "url": SRC["purple_s"]},
  {"title": "Thairath, 9 Jul 2026: Purple South progress (TH)", "url": "https://www.thairath.co.th/news/governmentpolicy/2945218"},
  {"title": "Khaosod English, 22 May 2026: Red Line extension contracts", "url": SRC["red_ext"]},
  {"title": "Daily News, 24 Jul 2026: Red extensions start (TH)", "url": SRC["red_ntp"]},
  {"title": "MGR Online, 8 Apr 2026: Red Missing Link timeline (TH)", "url": "https://mgronline.com/business/detail/9690000033761"},
  {"title": "Pattaya Mail, 22 Aug 2026: Grey and Silver lines, Brown delays", "url": "https://www.pattayamail.com/latestnews/news/thailand-moves-ahead-with-two-new-mrt-lines-targeting-cabinet-approval-in-2028-562321"},
  {"title": "SC Asset, Dec 2026: 17–45 baht fare cap from 1 Jan 2027 (TH)", "url": "https://www.scasset.com/th/blog/research-and-knowledge/train-fare-20-45-baht/"},
  {"title": "The Nation: Pink Line Muang Thong Thani branch opens", "url": SRC["pink"]},
  {"title": "MGR Online: Yellow Line Ratchayothin extension ended (TH)", "url": SRC["yellow"]},
  {"title": "Rail geometry © OpenStreetMap contributors (ODbL)", "url": "https://www.openstreetmap.org/copyright"},
 ],
 "features": {"type": "FeatureCollection", "features": feats},
}
for f in feats: print(f["properties"]["name_en"][:45], sum(len(p) for p in f["geometry"]["coordinates"]))
json.dump(doc, open("site/data/projects/rail.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("ok", len(feats))
