#!/usr/bin/env python3
"""Assemble site/data/projects/east-flood.json from research/flood-geom.json + curated facts
(research/flood-project.md). Facts are hand-curated; every segment carries a source."""
import json
G = {f["properties"]["id"]: f for f in json.load(open("research/flood-geom.json"))["features"]}
S = {
 "plan": "https://dds.bangkok.go.th/public_content/files/001/0011062_1.pdf",
 "council": "https://bmc.go.th/en/news-240467-5/",
 "cec": "https://www.civilengineering.co.th/th/our-business/projects-reference/water-infrastructure/390/",
 "monitor": "https://monitor.bangkok.go.th/mobile/myproject.php?pid=11000000-4236",
 "huamak": "https://siamrath.co.th/n/616294",
 "prawet": "https://siamrath.co.th/quality-of-life/335726",
 "nongbon": "https://www.thairath.co.th/news/politic/2967582",
 "walkway": "https://www.thairath.co.th/news/politic/2955285",
 "saensaep": "https://www.dailynews.co.th/news/5431304/",
 "watsaphan": "https://pr-bangkok.com/?p=595609",
 "tunnel": "https://www.thaipr.net/?p=3722600",
 "ps": "https://mgronline.com/qol/detail/9640000053659",
}
def seg(id_, status, tier, name_en, name_th, label_en, label_th, det_en, det_th, src, budget=None):
    f = G[id_]; p = f["properties"]
    p.update(status=status, tier=tier, name_en=name_en, name_th=name_th, label_en=label_en, label_th=label_th,
             detail_en=det_en, detail_th=det_th, source=S[src])
    if budget: p["budget_thb"] = budget
    return f
def pt(lon, lat, kind, name_en, name_th, det_en, det_th, src):
    return {"type": "Feature", "geometry": {"type": "Point", "coordinates": [lon, lat]},
            "properties": {"kind": kind, "tier": "core", "name_en": name_en, "name_th": name_th,
                           "detail_en": det_en, "detail_th": det_th, "source": S[src]}}
