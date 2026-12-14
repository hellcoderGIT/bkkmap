#!/usr/bin/env python3
"""Build site/data/projects/malls.json: new shopping malls in Greater Bangkok.
Facts hand-curated from research/malls.md (dated, sourced); landmark yardsticks from Wikipedia.
Footprints are the OSM outlines listed in research/malls.md section 3.
Size fields: gfa = whole-project gross floor/building area; retail = retail space (Cushman & Wakefield
pipeline figure where available, otherwise developer NLA). The two are not comparable with each other."""
import json, re

MD = open("research/malls.md").read()
FOOT = {}
for block in re.findall(r"```json\n(.*?)\n```", MD, re.S):
    FOOT.update(json.loads(block))

# id, status, name_en, name_th, dev, where_en, where_th, lat, lon, approx, gfa, retail, invest, opens(year for sorting),
# open_en, open_th, detail_en, detail_th, source
M = [
 # ---- under construction
 ("bangkok-mall", "building", "Bangkok Mall", "แบงค็อก มอลล์", "The Mall Group", "Bang Na", "บางนา", 13.67431, 100.61010, False,
  1_000_000, 80_000, 50e9, 2028.9, "Phase 1 Dec 2028 (reported)", "เฟสแรก ธ.ค. 2571 (ตามข่าว)",
  "Billed as Southeast Asia's largest mall/mixed-use, with a 16,000–18,000-seat arena, hotel and offices. Floor area reported as 1.0, 1.2 or 1.5 million m² (lower bound used); investment now over THB 50 bn. Started 2018, paused in COVID; the opening has slipped repeatedly (2026 → 2027 → Dec 2028 for phase 1).",
  "โครงการที่อ้างว่าเป็นศูนย์การค้า/มิกซ์ยูสใหญ่ที่สุดในเอเชียตะวันออกเฉียงใต้ มีฮอลล์คอนเสิร์ต 16,000–18,000 ที่นั่ง โรงแรม และสำนักงาน พื้นที่รวมมีรายงาน 1.0, 1.2 หรือ 1.5 ล้าน ตร.ม. (ใช้ค่าต่ำสุด) มูลค่ากว่า 5 หมื่นล้านบาท เริ่มสร้างปี 2561 หยุดช่วงโควิด กำหนดเปิดเลื่อนหลายครั้ง (2569 → 2570 → เฟสแรก ธ.ค. 2571)",
  "https://www.nationthailand.com/business/corporate/40074055"),
 ("the-central", "building", "The Central (Phahon Yothin)", "เดอะ เซ็นทรัล (พหลโยธิน)", "Central Pattana", "Chatuchak", "จตุจักร", 13.82156, 100.56187, False,
  457_409, 152_000, 21e9, 2027.1, "Q1 2027", "ไตรมาส 1/2570",
  "Central Pattana's fourth flagship, 300 m from Central Ladprao, on 49 rai between Phahon Yothin and Vibhavadi. 457,409 m² building area; ~100,000 m² leasable per CPN (C&W counts 152,000 m² retail). THB 21 bn. Slipped from Q4 2026 to Q1 2027.",
  "เรือธงแห่งที่ 4 ของเซ็นทรัลพัฒนา ห่างเซ็นทรัลลาดพร้าว 300 ม. บนที่ดิน 49 ไร่ ระหว่างพหลโยธินและวิภาวดีฯ พื้นที่อาคาร 457,409 ตร.ม. พื้นที่เช่าราว 100,000 ตร.ม. ตาม CPN (C&W นับพื้นที่ค้าปลีก 152,000 ตร.ม.) มูลค่า 21,000 ล้านบาท เลื่อนจากไตรมาส 4/2569 เป็นไตรมาส 1/2570",
  "https://investor.centralpattana.co.th/storage/document/shareholder-meetings/agm2026/cpn-agm2026-minutes-en.pdf"),
 ("central-central", "building", "CenTRal cENtrAL (Siam Square)", "เซ็นทรัล เซ็นทรัล (สยามสแควร์)", "Central Pattana + Mitsubishi Estate", "Pathum Wan", "ปทุมวัน", 13.74547, 100.53110, False,
  141_000, 30_000, 11e9, 2027.4, "Retail Q2 2027", "ส่วนค้าปลีก ไตรมาส 2/2570",
  "Youth-culture retail, offices and a 25hours Hotel on the former Scala cinema block at Siam Square, on land leased from Chulalongkorn University. 141,000 m² in three components, THB 11 bn.",
  "ศูนย์การค้าแนววัฒนธรรมวัยรุ่น สำนักงาน และโรงแรม 25hours บนที่ดินโรงภาพยนตร์สกาลาเดิม สยามสแควร์ เช่าจากจุฬาฯ พื้นที่ 141,000 ตร.ม. 3 ส่วน มูลค่า 11,000 ล้านบาท",
  "https://www.khaosodenglish.com/news/business/2026/07/07/central-pattana-launches-thb11bn-central-central-in-siam-square/"),
 ("central-embassy-2", "building", "Central Embassy 2", "เซ็นทรัล เอ็มบาสซี 2", "Central Group + Central Pattana", "Pathum Wan (Phloen Chit)", "ปทุมวัน (เพลินจิต)", 13.74495, 100.54654, False,
  450_000, 120_000, None, 2029.5, "2029", "2572",
  "\"Super-luxury\" extension on the rest of the former British Embassy land: 450,000 m² added (600,000 m² with the existing mall). The THB 83 bn joint-venture value covers both the old and new mall, so no investment is shown here.",
  "ส่วนขยายระดับซูเปอร์ลักชัวรีบนที่ดินสถานทูตอังกฤษเดิม เพิ่มพื้นที่ 450,000 ตร.ม. (รวมห้างเดิม 600,000 ตร.ม.) มูลค่ากิจการร่วมค้า 83,000 ล้านบาทรวมห้างเดิมด้วย จึงไม่แสดงมูลค่าลงทุนแยก",
  "https://www.brandbuffet.in.th/2026/11/cpn-and-central-group-joint-investment-in-central-embassy-2/"),
 ("central-bangna", "building", "Central Bangna rebuild", "เซ็นทรัล บางนา (ปรับโฉม)", "Central Pattana", "Bang Na", "บางนา", 13.66959, 100.63439, False,
  300_000, None, None, 2026.95, "Q4 2026 (not yet confirmed)", "ไตรมาส 4/2569 (ยังไม่ยืนยัน)",
  "The biggest renovation in the mall's ~30 years, turning the site into retail + offices (~300,000 m² for the whole site), staying open during works. Due Q4 2026; no reopening announcement found yet.",
  "ปรับโฉมครั้งใหญ่ที่สุดในรอบ ~30 ปี เป็นศูนย์การค้าและสำนักงาน (พื้นที่รวม ~300,000 ตร.ม.) เปิดให้บริการระหว่างก่อสร้าง กำหนดเสร็จไตรมาส 4/2569 ยังไม่พบประกาศเปิดใหม่",
  "https://www.nationthailand.com/business/property/40067587"),
 ("woeng-nakhon-kasem", "building", "Woeng Nakhon Kasem (Yaowarat)", "เวิ้งนาครเขษม (เยาวราช)", "Asset World (TCC)", "Samphanthawong", "สัมพันธวงศ์", 13.74507, 100.50423, False,
  135_000, 25_202, 16e9, 2029.0, "Pilot shops Q4 2026, full 2029", "โซนนำร่อง ไตรมาส 4/2569 เต็มรูปแบบ 2572",
  "Heritage shophouse conservation with a shopping pavilion and two luxury hotels in Chinatown, ~135,000 m² total. Retail size conflicts: 68,000 m² (Thai press) vs 25,202 m² (C&W). ~THB 16 bn incl. land.",
  "อนุรักษ์ตึกแถวเก่า พร้อมศูนย์การค้าและโรงแรมหรู 2 แห่งในเยาวราช พื้นที่รวม ~135,000 ตร.ม. พื้นที่ค้าปลีกขัดกัน: 68,000 ตร.ม. (ข่าวไทย) กับ 25,202 ตร.ม. (C&W) มูลค่า ~16,000 ล้านบาทรวมที่ดิน",
  "https://www.brandbuffet.in.th/2025/01/woeng-nakornkasem-yaowaraj-chinatown-largest-mixed-use/"),
 ("seacon-myscape", "building", "Seacon Square \"MyScape\" wing", "ซีคอนสแควร์ ศรีนครินทร์ (MyScape)", "Seacon Development", "Prawet", "ประเวศ", 13.69417, 100.64848, False,
  100_000, None, None, 2026.97, "Dec 2026 (not yet confirmed)", "ธ.ค. 2569 (ยังไม่ยืนยัน)",
  "New/redeveloped north wing of more than 100,000 m² (unclear how much is new floor area), 50% built in Jul 2026.",
  "ปีกเหนือสร้างใหม่/ปรับปรุงกว่า 100,000 ตร.ม. (ไม่ชัดว่าเป็นพื้นที่ใหม่เท่าใด) ก่อสร้างคืบหน้า 50% (ก.ค. 2569)",
  "https://www.bangkokbiznews.com/business/1243947"),
 ("platinum-palais", "building", "Platinum Palais", "แพลทินัม พาเล", "The Platinum Group", "Ratchathewi (Pratunam)", "ราชเทวี (ประตูน้ำ)", 13.75081, 100.54063, False,
  None, 30_000, 7.8e9, 2028.9, "Q4 2028 (reported)", "ไตรมาส 4/2571 (ตามข่าว)",
  "Fashion-wholesale hub next to Platinum Fashion Mall, part of a THB 7.8 bn mixed-use scheme. 30,000 m² retail (C&W).",
  "ศูนย์ค้าส่งแฟชั่นข้างแพลทินัม แฟชั่นมอลล์ ส่วนหนึ่งของโครงการมิกซ์ยูส 7,800 ล้านบาท พื้นที่ค้าปลีก 30,000 ตร.ม. (C&W)",
  "https://www.thaipr.net/?p=3715108"),
 # ---- announced with a site
 ("central-gr9", "planned", "Central GR9 (Rama 9 expansion)", "เซ็นทรัล จีอาร์ไนน์ (พระราม 9)", "Central Pattana", "Huai Khwang", "ห้วยขวาง", 13.75880, 100.56600, False,
  300_000, 34_000, None, 2028.0, "Phases from 2028", "ทยอยเปิดตั้งแต่ปี 2571",
  "Central Rama 9 to grow 2–3× to over 300,000 m² inside a 1.1 million m² \"new CBD\" district with offices and a hotel. C&W lists a first 34,000 m² part as under construction.",
  "ขยายเซ็นทรัล พระราม 9 อีก 2–3 เท่า เป็นกว่า 300,000 ตร.ม. ในย่านขนาด 1.1 ล้าน ตร.ม. พร้อมสำนักงานและโรงแรม C&W ระบุส่วนแรก 34,000 ตร.ม. อยู่ระหว่างก่อสร้าง",
  "https://www.brandbuffet.in.th/2026/03/centralpattana-5-years-plan-project/"),
 ("central-rangsit", "planned", "Central Rangsit district", "โครงการเซ็นทรัล ย่านรังสิต", "Central Pattana", "Khlong Luang, Pathum Thani", "คลองหลวง ปทุมธานี", 14.0100, 100.6100, True,
  None, None, None, 2031.0, "First phase by ~2031", "เฟสแรกราวปี 2574",
  "Central Pattana's largest project ever: a super-regional mall with offices and housing on 750 rai along Phahon Yothin. No floor area or budget published; location approximate.",
  "โครงการใหญ่ที่สุดของเซ็นทรัลพัฒนา ซูเปอร์รีเจียนัลมอลล์ พร้อมสำนักงานและที่อยู่อาศัย บนที่ดิน 750 ไร่ ริมพหลโยธิน ยังไม่เปิดเผยพื้นที่และงบประมาณ ตำแหน่งโดยประมาณ",
  "https://www.thansettakij.com/business/654833"),
 ("mega-expansion", "planned", "MEGA Bangna expansion", "เมกาบางนา ส่วนขยาย", "Central Pattana + Ikano", "Bang Phli, Samut Prakan", "บางพลี สมุทรปราการ", 13.64691, 100.68086, False,
  170_000, None, 6e9, 2028.7, "Q3 2028", "ไตรมาส 3/2571",
  "+170,000 m² taking MEGA Bangna to 800,000 m², THB 6 bn, first step of a 70 bn \"Mega City Bangna\" master plan.",
  "เพิ่มพื้นที่ 170,000 ตร.ม. รวมเป็น 800,000 ตร.ม. ลงทุน 6,000 ล้านบาท เป็นเฟสแรกของแผน Mega City Bangna 70,000 ล้านบาท",
  "https://www.nationthailand.com/business/corporate/40067833"),
 ("mall-lifestore-green", "planned", "The Mall Lifestore Green (Ramkhamhaeng)", "เดอะมอลล์ ไลฟ์สโตร์ กรีน (รามคำแหง)", "The Mall Group", "Bang Kapi", "บางกะปิ", 13.75065, 100.61081, True,
  None, None, 2e9, 2028.5, "Mid-2028", "กลางปี 2571",
  "\"Nature-led\" mall replacing The Mall 2 on 30 rai opposite 1981 Soul & Sold, timed to the Orange Line. Over THB 2 bn (single source); location approximate.",
  "ศูนย์การค้าแนวธรรมชาติแทนที่เดอะมอลล์ 2 บนที่ดิน 30 ไร่ ตรงข้าม 1981 Soul & Sold รับสายสีส้ม มูลค่ากว่า 2,000 ล้านบาท (แหล่งข่าวเดียว) ตำแหน่งโดยประมาณ",
  "https://www.thailand-business-news.com/news/345027-mall-group-plans-thb-2-billion-ramkhamhaeng-lifestyle-mall-redevelopment"),
 ("ploen-rangsit", "planned", "Ploen Rangsit", "เพลิน รังสิต", "Central Retail (Robinson)", "Thanyaburi, Pathum Thani", "ธัญบุรี ปทุมธานี", 14.00955, 100.70984, True,
  16_000, None, 1.5e9, 2027.6, "Q3 2027", "ไตรมาส 3/2570",
  "Community mall with Tops and a 220-stall fresh market, phase 1 of a 322-rai land bank at Khlong 5. THB 1.5 bn; location approximate.",
  "คอมมูนิตี้มอลล์ มีท็อปส์และตลาดสด 220 แผง เฟสแรกของที่ดิน 322 ไร่ คลอง 5 มูลค่า 1,500 ล้านบาท ตำแหน่งโดยประมาณ",
  "https://www.thansettakij.com/business/673114"),
 ("bigking-bangyai", "planned", "TCC mixed-use, ex-Big King Bang Yai", "มิกซ์ยูส ทีซีซี ที่ดินบิ๊กคิงส์ บางใหญ่", "TCC Group", "Bang Yai, Nonthaburi", "บางใหญ่ นนทบุรี", 13.88115, 100.40888, True,
  None, None, 2.2e9, 2029.9, "Not announced", "ยังไม่ประกาศ",
  "Mixed-use revival of the former Big King Bang Yai landmark (23+ rai) near the Purple Line; site being cleared (Feb 2026). THB 2.2 bn; location approximate.",
  "ฟื้นที่ดินบิ๊กคิงส์ บางใหญ่เดิม (23 ไร่+) ใกล้สายสีม่วง เป็นโครงการมิกซ์ยูส กำลังเคลียร์พื้นที่ (ก.พ. 2569) มูลค่า 2,200 ล้านบาท ตำแหน่งโดยประมาณ",
  "https://www.nationthailand.com/business/property/40063030"),
 # ---- opened 2024–26
 ("one-bangkok", "done", "One Bangkok retail", "วัน แบงค็อก", "TCC Assets + Frasers", "Pathum Wan (Rama 4)", "ปทุมวัน (พระราม 4)", 13.72752, 100.54710, False,
  None, 160_000, None, 2024.8, "Oct 2024", "ต.ค. 2567",
  "Parade, The Storeys and Post 1928: 160,000 m² of leasable retail inside the largest private development in Thai history.",
  "Parade, The Storeys และ Post 1928 พื้นที่ค้าปลีกให้เช่า 160,000 ตร.ม. ในโครงการเอกชนที่ใหญ่ที่สุดในประวัติศาสตร์ไทย",
  "https://www.frasersproperty.com/press-releases/2024/one-bangkok-newest-neighbourhood-opens-in-the-heart-of-bangkok"),
 ("phenix", "done", "Phenix (ex-Pantip Pratunam)", "ฟีนิกซ์ (พันธุ์ทิพย์ ประตูน้ำเดิม)", "Asset World (TCC)", "Ratchathewi (Pratunam)", "ราชเทวี (ประตูน้ำ)", 13.75041, 100.53727, False,
  69_000, None, None, 2024.5, "Jun 2024", "มิ.ย. 2567",
  "The old IT mall converted into a food wholesale and retail hub, over 69,000 m².",
  "เปลี่ยนห้างไอทีเดิมเป็นศูนย์ค้าส่งค้าปลีกอาหาร พื้นที่กว่า 69,000 ตร.ม.",
  "https://khaosodenglish.com/news/business/2024/06/26/pantip-pratunam-reborn-as-10b-baht-phenix-food-hub-in-bangkok"),
 ("central-park", "done", "Central Park (Dusit Central Park)", "เซ็นทรัล พาร์ค (ดุสิต เซ็นทรัล พาร์ค)", "Central Pattana + Dusit", "Bang Rak (Silom)", "บางรัก (สีลม)", 13.72847, 100.53749, False,
  130_000, 78_000, None, 2025.7, "Sep 2025", "ก.ย. 2568",
  "Mall in the THB 46 bn Dusit Central Park, with a 7-rai rooftop park overlooking Lumphini.",
  "ศูนย์การค้าในโครงการดุสิต เซ็นทรัล พาร์ค (46,000 ล้านบาท) มีสวนบนหลังคา 7 ไร่ มองเห็นสวนลุมพินี",
  "https://www.tatnews.org/2025/09/central-park-shopping-centre-opens-as-bangkoks-newest-world-class-landmark/"),
 ("central-northville", "done", "Central Northville", "เซ็นทรัล นอร์ทวิลล์", "Central Pattana", "Mueang Nonthaburi", "เมืองนนทบุรี", 13.86610, 100.49686, False,
  210_000, 45_000, 4.5e9, 2026.5, "Jul 2026", "ก.ค. 2569",
  "Rebuild of Central Rattanathibet as a \"longevity destination\" with an indoor garden. THB 4.5 bn.",
  "สร้างใหม่แทนเซ็นทรัล รัตนาธิเบศร์ แนวคิดเพื่อสุขภาพและอายุยืน มีสวนในอาคาร ลงทุน 4,500 ล้านบาท",
  "https://www.khaosod.co.th/economics/news_10309105"),
 ("soul-sold-1981", "done", "1981 Soul & Sold (ex-The Mall Ramkhamhaeng)", "1981 Soul & Sold (เดอะมอลล์ รามคำแหงเดิม)", "The Mall Group", "Bang Kapi", "บางกะปิ", 13.75312, 100.60925, False,
  100_000, 32_700, 1.3e9, 2026.5, "Jul 2026", "ก.ค. 2569",
  "Old The Mall Ramkhamhaeng rebuilt as a vintage, collectibles and culture hub.",
  "ปรับเดอะมอลล์ รามคำแหงเดิมเป็นศูนย์รวมของวินเทจ ของสะสม และวัฒนธรรม",
  "https://www.thansettakij.com/business/662696"),
 ("cloud-11", "done", "Cloud 11", "คลาวด์ 11", "MQDC", "Phra Khanong (Punnawithi)", "พระโขนง (ปุณณวิถี)", 13.68326, 100.60816, False,
  None, 71_000, None, 2026.55, "Jul 2026", "ก.ค. 2569",
  "\"Creator hub\" with studios, offices, a YOTEL and 71,000 m² of retail; opened after slipping from 2024 and 2025.",
  "ศูนย์รวมครีเอเตอร์ มีสตูดิโอ สำนักงาน โรงแรม YOTEL และพื้นที่ค้าปลีก 71,000 ตร.ม. เปิดหลังเลื่อนจากปี 2567 และ 2568",
  "https://mqdc.com/news/809-mqdc-unveils-cloud-11-a-new-creative-landmark-transforming-south-sukhumvit-into-asia-s-next-hub-for-innovation-and-the-creative-economy"),
 ("happitat", "done", "Happitat (The Forestias)", "Happitat (เดอะ ฟอเรสเทียส์)", "CP Axtra", "Bang Phli, Samut Prakan", "บางพลี สมุทรปราการ", 13.65650, 100.66656, False,
  200_000, None, 15e9, 2026.6, "Aug 2026", "ส.ค. 2569",
  "Nature-themed retail complex of over 200,000 m² on 60 rai at Bang Na–Trat km 7. Investment reported as over THB 15 bn (other reports: over 20 bn).",
  "ศูนย์การค้าแนวธรรมชาติกว่า 200,000 ตร.ม. บนที่ดิน 60 ไร่ บางนา–ตราด กม.7 ลงทุนกว่า 15,000 ล้านบาท (บางแหล่งว่ากว่า 20,000 ล้าน)",
  "https://www.nationthailand.com/business/40069996"),
 # ---- existing landmarks as yardsticks (not counted)
 ("ref-iconsiam", "reference", "ICONSIAM (2018)", "ไอคอนสยาม (2561)", "Siam Piwat + CP + MQDC", "Khlong San", "คลองสาน", 13.7267, 100.5102, False,
  None, 525_000, None, 2018.9, "Open since 2018", "เปิดปี 2561",
  "Existing landmark for comparison: 525,000 m² retail floor space (Wikipedia).", "ห้างเดิมเพื่อเปรียบเทียบ: พื้นที่ค้าปลีก 525,000 ตร.ม. (Wikipedia)",
  "https://en.wikipedia.org/wiki/Iconsiam"),
 ("ref-centralworld", "reference", "CentralWorld", "เซ็นทรัลเวิลด์", "Central Pattana", "Pathum Wan", "ปทุมวัน", 13.74654, 100.53905, False,
  550_000, 409_500, None, 1990.0, "Open since 1989/2006", "เปิดปี 2532/2549",
  "Existing landmark for comparison: 550,000 m² mall floor area, 409,500 m² leasable (Wikipedia).", "ห้างเดิมเพื่อเปรียบเทียบ: พื้นที่ศูนย์การค้า 550,000 ตร.ม. พื้นที่เช่า 409,500 ตร.ม. (Wikipedia)",
  "https://en.wikipedia.org/wiki/CentralWorld"),
 ("ref-paragon", "reference", "Siam Paragon (2005)", "สยามพารากอน (2548)", "Siam Piwat + MBK", "Pathum Wan", "ปทุมวัน", 13.74683, 100.53497, False,
  None, 400_000, None, 2005.9, "Open since 2005", "เปิดปี 2548",
  "Existing landmark for comparison: 400,000 m² (labelled retail area on Wikipedia).", "ห้างเดิมเพื่อเปรียบเทียบ: 400,000 ตร.ม. (Wikipedia ระบุเป็นพื้นที่ค้าปลีก)",
  "https://en.wikipedia.org/wiki/Siam_Paragon"),
 ("ref-mega", "reference", "MEGA Bangna (2012)", "เมกาบางนา (2555)", "Central Pattana + Ikano", "Bang Phli, Samut Prakan", "บางพลี สมุทรปราการ", 13.6471, 100.68048, False,
  630_000, None, None, 2012.9, "Open since 2012", "เปิดปี 2555",
  "Existing landmark for comparison: about 630,000 m² today (800,000 m² after the +170,000 m² expansion, per the developers).", "ห้างเดิมเพื่อเปรียบเทียบ: ปัจจุบันราว 630,000 ตร.ม. (800,000 ตร.ม. หลังขยาย 170,000 ตร.ม. ตามข้อมูลผู้พัฒนา)",
  "https://www.nationthailand.com/business/corporate/40067833"),
]
FOOT_MAP = {"the-central": "the-central-phahonyothin", "central-central": "central-central-siam"}

