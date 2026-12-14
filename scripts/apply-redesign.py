#!/usr/bin/env python3
"""
Apply the midnight-black and champagne-gold redesign shell to every inner page.

What it does (safe to re-run; each step is skipped when already applied):
  1. Adds css/redesign.css after css/styles.css in <head>, plus a font preload.
  2. Replaces the header navigation with the unified menu used on the new home page
     and adds the STONE TREND wordmark next to the logo mark.
  3. Renames the header "Start a Project" button to "Get a Quote" and moves Pay Invoice to the footer.
  4. Rebuilds the footer directory from scripts/site_shell.py.
  5. Adds js/track.js and the phone action bar (Call / Get a Quote / Materials) to every page.

Page content, URLs, titles, descriptions and the footer markup are left alone.
Usage:  python3 scripts/apply-redesign.py [--dry-run]
"""
import re, sys, pathlib, importlib.util

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = {"index.html", "email-preview.html"}   # index.html is the redesigned home page, shipped separately
DRY = "--dry-run" in sys.argv
_spec = importlib.util.spec_from_file_location("site_shell", pathlib.Path(__file__).with_name("site_shell.py"))
shell = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(shell)
nav_html = shell.nav_html


EARLY_THEME = '<script>try{if(localStorage.getItem("st-theme")==="light")document.documentElement.setAttribute("data-theme","light")}catch(e){}</script>'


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

    # 1b. light / dark switch: remembered choice applied before first paint, plus the small header button
    if "js/theme.js" not in h:
        h, n = re.subn(r'(<link rel="stylesheet" href="' + re.escape(p) + r'css/redesign\.css"\s*/?>)',
                       r'\1\n  ' + EARLY_THEME + '\n  <script src="' + p + 'js/theme.js" defer></script>', h, count=1)
        if n == 0:
            return "NO_THEME_HOOK"

    # 1c. edge swipe = back / forward between pages (phones)
    if "js/swipe-nav.js" not in h:
        h, n = re.subn(r'(<script src="' + re.escape(p) + r'js/theme\.js" defer></script>)',
                       r'\1\n  <script src="' + p + 'js/swipe-nav.js" defer></script>', h, count=1)
        if n == 0:
            return "NO_SWIPE_HOOK"

    # 1d. site search (menu search row, header magnifier, blog search box)
    if "js/site-search.js" not in h:
        h, n = re.subn(r'(<script src="' + re.escape(p) + r'js/swipe-nav\.js" defer></script>)',
                       r'\1\n  <script src="' + p + 'js/site-search.js" defer></script>', h, count=1)
        if n == 0:
            return "NO_SEARCH_HOOK"

    # 1e. lead tracking (campaign source, click-to-call, quote conversions); sends nothing unless a GA4 ID is configured
    if "js/track.js" not in h:
        h, n = re.subn(r'(<script src="' + re.escape(p) + r'js/site-search\.js" defer></script>)',
                       r'\1\n  <script src="' + p + 'js/track.js" defer></script>', h, count=1)
        if n == 0:
            return "NO_TRACK_HOOK"

    # 2. brand wordmark
    if "brand-text" not in h:
        h, n = re.subn(r'(<a href="[^"]*index\.html" class="brand">.*?</svg>)(\s*</a>)',
                       r'\1\n        <span class="brand-text">STONE TREND<small>CANADA</small></span>\2', h, count=1, flags=re.S)
        if n == 0:
            return "NO_BRAND"

    # 3. navigation: always rebuilt from scripts/site_shell.py so menu changes roll out everywhere
    h, n = re.subn(r'(?:<!-- st-nav -->)?<nav class="main-nav">\s*<ul>.*?</ul>\s*</nav>',
                   lambda m: "<!-- st-nav -->" + nav_html(p), h, count=1, flags=re.S)
    if n == 0:
        return "NO_NAV"

    # 4. header buttons: "Get a Quote" prominent; Pay Invoice lives (discreetly) in the footer
    h = re.sub(r'(<a href="' + re.escape(p) + r'index\.html#bidding" class="btn btn-cta btn-small">)Start a Project(</a>)',
               r'\1Get a Quote\2', h, count=1)
    h = h.replace(f'href="{p}index.html#bidding" class="btn btn-cta btn-small"', f'href="{p}index.html#quote" class="btn btn-cta btn-small"', 1)
    h = re.sub(r'\s*<a href="' + re.escape(p) + r'pay-invoice\.html" class="btn btn-outline btn-small">Pay Invoice</a>', '', h, count=1)

    # 5. footer directory + legal links
    h = re.sub(r'<nav class="footer-directory" aria-label="Site directory">.*?</nav>',
               lambda m: shell.footer_directory_html(p), h, count=1, flags=re.S)
    h = re.sub(r'<div class="footer-links">.*?</div>',
               lambda m: shell.footer_links_html(p), h, count=1, flags=re.S)

    # 6. phone action bar (Call / Get a Quote / Materials), plain links that work before any script loads
    if "<!-- st-mbar -->" not in h:
        h, n = re.subn(r'(</footer>)(\s*)', lambda m: m.group(1) + "\n  " + shell.mbar_html(p) + m.group(2), h, count=1)
        if n == 0:
            return "NO_FOOTER_FOR_MBAR"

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
