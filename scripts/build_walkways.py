#!/usr/bin/env python3
"""Build site/data/projects/chao-phraya.json: Chao Phraya riverside walkways.
Geometry: the OSM Chao Phraya water polygon (cache/cp.geojson, osmium export of a local extract),
split into east and west bank lines and cut between landmarks from research/chao-phraya-walkways.md."""
import json
from shapely.geometry import LineString, Point, shape
from shapely.ops import substring, unary_union

d = json.load(open("cache/cp.geojson"))
polys = [shape(f["geometry"]) for f in d["features"]
         if f["properties"].get("water") == "river" and f["geometry"]["type"] == "MultiPolygon"]
river = unary_union([p for p in polys if p.area * 1.2e10 / 1e6 > 2 and 100.4 < p.bounds[0] < 100.52]).buffer(0)
river = max(getattr(river, "geoms", [river]), key=lambda g: g.area)

# split the outline at its northern- and southern-most points into two bank chains
ring = list(river.exterior.coords)[:-1]
iN = max(range(len(ring)), key=lambda i: ring[i][1]); iS = min(range(len(ring)), key=lambda i: ring[i][1])
a, b = sorted((iN, iS))
c1 = LineString(ring[a:b + 1]); c2 = LineString(ring[b:] + ring[:a + 1])
wat_arun = Point(100.48851, 13.74390)
WEST, EAST = (c1, c2) if c1.distance(wat_arun) < c2.distance(wat_arun) else (c2, c1)

KX, KY = 111320 * 0.9716, 110574
def metres(g):
    c = list(g.coords)
    return sum((((q[0] - p[0]) * KX) ** 2 + ((q[1] - p[1]) * KY) ** 2) ** 0.5 for p, q in zip(c, c[1:]))
def bank(side, p, q):
    line = WEST if side == "W" else EAST
    da, db = sorted((line.project(Point(p[1], p[0])), line.project(Point(q[1], q[0]))))
    return substring(line, da, db).simplify(0.00002)
def across(p):
    """short line from the east bank to the west bank, nearest to point p (lat, lon)"""
    pt = Point(p[1], p[0])
    return LineString([EAST.interpolate(EAST.project(pt)), WEST.interpolate(WEST.project(pt))])

A = {  # (lat, lon) from research/chao-phraya-walkways.md section 3
    "rama7": (13.81403, 100.51389), "pinklao": (13.76203, 100.49087), "blue": (13.8058, 100.5176),
    "krungthon": (13.78103, 100.50248), "skypark": (13.73897, 100.49850), "kalayanamit": (13.74009, 100.49124),
    "siriraj": (13.75782, 100.48538), "sawasdee": (13.73620, 100.50931),
}
S = {
    "nation23": "https://www.nationthailand.com/thailand/general/40025580",
    "tpbsw": "https://www.thaipbsworld.com/around-thailand/why-bangkoks-chao-phraya-promenade-is-still-a-dream",
    "dn22": "https://www.dailynews.co.th/news/1841526/",
    "dn23": "https://www.dailynews.co.th/news/2843760/",
    "thaiger": "https://thethaiger.com/news/national/bangkok-and-royal-thai-navy-collaborate-on-riverfront-walkway-project",
    "skypark": "https://www.thaipbs.or.th/news/content/293992",
    "dn25": "https://www.dailynews.co.th/news/5035700/",
    "thaipr": "https://www.thaipr.net/?p=3724911",
    "thairath": "https://en.thairath.co.th/news/politic/2952567",
    "bridge": "https://www.nationthailand.com/thailand/bangkok/40069336",
}

def feat(g, status, name_en, name_th, label_en, label_th, det_en, det_th, src, budget=None, length=True):
    p = {"status": status, "tier": "core", "name_en": name_en, "name_th": name_th, "label_en": label_en, "label_th": label_th,
         "detail_en": det_en, "detail_th": det_th, "source": S[src]}
    if length: p["length_m"] = round(metres(g))
    if budget: p["budget_thb"] = budget
    return {"type": "Feature", "properties": p,
            "geometry": {"type": "LineString", "coordinates": [[round(x, 5), round(y, 5)] for x, y in g.coords]}}