feats = []
for (mid, st, en, th, dev, wen, wth, lat, lon, approx, gfa, retail, inv, oy, oen, oth, den, dth, src) in M:
    p = {"kind": "mall", "mid": mid, "status": st, "tier": "core", "name_en": en, "name_th": th, "dev": dev,
         "where_en": wen, "where_th": wth, "opens": oy, "open_en": oen, "open_th": oth,
         "detail_en": den, "detail_th": dth, "source": src}
    if approx: p["approx"] = True
    if gfa: p["gfa_m2"] = gfa
    if retail: p["retail_m2"] = retail
    if inv: p["invest_thb"] = int(inv)
    size = gfa or retail
    if size: p["size"] = size
    feats.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [lon, lat]}, "properties": p})
    ring = FOOT.get(FOOT_MAP.get(mid, mid))
    if ring and mid != "mall-lifestore-green":   # that outline is an unverified candidate
        feats.append({"type": "Feature", "geometry": {"type": "Polygon", "coordinates": ring},
                      "properties": {"kind": "footprint", "mid": mid, "status": st, "tier": "core", "name_en": en, "name_th": th,
                                     "detail_en": "Site / building outline from OpenStreetMap. " + den,
                                     "detail_th": "แนวเขตพื้นที่/อาคารจาก OpenStreetMap " + dth, "source": src}})

