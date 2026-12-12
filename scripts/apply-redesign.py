#!/usr/bin/env python3
"""
Apply the midnight-black and champagne-gold redesign shell to every inner page.

What it does (safe to re-run; each step is skipped when already applied):
  1. Adds css/redesign.css after css/styles.css in <head>, plus a font preload.
  2. Replaces the header navigation with the unified menu used on the new home page
     and adds the STONE TREND wordmark next to the logo mark.
  3. Renames the header "Start a Project" button to "Get a Quote".

Page content, URLs, titles, descriptions and the footer markup are left alone.
Usage:  python3 scripts/apply-redesign.py [--dry-run]
"""
import re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = {"index.html", "email-preview.html"}   # index.html is the redesigned home page, shipped separately
DRY = "--dry-run" in sys.argv


def nav_html(p):
    def a(label, href, extra=""):
        return f'<a href="{p}{href}"{extra}>{label}</a>'
    groups = [
        ("Materials", [
            ("All Materials", "materials.html"), ("Quartz", "quartz-slabs.html"), ("Quartzite", "quartzite-slabs.html"),
            ("Marble", "marble-slabs.html"), ("Granite", "granite-slabs.html"), ("Porcelain Slabs", "porcelain-slabs.html"),
            ("Porcelain Tiles", "porcelain-slabs.html#tiles"), ("Sintered Stone", "sintered-stone-slabs.html"),
            ("Natural Stone", "natural-stone-slabs.html"), ("Onyx &amp; Gemstone", "onyx-gemstone-slabs.html"),
            ("Travertine", "travertine-slabs.html"), ("Sinks &amp; Accessories", "sinks.html")]),
        ("Services", [
            ("Kitchen Countertops", "kitchen-countertops.html"), ("Waterfall Islands", "kitchen-countertops.html"),
            ("Bathroom Vanities", "bathroom-vanities.html"), ("Kitchen Backsplashes", "kitchen-backsplashes.html"),
            ("Porcelain Shower Walls", "porcelain-shower-walls.html"), ("Fireplace Surrounds", "fireplace-surrounds.html"),
            ("Feature Walls &amp; Cladding", "feature-walls.html"), ("Tile Flooring", "tile-flooring.html"),
            ("All Services", "index.html#services")]),
        ("Cabinets", [("Cabinetry Overview", "index.html#cabinetry"), ("Request a Consultation", "index.html#quote")]),
        ("Projects", [("Project Gallery", "gallery.html"), ("Featured Installations", "index.html#projects"),
                      ("Commercial Projects", "index.html#commercial")]),
        ("Company", [("About Stone Trend", "index.html#about"), ("Our Process", "index.html#process"),
                     ("Areas We Service", "areas-we-service.html"), ("Frequently Asked Questions", "index.html#faq"),
                     ("Contact", "index.html#contact")]),
        ("Commercial", [("Commercial Division", "index.html#commercial"), ("Commercial Tenders", "commercial-tenders.html"),
                        ("Trade Partners", "trade-partners.html"), ("Why Builders Work With Us", "why-builders-work-with-us.html"),
                        ("Become a Partner", "partner-apply.html")]),
    ]
    out = ['<nav class="main-nav">', "        <ul>"]
    for title, items in groups:
        out.append('          <li class="has-dropdown">')
        out.append(f"            <button>{title}</button>")
        out.append('            <div class="dropdown">')
        for label, href in items:
            out.append(f"              {a(label, href)}")
        out.append("            </div>")
        out.append("          </li>")
    out.append("        </ul>")
    out.append("      </nav>")
    return "\n".join(out)


def process(path):
    rel = path.relative_to(ROOT)
    depth = len(rel.parts) - 1
    p = "../" * depth
    h = path.read_text(encoding="utf-8")
    orig = h
    if '<header class="site-header' not in h:
        return None

    # 1. stylesheet + font preload
    if "css/redesign.css" not in h:
        h, n = re.subn(r'(<link rel="stylesheet" href="' + re.escape(p) + r'css/styles\.css"\s*/?>)',
                       r'\1\n  <link rel="preload" href="' + p + 'fonts/heading.woff" as="font" type="font/woff" crossorigin />\n'
                       r'  <link rel="stylesheet" href="' + p + 'css/redesign.css" />', h, count=1)
        if n == 0:
            return "NO_STYLES_LINK"

    # 2. brand wordmark
    if "brand-text" not in h:
        h, n = re.subn(r'(<a href="[^"]*index\.html" class="brand">.*?</svg>)(\s*</a>)',
                       r'\1\n        <span class="brand-text">STONE TREND<small>CANADA</small></span>\2', h, count=1, flags=re.S)
        if n == 0:
            return "NO_BRAND"

    # 3. navigation
    if 'aria-controls="d1"' not in h and "<!-- st-nav -->" not in h:
        h, n = re.subn(r'<nav class="main-nav">\s*<ul>.*?</ul>\s*</nav>',
                       lambda m: "<!-- st-nav -->" + nav_html(p), h, count=1, flags=re.S)
        if n == 0:
            return "NO_NAV"

    # 4. header buttons
    h = re.sub(r'(<a href="' + re.escape(p) + r'index\.html#bidding" class="btn btn-cta btn-small">)Start a Project(</a>)',
               r'\1Get a Quote\2', h, count=1)
    h = h.replace(f'href="{p}index.html#bidding" class="btn btn-cta btn-small"', f'href="{p}index.html#quote" class="btn btn-cta btn-small"', 1)

    if h != orig and not DRY:
        path.write_text(h, encoding="utf-8")
    return "changed" if h != orig else "same"


def main():
    counts = {}
    problems = []
    for path in sorted(ROOT.rglob("*.html")):
        rel = path.relative_to(ROOT)
        if rel.parts[0] in ("node_modules", ".git") or str(rel) in SKIP:
            continue
        r = process(path)
        counts[r] = counts.get(r, 0) + 1
        if r not in ("changed", "same", None):
            problems.append((str(rel), r))
    print(counts)
    for pr in problems[:30]:
        print("PROBLEM", pr)


if __name__ == "__main__":
    main()
