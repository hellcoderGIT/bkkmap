#!/usr/bin/env python3
"""Thai -> English for report texts, cached by ticket id.

Uses Google Translate's free public web endpoint (no key). Only texts that are
not in the cache get translated, so the nightly job only does the new ones.
Usage: translate.py tickets.json cache.json [seed.json ...]
Adds an "en" field (index in fields) to every row of tickets.json."""
import json, os, sys, time, urllib.parse, urllib.request

URL = "https://translate.googleapis.com/translate_a/single?" + urllib.parse.urlencode(
    {"client": "gtx", "sl": "th", "tl": "en", "dt": "t"})
SEP = "\n⁂\n"
MAX_CHARS = 4500   # per request (endpoint limit is ~5000)
MAX_LEN = 600      # per report


def call(texts):
    q = SEP.join(texts)
    for i in range(5):
        try:
            req = urllib.request.Request(URL, data=urllib.parse.urlencode({"q": q}).encode(),
                                         headers={"User-Agent": "Mozilla/5.0 (bkkmap open-data viewer)"})
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.load(r)
            out = "".join(s[0] for s in d[0] if s and s[0]).split("⁂")
            if len(out) == len(texts):
                return [o.strip() for o in out]
            if len(texts) == 1:
                return [" ".join(out).strip()]
            # separator got mangled: split the batch
            h = len(texts) // 2
            return call(texts[:h]) + call(texts[h:])
        except Exception as e:  # noqa
            print(f"  retry {i+1}: {e}", file=sys.stderr)
            time.sleep(10 * (i + 1))
    return [None] * len(texts)


def main():
    tickets_p, cache_p, *seeds = sys.argv[1:]
    cache = {}
    for p in seeds + [cache_p]:
        try:
            cache.update(json.load(open(p)))
        except Exception:
            pass
    d = json.load(open(tickets_p))
    F = {f: i for i, f in enumerate(d["fields"])}
    full = d.pop("_full", {})   # id -> full description (from snapshot.py)
    desc_of = {r[F["id"]]: r[F["desc"]] for r in d["rows"]}
    todo = [r[F["id"]] for r in d["rows"] if r[F["id"]] not in cache and (full.get(r[F["id"]]) or r[F["desc"]])]
    print(f"{len(d['rows'])} reports, {len(todo)} to translate", file=sys.stderr)
    budget = float(os.environ.get("TRANSLATE_MAX_MIN", "40")) * 60
    workers = int(os.environ.get("TRANSLATE_WORKERS", "2"))
    batches, batch, size = [], [], 0
    for tid in todo:
        txt = ((full.get(tid) or "").strip() or desc_of[tid])[:MAX_LEN].replace("⁂", "*")
        if batch and size + len(txt) > MAX_CHARS:
            batches.append(batch); batch, size = [], 0
        batch.append((tid, txt)); size += len(txt) + 3
    if batch:
        batches.append(batch)
    t0, done = time.time(), 0

    def work(b):
        if time.time() - t0 > budget:
            return b, [None] * len(b)
        res = call([t for _, t in b])
        time.sleep(0.3)
        return b, res

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(workers) as ex:
        for i, (b, res) in enumerate(ex.map(work, batches)):
            for (tid, _), en in zip(b, res):
                if en:
                    cache[tid] = en
            done += len(b)
            if i % 50 == 0:
                print(f"  {done}/{len(todo)} ({time.time()-t0:.0f}s)", file=sys.stderr)
                json.dump(cache, open(cache_p, "w"), ensure_ascii=False)
    if time.time() - t0 > budget:
        print("time budget reached; the rest is done next run", file=sys.stderr)

    keep = {r[F["id"]] for r in d["rows"]}
    cache = {k: v for k, v in cache.items() if k in keep}
    json.dump(cache, open(cache_p, "w"), ensure_ascii=False, separators=(",", ":"))
    d["fields"].append("en")
    for r in d["rows"]:
        r.append((cache.get(r[F["id"]]) or "")[:400])
    json.dump(d, open(tickets_p, "w"), ensure_ascii=False, separators=(",", ":"))
    print(f"translated {sum(1 for r in d['rows'] if r[-1])}/{len(d['rows'])}", file=sys.stderr)


if __name__ == "__main__":
    main()