# ---- existing malls from OpenStreetMap (shop=mall / department_store with a named outline >= 8,000 m²)
# input: cache/gmalls.geojson (osmium export of the Greater Bangkok extract, see README)
from shapely.geometry import shape, mapping
KX, KY = 111320 * 0.9716, 110574
SAME = {  # OSM mall that IS one of the project malls above -> borrow its outline instead of listing it twice
    "Phenix": "phenix", "1981 Soul & Sold": "soul-sold-1981", "Central Northville": "central-northville",
    "Central world": "ref-centralworld", "MEGAbangna": "ref-mega", "ICONSIAM": "ref-iconsiam", "Siam Paragon": "ref-paragon",
    "Parade": "one-bangkok", "Post 1928": "one-bangkok", "The Storeys": "one-bangkok", "Happitat": "happitat",
    "Central Park Bangkok": "central-park",
}
status_of = {f["properties"]["mid"]: f["properties"] for f in feats if f["properties"]["kind"] == "mall"}
has_foot = {f["properties"]["mid"] for f in feats if f["properties"]["kind"] == "footprint"}
def ring(g):
    g = g.simplify(0.00002)
    return mapping(g)
n_exist = 0
for f in json.load(open("cache/gmalls.geojson"))["features"]:
    p = f["properties"]; g = shape(f["geometry"])
    if g.geom_type not in ("Polygon", "MultiPolygon") or not p.get("name") or p.get("shop") not in ("mall", "department_store"): continue
    area = g.area * KX * KY
    if area < 8000: continue
    en = p.get("name:en") or p["name"]; th = p.get("name:th") or p["name"]
    mid = SAME.get(en)
    if mid:
        q = status_of[mid]
        if mid not in has_foot or mid == "one-bangkok":
            feats.append({"type": "Feature", "geometry": ring(g), "properties": {"kind": "footprint", "mid": mid, "status": q["status"], "tier": "core",
                          "name_en": q["name_en"], "name_th": q["name_th"], "detail_en": "Building outline from OpenStreetMap. " + q["detail_en"],
                          "detail_th": "แนวอาคารจาก OpenStreetMap " + q["detail_th"], "source": q["source"]}})
            has_foot.add(mid)
        continue
    n_exist += 1
    det_en = f"Existing mall (OpenStreetMap). Building footprint about {round(area, -3):,.0f} m² of ground (not floor area)."
    det_th = f"ห้างที่เปิดอยู่แล้ว (OpenStreetMap) พื้นที่ฐานอาคารราว {round(area, -3):,.0f} ตร.ม. (ไม่ใช่พื้นที่รวมทุกชั้น)"
    base = {"kind": "existing", "status": "existing", "tier": "core", "name_en": en, "name_th": th, "detail_en": det_en, "detail_th": det_th,
            "source": f"https://www.openstreetmap.org/{p['@type'] if '@type' in p else 'way'}/{p['@id']}" if "@id" in p else "https://www.openstreetmap.org/copyright"}
    feats.append({"type": "Feature", "geometry": ring(g), "properties": base})
    c = g.representative_point()
    feats.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [round(c.x, 5), round(c.y, 5)]}, "properties": {**base, "foot_m2": round(area)}})
