#!/usr/bin/env python3
"""Writes a tiny redirect page at every OLD product URL listed in scripts/url-renames.json, so old links, bookmarks
and saved boards keep working after the SEO renames. (vercel.json is already near Vercel's 2,048-redirect cap, so
pages use meta-refresh + canonical stubs instead; renamed photos use real 301s in vercel.json.)
Stubs carry the marker <!-- st-redirect-stub --> and are skipped by build-seo.py / build-search-index.py.
Safe to re-run; run it last (build-site.sh does). If the public domain changes: SITE_URL=https://... python3 -I scripts/make-redirect-stubs.py"""
import json, os, pathlib, html
ROOT = pathlib.Path(__file__).resolve().parent.parent
CFG = json.loads((pathlib.Path(__file__).with_name("seo.config.json")).read_text())
SITE = os.environ.get("SITE_URL", CFG["site_url"]).rstrip("/")
renames = json.loads((pathlib.Path(__file__).with_name("url-renames.json")).read_text())["pages"]
TPL = """<!DOCTYPE html>
<!-- st-redirect-stub -->
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>This page has moved | Stone Trend Canada</title>
<link rel="canonical" href="{site}/{new}">
<meta http-equiv="refresh" content="0; url=/{new}">
<meta name="theme-color" content="#080909">
</head><body style="margin:0;padding:2rem;background:#080909;color:#f4efe6;font:16px/1.5 system-ui,sans-serif">
<p>This page has moved. <a href="/{new}" style="color:#c9ad73">Continue to the new page</a>.</p>
</body></html>
"""
made = skipped = 0
for old, new in sorted(renames.items()):
    if not (ROOT / new).exists():
        skipped += 1
        continue
    p = ROOT / old
    if p.exists() and "<!-- st-redirect-stub -->" not in p.read_text(encoding="utf-8")[:400]:
        skipped += 1          # a real page now lives at the old name: never overwrite it
        continue
    p.write_text(TPL.format(site=SITE, new=html.escape(new, quote=True)), encoding="utf-8")
    made += 1
print({"stubs_written": made, "skipped": skipped})
