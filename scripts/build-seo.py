#!/usr/bin/env python3
"""
SEO foundation for every HTML page, plus robots.txt and the XML sitemaps.

Per page (idempotent, content between <!-- st-seo --> and <!-- /st-seo --> is regenerated each run):
  - canonical URL
  - Open Graph + Twitter card tags, share image (product pages use their own slab photo)
  - favicon / apple-touch-icon / theme colour
  - BreadcrumbList structured data built from the visible breadcrumb
  - FAQPage structured data on pages with visible FAQ accordions (copied from the visible question and answer text)
  - Service structured data on service pages, Article structured data on Stone Journal articles
  - home page: complete LocalBusiness structured data

No prices, ratings, reviews, stock or offers are ever emitted. Product structured data is intentionally NOT
emitted, because Google only supports Product rich results with offers, reviews or ratings.

The public host is read from SITE_URL (env var) or scripts/seo.config.json. Change it there when the final
domain is confirmed and re-run:   SITE_URL=https://www.example.ca python3 -I scripts/build-seo.py
"""
import html
import json
import os
import pathlib
import posixpath
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CFG = json.loads((pathlib.Path(__file__).with_name("seo.config.json")).read_text())
SITE = os.environ.get("SITE_URL", CFG["site_url"]).rstrip("/")
PUBLISHED = CFG["journal_published"]
DEFAULT_OG = "images/stone-trend-canada-stone-countertops-toronto-share-image.jpg"
NOINDEX = {"email-preview.html", "my-board.html"}   # internal / personal pages
NOT_IN_SITEMAP = {"email-preview.html", "pay-invoice.html"}
SERVICE_PAGES = {
    "kitchen-countertops.html": "Kitchen countertops",
    "waterfall-islands.html": "Waterfall islands",
    "quartz-countertops.html": "Quartz countertops",
    "kitchen-cabinets.html": "Kitchen cabinets",
    "bathroom-vanities.html": "Bathroom vanity countertops",
    "kitchen-backsplashes.html": "Kitchen backsplashes",
    "porcelain-shower-walls.html": "Porcelain shower walls",
    "fireplace-surrounds.html": "Fireplace surrounds",
    "feature-walls.html": "Feature walls and cladding",
    "tile-flooring.html": "Tile flooring",
    "outdoor-kitchens.html": "Outdoor kitchen countertops",
    "stone-slab-fabrication-toronto.html": "Stone slab fabrication",
}


SAME_STONE = json.loads((ROOT / "scripts" / "same-stone.json").read_text(encoding="utf-8"))


