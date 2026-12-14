# Bangkok PM2.5: long-term, free, keyless sources

Researched 2026-12-14. **CONFIRMED** means I downloaded or tested it from this machine, or it comes straight from a primary file. **REPORTED** means it comes from a secondary source or web snippet and was not verified.

## TL;DR: recommended pipeline

1. **Backbone, 2011 to 2025: PCD daily per-station CSVs on the government open-data catalog (CKAN, no key).** CONFIRMED.
   - Daily 24-h mean PM2.5 for every PCD station in Bangkok and its vicinity.
   - One file per year:
     - 2011 to 2020 are wide CSVs.
     - 2021 to 2024 are wide CSVs.
     - 2025 is a tidy long CSV with a validity flag.
   - These are the official validated numbers. They match PCD's own annual summary tables.
   - This is the longest consistent series available. It beats OpenAQ, which only starts in April 2021.
2. **Gap fill and current data, 2023-H2 and 2026 to now:**
   - **OpenAQ S3 archive**, hourly. Has 7 of the 12 long-running Bangkok PCD stations, from 2021-04-30. The archive lags real time by about 4 days.
   - **Air4Thai `getHistoryData`**, hourly, last ~6 months. Has every station, including the 5 not found in OpenAQ.
   - The nightly job aggregates hourly values to daily means using local time (Asia/Bangkok, 01:00 to 24:00).
3. **Headline annual stats: PCD annual-summary CSVs**, 2015 to 2025. These give each station's annual mean, max/min daily value, and exceedance count / valid days. Use them to cross-check, or directly for the "has it got worse?" chart.
4. **"Bangkok average" definition.** Station membership changes a lot over time: 1 station in 2011, about 12 from 2019. A naive all-station average therefore shifts with the station mix. For the trend chart use one of these:
   - (a) **54T Din Daeng (roadside) alone**, 2011 to 2025. The only station covering the whole period.
   - (b) **Fixed core 59T + 61T**, ambient, 2015 to 2025.
   - (c) **The 12-station mean from 2019 on.**
   Each figure should be labelled with which of these it uses.

## 1. PCD daily per-station PM2.5 (the backbone)

**Dataset page:** "ข้อมูลคุณภาพอากาศจากจุดตรวจวัดคุณภาพอากาศอัตโนมัติพื้นที่กรุงเทพมหานครและปริมณฑล" (PCD automatic stations, Bangkok and vicinity). It is published in two places:
- data.go.th: `air-quality-bangkok-metropolitan-region1`. This copy only goes up to 2024.
- PCD's own CKAN: `12_02_aaq_pm2-5_bkk_metro`. This copy **has 2025**.

**Metadata API (keyless, CKAN 3).** CONFIRMED.
```
https://pcd.gdcatalog.go.th/api/3/action/package_show?id=12_02_aaq_pm2-5_bkk_metro
https://data.go.th/api/3/action/package_show?id=air-quality-bangkok-metropolitan-region1   (mirror, up to 2024)
```
The nightly job should read `result.resources[].url` instead of hard-coding the links. New years get appended, for example the 2025 file was added on 2026-07-21.

**Files.** All downloaded OK with `curl -sk`. The PCD catalog TLS chain may need `-k`, like Air4Thai.

