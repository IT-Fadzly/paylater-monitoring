#!/usr/bin/env python3
"""Crawl Atome Malaysia's public merchant directory into one JSON file.

Starts from https://www.atome.my/paylater-merchants/sitemap.xml (robots.txt
allows all) and the merchants in a previous run's file, then follows every
merchant page's "recommended merchants" links until no new merchant turns up.
The sitemap alone misses live merchants (Adidas, for one, in Dec 2026).
Keeps for each merchant: name, slug, categories, website (if it sells
online) and every in-store outlet with its address.

Usage: python3 scripts/crawl_atome.py OUT.json [--workers 4] [--prev OLD.json] [--extra slug ...]
"""
import argparse, concurrent.futures as cf, datetime, html, json, re, sys, time, urllib.parse, urllib.request

BASE = "https://www.atome.my"
UA = "Mozilla/5.0 (compatible; paylater-monitoring/1.0)"
NEXT = re.compile(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', re.S)


def get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-MY"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return 404, ""
            err = e
        except Exception as e:  # network hiccup: back off and retry
            err = e
        time.sleep(2 * (i + 1))
    print(f"failed {url}: {err}", file=sys.stderr)
    return 0, ""


def next_data(page):
    m = NEXT.search(page)
    return json.loads(m.group(1)) if m else None


def categories(index_data):
    """Map merchant id -> directory section titles (Women, Beauty, ...)."""
    cats = {}
    for sec in index_data["props"]["contextContainer"].get("merchantData", []):
        if sec.get("reference") in ("allstore", "featured"):
            continue
        for mid in sec.get("topContents") or []:
            cats.setdefault(mid, []).append(sec.get("title"))
    return cats


def strip_brand(outlet_name, brand):
    m = re.match(r"^\s*" + re.escape(brand) + r"\s*\((.*)\)\s*$", outlet_name, re.I)
    return m.group(1) if m else outlet_name


def merchant(slug):
    status, page = get(f"{BASE}/paylater-merchants/{urllib.parse.quote(slug, safe='+-._~')}")
    if status != 200:
        return slug, None, status
    d = next_data(page)
    b = (d or {}).get("props", {}).get("pageProps", {}).get("brand")
    if not b:
        return slug, None, status
    name = html.unescape(b.get("displayName") or slug).strip()
    web = ""
    for om in b.get("onlineMerchants") or []:
        u = om.get("redirectUrl") or ""
        if u.startswith("https://") or u.startswith("http://"):
            web = u
            break
    outlets = []
    for o in b.get("offlineMerchants") or []:
        outlets.append([strip_brand(html.unescape(o.get("displayName") or ""), name),
                        re.sub(r"\s+", " ", html.unescape(o.get("address") or "")).strip()])
    l3 = b.get("level3Categories")
    recs = [r.get("slug") for r in (d["props"]["pageProps"].get("recomments") or []) if r.get("slug")]
    return slug, {"id": b.get("id"), "n": name, "s": slug, "w": web, "o": outlets,
                  "status": b.get("opsStatus"), "l3": l3 if isinstance(l3, list) else [], "recs": recs}, status


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--prev", help="previous output; its merchants are re-checked so none drop out unnoticed")
    ap.add_argument("--extra", nargs="*", default=[], help="slugs to check that may be missing from the sitemap")
    a = ap.parse_args()

    _, sm = get(f"{BASE}/paylater-merchants/sitemap.xml")
    slugs = [urllib.parse.unquote(html.unescape(u.rsplit("/", 1)[1])) for u in re.findall(r"<loc>([^<]+)</loc>", sm)]
    if not slugs:
        sys.exit("sitemap empty or unreachable")
    in_sitemap = set(slugs)
    if a.prev:
        try:
            old = json.load(open(a.prev, encoding="utf-8"))
            if "merchants" in old:  # crawl output
                slugs += [m["s"] for m in old["merchants"]]
            else:  # the page's atome.json
                slugs += [urllib.parse.unquote(i["u"].split("/paylater-merchants/", 1)[1])
                          for i in old["items"] if "/paylater-merchants/" in i.get("u", "") and not i.get("gone")]
        except (OSError, ValueError, KeyError) as e:
            print(f"ignoring --prev: {e}", file=sys.stderr)
    slugs += a.extra
    print(f"{len(in_sitemap)} merchants in sitemap", file=sys.stderr)

    _, idx = get(f"{BASE}/paylater-merchants/{urllib.parse.quote(slugs[0], safe='+-._~')}")
    cats = categories(next_data(idx)) if idx else {}

    out, missing, seen = [], [], set()
    with cf.ThreadPoolExecutor(a.workers) as ex:
        todo = set()
        def add(s):
            if s and s not in seen:
                seen.add(s)
                todo.add(ex.submit(merchant, s))
        for s in slugs:
            add(s)
        while todo:
            done, todo = cf.wait(todo, return_when=cf.FIRST_COMPLETED)
            for f in done:
                slug, m, st = f.result()
                if m:
                    for r in m.pop("recs"):
                        add(r)
                    m["c"] = cats.get(m.pop("id"), [])
                    m["d"] = slug in in_sitemap  # listed in Atome's sitemap
                    out.append(m)
                elif slug in in_sitemap:
                    missing.append([slug, st])
                if (len(out) + len(missing)) % 200 == 0:
                    print(f"{len(out)} found, {len(seen)} queued", file=sys.stderr)
    # Merchants outside the directory's category lists: borrow the category most
    # often given to other merchants with the same Atome sub-category ids.
    votes = {}
    for m in out:
        for l in m["l3"]:
            for c in m["c"]:
                votes.setdefault(l, {}).setdefault(c, 0)
                votes[l][c] += 1
    for m in out:
        if not m["c"]:
            tally = {}
            for l in m["l3"]:
                for c, n in votes.get(l, {}).items():
                    tally[c] = tally.get(c, 0) + n
            if tally:
                m["c"] = [max(tally, key=tally.get)]
        del m["l3"]
    out.sort(key=lambda m: m["n"].lower())
    doc = {"updated": datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d"),
           "source": f"{BASE}/paylater-merchants (sitemap plus recommended-merchant links)", "count": len(out),
           "outlets": sum(len(m["o"]) for m in out), "not_in_sitemap": sum(1 for m in out if not m["d"]), "missing": missing, "merchants": out}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))
    print(f"wrote {len(out)} merchants, {doc['outlets']} outlets, {len(missing)} missing", file=sys.stderr)


if __name__ == "__main__":
    main()
