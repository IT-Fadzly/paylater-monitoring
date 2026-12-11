#!/usr/bin/env python3
"""Turn crawl_atome.py output into atome.json, the file the page loads.

Usage: python3 scripts/atome_page.py CRAWL.json OUT.json [--notes scripts/atome_notes.json]
"""
import argparse, json, os, urllib.parse

ap = argparse.ArgumentParser()
ap.add_argument("crawl")
ap.add_argument("out")
ap.add_argument("--notes", default=os.path.join(os.path.dirname(__file__), "atome_notes.json"))
a = ap.parse_args()

crawl = json.load(open(a.crawl, encoding="utf-8"))
notes = json.load(open(a.notes, encoding="utf-8"))
year = int(crawl["updated"][:4])
items, names = [], set()
for m in crawl["merchants"]:
    it = {"n": m["n"], "c": (m.get("c") or ["Other"])[0], "on": bool(m.get("w")), "st": bool(m.get("o")),
          "u": "https://www.atome.my/paylater-merchants/" + urllib.parse.quote(m["s"], safe="+-._~"),
          "y": year, "v": "In Atome's directory today"}
    if m.get("w", "").startswith("https://"):
        it["w"] = m["w"]
    if m.get("o"):
        it["o"] = m["o"]
    if not it["on"] and not it["st"]:
        it["x"] = "Atome lists no website or outlet for it; ask the shop how to pay with Atome."
    it.update(notes["notes"].get(m["s"].lower(), {}))
    names.add(it["n"].lower())
    items.append(it)
for e in notes["extra"]:
    if e["n"].lower() not in names:
        e = dict(e)
        if not e.get("gone") and int(e.get("y") or 0) < 2025:
            e["gone"] = f"Not in Atome's directory (last seen {e.get('y')})"
        items.append(e)
items.sort(key=lambda i: i["n"].lower())
doc = {"updated": crawl["updated"], "source": crawl["source"], "items": items}
json.dump(doc, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(f"{len(items)} items, {sum(len(i.get('o', [])) for i in items)} outlets, {os.path.getsize(a.out)//1024} KB")
