#!/usr/bin/env python3
"""Build site/data/projects/saen-saep.json: Khlong Saen Saep wall + walkway + bike path.
Geometry: OSM canal centreline (research/ebkk-waterways.geojson, osmium export) cut between
landmark anchors from research/saen-saep.md. Facts are hand-curated from that file."""
import json
from shapely.geometry import Point, shape
from shapely.ops import linemerge, substring

src = json.load(open("research/ebkk-waterways.geojson"))
canal = linemerge([shape(f["geometry"]) for f in src["features"]
                   if f["properties"].get("name") in ("คลองแสนแสบ", "คลองมหานาค")])
assert canal.geom_type == "LineString", canal.geom_type

KX, KY = 111320 * 0.9716, 110574
def metres(g):
    c = list(g.coords)
    return sum((((b[0] - a[0]) * KX) ** 2 + ((b[1] - a[1]) * KY) ** 2) ** 0.5 for a, b in zip(c, c[1:]))
def cut(a, b):
    da, db = sorted((canal.project(Point(a[1], a[0])), canal.project(Point(b[1], b[0]))))
    return substring(canal, da, db).simplify(0.00003)

A = {  # (lat, lon), research/saen-saep.md section 3
    "phanfa": (13.75615, 100.50571), "expwy": (13.7479, 100.5499), "khlongtan": (13.74191, 100.59826),
    "sibunruang": (13.76772, 100.65211), "bangchan": (13.79728, 100.70455), "ram185": (13.79777, 100.70872),
    "ratuthit37": (13.82, 100.76), "liapwari32": (13.85441, 100.82843), "chueam": (13.8573, 100.8633),
    "border": (13.84825, 100.90523),
}
S = {
    "dn251222": "https://www.dailynews.co.th/news/5431304/",
    "dn260703": "https://www.dailynews.co.th/news/5997183/",
    "dn250916": "https://www.dailynews.co.th/news/5117087/",
    "dn241203": "https://www.dailynews.co.th/news/4147046/",
    "tr260130": "https://www.thairath.co.th/news/local/2910863",
    "tr260324": "https://www.thairath.co.th/news/local/bangkok/2922076",
    "naewna": "https://www.naewna.com/local/897157",
    "dds": "https://dds.bangkok.go.th/public_content/files/001/0011062_1.pdf",
    "active": "https://theactive.thaipbs.or.th/news/sustainable-20260627",
    "innews": "http://innews.news/news.php?n=24931",
    "mgr": "https://mgronline.com/qol/detail/9610000070211",
    "boat": "https://en.wikipedia.org/wiki/Khlong_Saen_Saep_boat_service",
}

def seg(a, b, status, name_en, name_th, label_en, label_th, det_en, det_th, src, budget=None):
    g = cut(A[a], A[b])
    p = {"status": status, "tier": "core", "name_en": name_en, "name_th": name_th, "label_en": label_en,
         "label_th": label_th, "detail_en": det_en, "detail_th": det_th, "source": S[src], "length_m": round(metres(g))}
    if budget: p["budget_thb"] = budget
    return {"type": "Feature", "properties": p,
            "geometry": {"type": "LineString", "coordinates": [[round(x, 5), round(y, 5)] for x, y in g.coords]}}
def pt(lat, lon, kind, name_en, name_th, det_en, det_th, src, status=None):
    p = {"kind": kind, "tier": "core", "name_en": name_en, "name_th": name_th, "detail_en": det_en, "detail_th": det_th, "source": S[src]}
    if status: p["status"] = status
    return {"type": "Feature", "geometry": {"type": "Point", "coordinates": [lon, lat]}, "properties": p}