def _city_pages():
    """stone-countertops-<city>.html -> city name (from scripts/city_pages_data.py)."""
    import importlib.util
    here = pathlib.Path(__file__).resolve().parent
    spec = importlib.util.spec_from_file_location("city_pages_data", here / "city_pages_data.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return {mod.city_file(c): c["name"] for c in mod.CITIES}


CITY_PAGES = _city_pages()
BIZ_ID = SITE + "/#business"
LOGO_URL = SITE + "/apple-touch-icon.png"
AREA = ["Toronto", "Greater Toronto Area", "Ontario"]

HOME_LD = {
    "@context": "https://schema.org",
    "@type": "HomeAndConstructionBusiness",
    "@id": BIZ_ID,
    "name": "Stone Trend Canada Corporation",
    "legalName": "Stone Trend Canada Corporation",
    "alternateName": ["Stone Trend Canada", "Stone Trend"],
    "url": SITE + "/",
    # profiles that belong to this business, so search engines can tell it apart from other companies called "Stone Trend"
    "sameAs": [
        "https://www.instagram.com/stonetrendcanada/",
        "https://www.tiktok.com/@stonetrendcorp",
    ],
    "description": "Natural and engineered stone countertops, waterfall islands, backsplashes and cabinetry, fabricated and installed across Toronto and the GTA.",
    "telephone": "+1-905-512-5163",
    "email": "info@stonetrendcanada.com",
    "logo": LOGO_URL,
    "image": SITE + "/" + DEFAULT_OG,
    "address": {"@type": "PostalAddress", "streetAddress": "Unit 3, 795 Middlefield Rd", "addressLocality": "Scarborough",
                "addressRegion": "ON", "postalCode": "M1V 2T9", "addressCountry": "CA"},
    "openingHoursSpecification": [
        {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "10:00", "closes": "18:00"},
        {"@type": "OpeningHoursSpecification", "dayOfWeek": "Saturday", "opens": "10:00", "closes": "17:00"},
    ],
    "areaServed": AREA,
}


# site name for search results: tells Google the site is "Stone Trend Canada" and who publishes it
WEBSITE_LD = {
    "@type": "WebSite",
    "@id": SITE + "/#website",
    "url": SITE + "/",
    "name": "Stone Trend Canada",
    "alternateName": ["Stone Trend Canada Corporation", "Stone Trend"],
    "inLanguage": "en-CA",
    "publisher": {"@id": BIZ_ID},
}
HOME_GRAPH = {
    "@context": "https://schema.org",
    "@graph": [{k: v for k, v in HOME_LD.items() if k != "@context"}, WEBSITE_LD],
}


PROVIDER = {"@type": "HomeAndConstructionBusiness", "name": "Stone Trend Canada Corporation", "url": SITE + "/",
            "telephone": "+1-905-512-5163", "address": HOME_LD["address"]}


def page_url(rel):
    if rel == "index.html":
        return SITE + "/"
    return SITE + "/" + rel


def abs_asset(rel_page, src):
    if src.startswith("http"):
        return src
    t = posixpath.normpath(posixpath.join(posixpath.dirname(rel_page), src))
    return SITE + "/" + t


def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"


def strip_tags(s):
    s = re.sub(r"</?(?:a|b|strong|em|i|span|small|time|abbr|sup|sub)\b[^>]*>", "", s)      # words joined by inline tags stay joined
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))).strip()


def first_main_image(h):
    m = re.search(r"<main.*?</main>", h, re.S)
    if not m:
        return None
    for im in re.finditer(r'<img\b[^>]*?\bsrc="([^"]+)"[^>]*>', m.group(0)):
        src = im.group(1)
        if src.startswith("data:") or src.lower().endswith(".svg") or "/logos/" in src:
            continue
        alt = re.search(r'\balt="([^"]*)"', im.group(0))
        return src, (html.unescape(alt.group(1)) if alt else "")
    return None


def breadcrumb_ld(rel, h):
    m = re.search(r'<nav class="slab-breadcrumb".*?</nav>', h, re.S)
    if not m:
        return None
    items = []
    for part in re.finditer(r'<a href="([^"]*)"[^>]*>(.*?)</a>|<span(?! aria-hidden)[^>]*>(.*?)</span>', m.group(0), re.S):
        if part.group(1) is not None:
            href, label = part.group(1), strip_tags(part.group(2))
            if href.startswith(("http", "#")):
                continue
            base = href.split("#")[0]
            if base.startswith("/"):       # root-relative link, e.g. the homepage "/"
                t = base.lstrip("/") or "index.html"
            else:
                t = posixpath.normpath(posixpath.join(posixpath.dirname(rel), base or rel))
            url = page_url(t)
            items.append((label, url))
        else:
            label = strip_tags(part.group(3))
            if label and label != "/":
                items.append((label, page_url(rel)))
    seen, clean = set(), []
    for label, url in items:           # drop duplicate targets (anchored links to the same page)
        if url in seen and url != page_url(rel):
            continue
        seen.add(url)
        clean.append((label, url))
    if clean and clean[0][1] != SITE + "/":
        clean.insert(0, ("Home", SITE + "/"))
    if len(clean) < 2:
        return None
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(clean)]}