print(n_exist, "existing malls from OSM")

doc = {
 "id": "malls", "icon": "🛍️", "asOf": "14 Dec 2026",
 "title": {"en": "New shopping malls", "th": "ห้างสรรพสินค้าใหม่"},
 "tagline": {"en": "Size, money and opening dates, compared", "th": "เทียบขนาด เงินลงทุน และกำหนดเปิด"},
 "compare": True,
 "existingCount": None,
 "statusLabels": {
   "done": {"en": "Opened 2024–26", "th": "เปิดแล้ว 2567–69"},
   "building": {"en": "Under construction", "th": "กำลังก่อสร้าง"},
   "planned": {"en": "Announced", "th": "ประกาศแล้ว"},
   "reference": {"en": "Existing landmark", "th": "ห้างเดิม (เทียบขนาด)"},
   "existing": {"en": "Existing mall", "th": "ห้างที่เปิดอยู่แล้ว"},
 },
 "summary": {
  "en": "Bangkok's mall building has not slowed. About 600,000 m² of new retail space is under construction for 2026–2030, and much more is announced. The largest projects are The Mall Group's Bangkok Mall in Bang Na (over THB 50 bn, phase 1 now aimed at late 2028), Central Pattana's The Central on Phahon Yothin (Q1 2027) and Central Embassy 2 (2029). Most new projects are mixed-use, combining shops with offices, hotels, homes or arenas, and many sit on rail lines or replace older malls.\n\nAnalysts are divided. Krungsri Research expects average occupancy to fall to about 89% in 2026 and warns of oversupply outside the centre in 2027–28. Bang Na–Trat, already congested, gains several large centres at once. Opening dates often slip.",
  "th": "การสร้างศูนย์การค้าในกรุงเทพฯ ยังไม่ชะลอตัว ปัจจุบันมีพื้นที่ค้าปลีกใหม่ราว 600,000 ตร.ม. อยู่ระหว่างก่อสร้าง กำหนดทยอยเปิดในปี 2569–2573 และยังมีโครงการที่ประกาศแล้วอีกจำนวนมาก โครงการใหญ่ที่สุดได้แก่ แบงค็อก มอลล์ ของเดอะมอลล์ กรุ๊ป ที่บางนา (มูลค่ากว่า 5 หมื่นล้านบาท เฟสแรกล่าสุดตั้งเป้าปลายปี 2571) เดอะ เซ็นทรัล พหลโยธิน ของเซ็นทรัลพัฒนา (ไตรมาสแรกปี 2570) และเซ็นทรัล เอ็มบาสซี 2 (ปี 2572) โครงการใหม่ส่วนใหญ่เป็นมิกซ์ยูสที่รวมร้านค้า สำนักงาน โรงแรม ที่อยู่อาศัย หรือฮอลล์คอนเสิร์ตไว้ด้วยกัน และหลายแห่งตั้งอยู่แนวรถไฟฟ้าหรือสร้างแทนห้างเก่า\n\nนักวิเคราะห์ยังเห็นต่างกัน วิจัยกรุงศรีคาดว่าอัตราการเช่าเฉลี่ยจะลดลงเหลือราว 89% ในปี 2569 และเตือนถึงภาวะพื้นที่ล้นตลาดนอกเขตใจกลางเมืองในปี 2570–2571 ถนนบางนา–ตราดซึ่งรถติดอยู่แล้วจะมีศูนย์การค้าขนาดใหญ่เปิดพร้อมกันหลายแห่ง และกำหนดเปิดของหลายโครงการมักเลื่อนออกไป",
 },
 "facts": [
  {"value": {"en": "~596,000 m²", "th": "~596,000 ตร.ม."}, "label": {"en": "retail space under construction, opening 2026–30 (C&W)", "th": "พื้นที่ค้าปลีกระหว่างก่อสร้าง เปิดปี 2569–73 (C&W)"}},
  {"value": {"en": "~89%", "th": "~89%"}, "label": {"en": "expected average occupancy 2026 (94.6% in 2024)", "th": "อัตราการเช่าเฉลี่ยคาดการณ์ปี 2569 (ปี 2567: 94.6%)"}},
  {"value": {"en": "330,000 m²", "th": "330,000 ตร.ม."}, "label": {"en": "new retail space expected in 2026, 4× 2025", "th": "พื้นที่ค้าปลีกใหม่ปี 2569 มากกว่าปี 2568 กว่า 4 เท่า"}},
  {"value": {"en": "> 50 bn ฿", "th": "> 5 หมื่นล้าน"}, "label": {"en": "Bangkok Mall, Bang Na: the largest project", "th": "แบงค็อก มอลล์ บางนา โครงการใหญ่ที่สุด"}},
 ],
 "timeline": [
  {"date": "Dec 2026", "en": "Central Bangna rebuild and Seacon \"MyScape\" due (not yet confirmed)", "th": "เซ็นทรัล บางนา ปรับโฉม และซีคอน MyScape ครบกำหนด (ยังไม่ยืนยัน)"},
  {"date": "Q1 2027", "en": "The Central, Phahon Yothin", "th": "เดอะ เซ็นทรัล พหลโยธิน"},
  {"date": "Q2 2027", "en": "CenTRal cENtrAL, Siam Square", "th": "เซ็นทรัล เซ็นทรัล สยามสแควร์"},
  {"date": "Q3 2027", "en": "Ploen Rangsit", "th": "เพลิน รังสิต"},
  {"date": "2028", "en": "Central GR9 phases, Lifestore Green, MEGA Bangna expansion, Platinum Palais", "th": "เซ็นทรัล จีอาร์ไนน์ ไลฟ์สโตร์ กรีน เมกาบางนาส่วนขยาย แพลทินัม พาเล"},
  {"date": "Dec 2028", "en": "Bangkok Mall phase 1 (reported)", "th": "แบงค็อก มอลล์ เฟสแรก (ตามข่าว)"},
  {"date": "2029", "en": "Central Embassy 2; Woeng Nakhon Kasem full opening", "th": "เซ็นทรัล เอ็มบาสซี 2 / เวิ้งนาครเขษม เปิดเต็มรูปแบบ"},
  {"date": "~2031", "en": "Central Rangsit first phase", "th": "เซ็นทรัล ย่านรังสิต เฟสแรก"},
 ],
 "note": {
  "en": "Two size measures are kept apart because they are not comparable: \"floor area\" is the whole project (often including offices, hotels or parking); \"retail space\" is mostly Cushman & Wakefield's pipeline figure or the developer's leasable area. Not on the map: Riva Ramkhamhaeng (Central Retail, 54,000 m², 2028) and Live Ramintra (C&W only), whose exact sites are unknown; TEN Bangkok and Asiatique are luxury / attraction-led, not malls. Locations marked \"approx.\" are not exact.",
  "th": "แยกขนาดเป็น 2 แบบเพราะเทียบกันไม่ได้: \"พื้นที่รวม\" คือทั้งโครงการ (มักรวมสำนักงาน โรงแรม หรือที่จอดรถ) ส่วน \"พื้นที่ค้าปลีก\" ส่วนใหญ่มาจากตัวเลขของ Cushman & Wakefield หรือพื้นที่ให้เช่าของผู้พัฒนา ไม่ได้แสดงบนแผนที่: ริว่า รามคำแหง (เซ็นทรัล รีเทล 54,000 ตร.ม. ปี 2571) และ Live Ramintra (ข้อมูล C&W เท่านั้น) เพราะไม่ทราบที่ตั้งแน่ชัด ส่วน TEN Bangkok และเอเชียทีคเป็นโครงการหรู/แหล่งท่องเที่ยว ไม่ใช่ศูนย์การค้า ตำแหน่งที่ระบุว่า \"โดยประมาณ\" ไม่ใช่ตำแหน่งจริง",
 },
 "nearMeters": 0,
 "sources": [
  {"title": "Cushman & Wakefield, Bangkok retail MarketBeat Q2 2026 (PDF)", "url": "https://assets.cushmanwakefield.com/-/media/cw/marketbeat-pdfs/2026/q2/apac-and-gc/thailand-bangkok-retail-mb-2q2026.pdf"},
  {"title": "Central Pattana AGM 2026 minutes (PDF)", "url": "https://investor.centralpattana.co.th/storage/document/shareholder-meetings/agm2026/cpn-agm2026-minutes-en.pdf"},
  {"title": "The Nation, 29 Nov 2026: Bangkok Mall phase 1 Dec 2028", "url": "https://www.nationthailand.com/business/corporate/40074055"},
  {"title": "The Nation, 11 Dec 2026: Bangkok's next wave of megaprojects", "url": "https://www.nationthailand.com/business/property/40074505"},
  {"title": "Khaosod English, Jul 2026: CenTRal cENtrAL, THB 11 bn", "url": "https://www.khaosodenglish.com/news/business/2026/07/07/central-pattana-launches-thb11bn-central-central-in-siam-square/"},
  {"title": "Brand Buffet, Nov 2026: Central Embassy 2 JV (TH)", "url": "https://www.brandbuffet.in.th/2026/11/cpn-and-central-group-joint-investment-in-central-embassy-2/"},
  {"title": "Brand Buffet, Mar 2026: CPN 5-year plan, GR9 (TH)", "url": "https://www.brandbuffet.in.th/2026/03/centralpattana-5-years-plan-project/"},
  {"title": "Thansettakij: Central Rangsit 750 rai (TH)", "url": "https://www.thansettakij.com/business/654833"},
  {"title": "The Nation, Jul 2026: MEGA Bangna expansion", "url": "https://www.nationthailand.com/business/corporate/40067833"},
  {"title": "Bangkokbiznews, Nov 2026: Riva Ramkhamhaeng (TH)", "url": "https://www.bangkokbiznews.com/business/1259904"},
  {"title": "Thailand Business News, 10 Dec 2026: Lifestore Green", "url": "https://www.thailand-business-news.com/news/345027-mall-group-plans-thb-2-billion-ramkhamhaeng-lifestyle-mall-redevelopment"},
  {"title": "Krungsri Research, May 2026: retail occupancy outlook", "url": "https://www.krungsri.com/en/research/industry/industry-outlook/real-estate/commercial-buildings-in-bmr/io/retail-space-2026"},
  {"title": "Bangkok Post: analysts dubious of CP Axtra (Happitat)", "url": "https://www.bangkokpost.com/business/general/2921897/analysts-dubious-of-cp-axtra-project"},
  {"title": "Wikipedia: ICONSIAM (yardstick)", "url": "https://en.wikipedia.org/wiki/Iconsiam"},
  {"title": "Wikipedia: CentralWorld (yardstick)", "url": "https://en.wikipedia.org/wiki/CentralWorld"},
  {"title": "Wikipedia: Siam Paragon (yardstick)", "url": "https://en.wikipedia.org/wiki/Siam_Paragon"},
  {"title": "Outlines © OpenStreetMap contributors (ODbL)", "url": "https://www.openstreetmap.org/copyright"},
 ],
 "features": {"type": "FeatureCollection", "features": feats},
}
doc["existingCount"] = n_exist
json.dump(doc, open("site/data/projects/malls.json", "w"), ensure_ascii=False, separators=(",", ":"))
from collections import Counter
print(Counter(f["properties"]["status"] for f in feats if f["properties"]["kind"] == "mall"),
      sum(1 for f in feats if f["properties"]["kind"] == "footprint"), "footprints")
