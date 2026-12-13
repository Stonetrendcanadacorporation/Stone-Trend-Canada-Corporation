#!/usr/bin/env python3
"""
Adds a short project title + description (data-title attribute and a hidden <p class="gallery-desc">) to the gallery photos listed in
scripts/gallery-descriptions.json, and loads the photo viewer script. Idempotent. The text stays in the page HTML so it is crawlable;
the viewer (js/gallery-viewer.js) shows it when a photo is opened.   Usage: python3 -I scripts/add-gallery-descriptions.py
"""
import html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "scripts" / "gallery-descriptions.json").read_text(encoding="utf-8"))["items"]
p = ROOT / "gallery.html"
s = p.read_text(encoding="utf-8")

ART = re.compile(r'(<article class="gallery-item gallery-item--photo"[^>]*?)((?: data-title="[^"]*")?)(>)(\s*<div class="gallery-media">\s*<img src="[^"]*?/([^"/]+)"[^>]*>\s*</div>)((?:\s*<p class="gallery-desc" hidden>.*?</p>)?)', re.S)
used = set()

def sub(m):
    fname = m.group(5)
    matches = [k for k in data if fname.startswith(k)]
    if matches:
        key = max(matches, key=len)  # the longest key wins, so a file name that extends another key gets its own text
        title, desc = data[key]
        if True:
            used.add(key)
            return (m.group(1) + f' data-title="{html.escape(title, quote=True)}"' + m.group(3) + m.group(4) +
                    f'\n            <p class="gallery-desc" hidden>{html.escape(desc, quote=False)}</p>')
    return m.group(0)

new = ART.sub(sub, s)
missing = sorted(set(data) - used)
if missing:
    sys.exit("No gallery photo found for: %s" % missing)
if '<script src="js/gallery-viewer.js"' not in new:
    new = new.replace('<script src="js/main.js"></script>', '<script src="js/gallery-viewer.js" defer></script>\n  <script src="js/main.js"></script>', 1)
if new != s:
    p.write_text(new, encoding="utf-8")
print({"described": len(used), "changed": new != s})
