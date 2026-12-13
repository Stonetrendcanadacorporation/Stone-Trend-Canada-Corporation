#!/usr/bin/env python3
"""
Adds a short "Related guides" list (contextual internal links to Stone Journal articles and key pages) to service and
material pages, between <!-- st-related --> markers so it can be re-run safely. Edit the RELATED map below to change links.
Usage: python3 -I scripts/add-related-guides.py
"""
import html, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
J = "journal/"
RELATED = {
    "kitchen-countertops.html": [
        (J + "how-to-measure-kitchen-countertops.html", "How to measure your kitchen countertops for an estimate"),
        (J + "replacing-countertops-without-replacing-cabinets.html", "Can you replace countertops without replacing your cabinets?"),
        (J + "quartz-vs-quartzite.html", "Quartz vs quartzite: what's the difference?"),
        (J + "granite-vs-quartz-countertops.html", "Granite vs quartz countertops: which to choose?"),
        (J + "choosing-a-countertop-edge-profile.html", "Choosing a countertop edge profile"),
        (J + "how-countertop-templating-works.html", "How countertop templating works"),
    ],
    "kitchen-backsplashes.html": [
        (J + "full-height-stone-backsplashes.html", "Full-height stone backsplashes: a guide"),
        (J + "matching-countertops-with-kitchen-cabinets.html", "Matching countertops with kitchen cabinets"),
        ("kitchen-countertops.html#pricing", "Kitchen countertop pricing and estimator"),
    ],
    "kitchen-cabinets.html": [
        (J + "matching-countertops-with-kitchen-cabinets.html", "Matching countertops with kitchen cabinets"),
        (J + "replacing-countertops-without-replacing-cabinets.html", "Can you replace countertops without replacing your cabinets?"),
        ("kitchen-countertops.html#estimate", "Estimate your countertop cost"),
    ],
    "bathroom-vanities.html": [
        (J + "caring-for-natural-stone.html", "Caring for natural stone countertops"),
        (J + "choosing-a-countertop-edge-profile.html", "Choosing a countertop edge profile"),
        ("sinks.html", "Sinks for stone vanity tops"),
    ],
    "porcelain-shower-walls.html": [
        (J + "porcelain-vs-sintered-stone.html", "Porcelain vs sintered stone: large slabs compared"),
        ("porcelain-slabs.html", "Browse porcelain slabs and tiles"),
    ],
    "our-process.html": [
        (J + "how-to-measure-kitchen-countertops.html", "How to measure your kitchen countertops for an estimate"),
        (J + "how-countertop-templating-works.html", "How countertop templating works"),
        ("kitchen-countertops.html#estimate", "Estimate your countertop cost online"),
    ],
    "quartz-slabs.html": [
        (J + "quartz-vs-quartzite.html", "Quartz vs quartzite: what's the difference?"),
        (J + "granite-vs-quartz-countertops.html", "Granite vs quartz countertops: which to choose?"),
        ("kitchen-countertops.html#pricing", "Kitchen countertop pricing in Toronto and the GTA"),
    ],
    "granite-slabs.html": [
        (J + "granite-vs-quartz-countertops.html", "Granite vs quartz countertops: which to choose?"),
        (J + "caring-for-natural-stone.html", "Caring for natural stone countertops"),
    ],
    "quartzite-slabs.html": [
        (J + "quartz-vs-quartzite.html", "Quartz vs quartzite: what's the difference?"),
        (J + "caring-for-natural-stone.html", "Caring for natural stone countertops"),
    ],
    "marble-slabs.html": [(J + "caring-for-natural-stone.html", "Caring for natural stone countertops")],
    "natural-stone-slabs.html": [(J + "caring-for-natural-stone.html", "Caring for natural stone countertops")],
    "travertine-slabs.html": [(J + "caring-for-natural-stone.html", "Caring for natural stone countertops")],
    "porcelain-slabs.html": [(J + "porcelain-vs-sintered-stone.html", "Porcelain vs sintered stone: large slabs compared")],
    "sintered-stone-slabs.html": [(J + "porcelain-vs-sintered-stone.html", "Porcelain vs sintered stone: large slabs compared")],
    "materials.html": [
        (J + "quartz-vs-quartzite.html", "Quartz vs quartzite: what's the difference?"),
        (J + "granite-vs-quartz-countertops.html", "Granite vs quartz countertops: which to choose?"),
        (J + "porcelain-vs-sintered-stone.html", "Porcelain vs sintered stone: large slabs compared"),
        (J + "caring-for-natural-stone.html", "Caring for natural stone countertops"),
    ],
}

MARK = re.compile(r"\s*<!-- st-related -->.*?<!-- /st-related -->", re.S)
changed = 0
for rel, links in RELATED.items():
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    s0 = s
    s = MARK.sub("", s)
    items = "\n".join(f'            <li><a href="{href}">{html.escape(label, quote=False)}</a></li>' for href, label in links)
    block = (f'\n    <!-- st-related -->\n    <section class="section section-light related-guides">\n      <div class="container">\n'
             f'        <h2>Related guides</h2>\n        <ul class="related-list">\n{items}\n        </ul>\n      </div>\n    </section>\n    <!-- /st-related -->')
    i = s.rindex("</main>")
    s = s[:i].rstrip() + block + "\n  " + s[i:]
    if s != s0:
        p.write_text(s, encoding="utf-8")
        changed += 1
print({"pages": len(RELATED), "changed": changed})