def faq_ld(h):
    """FAQPage data built from the page's own visible accordions (homepage <details class="q"> in #faq, and .faq-lite blocks).
    Question and answer text are copied from the visible markup, never written separately."""
    blocks = []
    m = re.search(r'<section[^>]*id="faq".*?</section>', h, re.S)
    if m:
        blocks.append(m.group(0))
    blocks += re.findall(r'<div class="faq-lite[^"]*">(.*?)</div>', h, re.S)
    items, seen = [], set()
    for b in blocks:
        for q in re.finditer(r"<details[^>]*>\s*<summary[^>]*>(.*?)</summary>(.*?)</details>", b, re.S):
            name, ans = strip_tags(q.group(1)), strip_tags(q.group(2))
            if name and ans and name not in seen:
                seen.add(name)
                items.append({"@type": "Question", "name": name, "acceptedAnswer": {"@type": "Answer", "text": ans}})
    if not items:
        return None
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": items}


def build_block(rel, h):
    title = strip_tags(re.search(r"<title>(.*?)</title>", h, re.S).group(1))
    dm = re.search(r'<meta name="description" content="(.*?)"\s*/?>', h, re.S)
    desc = html.unescape(dm.group(1)).strip() if dm else ""
    url = page_url(rel)
    canonical = page_url(SAME_STONE.get(rel, rel))   # a second page for the same stone points Google to the main one
    p = "../" * (len(rel.split("/")) - 1)
    is_article = rel.startswith("journal/")
    img = first_main_image(h) if rel != "index.html" and "slab-carousel--pending" not in h else None   # no photo yet: never borrow another product's image
    if img and not rel.startswith("journal/"):
        og_img, og_alt = abs_asset(rel, img[0]), img[1]
        if not re.search(r"\.(jpe?g|png|webp)(\?|$)", og_img, re.I):
            og_img, og_alt = SITE + "/" + DEFAULT_OG, "Stone Trend Canada"
    else:
        og_img, og_alt = SITE + "/" + DEFAULT_OG, "Stone Trend Canada: stone countertops, waterfall islands and cabinetry"
    e = lambda s: html.escape(s, quote=True)
    lines = [
        "<!-- st-seo -->",
        f'<link rel="canonical" href="{e(canonical)}">',
        '<meta property="og:site_name" content="Stone Trend Canada">',
        '<meta property="og:locale" content="en_CA">',
        f'<meta property="og:type" content="{"article" if is_article else "website"}">',
        f'<meta property="og:title" content="{e(title)}">',
    ]
    if desc:
        lines.append(f'<meta property="og:description" content="{e(desc)}">')
    lines += [
        f'<meta property="og:url" content="{e(url)}">',
        f'<meta property="og:image" content="{e(og_img)}">',
        f'<meta property="og:image:alt" content="{e(og_alt or title)}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<link rel="icon" href="{p}favicon.svg" type="image/svg+xml">',
        f'<link rel="icon" href="{p}favicon-32.png" sizes="32x32" type="image/png">',
        f'<link rel="apple-touch-icon" href="{p}apple-touch-icon.png">',
        '<meta name="theme-color" content="#080909">',
    ]
    if rel in NOINDEX and 'name="robots"' not in h:
        lines.append('<meta name="robots" content="noindex">')
    bc = breadcrumb_ld(rel, h)
    if bc:
        lines.append(jsonld(bc))
    fq = faq_ld(h)
    if fq:
        lines.append(jsonld(fq))
    if rel in SERVICE_PAGES:
        h1 = strip_tags(re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S).group(1))
        lines.append(jsonld({"@context": "https://schema.org", "@type": "Service", "name": h1, "serviceType": SERVICE_PAGES[rel],
                             "description": desc, "url": url, "provider": PROVIDER, "areaServed": AREA}))
    if rel in CITY_PAGES:
        h1 = strip_tags(re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S).group(1))
        city = {"@type": "City", "name": CITY_PAGES[rel], "containedInPlace": {"@type": "AdministrativeArea", "name": "Ontario"}}
        lines.append(jsonld({"@context": "https://schema.org", "@type": "Service", "name": h1, "serviceType": "Countertop fabrication and installation",
                             "description": desc, "url": url, "provider": PROVIDER, "areaServed": city}))
    if rel == "kitchen-cabinet-styles.html":
        items = []
        for m in re.finditer(r'<a class="cab-card" href="([^"]+)"><img[^>]*\balt="([^"]*)"', h):
            items.append({"@type": "ListItem", "position": len(items) + 1, "url": page_url(m.group(1)), "name": html.unescape(m.group(2)).replace(", digital render", "")})
        h1 = strip_tags(re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S).group(1))
        lines.append(jsonld({"@context": "https://schema.org", "@type": "CollectionPage", "name": h1, "url": url, "description": desc,
                             "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": items}}))
    if is_article:
        h1 = strip_tags(re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S).group(1))
        lines.append(jsonld({"@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc,
                             "datePublished": PUBLISHED, "dateModified": PUBLISHED, "image": og_img, "mainEntityOfPage": url,
                             "author": {"@type": "Organization", "name": "Stone Trend Canada Corporation", "url": SITE + "/"},
                             "publisher": {"@type": "Organization", "name": "Stone Trend Canada Corporation", "url": SITE + "/",
                                           "logo": {"@type": "ImageObject", "url": LOGO_URL}}}))
    lines.append("<!-- /st-seo -->")
    return "\n  ".join(lines)