| Year | URL (prefix `https://pcd.gdcatalog.go.th/dataset/78495048-ce78-4b53-b6b9-63610fc9e841/resource/`) | Format |
|---|---|---|
| 2011 (BE 2554) | `d15285e8-d00f-4da0-8607-659dc86ce8c0/download/aqpm2.5bangkokmetropolitanregion2554.csv` | wide, M/D/YYYY, cp874 |
| 2012 | `7c842b7c-a24b-4b04-9d1a-a946beee0b6e/download/aqpm2.5bangkokmetropolitanregion2555.csv` | wide, M/D/YYYY |
| 2013 | `f166a354-724a-4a9a-bc50-7df0ad50a4a8/download/aqpm2.5bangkokmetropolitanregion2556.csv` | wide, M/D/YYYY |
| 2014 | `4891a2bd-bd45-434b-88e1-48b5a64f3dcb/download/aqpm2.5bangkokmetropolitanregion2557.csv` | wide, M/D/YYYY |
| 2015 | `ab49f737-e0b3-4a38-9353-c665f22f3d8a/download/aqpm2.5bangkokmetropolitanregion2558.csv` | wide, M/D/YYYY |
| 2016 | `b2f28cbc-39f6-4109-987c-32c8deb7f2b5/download/aqpm2.5bangkokmetropolitanregion2559.csv` | wide, M/D/YYYY |
| 2017 | `86f496d1-c1d7-414e-a3ab-77012ead0609/download/aqpm2.5bangkokmetropolitanregion2560.csv` | wide, M/D/YYYY |
| 2018 | `f90c1537-8945-4550-a03e-d9707ad204c5/download/aqpm2.5bangkokmetropolitanregion2561.csv` | wide, M/D/YYYY |
| 2019 | `34bf6524-f421-4f19-b771-9ea6f2c09155/download/aqpm2.5bangkokmetropolitanregion2562.csv` | wide, M/D/YYYY |
| 2020 | `891ffa28-4fbb-460f-98f5-fbe53f4f6878/download/aqpm2.5bangkokmetropolitanregion2563.csv` | wide, M/D/YYYY |
| 2021 | `db3b9fb8-9942-41e5-b2de-bc8921b77ecb/download/pm2.52021.csv` | wide, M/D/YYYY, nationwide (~78 stations) |
| 2022 | `abef7c27-0493-4926-a751-549a19d55159/download/pm2.52022.csv` | wide, M/D/YYYY, nationwide |
| 2023 | `c0953258-884e-4ac0-837f-60efcfbe8bd4/download/pm2.52023.csv` | wide, M/D/YYYY, **only Jan to Jun (181 days)** |
| 2024 | `0ffc0ce3-bad5-4daf-9223-8212b165ac15/download/pm2.52024.csv` | wide, **D/M/YYYY**, 1 decimal, thousands of trailing blank rows |
| 2025 | `131fb591-1475-408d-bc4e-ec589763f08d/download/pm2.5_daily_2025_single_sheet.csv` | **long**, UTF-8 |

**Format notes** (CONFIRMED by parsing every file):
- **Wide files:** the header is `Date,02T,05T,...`. There is one column per station code; an empty cell means no data.
  - 2011 to 2022 values are integers. From 2024 they have 1 decimal.
  - Encoding: older files are cp874/TIS-620 (only the footer note has Thai text). 2023 and later are ASCII or UTF-8.
- **Date order changes in 2024**, from M/D to D/M. Detect it per file: if any first field is greater than 12, the file is D/M.
  - The 2021 header has `72T(เก่า)` and `72T(ใหม่)` (old and new 72T).
  - Drop rows whose first field isn't a date. These are blank padding rows and a footer note.
- **2025 long file:** columns are `observation_date (ISO),parameter,averaging_period (24-hour),station_code,station_name,station_location,measured_value,original_value,data_status (Valid|Missing|Not Available),unit`. There are 38,325 rows, about 105 stations × 365 days.
- **Coverage of the 12 Bangkok stations:** days with data per year, CONFIRMED from the files:

| Station | 2011 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 (H1) | 24 | 25 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 54T Din Daeng roadside | 215 | 330 | 266 | 282 | 341 | 134 | 0 | 157 | 362 | 362 | 362 | 363 | 181 | 366 | 365 |
| 61T Bodindecha, Wang Thonglang | | | | 120 | 350 | 318 | 343 | 319 | 358 | 346 | 358 | 363 | 178 | 321 | 360 |
| 59T Public Relations Dept, Phaya Thai | | | | | 262 | 348 | 331 | 300 | 364 | 365 | 364 | 363 | 181 | 366 | 363 |
| 05T TMD Bang Na | | | | | | 190 | 313 | 346 | 364 | 366 | 364 | 363 | 179 | 351 | 357 |
| 52T Thonburi roadside | | | | | | 188 | 348 | 359 | 365 | 362 | 364 | 361 | 181 | 360 | 339 |
| 50T Chula Hospital, Rama IV roadside | | | | | | | 204 | 362 | 363 | 361 | 360 | 356 | 148 | 365 | 364 |
| 53T Chokchai police, Lat Phrao roadside | | | | | | | 205 | 365 | 365 | 359 | 357 | 320 | 162 | 365 | 352 |
| 03T Kanchanaphisek, Bang Khun Thian | | | | | | | | 76 | 359 | 364 | 360 | 364 | 175 | 356 | 361 |
| 10T Khlong Chan, Bang Kapi | | | | | | | | 68 | 353 | 357 | 353 | 345 | 175 | 355 | 358 |
| 11T Huai Khwang NHA (Din Daeng dist.) | | | | | | | | 76 | 360 | 364 | 364 | 363 | 181 | 321 | 121 |
| 02T Bansomdej Univ., Thon Buri | | | | | | | | | 134 | 363 | 361 | 362 | 179 | 366 | 361 |
| 12T Nonsi Witthaya, Yan Nawa | | | | | | | | | 136 | 365 | 362 | 353 | 174 | 345 | 365 |

