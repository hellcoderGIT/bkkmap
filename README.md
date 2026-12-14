# Bangkok Fix Map

Interactive map of problems reported by Bangkok residents through
[Traffy Fondue](https://www.traffy.in.th/) (public open-data API, no key).

- `scripts/snapshot.py` pulls the last 30 days from
  `publicapi.traffy.in.th/share/teamchadchart/search` (1000/page), guesses a
  category from the Thai description (the API no longer returns `type`), and
  writes a compact `site/data/tickets.json`.
- `scripts/translate.py` adds English (machine) translations via Google
  Translate's free web endpoint, cached by ticket id: each night only new
  reports get translated. The cache is published as `data/en.json` and read
  back by the next run (bootstrap seed: release `translations`).
- `site/` is a static MapLibre page (OpenFreeMap dark basemap, free, no key).
  Clicking a report re-fetches it live from the API for the full text and
  current status.
- `.github/workflows/update.yml` refreshes the snapshot nightly (03:00 Bangkok) and deploys
  to GitHub Pages, so it costs $0 to run.

Local: `python3 scripts/snapshot.py && python3 scripts/translate.py site/data/tickets.json site/data/en.json && cd site && python3 -m http.server`

The site is bilingual (ไทย / English); it picks the browser language and remembers the choice.