def process(path):
    rel = str(path.relative_to(ROOT))
    h = path.read_text(encoding="utf-8")
    if "<!-- st-redirect-stub -->" in h[:400]:   # redirect stub for a renamed URL: leave untouched
        return "same"
    orig = h
    if "<title>" not in h or "</head>" not in h:
        return "skip"
    # remove anything this script (or the original home page) put there before
    h = re.sub(r"\s*<!-- st-seo -->.*?<!-- /st-seo -->", "", h, flags=re.S)
    h = re.sub(r'\s*<link rel="canonical"[^>]*>', "", h)
    h = re.sub(r'\s*<meta (?:property="og:[^"]*"|name="twitter:[^"]*")[^>]*>', "", h)
    h = re.sub(r'\s*<meta name="theme-color"[^>]*>', "", h)
    if rel == "index.html":
        h = re.sub(r'\s*<link rel="icon" href="data:[^>]*>', "", h)
        h = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: jsonld(HOME_GRAPH), h, count=1, flags=re.S)
    block = build_block(rel, h)
    h = h.replace("</head>", "  " + block + "\n</head>", 1)
    if h != orig:
        path.write_text(h, encoding="utf-8")
        return "changed"
    return "same"


def all_pages():
    for p in sorted(ROOT.rglob("*.html")):
        r = p.relative_to(ROOT)
        if r.parts[0] in (".git", "node_modules"):
            continue
        if "<!-- st-redirect-stub -->" in p.read_text(encoding="utf-8")[:400]:
            continue   # redirect stubs are not real pages: no SEO block, not in the sitemap
        yield p


def sitemaps():
    groups = {}
    for p in all_pages():
        rel = str(p.relative_to(ROOT))
        if rel in NOT_IN_SITEMAP or rel in NOINDEX or rel in SAME_STONE:
            continue
        top = rel.split("/")[0] if "/" in rel else "pages"
        groups.setdefault(top, []).append(rel)
    for old in ROOT.glob("sitemap*.xml"):
        old.unlink()
    index = ['<?xml version="1.0" encoding="UTF-8"?>', '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    total = 0
    for name in sorted(groups, key=lambda n: (n != "pages", n)):
        urls = sorted(groups[name])
        total += len(urls)
        fname = f"sitemap-{name}.xml"
        body = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        for rel in urls:
            body.append(f"  <url><loc>{html.escape(page_url(rel))}</loc></url>")
        body.append("</urlset>")
        (ROOT / fname).write_text("\n".join(body) + "\n", encoding="utf-8")
        index.append(f"  <sitemap><loc>{SITE}/{fname}</loc></sitemap>")
    index.append("</sitemapindex>")
    (ROOT / "sitemap.xml").write_text("\n".join(index) + "\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nDisallow: /api/\n\n"
        f"Sitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    return total, len(groups)


def main():
    counts = {}
    for p in all_pages():
        r = process(p)
        counts[r] = counts.get(r, 0) + 1
    total, n = sitemaps()
    print(counts, f"| sitemap: {total} URLs in {n} files | site url {SITE}")


if __name__ == "__main__":
    main()