feats = [
 seg("P0", "unknown", "core", "Chao Phraya → Old Railway Rd: older walls, gaps", "แม่น้ำเจ้าพระยา → ถ.ทางรถไฟสายเก่า: เขื่อนเดิม มีช่วงฟันหลอ",
     "Older walls · gaps", "เขื่อนเดิม · ฟันหลอ",
     "Older walls with gaps. A 1 km 'gap-tooth' fix at Wat Saphan (THB 50 M) is in the FY2026 plan but marked unfunded; in April 2026 leaks here flooded 8 houses at Ko Klang Phra Khanong community.",
     "เขื่อนเดิมที่ยังมีช่วงฟันหลอ งานแก้ไขแนวฟันหลอบริเวณวัดสะพาน 1 กม. (50 ล้านบาท) อยู่ในแผนปี 2569 แต่ไม่ได้รับงบประมาณ เม.ย. 2569 น้ำซึมเข้าชุมชนเกาะกลางพระโขนง 8 หลังคาเรือน", "watsaphan"),
 seg("P0B", "done", "core", "Old Railway Rd → Phra Khanong pumping station", "ถ.ทางรถไฟสายเก่า → สถานีสูบน้ำพระโขนง",
     "Wall done 2017", "เขื่อนเสร็จ 2560",
     "Reinforced-concrete wall, stage 2, completed in November 2017 (BMA project monitor: 100%). Built because heavy outflow from the pumping station was scouring the banks.",
     "เขื่อน ค.ส.ล. ระยะ 2 แล้วเสร็จ พ.ย. 2560 (ระบบติดตามโครงการ กทม. 100%) สร้างเพราะน้ำจากสถานีสูบน้ำกัดเซาะตลิ่ง", "monitor"),
 seg("P1", "building", "core", "Pumping station → Sukhumvit Rd", "หน้าสถานีสูบน้ำพระโขนง → ถ.สุขุมวิท",
     "New wall · 447 M ฿", "เขื่อนใหม่ · 447 ล้าน",
     "New reinforced-concrete wall, THB 446.9 M, contractor Civil Engineering PCL, contract Sep 2023 – Sep 2025. Sources conflict on whether it is finished; walkway and pumping-station works were still under way here in Aug 2026.",
     "เขื่อน ค.ส.ล. ใหม่ 446.9 ล้านบาท ผู้รับจ้าง บมจ.ซีวิลเอนจีเนียริง สัญญา ก.ย. 2566 – ก.ย. 2568 แหล่งข้อมูลยังขัดกันว่าเสร็จแล้วหรือไม่ ส.ค. 2569 ยังมีงานทางเดินและปรับปรุงสถานีสูบน้ำในบริเวณนี้", "cec", 446_900_000),
 seg("P2", "planned", "core", "Sukhumvit Rd → Soi On Nut 19", "ถ.สุขุมวิท → ซอยอ่อนนุช 19",
     "New wall · 490 M ฿", "เขื่อนใหม่ · 490 ล้าน",
     "New reinforced-concrete wall continuing from the existing wall at Sukhumvit, THB 490 M (multi-year 2025–27). Tendered in July 2025; winning contractor and physical progress not published (BMA tracker shows an undated 25%).",
     "เขื่อน ค.ส.ล. ต่อจากเขื่อนเดิมที่ ถ.สุขุมวิท 490 ล้านบาท (งบผูกพันปี 2568–2570) ประกวดราคา ก.ค. 2568 ยังไม่พบข้อมูลผู้ชนะและความคืบหน้าจริง (ระบบติดตาม กทม. แสดง 25% ไม่ระบุวันที่)", "plan", 490_000_000),
 seg("P3", "building", "core", "Soi On Nut 19 → Khlong Hua Mak", "ซอยอ่อนนุช 19 → คลองหัวหมาก",
     "New wall + walkway · 510 M ฿", "เขื่อน + ทางเดิน · 510 ล้าน",
     "New reinforced-concrete wall with canal-side walkway, THB 510 M, contract period Apr 2025 – Apr 2027 per BMA's tracker (25% shown, undated).",
     "เขื่อน ค.ส.ล. พร้อมทางเดินริมคลอง 510 ล้านบาท ระยะสัญญา เม.ย. 2568 – เม.ย. 2570 ตามระบบติดตาม กทม. (แสดง 25% ไม่ระบุวันที่)", "plan", 510_000_000),
 seg("PK_UP", "unknown", "core", "Khlong Hua Mak → Srinakarin Rd", "คลองหัวหมาก → ถ.ศรีนครินทร์",
     "No project found", "ยังไม่พบโครงการ",
     "No current wall contract found for this stretch. A 'phase 3' from 'Khlong Khun Sakon' to Khlong Hua Mak was proposed by a council committee in 2024; that anchor could not be located.",
     "ยังไม่พบสัญญาก่อสร้างเขื่อนในช่วงนี้ คณะกรรมการวิสามัญสภา กทม. ปี 2567 เสนอระยะที่ 3 จาก 'คลองขุนสกล' ถึงคลองหัวหมาก แต่ระบุตำแหน่งคลองขุนสกลไม่ได้", "council"),
 seg("R1", "building", "related", "Khlong Hua Mak wall (to Khlong Lao)", "เขื่อนคลองหัวหมาก (ถึงคลองลาว)",
     "Hua Mak wall · 265 M ฿", "เขื่อนหัวหมาก · 265 ล้าน",
     "Related project: wall, canal lining and dredging (to −3 m MSL) from Khlong Phra Khanong to Khlong Lao, ~1.4–2 km, THB 265 M, walkway improvements in some sections. Starting as of Apr 2025; no later progress found.",
     "โครงการที่เกี่ยวข้อง: เขื่อน ค.ส.ล. ดาดท้องคลอง และขุดลอกถึงระดับ −3 ม.รทก. จากคลองพระโขนงถึงคลองลาว ราว 1.4–2 กม. 265 ล้านบาท ปรับปรุงทางเดินบางช่วง เริ่มงาน เม.ย. 2568", "huamak", 265_000_000),
 seg("R2a", "building", "related", "Khlong Prawet Burirom wall, phase 1 (to Khlong Song Hong)", "เขื่อนคลองประเวศบุรีรมย์ ระยะ 1 (ถึงคลองสองห้อง)",
     "Prawet wall · phase 1", "เขื่อนประเวศ · ระยะ 1",
     "Related: 23 km of flood wall planned on Khlong Prawet Burirom inside Bangkok; about 6 km built as of Nov 2026 (locations not published). Phase 1 funded up to Khlong Song Hong; sandbags fill gaps meanwhile.",
     "โครงการที่เกี่ยวข้อง: แผนเขื่อนคลองประเวศบุรีรมย์ 23 กม. ในเขต กทม. สร้างแล้วราว 6 กม. (พ.ย. 2569 ไม่ระบุตำแหน่ง) ระยะแรกได้งบถึงคลองสองห้อง ระหว่างนี้ใช้กระสอบทรายอุดช่วงฟันหลอ", "prawet"),
 seg("R2b", "planned", "related", "Khlong Prawet Burirom wall, later phases", "เขื่อนคลองประเวศบุรีรมย์ ระยะถัดไป",
     "Prawet wall · later phases", "เขื่อนประเวศ · ระยะถัดไป",
     "Remaining part of the 23 km plan (about 17 km still to build as of Nov 2026), east toward Lat Krabang.",
     "ส่วนที่เหลือของแผน 23 กม. (ยังต้องสร้างอีกราว 17 กม. ณ พ.ย. 2569) ไปทางลาดกระบัง", "prawet"),
 seg("R3", "planned", "related", "Khlong Nong Bon wall (to Bueng Nong Bon)", "เขื่อนคลองหนองบอน (ถึงบึงหนองบอน)",
     "Nong Bon wall · 445 M ฿", "เขื่อนหนองบอน · 445 ล้าน",
     "Related: ~5.8 km of wall (likely both banks), THB 444.8 M (70% central government). Banks still bare earth in Oct 2026; council extended the budget commitment after a contractor was found.",
     "โครงการที่เกี่ยวข้อง: เขื่อน ค.ส.ล. ราว 5.8 กม. (น่าจะนับสองฝั่ง) 444.8 ล้านบาท (เงินอุดหนุนรัฐ 70%) ต.ค. 2569 ตลิ่งยังเป็นดิน สภา กทม. ขยายเวลาผูกพันงบหลังได้ผู้รับจ้าง", "nongbon", 444_800_000),
 pt(100.59520, 13.70903, "pump", "Phra Khanong pumping station", "สถานีสูบน้ำพระโขนง",
    "Bangkok's largest pumping station (155–173 m³/s, figures vary by year) at Sukhumvit Soi 50, the outlet of Khlong Phra Khanong, Prawet Burirom and (via tunnel) Saen Saep. Being upgraded (THB 300 M phase 1).",
    "สถานีสูบน้ำใหญ่ที่สุดของ กทม. (155–173 ลบ.ม./วินาที แล้วแต่ปีที่รายงาน) สุขุมวิท 50 ระบายน้ำจากคลองพระโขนง ประเวศบุรีรมย์ และแสนแสบ (ผ่านอุโมงค์) กำลังปรับปรุงระยะที่ 1 (300 ล้านบาท)", "ps"),
 pt(100.6573, 13.6962, "lake", "Bueng Nong Bon (monkey cheek + tunnel)", "บึงหนองบอน (แก้มลิง + อุโมงค์)",
    "Retention lake (4–5 million m³) and start of the 9.4 km drainage tunnel to the Chao Phraya (60 m³/s). A THB 9.56 bn tunnel extension toward Prawet Burirom and Khlong 4 is stalled: the lowest bidder's lead firm entered business rehabilitation (2026).",
    "แก้มลิงจุน้ำ 4–5 ล้าน ลบ.ม. และต้นอุโมงค์ระบายน้ำยาว 9.4 กม. ลงเจ้าพระยา (60 ลบ.ม./วินาที) โครงการอุโมงค์ส่วนต่อขยาย 9,561 ล้านบาท ไปคลองประเวศฯ และคลองสี่ ยังไม่ลงนาม เพราะบริษัทแกนนำผู้เสนอราคาต่ำสุดเข้าแผนฟื้นฟูกิจการ (2569)", "tunnel"),
 pt(100.5882, 13.7043, "gap", "Wat Saphan gap", "ช่วงฟันหลอวัดสะพาน",
    "1 km flood-barrier gap fix (THB 50 M) planned but unfunded in FY2026.", "แนวป้องกันน้ำท่วมช่วงฟันหลอ 1 กม. (50 ล้านบาท) อยู่ในแผนแต่ไม่ได้รับงบปี 2569", "watsaphan"),
]
doc = {
 "id": "east-flood", "icon": "🌊", "asOf": "14 Dec 2026",
 "title": {"en": "East Bangkok canal walls", "th": "เขื่อนริมคลองฝั่งตะวันออก"},
 "tagline": {"en": "Khlong Phra Khanong flood walls & walkway", "th": "เขื่อนป้องกันน้ำท่วมและทางเดินริมคลองพระโขนง"},
 "summary": {
  "en": "Bangkok's Drainage Department is replacing old, eroding banks along Khlong Phra Khanong with new reinforced-concrete walls, section by section, working upstream from the Phra Khanong pumping station at Sukhumvit Soi 50: THB 447 M to Sukhumvit Road (2023–25), THB 490 M on to Soi On Nut 19 and THB 510 M on to Khlong Hua Mak (2025–27), with a canal-side walkway being built in 2026.\n\nThe walls are meant to stop canal water spilling into nearby sois during heavy rain and high tides, and to let the canal carry more water to the river. Related works include walls on Khlong Hua Mak, Prawet Burirom and Nong Bon, and a stalled new tunnel at Bueng Nong Bon.",
  "th": "สำนักการระบายน้ำ กทม. กำลังทยอยสร้างเขื่อน ค.ส.ล. ริมคลองพระโขนงแทนตลิ่งเดิมที่ชำรุด ไล่จากสถานีสูบน้ำพระโขนง (สุขุมวิท 50) ขึ้นไปทางต้นน้ำ: ถึง ถ.สุขุมวิท 447 ล้านบาท (2566–2568) ต่อถึงซอยอ่อนนุช 19 อีก 490 ล้านบาท และถึงคลองหัวหมาก 510 ล้านบาท (2568–2570) พร้อมงานทางเดินริมคลองในปี 2569\n\nเป้าหมายคือป้องกันน้ำในคลองล้นเข้าซอยและบ้านเรือนช่วงฝนตกหนักหรือน้ำหนุน และเพิ่มการระบายน้ำลงแม่น้ำเจ้าพระยา งานที่เกี่ยวข้อง ได้แก่ เขื่อนคลองหัวหมาก ประเวศบุรีรมย์ หนองบอน และอุโมงค์ส่วนต่อขยายบึงหนองบอนที่ยังติดขัด",
 },
 "facts": [
  {"value": {"en": "1.45 bn ฿", "th": "1,447 ล้าน"}, "label": {"en": "3 new Phra Khanong wall contracts", "th": "เขื่อนคลองพระโขนงใหม่ 3 สัญญา"}},
  {"value": {"en": "≈ 4.7 km", "th": "≈ 4.7 กม."}, "label": {"en": "of canal, pumping station → Khlong Hua Mak", "th": "ความยาวคลอง สถานีสูบน้ำ → คลองหัวหมาก"}},
  {"value": {"en": "23 km", "th": "23 กม."}, "label": {"en": "Prawet Burirom wall planned (≈6 km built)", "th": "แผนเขื่อนคลองประเวศฯ (สร้างแล้ว ≈6 กม.)"}},
  {"value": {"en": "155–173 m³/s", "th": "155–173 ลบ.ม./วิ"}, "label": {"en": "Phra Khanong pumping station, Bangkok's largest", "th": "สถานีสูบน้ำพระโขนง ใหญ่ที่สุดใน กทม."}},
 ],
 "timeline": [
  {"date": "2017", "en": "Wall from Old Railway Rd to the pumping station completed", "th": "เขื่อนช่วง ถ.ทางรถไฟสายเก่า – สถานีสูบน้ำ แล้วเสร็จ"},
  {"date": "Sep 2023", "en": "Contract: pumping station → Sukhumvit (THB 446.9 M)", "th": "ลงนามสัญญา สถานีสูบน้ำ → สุขุมวิท (446.9 ล้านบาท)"},
  {"date": "Apr 2025", "en": "Contract period starts: On Nut 19 → Khlong Hua Mak (THB 510 M)", "th": "เริ่มระยะสัญญา อ่อนนุช 19 → คลองหัวหมาก (510 ล้านบาท)"},
  {"date": "Jul 2025", "en": "Tender: Sukhumvit → On Nut 19 (THB 490 M)", "th": "ประกวดราคา สุขุมวิท → อ่อนนุช 19 (490 ล้านบาท)"},
  {"date": "Aug 2026", "en": "Walkway works under way; contractor fined for dumping concrete waste in the canal", "th": "ก่อสร้างทางเดินริมคลอง ผู้รับจ้างถูกปรับฐานกวาดเศษปูนลงคลอง"},
  {"date": "Nov 2026", "en": "Prawet Burirom: ≈6 of 23 km of wall built", "th": "คลองประเวศฯ สร้างเขื่อนแล้ว ≈6 จาก 23 กม."},
  {"date": "Apr 2027", "en": "Planned end of the On Nut 19 → Khlong Hua Mak contract", "th": "กำหนดสิ้นสุดสัญญา อ่อนนุช 19 → คลองหัวหมาก"},
 ],
 "note": {
  "en": "BMA has not published maps of these works. Lines follow the canal (OpenStreetMap) between the landmarks named in tenders, and do not say which bank(s) are built. For Phra Khanong the sources say \"walkway\"; a bike path is only confirmed on Khlong Saen Saep (see that project).",
  "th": "กทม. ไม่ได้เผยแพร่แผนที่โครงการ เส้นบนแผนที่ลากตามแนวคลอง (OpenStreetMap) ระหว่างจุดอ้างอิงที่ระบุในเอกสารประกวดราคา และไม่ได้ระบุว่าสร้างฝั่งใด สำหรับคลองพระโขนงแหล่งข้อมูลระบุเพียง \"ทางเดิน\" ทางจักรยานยืนยันได้เฉพาะคลองแสนแสบ (ดูโครงการแสนแสบ)",
 },
 "nearMeters": 500, "nearCats": ["flood", "drain"],
 "sources": [
  {"title": "BMA Drainage Dept, FY2026 action plan (PDF, TH)", "url": S["plan"]},
  {"title": "Bangkok council flood committee report, Apr 2024 (TH)", "url": S["council"]},
  {"title": "Civil Engineering PCL: Phra Khanong wall project", "url": S["cec"]},
  {"title": "BMA project monitor: Phra Khanong wall stage 2", "url": S["monitor"]},
  {"title": "Thairath, 26 Aug 2026: governor at Khlong Phra Khanong", "url": S["walkway"]},
  {"title": "Siam Rath, 21 Apr 2025: Khlong Hua Mak wall", "url": S["huamak"]},
  {"title": "Siam Rath, 15 Nov 2026: Prawet Burirom 23 km / 6 km", "url": S["prawet"]},
  {"title": "Thairath, 21 Oct 2026: Khlong Nong Bon wall", "url": S["nongbon"]},
  {"title": "PR Bangkok, 27 Apr 2026: leaks at Ko Klang Phra Khanong", "url": S["watsaphan"]},
  {"title": "ThaiPR / BMA, May 2026: Bueng Nong Bon tunnel extension", "url": S["tunnel"]},
  {"title": "MGR Online 2021: Phra Khanong pumping station", "url": S["ps"]},
   {"title": "Canal geometry © OpenStreetMap contributors (ODbL)", "url": "https://www.openstreetmap.org/copyright"},
 ],
 "features": {"type": "FeatureCollection", "features": feats},
}
json.dump(doc, open("site/data/projects/east-flood.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("ok", len(feats), "features")
