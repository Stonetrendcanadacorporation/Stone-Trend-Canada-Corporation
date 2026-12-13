#!/usr/bin/env python3
"""
Add the "your slab in a 3D kitchen" picture to every slab product page (tiles and mosaics get the
same kitchen with the tile laid on the floor).

The first picture stays the real photo of the slab. A second picture, a 3D kitchen with
that exact slab on the island, backsplash and counters, is generated in the browser by
js/kitchen-preview.js. Pages with more slab photos (onyx and gemstone) keep them and get
the kitchen as the last picture.

Safe to re-run: pages that already have the preview are skipped. If product pages are
regenerated from the generate-*-detail-pages.py scripts, run this script again afterwards.

Usage: python3 scripts/add-kitchen-preview.py [--dry-run]
"""
import glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRY = "--dry-run" in sys.argv
CATEGORIES = ["quartz", "granite", "marble", "quartzite", "porcelain", "sintered-stone",
              "natural-stone", "onyx-gemstone", "travertine", "lucent-quartz"]
ALWAYS_SLAB = {"quartz", "quartzite", "sintered-stone", "natural-stone", "onyx-gemstone", "travertine", "lucent-quartz"}

SINGLE = re.compile(
    r'<div class="slab-detail-media">\s*<img\s+([^>]*?)class="slab-detail-image"([^>]*)>\s*</div>', re.S)
CAROUSEL = re.compile(
    r'<div class="slab-detail-media slab-detail-media--carousel">.*?</div>\s*</div>\s*</div>(?=\s*<div class="slab-detail-info">)', re.S)
INLINE_CAROUSEL_JS = re.compile(r'\s*<script>\s*\(function \(\) \{\s*var root = document\.querySelector\("\[data-slab-carousel\]"\);.*?\}\)\(\);\s*</script>', re.S)
SLIDES = re.compile(r'var slides = (\[.*?\]);', re.S)


def attr(tag, name):
    m = re.search(r'\b%s="([^"]*)"' % name, tag)
    return html.unescape(m.group(1)) if m else ""


def markup(slides, mode="slab"):
    first = slides[0]
    data = html.escape(json.dumps(slides, ensure_ascii=False), quote=True)
    return (
        '<div class="slab-detail-media slab-detail-media--carousel slab-detail-media--kitchen" data-kitchen-preview%s data-slides="%s">\n'
        '            <div class="slab-carousel" data-slab-carousel>\n'
        '              <div class="slab-carousel-viewport">\n'
        '                <img class="slab-carousel-image slab-detail-image" src="%s" alt="%s" width="800" height="800">\n'
        '              </div>\n'
        '              <div class="slab-carousel-controls">\n'
        '                <button type="button" class="slab-carousel-btn slab-carousel-btn--prev" aria-label="Previous image">&#8249;</button>\n'
        '                <span class="slab-carousel-count" aria-live="polite">1 / %d</span>\n'
        '                <button type="button" class="slab-carousel-btn slab-carousel-btn--next" aria-label="Next image">&#8250;</button>\n'
        '              </div>\n'
        '            </div>\n'
        '          </div>'
    ) % (' data-kitchen-mode="floor"' if mode == "floor" else "", data, html.escape(first["src"], quote=True), html.escape(first["alt"], quote=True), len(slides) + 1)


def process(path, cat):
    h = open(path, encoding="utf-8").read()
    if "<!-- st-redirect-stub -->" in h[:400]:
        return "same"
    if "data-kitchen-preview" in h:
        return "same"
    fmt = re.search(r"<th>Format</th><td>([^<]*)</td>", h)
    kind = fmt.group(1).strip() if fmt else ""
    if kind in ("Tile", "Mosaic"):
        mode = "floor"          # tiles and mosaics: shown on the kitchen floor
    elif kind == "Slab" or (not kind and cat in ALWAYS_SLAB):
        mode = "slab"
    else:
        return "skip-format"    # trim pieces, ledger panels
    new = h
    m = SINGLE.search(h)
    if m:
        tag = m.group(1) + m.group(2)
        src, alt = attr(tag, "src"), attr(tag, "alt")
        if not src:
            return "no-src"
        new = h[:m.start()] + markup([{"src": src, "alt": alt}], mode) + h[m.end():]
    elif "slab-detail-media--carousel" in h and "var slides" in h:
        sm = SLIDES.search(h)
        raw = sm.group(1)
        slides = json.loads(re.sub(r'(\{|,)\s*(src|alt)\s*:', r'\1"\2":', raw))
        cm = CAROUSEL.search(h)
        if not cm:
            return "carousel-nomatch"
        new = h[:cm.start()] + markup(slides, mode) + h[cm.end():]
        new = INLINE_CAROUSEL_JS.sub("", new)
    else:
        return "no-media"
    tag = '<script src="../js/kitchen-preview.js" defer></script>'
    if "kitchen-preview.js" not in new:
        anchor = '<script src="../js/main.js"></script>'
        if anchor not in new:
            return "no-main-js"
        new = new.replace(anchor, anchor + "\n  " + tag, 1)
    if not DRY:
        open(path, "w", encoding="utf-8").write(new)
    return "changed"


def main():
    tally = {}
    bad = []
    for cat in CATEGORIES:
        for p in sorted(glob.glob(os.path.join(ROOT, cat, "*.html"))):
            r = process(p, cat)
            tally[(cat, r)] = tally.get((cat, r), 0) + 1
            if r not in ("changed", "same", "skip-format"):
                bad.append((os.path.relpath(p, ROOT), r))
    for k in sorted(tally):
        print("%-16s %-14s %d" % (k[0], k[1], tally[k]))
    print("problems:", bad[:15], len(bad))


if __name__ == "__main__":
    main()