- **Vicinity stations** in the same files: 08T, 13T, 14T, 16T–20T, 22T, 27T, 81T and others (Samut Prakan, Nonthaburi, Pathum Thani, Samut Sakhon).
- **Station areas and coordinates:** take them from the live Air4Thai JSON (`getNewAQI_JSON.php`, fields `areaEN`, `lat`, `long`).
- **Known gap:** 2023-07-01 to 2023-12-31 is missing from PCD's daily file. Fill it from OpenAQ (section 2) and accept gaps for the 5 stations OpenAQ doesn't carry. Or use the PCD annual summary for 2023 (section 3), which covers the full year.
- **Sanity check** (CONFIRMED): 54T on 2023-01-02 is 33 in the PCD file. The OpenAQ hourly mean for the same day is 31.3 (24 h). That is close; the small difference comes from the PCD averaging window and validation.

## 2. OpenAQ S3 archive: confirmed Bangkok location IDs

- **URL pattern:** `https://openaq-data-archive.s3.amazonaws.com/records/csv.gz/locationid=<ID>/year=YYYY/month=MM/location-<ID>-YYYYMMDD.csv.gz` (keyless).
- **Values:** hourly, local-time timestamps (+07:00).
- **Provider:** "Air4Thai" (OpenAQ provider id 118). The OpenAQ Air4Thai adapter went live 2021-04-29 (openaq-fetch PR #747), so **no Thai data in OpenAQ starts before 2021-04-30**.
- **Older OpenAQ "Thailand" adapter:** an earlier adapter scraped aqmthai.com from 2015 and is now inactive. I did not find any archive location IDs for it.
- **aqmthai.com itself:** the site is now broken ("Connection failed" DB error), so it is not a usable source either.

**Metadata trick (keyless):**
- `https://explore.openaq.org/locations/<ID>` is server-rendered. The HTML embeds the location JSON: name, provider, sensors, coordinates, `datetimeFirst`, `datetimeLast`.
- `api.openaq.org/v3` still returns 401 without a key.

**IDs found by probing the archive** (about 280 small requests over 225500–225720 and 368385–368420; the name and lat/lon come from a downloaded file). CONFIRMED.

**Long-running PCD stations:** all have year= prefixes 2021 to 2026 and a first file on 2021-04-30.

| OpenAQ ID | OpenAQ name | PCD code | Lat, Lon | Last file seen |
|---|---|---|---|---|
| 225612 | Bansomdejchaopraya Rajabhat University | 02T | 13.732846, 100.487662 | 2026-12-10 |
| 225686 | Highway NO.3902 km.13 +600 | 03T | 13.636514, 100.414262 | 2026-12-10 |
| 225580 | National Housing Authority Klongchan | 10T | 13.779873, 100.646009 | 2026-12-10 |
| 225685 | National Housing Huaykwang | 11T | 13.77553, 100.569195 | **no 2026 folder; stops in 2025** (matches 11T having only 121 days in PCD 2025) |
| 225653 | Chokchai Police Station | 53T | 13.7954248, 100.5930298 | 2026-12-10 |
| 225673 | National Housing Authority Dindaeng | 54T | 13.76251667, 100.5502 | 2026-12-10 |
| 225650 | The Government Public Relations Department | 59T | 13.783185, 100.540489 | 2026-12-10 |

**Not found in OpenAQ:** 05T (TMD Bang Na), 12T (Nonsi), 50T (Chula), 52T (Thonburi substation) and 61T (Bodindecha) were not in the probed ID blocks. They may exist under IDs I didn't probe, or OpenAQ may have dropped them; that is unverified. For these stations use PCD files plus Air4Thai history.

**BMA / district-office sites relayed by Air4Thai** (Air4Thai ids `bkpNNt`), all from 2021:

| ID | Name |
|---|---|
| 225641 | Din Dang, Bangkok (= Air4Thai bkp56t; **different** from 54T) |
| 225642 | Bang Phlat District Office |
| 225568 | Bang Khen DO |
| 225571 | Bang Khun Thian DO |
| 225572 | Kasetsart University |
| 225574 | Phra Khanong DO |
| 225575 | Bangkok Noi Train Police Station |
| 225577 | Bank of Ayudhya HQ Yan Nawa |
| 225582 | Khlong Toei DO |
| 225590 | Sai Mai DO |
| 225591 | Lat Phrao DO |
| 225593 | Big C Bang Na |
| 225595 | Bang Bon 5 Market |
| 225596 | Sathon DO |
| 225599 | Bangrak Lovely Plaza |
| 225604 | Seacon Square |
| 225610 | Bueng Kum DO |
| 225613 | Lat Krabang Hospital |
| 225614 | Tha Phra Intersection |
| 225617 | Suan Luang DO |
| 225619 | Don Mueang DO |
| 225621 | Thon Buri Market Sanam Luang 2 |
| 225622 | Huai Khwang DO |
| 225624 | Odeon Circus |
| 225631 | NESDC Office |
| 225632 | Chom Thong DO |
| 225633 | Siam University |
| 225634 | Rat Burana DO |
| 225635 | Wang Thonglang DO |
| 225638 | Samyan Mitrtown |
| 225640 | Library under King Taksin Bridge |
| 225647 | Phra Nakhon DO |
| 225651 | Saphan Sung DO |
| 225652 | Thanon Tok Intersection |
| 225656 | Bang Sue DO |
| 225660 | Rama 9 Park Min Buri |
| 225667 | Mahaisawan Intersection |
| 225668 | Bang Kapi DO |
| 225671 | Khlong Sam Wa DO |
| 225672 | Suan Sayam–Ram Intra |
| 225677 | Lak Si DO |
| 225678 | Bang Khae DO |
| 225679 | Dusit DO |
| 225680 | Sri Nakhon Khuean Khan Park |
| 225681 | Sukhumvit 63 roadside |
| 225682 | KMUTT |
| 225683 | Nong Chok DO |
| 225684 | Army Apartment Sam Sen |
| 225688 | Ratchathewi DO |

**BMA park sensors**, from 2022:

| ID | Name |
|---|---|
| 368390 | Thawee Wanarom |
| 368391 | Suan Luang Rama IX |
| 368392 | Ramintra Sports Park |
| 368393 | Rommani Thungsikan |
| 368394 | Lumpini |
| 368395 | Thonburirom |
| 368396 | Queen Sirikit Park |
| 368397 | Rama VIII Park |
| 368398 | Santiphap |
| 368399 | Benjakitti |
| 368400 | Bang Kho Laem DO (Mobile) |
| 368401 | Nong Chok Park |
| 368402 | Serithai |
| 368403 | Chatuchak Park |
| 368404 | 60th Anniv. Queen Sirikit Park |
| 368405 | Bang Khae Phirom |
| 368406 | 80th Anniv. Park |
| 368407 | Wachirabenchathat |
| 368408 | Phra Nakhon Park |

**Vicinity:**

| ID | Name | PCD code |
|---|---|---|
| 225629 | Dept of Disease Control, Nonthaburi | 13T |
| 225637 | South Bangkok Power Plant | 16T |
| 225643 | Bangkok Univ. Rangsit | 20T |
| 225645 | NHA Bangplee | 19T |
| 225665 | Samut Prakan City Hall | 18T |

**Archive quirks** (CONFIRMED):
- Some days are missing. 225673 has 309 daily files in 2023, and the 2024-01-01 file has no pm25 rows.
- One location can have two pm25 sensor ids; 225642 does (1304146 and 16312587). Average or dedupe by datetime.

**US Embassy Bangkok:** I found no evidence of a US Embassy / AirNow-DOS PM2.5 monitor in Bangkok (REPORTED negative; the AirNow embassy page didn't confirm one). It is not in OpenAQ's Bangkok results either. As the brief noted, dosairnowdata.org is dead.

## 3. Published annual statistics (PCD, primary)

**Annual summary CSVs:**
- Dataset `12_15_pm2-5_as_1y` on data.go.th (2015 to 2024).
- PCD CKAN `12_14_aaq_pm2-5_average` (adds 2025: `.../resource/9729cb19-ad5f-42a9-b4ef-e17d7e830546/download/pm2.5-2025-english-headers.csv`).
- Per year, the files are `bkk-amb_YYYY_pm2.5.csv` (Bangkok ambient) and `bkk-road_YYYY_pm2.5.csv` (Bangkok roadside); also `bma_` (vicinity) and `prov_` (provinces).
- Columns: `Station, max 24h, min 24h, Exceed_Count ("n/valid_days"), annual mean`. The last row is the standard.

CONFIRMED (downloaded and parsed). Format: **annual mean µg/m³ (days over the Thai daily standard / valid days)**. The standard in force was 50 µg/m³ up to 2022. The 2023 row is labelled "50** 37.5***" because the standard changed mid-year. It was 37.5 from 2024. The annual standard was 25, changed to 15 from 2022/23.

Ambient Bangkok stations:

| Year | 02T Thon Buri | 05T Bang Na | 10T Khlong Chan | 11T Din Daeng | 12T Chong Nonsi | 59T Phaya Thai | 61T Wang Thonglang |
|---|---|---|---|---|---|---|---|
| 2015 | – | – | – | – | – | 18 (3/262) | 27 (26/350) |
| 2016 | – | 28 (16/190) | – | – | – | 23 (5/348) | 27 (33/318) |
| 2017 | – | 24 (23/313) | – | – | – | 25 (15/331) | 26 (27/343) |
| 2018 | – | 23 (19/346) | – | – | – | 20 (13/300) | 25 (27/319) |
| 2019 | 25 (3/134) | 21 (17/364) | 21 (14/353) | 24 (18/360) | 24 (1/136) | 21 (12/364) | 26 (23/358) |
| 2020 | 24 (24/263) | 19 (17/366) | 20 (9/357) | 21 (13/364) | 21 (14/265) | 19 (11/365) | 22 (16/346) |
| 2021 | 24 (26/362) | 20 (16/365) | 20 (7/354) | 21 (14/365) | 20 (13/363) | 18 (13/365) | 21 (6/359) |
| 2022 | 23 (6/362) | 23 (7/363) | 19 (1/345) | 20 (4/363) | 22 (3/353) | 16 (2/363) | 20 (3/363) |
| 2023 | 28 (59/355) | 26 (39/363) | 22 (17/321) | 24 (27/363) | 24 (25/356) | 18 (6/365) | 22 (11/360) |
| 2024 | 26 (63/366) | 23 (34/351) | 20 (27/355) | 22 (30/321) | 21 (25/345) | 16 (13/366) | 21 (18/321) |
| 2025 | 23 (55/361) | 21 (39/357) | 21 (35/358) | 31 (33/121) | 21 (38/365) | 17 (24/363) | 21 (37/360) |

Roadside Bangkok stations:

| Year | 03T Kanchanaphisek* | 50T Rama IV | 52T Intharaphitak | 53T Lat Phrao | 54T Din Daeng |
|---|---|---|---|---|---|
| 2015 | – | – | – | – | 36 (60/341) |
| 2016 | – | – | 29 (22/188) | – | 43 (37/134) |
| 2017 | (file has shifted columns, unusable) | | | | |
| 2018 | 41 (19/76) | 28 (25/362) | 29 (45/359) | 26 (22/365) | 35 (18/157) |
| 2019 | 36 (39/359) | 27 (23/363) | 25 (22/365) | 26 (21/365) | 33 (33/362) |
| 2020 | 30 (42/364) | 25 (24/361) | 23 (19/362) | 22 (24/359) | 32 (45/362) |
| 2021 | 30 (35/361) | 25 (20/361) | 25 (24/365) | 24 (26/358) | 33 (46/363) |
| 2022 | 28 (20/364) | 26 (10/356) | 22 (5/361) | 22 (8/320) | 31 (19/363) |
| 2023 | 36 (92/357) | 27 (37/328) | 27 (47/363) | 26 (48/342) | 33 (66/365) |
| 2024 | 26 (57/356) | 26 (50/365) | 24 (49/360) | 23 (48/365) | 30 (86/366) |
| 2025 | 25 (58/361) | 25 (59/364) | 25 (57/339) | 25 (58/352) | 26 (63/365) |

\* In the 2015–2024 roadside files, the first roadside row is labelled "มหาวิทยาลัยราชภัฏบ้านสมเด็จเจ้าพระยา" (Bansomdej University), which looks like a template copy error. The 2025 file names the same row "ริมถนนกาญจนาภิเษก เขตบางขุนเทียน" (Kanchanaphisek Road, Bang Khun Thian), which is 03T. The values match my recompute of 03T from the daily file, e.g. 2019: 35.9.

**Recomputed from the PCD daily files** (CONFIRMED, my own computation). Format: annual mean / days > 37.5 / days > 50. Only years with at least 200 valid days are shown. All years use the **same thresholds**, so they are comparable across the 2023 rule change.

| Station | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2024 | 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 54T | 33.2/70/23 (215 d) | 33.7/90/46 | 35.1/83/40 | 35.9/103/41 | 36.2/137/60 | – | – | – | 33.4/105/33 | 32.1/98/45 | 32.6/101/46 | 30.9/93/19 | 30.1/86/20 | 25.8/63/22 |
| 61T | – | – | – | – | 27.4/70/26 | 26.9/66/33 | 25.6/66/27 | 25.3/53/27 | 25.8/54/23 | 21.8/39/16 | 20.7/24/6 | 19.8/11/3 | 21.1/18/5 | 20.9/37/13 |
| 59T | – | – | – | – | 18.5/13/3 | 23.2/35/5 | 24.9/50/15 | 20.4/31/13 | 20.9/36/12 | 19.1/37/11 | 18.3/36/13 | 16.4/10/2 | 16.4/13/2 | 16.7/24/5 |
| 05T | – | – | – | – | – | – | 23.8/64/23 | 22.7/55/19 | 21.5/47/17 | 19.4/41/17 | 19.8/43/16 | 23.1/44/7 | 23.3/34/12 | 21.3/39/15 |

Other stations, recomputed the same way:
- 52T: 2017 31.1 → 2025 24.8.
- 50T: about 25 to 28 throughout.
- 03T: 2019 35.9 → 2025 25.0.

**All-Bangkok-station daily mean** (recomputed: average of the Bangkok stations available each day, then the annual mean of that):

| Year | Annual mean | Days > 37.5 | Days > 50 | Days > 15 (WHO 24-h) | Avg stations per day |
|---|---|---|---|---|---|
| 2011 | 33.2 | 70 | 23 | 206 | 1 (54T only) |
| 2012 | 33.7 | 90 | 46 | 324 | 1 |
| 2013 | 35.1 | 83 | 40 | 261 | 1 |
| 2014 | 31.9 | 80 | 31 | 266 | 1.4 |
| 2015 | 28.9 | 79 | 33 | 333 | 2.6 |
| 2016 | 28.6 | 83 | 30 | 318 | 3.2 |
| 2017 | 26.0 | 65 | 26 | 297 | 4.8 |
| 2018 | 26.8 | 76 | 32 | 297 | 6.7 |
| 2019 | 25.8 | 54 | 19 | 305 | 10.6 |
| 2020 | 23.1 | 46 | 23 | 243 | 11.8 |
| 2021 | 23.4 | 54 | 17 | 231 | 11.9 |
| 2022 | 22.7 | 35 | 7 | 282 | 11.7 |
| 2023 (H1 only) | 31.4 | 53 | 27 | 162 | 11.6 |
| 2024 | 23.1 | 37 | 10 | 265 | 11.6 |
| 2025 | 22.5 | 46 | 16 | 246 | 11.1 |

Caveats:
- Before 2019 this series is dominated by roadside 54T, so it is biased high. Don't present the 2011 to 2018 decline as a city-wide trend without saying so.
- Every Bangkok station is far above the WHO annual guideline of 5 µg/m³ in every year.

**Other figures:**
- PCD `pm2.5exceedratio.csv` (CONFIRMED download): "% PM2.5 exceeding the standard (37.5)" by year.
  - Values: 2018 38.36, 2019 47.12, 2020 31.69, 2021 34.25, 2022 29.59, 2023 42.47, 2024 36.07.
  - Its scope is not stated: it is probably the share of stations or station-days nationwide, not Bangkok. Don't use it for Bangkok.
- REPORTED: Thai PBS Policy Watch says Bangkok's 2025 average PM2.5 was 17.6 µg/m³ and the national figure 17.8, with 2023 up 13% on 2022. The station set is unknown and the value is lower than the PCD per-station means above. It probably includes the BMA sensor network.

## 4. Other sources checked

- **Air4Thai history API** (already known): about the last 6 months only, hourly, all stations including bkp*. Use it for the current period and for stations missing from OpenAQ.
- **aqmthai.com** (old PCD portal, 1990s to 2010s history download): **dead**. `public_report.php` returns 404 and `/web/home.php` shows a DB connection error. CONFIRMED.
- **BMA open data** (`https://data.bangkok.go.th/api/3/action/package_search?q=PM2.5`, CKAN, keyless; CONFIRMED):
  - `kpisbangkok_1102`: a 2020-only XLSX of monthly min/max for 7 PCD stations.
  - Nothing long-term.
- BMA's own sensor network (bangkokairquality.com) did not connect from this machine. Its sensors are relayed through Air4Thai (bkp*) and OpenAQ (district offices from 2021, parks from 2022), so that is the practical keyless route.
- **Berkeley Earth:** the old `berkeleyearth.lbl.gov/air-quality/...` text files don't connect. The current site offers per-location "Download Hourly Data" (REPORTED). It is an interpolated model product that only covers recent years, so it is not useful for a 2011+ station series.
- **Mendeley dataset** gshnd9tsrr: daily PM2.5 for 12 Bangkok stations, 2020–2024 (REPORTED). It is redundant with the PCD files.

## 5. Nightly job sketch

1. **One-off backfill** (commit the result as static JSON/CSV in the repo):
   - Fetch the PCD CKAN `package_show` for `12_02_aaq_pm2-5_bkk_metro` and download every resource.
   - Parse the wide files, detecting M/D vs D/M per file; parse the 2025 long file, keeping `data_status == Valid`.
   - Produce a tidy table `date, station_code, pm25_daily`.
   - Fill 2023-07..12 from OpenAQ for 02T, 03T, 10T, 11T, 53T, 54T, 59T: hourly → daily mean.
2. **Nightly:**
   - Pull Air4Thai `getHistoryData` (curl -k) for the last ~7 days for the 12 core stations. Upsert daily means for days not yet covered by an official PCD file.
   - Optionally use OpenAQ S3 as a second source.
   - Check the PCD `package_show` monthly for a new year's file (the 2026 file is likely around mid-2027). When it appears, replace provisional values with official ones.
3. **Chart:**
   - "Has it got worse?" Use the fixed stations 54T (2011+), 61T and 59T (2015+), and the 12-station mean (2019+).
   - Show days > 37.5 and > 15 computed with the **same** thresholds for every year. Don't mix in PCD's official exceedance counts, which switch threshold in 2023.

Sources: data.go.th and pcd.gdcatalog.go.th CKAN APIs (above); openaq-data-archive S3; explore.openaq.org location pages; github.com/openaq/openaq-fetch (`src/adapters/air4thai.js`, `src/sources/th.json`); Thai PBS Policy Watch (policywatch.thaipbs.or.th/article/life-281, REPORTED figures).
