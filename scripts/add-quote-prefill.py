#!/usr/bin/env python3
"""
Product pages: make the main "Request a quote" button open the home-page quote form with the product (and material)
already filled in:   ../index.html?product=Super%20White...&material=Quartz#quote

The home page reads ?product= and ?material= (see index.html) and fills "Selected product" and "Preferred material".
Links are rel="nofollow" so the parameter URLs are not crawled; the home page's canonical stays the clean URL.
Idempotent. Usage: python3 -I scripts/add-quote-prefill.py [--dry-run]
"""
import html, pathlib, re, sys, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
DRY = "--dry-run" in sys.argv
MATERIAL = {
    "quartz": "Quartz", "lucent-quartz": "Quartz", "quartzite": "Quartzite", "marble": "Marble", "granite": "Granite",
    "porcelain": "Porcelain slabs & tiles", "sintered-stone": "Sintered stone", "natural-stone": "Natural stone",
    "onyx-gemstone": "Onyx & gemstone", "travertine": "Travertine", "sinks": None,
}
PAT = re.compile(r'<a href="\.\./index\.html[^"]*"( rel="nofollow")? class="btn btn-cta">Request a quote</a>')
n = {"changed": 0, "same": 0, "nobtn": 0}
for folder, mat in MATERIAL.items():
    for p in sorted((ROOT / folder).glob("*.html")):
        h = p.read_text(encoding="utf-8")
        m = re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S)
        if not m:
            n["nobtn"] += 1
            continue
        name = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1)))).strip()[:120]
        q = {"product": name}
        if mat:
            q["material"] = mat
        url = "../index.html?" + urllib.parse.urlencode(q, quote_via=urllib.parse.quote) + "#quote"
        new = f'<a href="{html.escape(url, quote=True)}" rel="nofollow" class="btn btn-cta">Request a quote</a>'
        h2, c = PAT.subn(lambda _: new, h, count=1)
        if c == 0:
            n["nobtn"] += 1
            continue
        if h2 == h:
            n["same"] += 1
            continue
        n["changed"] += 1
        if not DRY:
            p.write_text(h2, encoding="utf-8")
print(n)