feats = [
 seg("phanfa", "expwy", "building", "Phan Fa Lilat Bridge → Chaloem Mahanakhon Expressway", "สะพานผ่านฟ้าลีลาศ → ทางด่วนเฉลิมมหานคร",
     "Wall rebuild · under construction", "ปรับปรุงเขื่อน · กำลังก่อสร้าง",
     "Old-town and Pratunam section: new and rebuilt reinforced-concrete wall with walkway. Budget THB 369.5 M in one table of the Drainage Department's FY2026 plan and 396.5 M in another (probably a typo). Reported under construction since Sep 2025; the Rama VI Rd → Hua Chang stretch was being widened in Jul 2025. BMA's mid-2026 target for this part has not been confirmed as met.",
     "ช่วงเมืองเก่าและประตูน้ำ: ก่อสร้างและปรับปรุงเขื่อน ค.ส.ล. พร้อมทางเดิน งบประมาณ 369.5 ล้านบาทในตารางหนึ่งของแผนปฏิบัติราชการสำนักการระบายน้ำ ปี 2569 และ 396.5 ล้านบาทในอีกตาราง (น่าจะพิมพ์ผิด) มีรายงานว่าอยู่ระหว่างก่อสร้างตั้งแต่ ก.ย. 2568 ช่วงถนนพระรามที่ 6 – สะพานหัวช้างกำลังขยายเขื่อนเมื่อ ก.ค. 2568 ยังไม่พบข่าวยืนยันว่าแล้วเสร็จตามเป้ากลางปี 2569",
     "dn250916", 369_500_000),
 seg("expwy", "khlongtan", "building", "Expressway → Khlong Tan sluice gate", "ทางด่วนเฉลิมมหานคร → ประตูระบายน้ำคลองตัน",
     "Wall · 205 M ฿", "เขื่อน · 205 ล้าน",
     "Asok, Prasanmit and Thong Lo section: 500 m of new wall and 3.2 km rebuilt, THB 204.6 M, contract 27 Aug 2024 – 19 Nov 2025 (night piling because the boats run by day). The contract end date has passed, but no completion announcement was found; still listed as current work in Jan 2026.",
     "ช่วงอโศก ประสานมิตร ทองหล่อ: เขื่อนใหม่ 500 ม. และปรับปรุงเขื่อนเดิม 3.2 กม. 204.6 ล้านบาท สัญญา 27 ส.ค. 2567 – 19 พ.ย. 2568 (ตอกเข็มกลางคืนเพราะกลางวันมีเรือโดยสาร) พ้นกำหนดสัญญาแล้ว แต่ยังไม่พบประกาศแล้วเสร็จ ม.ค. 2569 ยังอยู่ในรายการงานที่กำลังดำเนินการ",
     "dn241203", 204_600_000),
 seg("khlongtan", "sibunruang", "done", "Khlong Tan → Wat Si Bun Ruang", "คลองตัน → วัดศรีบุญเรือง",
     "Walkway built · upgrades", "ทางเดินแล้วเสร็จ · ปรับปรุง",
     "Ramkhamhaeng and Bang Kapi section: wall and walkway already exist and are counted in BMA's \"done\" figure. FY2026 has THB 60 M for upgrades to the walkway and footbridges, including the new Khlong Ban Ma steel bridge.",
     "ช่วงรามคำแหง บางกะปิ: มีเขื่อนและทางเดินแล้ว นับอยู่ในตัวเลขแล้วเสร็จของ กทม. ปีงบ 2569 มีงบ 60 ล้านบาทปรับปรุงทางเดินและสะพานข้ามคลอง รวมสะพานเหล็กคลองบ้านม้า",
     "dds"),
 seg("sibunruang", "bangchan", "done", "Wat Si Bun Ruang → Khlong Bang Chan", "วัดศรีบุญเรือง → คลองบางชัน",
     "Largely built", "สร้างแล้วเป็นส่วนใหญ่",
     "Along the electric-boat route past Kanchanaphisek Rd. BMA counts this stretch in the \"Phan Fa – Bang Chan walkable by mid-2026\" route, which implies it is largely built; no section-level data has been published.",
     "ตามเส้นทางเรือไฟฟ้า ผ่านถนนกาญจนาภิเษก กทม. นับช่วงนี้อยู่ในเส้นทาง \"ผ่านฟ้า – บางชัน เดินได้ต่อเนื่องกลางปี 2569\" จึงน่าจะสร้างแล้วเป็นส่วนใหญ่ แต่ยังไม่มีข้อมูลรายช่วงเผยแพร่",
     "dn251222"),
 seg("ram185", "ratuthit37", "building", "Phase 1: Soi Ramkhamhaeng 185 → Soi Rat Uthit 37 (Min Buri)", "ระยะที่ 1: ซอยรามคำแหง 185 → ซอยราษฎร์อุทิศ 37 (มีนบุรี)",
     "Wall + sewer · phase 1", "เขื่อน + ท่อน้ำเสีย · ระยะ 1",
     "New reinforced-concrete wall with a sewage interceptor under the walkway. Tendered in Jul 2025 and reported under construction from Dec 2025; BMA targets 2027 for the stretch to Min Buri. Budget and contractor not published. The end point (Soi Rat Uthit 37) is approximate.",
     "เขื่อน ค.ส.ล. ใหม่ พร้อมท่อรวบรวมน้ำเสียใต้ทางเดิน จัดซื้อจัดจ้าง ก.ค. 2568 มีรายงานว่าเริ่มก่อสร้าง ธ.ค. 2568 กทม. ตั้งเป้าช่วงถึงมีนบุรีเสร็จปี 2570 ยังไม่พบข้อมูลงบประมาณและผู้รับจ้าง จุดสิ้นสุด (ซอยราษฎร์อุทิศ 37) เป็นตำแหน่งโดยประมาณ",
     "tr260130"),
 seg("ratuthit37", "liapwari32", "planned", "Phase 2: Soi Rat Uthit 37 → Soi Liap Wari 32", "ระยะที่ 2: ซอยราษฎร์อุทิศ 37 → ซอยเลียบวารี 32",
     "Phase 2 · 614 M ฿ · not funded", "ระยะ 2 · 614 ล้าน · ยังไม่ได้งบ",
     "Wall and sewer, THB 613.7 M, listed as not funded in FY2026; budget requested for FY2027. Thai PBS (Jun 2026) and the Siam Society (Sep 2026) published objections from residents who want to keep the natural banks and trees.",
     "เขื่อนพร้อมท่อรวบรวมน้ำเสีย 613.7 ล้านบาท ไม่ได้รับงบปี 2569 ขอตั้งงบปี 2570 ไทยพีบีเอส (มิ.ย. 2569) และสยามสมาคม (ก.ย. 2569) เผยแพร่ข้อคัดค้านของชาวบ้านที่ต้องการรักษาตลิ่งธรรมชาติและต้นไม้",
     "active", 613_700_000),
 seg("liapwari32", "chueam", "planned", "Phase 3: Soi Liap Wari 32 → Chueam Samphan Rd (Nong Chok)", "ระยะที่ 3: ซอยเลียบวารี 32 → ถนนเชื่อมสัมพันธ์ (หนองจอก)",
     "Phase 3 · planned", "ระยะ 3 · อยู่ในแผน",
     "Wall and sewer to Nong Chok district office, in a 3-year plan for FY2027–29. Contested by some residents.",
     "เขื่อนพร้อมท่อรวบรวมน้ำเสียถึงสำนักงานเขตหนองจอก อยู่ในแผน 3 ปี (ปีงบ 2570–2572) ชาวบ้านบางส่วนคัดค้าน",
     "naewna"),
 seg("chueam", "border", "building", "Nong Chok → Chachoengsao border", "หนองจอก → สุดเขตกรุงเทพฯ (ฉะเชิงเทรา)",
     "92.5% built · stalled", "คืบหน้า 92.5% · หยุดชะงัก",
     "Older wall + walkway contract started in Apr 2016 and stalled at 92.5% (2022): 4 wall failures on soft soil in 2019 and court cases over encroachment, including a 300 m gap at Nong Chok market. No later outcome found.",
     "สัญญาเขื่อนพร้อมทางเดินเดิม เริ่ม เม.ย. 2559 คืบหน้า 92.5% แล้วหยุดชะงัก (2565) เขื่อนพัง 4 จุดบนดินอ่อนเมื่อปี 2562 และติดคดีรุกล้ำ รวมช่วง 300 ม. ที่ตลาดหนองจอก ยังไม่พบผลคดีล่าสุด",
     "innews"),
 pt(13.79728, 100.70455, "lock", "Khlong Bang Chan sluice + boat lock", "ประตูระบายน้ำและประตูเรือสัญจรคลองบางชัน",
    "New sluice gate with a navigation lock, reported under construction (2025). Bang Chan is the end of the stretch BMA wants walkable from Phan Fa.",
    "ประตูระบายน้ำพร้อมประตูเรือสัญจรแห่งใหม่ มีรายงานว่าอยู่ระหว่างก่อสร้าง (2568) บางชันคือปลายทางของช่วงที่ กทม. ต้องการให้เดินได้ต่อเนื่องจากผ่านฟ้า",
    "dn251222", "building"),
 pt(13.74936, 100.54149, "gap", "Pratunam: encroaching shops", "ประตูน้ำ: ร้านค้ารุกล้ำ",
    "Behind Platinum Mall, 11 shops built over the bank block the wall; 4 had been removed and 7 remained in Mar 2026.",
    "หลังห้างแพลทินัม มีร้านค้ารุกล้ำแนวเขื่อน 11 หลัง รื้อแล้ว 4 หลัง เหลือ 7 หลัง (มี.ค. 2569)",
    "tr260324"),
]
doc = {
 "id": "saen-saep", "icon": "🚤", "asOf": "14 Dec 2026",
 "title": {"en": "Khlong Saen Saep walkway", "th": "ทางเดินริมคลองแสนแสบ"},
 "tagline": {"en": "47.5 km of flood wall, walkway & bike path", "th": "เขื่อน ทางเดิน และทางจักรยาน 47.5 กม."},
 "summary": {
  "en": "Khlong Saen Saep crosses Bangkok for 47.5 km, from Phan Fa Lilat Bridge in the old town to Nong Chok at the city's eastern edge. BMA is replacing old banks with reinforced-concrete flood walls topped by a walkway and bike path, with sewage interceptor pipes in the outer sections.\n\nOf about 95 km of bank (both sides), about 62.6 km was reported finished and about 15.2 km under construction (BMA, Dec 2025, repeated Jul 2026). Current works run from Phan Fa to the Chaloem Mahanakhon Expressway and from Ramkhamhaeng Soi 185 toward Rat Uthit Road in Min Buri, plus a new lock at Khlong Bang Chan. BMA targets 2027 for Min Buri and 2029 for the whole canal. The Nong Chok phases are still unfunded and disputed by some residents.",
  "th": "คลองแสนแสบช่วงในกรุงเทพฯ ยาว 47.5 กม. จากสะพานผ่านฟ้าลีลาศถึงเขตหนองจอก กทม. กำลังก่อสร้างเขื่อนคอนกรีตเสริมเหล็กแทนตลิ่งเดิม ด้านบนเป็นทางเดินและทางจักรยาน และในช่วงรอบนอกมีท่อรวบรวมน้ำเสียใต้ทางเดิน\n\nจากความยาวตลิ่งรวมสองฝั่งราว 95 กม. กทม. รายงานว่าแล้วเสร็จประมาณ 62.6 กม. และอยู่ระหว่างก่อสร้างประมาณ 15.2 กม. (ธ.ค. 2568 และยืนยันตัวเลขเดิมเมื่อ ก.ค. 2569) งานปัจจุบันได้แก่ช่วงผ่านฟ้าถึงทางด่วนเฉลิมมหานคร ช่วงซอยรามคำแหง 185 ถึงซอยราษฎร์อุทิศ 37 เขตมีนบุรี และประตูระบายน้ำพร้อมประตูเรือที่คลองบางชัน กทม. ตั้งเป้าให้ช่วงถึงมีนบุรีเสร็จในปี 2570 และเสร็จทั้งเส้นในปี 2572 ส่วนช่วงหนองจอกยังรองบประมาณ และชาวบ้านบางส่วนยังคัดค้าน",
 },
 "facts": [
  {"value": {"en": "47.5 km", "th": "47.5 กม."}, "label": {"en": "canal inside Bangkok, Phan Fa → Nong Chok", "th": "ความยาวคลองในเขต กทม. ผ่านฟ้า – หนองจอก"}},
  {"value": {"en": "62.6 / 95 km", "th": "62.6 / 95 กม."}, "label": {"en": "of bank with wall + walk/bike path built (both banks)", "th": "ตลิ่งที่สร้างเขื่อน + ทางเดิน-จักรยานแล้ว (รวม 2 ฝั่ง)"}},
  {"value": {"en": "15.2 km", "th": "15.2 กม."}, "label": {"en": "of bank under construction (Dec 2025)", "th": "อยู่ระหว่างก่อสร้าง (ธ.ค. 2568)"}},
  {"value": {"en": "2029", "th": "2572"}, "label": {"en": "target to finish the whole canal", "th": "เป้าหมายแล้วเสร็จทั้งเส้น"}},
 ],
 "timeline": [
  {"date": "1837–40", "en": "Canal dug on King Rama III's order", "th": "ขุดคลองแสนแสบตามพระราชดำริรัชกาลที่ 3"},
  {"date": "1990", "en": "Saen Saep express boat service begins", "th": "เริ่มเดินเรือโดยสารคลองแสนแสบ"},
  {"date": "Apr 2016", "en": "Nong Chok wall contract starts; later stalls at 92.5%", "th": "เริ่มสัญญาเขื่อนช่วงหนองจอก ต่อมาหยุดที่ 92.5%"},
  {"date": "Feb 2022", "en": "Electric boats extended to Min Buri", "th": "เปิดเรือไฟฟ้าส่วนต่อขยายถึงมีนบุรี"},
  {"date": "Aug 2024", "en": "Contract: Expressway → Khlong Tan (THB 204.6 M)", "th": "เริ่มสัญญาช่วงทางด่วน – คลองตัน (204.6 ล้านบาท)"},
  {"date": "Jul 2025", "en": "BMA: 60.4 km built, 4.7 km under construction", "th": "กทม.: แล้วเสร็จ 60.4 กม. กำลังก่อสร้าง 4.7 กม."},
  {"date": "Dec 2025", "en": "BMA: 62.6 km built, 15.2 km under construction, whole canal by 2029", "th": "กทม.: แล้วเสร็จ 62.6 กม. กำลังก่อสร้าง 15.2 กม. ครบทั้งเส้นปี 2572"},
  {"date": "Mid-2026", "en": "Target: Phan Fa → Bang Chan walkable end to end (not confirmed)", "th": "เป้าหมาย: ผ่านฟ้า – บางชัน เดินได้ต่อเนื่อง (ยังไม่พบข่าวยืนยัน)"},
  {"date": "2027", "en": "Target: Bang Chan → Min Buri", "th": "เป้าหมาย: บางชัน – มีนบุรี"},
  {"date": "2029", "en": "Target: all 47.5 km", "th": "เป้าหมาย: ครบ 47.5 กม."},
 ],
 "note": {
  "en": "BMA reports kilometres for both banks combined and does not say which bank each section is on, so the line follows the canal centre (OpenStreetMap) between the landmarks named in plans and news. The walkway width is not stated in any source found.",
  "th": "กทม. รายงานระยะทางรวมสองฝั่งและไม่ได้ระบุว่าแต่ละช่วงสร้างฝั่งใด เส้นบนแผนที่จึงลากตามกึ่งกลางคลอง (OpenStreetMap) ระหว่างจุดอ้างอิงที่ระบุในแผนและข่าว ไม่พบแหล่งข้อมูลที่ระบุความกว้างทางเดิน",
 },
 "nearMeters": 300, "nearCats": ["flood", "drain"],
 "sources": [
  {"title": "Daily News, 22 Dec 2025: 62.62 km built, 15.18 km under construction (TH)", "url": S["dn251222"]},
  {"title": "Thairath, 30 Jan 2026: Saen Saep progress (TH)", "url": S["tr260130"]},
  {"title": "Daily News, 3 Jul 2026: Drainage Dept plan, same figures (TH)", "url": S["dn260703"]},
  {"title": "Naewna, 7 Jul 2025: section-by-section breakdown (TH)", "url": S["naewna"]},
  {"title": "BMA Drainage Dept, FY2026 action plan (PDF, TH)", "url": S["dds"]},
  {"title": "Daily News, 3 Dec 2024: Expressway → Khlong Tan contract (TH)", "url": S["dn241203"]},
  {"title": "Daily News, 16 Sep 2025: Phan Fa → Expressway works (TH)", "url": S["dn250916"]},
  {"title": "Thairath, 24 Mar 2026: Pratunam encroachment (TH)", "url": S["tr260324"]},
  {"title": "Thai PBS The Active, 27 Jun 2026: Min Buri – Nong Chok concerns (TH)", "url": S["active"]},
  {"title": "innews, ~2022: Nong Chok contract at 92.5% (TH)", "url": S["innews"]},
  {"title": "MGR Online, 14 Jul 2018: Nong Chok contract (TH)", "url": S["mgr"]},
  {"title": "The Nation, 8 Jul 2025: 60.38 km walkway update", "url": "https://www.nationthailand.com/thailand/bangkok/40052290"},
  {"title": "Wikipedia: Khlong Saen Saep boat service", "url": S["boat"]},
  {"title": "Canal geometry © OpenStreetMap contributors (ODbL)", "url": "https://www.openstreetmap.org/copyright"},
 ],
 "features": {"type": "FeatureCollection", "features": feats},
}
for f in feats:
    if f["geometry"]["type"] == "LineString": print(f["properties"]["name_en"][:50], f["properties"]["length_m"], "m")
json.dump(doc, open("site/data/projects/saen-saep.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("ok", len(feats))
