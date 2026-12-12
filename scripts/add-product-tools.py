#!/usr/bin/env python3
"""Adds js/product-tools.js (image zoom + My Material Board) to every product page (pages containing .slab-detail). Idempotent."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
n = {"changed": 0, "same": 0}
for folder in ["quartz", "lucent-quartz", "quartzite", "marble", "granite", "porcelain", "sintered-stone", "natural-stone", "onyx-gemstone", "travertine", "sinks"]:
    for p in sorted((ROOT / folder).glob("*.html")):
        h = p.read_text(encoding="utf-8")
        if 'class="slab-detail' not in h:
            continue
        if "product-tools.js" in h:
            n["same"] += 1
            continue
        h2 = re.sub(r'(<script src="\.\./js/main\.js"></script>)', r'\1\n  <script src="../js/product-tools.js" defer></script>', h, count=1)
        if h2 == h:
            h2 = h.replace("</body>", '  <script src="../js/product-tools.js" defer></script>\n</body>', 1)
        p.write_text(h2, encoding="utf-8")
        n["changed"] += 1
print(n)