PROM_EN = ("The 14 km promenade (7 km on each bank, Rama VII → Pinklao bridges, about THB 8.4 bn) was never built. "
           "Courts suspended it in 2020 and halted it in March 2023 pending public hearings, an environmental study and "
           "Marine and Fine Arts Department permits; BMA did not appeal and Governor Chadchart called it not worth it.")
PROM_TH = ("ทางเลียบแม่น้ำเจ้าพระยา 14 กม. (ฝั่งละ 7 กม. สะพานพระราม 7 – พระปิ่นเกล้า ราว 8,400 ล้านบาท) ไม่เคยได้ก่อสร้าง "
           "ศาลปกครองสั่งระงับในปี 2563 และพิพากษาให้ระงับเมื่อ มี.ค. 2566 จนกว่าจะรับฟังความเห็นประชาชน ทำรายงานสิ่งแวดล้อม "
           "และได้รับอนุญาตจากกรมเจ้าท่าและกรมศิลปากร กทม. ไม่อุทธรณ์ และผู้ว่าฯ ชัชชาติระบุว่าไม่คุ้มค่า")
feats = [
 feat(bank("E", A["rama7"], A["pinklao"]), "shelved", "Riverside promenade, east bank (shelved)", "ทางเลียบเจ้าพระยา ฝั่งพระนคร (ระงับ)",
      "14 km promenade · halted by court", "ทางเลียบ 14 กม. · ศาลสั่งระงับ", PROM_EN, PROM_TH, "nation23"),
 feat(bank("W", A["rama7"], A["pinklao"]), "shelved", "Riverside promenade, west bank (shelved)", "ทางเลียบเจ้าพระยา ฝั่งธนบุรี (ระงับ)",
      "14 km promenade · halted by court", "ทางเลียบ 14 กม. · ศาลสั่งระงับ", PROM_EN, PROM_TH, "tpbsw"),
 feat(bank("W", A["blue"], A["krungthon"]), "planned", "Bang Phlat riverside path", "โครงการพัฒนาพื้นที่ริมแม่น้ำเจ้าพระยา เขตบางพลัด",
      "Bang Phlat path · 264 M ฿", "ริมน้ำบางพลัด · 264 ล้าน",
      "Walk and bike path behind the existing flood wall, from the MRT Blue Line bridge to Krung Thon Bridge (3.5 km in 2025; about 3 km to Wat Thepakorn in 2026). THB 264.3 M for FY2026–27, awaiting e-bidding in May 2026. Bang O mosque residents oppose it (complaints Feb and Aug 2026); reports conflict on whether BMA paused it after the June 2026 election. Line drawn on the riverbank; the exact alignment is not published.",
      "ทางเดินและทางจักรยานด้านหลังเขื่อนเดิม จากสะพานรถไฟฟ้าสายสีน้ำเงินถึงสะพานกรุงธน (3.5 กม. ตามข้อมูลปี 2568 หรือราว 3 กม. ถึงวัดเทพากร ตามข้อมูลปี 2569) งบ 264.3 ล้านบาท ปีงบ 2569–2570 รอประกวดราคา e-bidding (พ.ค. 2569) ชุมชนมัสยิดบางอ้อคัดค้าน (ร้องเรียน ก.พ. และ ส.ค. 2569) ข่าวยังขัดกันว่า กทม. ชะลอโครงการหลังการเลือกตั้ง มิ.ย. 2569 หรือไม่ เส้นลากตามแนวตลิ่ง ยังไม่มีแนวเส้นทางจริงเผยแพร่",
      "thaipr", 264_268_000),
 feat(bank("W", A["skypark"], A["kalayanamit"]), "done", "Kudi Chin riverside walk", "ทางเดินริมน้ำย่านกะดีจีน–กุฎีจีน",
      "Kudi Chin walk · open", "ทางเดินกุฎีจีน · เปิดแล้ว",
      "Riverside boardwalk from under Phra Pok Klao Bridge past Wat Prayurawong, Santa Cruz Church and Kian Un Keng Shrine to Wat Kalayanamit. Bangkok 250 project, contract Sep 2021 – Sep 2022, open by Oct 2023. Length and budget were not published.",
      "ทางเดินริมน้ำจากใต้สะพานพระปกเกล้า ผ่านวัดประยุรวงศาวาส โบสถ์ซางตาครู้ส ศาลเจ้าเกียนอันเกง ถึงวัดกัลยาณมิตร โครงการกรุงเทพฯ 250 สัญญา ก.ย. 2564 – ก.ย. 2565 เปิดใช้แล้ว ต.ค. 2566 ไม่มีการเผยแพร่ความยาวและงบประมาณ",
      "dn23"),
 feat(bank("W", A["kalayanamit"], A["siriraj"]), "planned", "Thonburi heritage walk: Wat Kalayanamit → Wat Arun → Siriraj", "ทางเดินริมน้ำ วัดกัลยาณมิตร – วัดอรุณ – ศิริราช",
      "Wat Arun walk · plan", "ทางเดินวัดอรุณ · แผน",
      "Planned extension past Wichai Prasit Fort (Navy land), Wat Arun and Wat Rakhang to Wang Lang and Siriraj. BMA and the Royal Thai Navy set up a joint committee in Oct 2023; no design, budget or construction found since.",
      "แผนต่อขยายผ่านป้อมวิไชยประสิทธิ์ (พื้นที่กองทัพเรือ) วัดอรุณ วัดระฆัง ถึงวังหลังและศิริราช กทม. และกองทัพเรือตั้งคณะทำงานร่วม ต.ค. 2566 ยังไม่พบแบบ งบประมาณ หรือการก่อสร้างหลังจากนั้น",
      "thaiger"),
 feat(across(A["skypark"]), "done", "Chao Phraya Sky Park", "สวนลอยฟ้าเจ้าพระยา",
      "Sky Park", "สวนลอยฟ้า",
      "280 m park and walkway on the unused middle span of Phra Pok Klao Bridge, opened 25 Jun 2020. Links the Kudi Chin walk with Phra Nakhon.",
      "สวนและทางเดินยาว 280 ม. บนสะพานด้วน (ช่วงกลางสะพานพระปกเกล้า) เปิด 25 มิ.ย. 2563 เชื่อมทางเดินกุฎีจีนกับฝั่งพระนคร",
      "skypark", length=False),
 feat(across(A["sawasdee"]), "planned", "Song Wat – Khlong San pedestrian & bike bridge", "สะพานคนเดินและจักรยาน ทรงวาด – คลองสาน",
      "Walk/bike bridge · 2030", "สะพานคนเดิน · 2573",
      "Planned 300 m pedestrian and cycle bridge from Sawasdee pier on Song Wat Rd to Khlong San, over THB 1 bn. Design and environmental study by Chulalongkorn University; construction 2028 if funded, target opening 2030. Position approximate.",
      "สะพานคนเดินและจักรยานยาว 300 ม. จากท่าเรือสวัสดี ถนนทรงวาด ไปฝั่งคลองสาน วงเงินกว่า 1,000 ล้านบาท จุฬาฯ ออกแบบและศึกษาผลกระทบสิ่งแวดล้อม ก่อสร้างปี 2571 หากได้งบ เป้าหมายเปิดปี 2573 ตำแหน่งโดยประมาณ",
      "bridge", 1_000_000_000, length=False),
]
doc = {
 "id": "chao-phraya", "icon": "🚶", "asOf": "14 Dec 2026",
 "title": {"en": "Chao Phraya riverside walks", "th": "ทางเดินริมแม่น้ำเจ้าพระยา"},
 "tagline": {"en": "Shelved 14 km promenade, small walks instead", "th": "ทางเลียบ 14 กม. ถูกระงับ เหลือโครงการช่วงสั้น"},
 "summary": {
  "en": "Bangkok has discussed a continuous public walkway along the Chao Phraya for a decade. In 2015 the government backed a 14 km riverside promenade on both banks between Rama VII and Pinklao bridges, the first stage of a 57 km plan. Critics warned it would narrow the river, harm heritage sites and displace communities. Courts suspended it in 2020 and halted it in 2023, and it was never built.\n\nSince then the city has pursued smaller pieces. A riverside walk at Kudi Chin in Thonburi is open. An extension past Wat Arun to Siriraj is still a plan. A 264-million-baht riverside path in Bang Phlat awaits construction amid local opposition. A pedestrian bridge from Song Wat to Khlong San targets 2030.",
  "th": "กรุงเทพฯ พูดถึงทางเดินสาธารณะต่อเนื่องริมแม่น้ำเจ้าพระยามากว่าสิบปี ในปี 2558 รัฐบาลสนับสนุนโครงการทางเลียบแม่น้ำเจ้าพระยาระยะนำร่อง 14 กม. สองฝั่งแม่น้ำ ช่วงสะพานพระราม 7 ถึงสะพานพระปิ่นเกล้า ซึ่งเป็นส่วนแรกของแผน 57 กม. ฝ่ายคัดค้านเตือนว่าจะทำให้แม่น้ำแคบลง กระทบโบราณสถาน และชุมชนริมน้ำ ศาลปกครองสั่งระงับในปี 2563 และพิพากษาให้ระงับในปี 2566 โครงการจึงไม่เคยได้ก่อสร้าง\n\nหลังจากนั้น กทม. หันมาทำทีละช่วงขนาดเล็ก ทางเดินริมน้ำย่านกะดีจีนฝั่งธนบุรีเปิดใช้แล้ว ส่วนต่อขยายผ่านวัดอรุณถึงศิริราชยังเป็นแผน โครงการริมน้ำเขตบางพลัดวงเงิน 264 ล้านบาทรอการก่อสร้างท่ามกลางเสียงคัดค้านของชุมชน และสะพานคนเดินทรงวาด–คลองสานตั้งเป้าเปิดปี 2573",
 },
 "facts": [
  {"value": {"en": "14 km", "th": "14 กม."}, "label": {"en": "promenade pilot, both banks — never built", "th": "ทางเลียบระยะนำร่อง 2 ฝั่ง — ไม่เคยสร้าง"}},
  {"value": {"en": "~8.4 bn ฿", "th": "~8,400 ล้าน"}, "label": {"en": "its estimated cost (reports range 8–14 bn)", "th": "ค่าก่อสร้างโดยประมาณ (บางแหล่ง 8,000–14,000 ล้าน)"}},
  {"value": {"en": "9 Mar 2023", "th": "9 มี.ค. 2566"}, "label": {"en": "court halts it pending hearings and EIA", "th": "ศาลพิพากษาระงับจนกว่าจะรับฟังความเห็นและทำ EIA"}},
  {"value": {"en": "264 M ฿", "th": "264 ล้าน"}, "label": {"en": "Bang Phlat riverside path, 3–3.5 km", "th": "ทางริมน้ำเขตบางพลัด 3–3.5 กม."}},
 ],
 "timeline": [
  {"date": "May 2015", "en": "Cabinet backs the 14 km Rama VII – Pinklao pilot", "th": "ครม. เห็นชอบกรอบโครงการ ช่วงนำร่อง 14 กม."},
  {"date": "Nov 2018", "en": "Civic groups sue at the Administrative Court", "th": "ภาคประชาสังคมยื่นฟ้องศาลปกครองกลาง"},
  {"date": "Feb 2020", "en": "Court injunction suspends the works", "th": "ศาลมีคำสั่งคุ้มครองชั่วคราว ระงับการก่อสร้าง"},
  {"date": "Jun 2020", "en": "Chao Phraya Sky Park opens", "th": "เปิดสวนลอยฟ้าเจ้าพระยา"},
  {"date": "Mar 2023", "en": "Court halts the promenade; BMA does not appeal", "th": "ศาลพิพากษาระงับโครงการ กทม. ไม่อุทธรณ์"},
  {"date": "Oct 2023", "en": "Kudi Chin walk open; BMA–Navy committee for the Wat Arun extension", "th": "ทางเดินกุฎีจีนเปิดใช้ ตั้งคณะทำงาน กทม.–กองทัพเรือ ต่อขยายถึงวัดอรุณ"},
  {"date": "Aug 2025", "en": "Bang Phlat path public hearing", "th": "รับฟังความเห็นโครงการริมน้ำบางพลัด"},
  {"date": "May 2026", "en": "Bang Phlat: THB 264 M procurement; opposition grows", "th": "บางพลัด: จัดซื้อจัดจ้าง 264 ล้านบาท ชุมชนคัดค้าน"},
  {"date": "2030", "en": "Target: Song Wat – Khlong San footbridge", "th": "เป้าหมาย: สะพานคนเดินทรงวาด – คลองสาน"},
 ],
 "note": {
  "en": "Lines follow the riverbank (OpenStreetMap) between landmarks named in the sources; no official alignment maps are published. Private riverfronts (ICONSIAM, Lhong 1919, hotels) are not part of a public walkway programme and are not drawn. No dedicated riverside bike path exists or is approved.",
  "th": "เส้นลากตามแนวตลิ่ง (OpenStreetMap) ระหว่างจุดอ้างอิงที่ระบุในแหล่งข้อมูล ไม่มีแผนที่แนวเส้นทางอย่างเป็นทางการ ริมน้ำของเอกชน (ไอคอนสยาม ล้ง 1919 โรงแรม) ไม่ใช่โครงการทางเดินสาธารณะจึงไม่ได้แสดง และยังไม่มีทางจักรยานริมแม่น้ำที่เปิดใช้หรืออนุมัติ",
 },
 "nearMeters": 0,
 "sources": [
  {"title": "The Nation, 10 Mar 2023: court halts the riverside revamp", "url": S["nation23"]},
  {"title": "Thai PBS World, 2021: why the promenade is still a dream", "url": S["tpbsw"]},
  {"title": "Eco-Business / Reuters, Feb 2020: court halts promenade", "url": "https://eco-business.com/news/bangkok-court-halts-river-promenade-project-that-would-worsen-flooding"},
  {"title": "Bangkok Biz News: ruling of 9 Mar 2023 (TH)", "url": "https://www.bangkokbiznews.com/politics/1056981"},
  {"title": "Daily News, 29 Dec 2022: Kudi Chin walk 72% (TH)", "url": S["dn22"]},
  {"title": "Daily News, 27 Oct 2023: Thonburi walkway plan (TH)", "url": S["dn23"]},
  {"title": "Thaiger, Oct 2023: BMA and Navy riverfront walkway", "url": S["thaiger"]},
  {"title": "Thai PBS, Jun 2020: Sky Park opens (TH)", "url": S["skypark"]},
  {"title": "Daily News, Aug 2025: Bang Phlat public hearing (TH)", "url": S["dn25"]},
  {"title": "ThaiPR / BMA, 26 May 2026: Bang Phlat budget (TH)", "url": S["thaipr"]},
  {"title": "Thairath English, 13 Aug 2026: residents petition", "url": S["thairath"]},
  {"title": "The Nation, Aug 2026: Song Wat – Khlong San bridge", "url": S["bridge"]},
  {"title": "River geometry © OpenStreetMap contributors (ODbL)", "url": "https://www.openstreetmap.org/copyright"},
 ],
 "features": {"type": "FeatureCollection", "features": feats},
}
for f in feats: print(f["properties"]["name_en"][:45], f["properties"].get("length_m"), len(f["geometry"]["coordinates"]))
json.dump(doc, open("site/data/projects/chao-phraya.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("ok", len(feats))
