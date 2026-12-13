#!/usr/bin/env python3
"""
Builds js/search-index.json, the data behind the site search (header menu + The Stone Journal search box).

It reads the finished HTML pages, so it must run after the other build steps (see scripts/build-site.sh).
Entry format (compact, one array per entry):  [type, title, url, text, extra, keywords]
  type   m = material page, s = slab / product, k = sink, c = cabinet style, k = sink, v = service, g = guide (blog post),
         q = question with a short answer (extra = guide url), p = other page
  title  short display name
  url    path from the site root
  text   searchable text (description, material, colour words)
  extra  q: url of the guide that answers it; g: list of typical questions the guide answers
  keywords  extra words people type for this entry (searched, never shown)
"""
import json, re, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "js" / "search-index.json"

MATERIAL_DIRS = {
    "quartz": "Quartz", "lucent-quartz": "Pandora Porcelain and Quartz", "quartzite": "Quartzite", "granite": "Granite",
    "marble": "Marble", "porcelain": "Porcelain", "sintered-stone": "Sintered Stone",
    "natural-stone": "Natural Stone", "onyx-gemstone": "Onyx and Gemstone", "travertine": "Travertine",
}
SKIP_ROOT = {"email-preview.html", "privacy-policy.html", "terms-and-conditions.html", "pay-invoice.html", "my-board.html"}

# What each page is good for, in the words a homeowner would type.
PAGE_KEYWORDS = {
    "materials.html": "all materials compare countertop stone options which material kitchen",
    "quartz-slabs.html": "quartz engineered countertops white black grey colours slabs caesarstone silestone",
    "quartzite-slabs.html": "quartzite natural stone hard durable taj mahal slabs",
    "marble-slabs.html": "marble carrara calacatta statuario white veined slabs",
    "granite-slabs.html": "granite black speckled natural slabs",
    "porcelain-slabs.html": "porcelain slabs tiles large format thin shower walls floors",
    "sintered-stone-slabs.html": "sintered stone neolith dekton large slabs outdoor kitchens",
    "natural-stone-slabs.html": "natural stone crystal semi precious exotic slabs",
    "onyx-gemstone-slabs.html": "onyx gemstone translucent backlit slabs",
    "travertine-slabs.html": "travertine cream beige warm tile paving slabs",
    "sinks.html": "sinks kitchen sink undermount bathroom sink accessories faucets",
    "kitchen-countertops.html": "kitchen countertops counters island quote install",
    "waterfall-islands.html": "waterfall island kitchen island mitred edge cascade",
    "kitchen-cabinets.html": "kitchen cabinets cabinetry service door styles finishes colours quote",
    "kitchen-cabinet-styles.html": "kitchen cabinets cabinetry doors shaker slab fluted styles colours finishes",
    "bathroom-vanities.html": "bathroom vanity vanities countertop sink basin",
    "kitchen-backsplashes.html": "backsplash full height splash back wall behind range",
    "porcelain-shower-walls.html": "shower walls porcelain panels bathroom tile waterproof",
    "fireplace-surrounds.html": "fireplace surround mantel stone",
    "feature-walls.html": "feature wall cladding accent wall stone panels",
    "tile-flooring.html": "tile flooring floor tiles porcelain stone",
    "outdoor-kitchens.html": "outdoor kitchen bbq patio countertop weatherproof",
    "our-services.html": "services what we do residential install fabrication",
    "our-process.html": "process steps how it works timeline from quote to install templating fabrication",
    "edge-profiles.html": "edge profiles bevel bullnose ogee eased countertop edges",
    "gallery.html": "project gallery photos pictures installations before after kitchens bathrooms fireplaces",
    "areas-we-service.html": "areas we service toronto gta richmond hill markham vaughan mississauga where service area",
    "commercial-tenders.html": "commercial tenders contractors builders bids",
    "trade-partners.html": "trade partners designers contractors builders pricing partner",
    "why-builders-work-with-us.html": "builders developers condos contractors why us",
    "partner-apply.html": "become a partner trade application apply",
    "the-stone-journal.html": "blog articles guides advice journal learn",
}

# Typical questions each guide answers (hand written, in everyday words).
GUIDE_QUESTIONS = {
    "quartz-vs-quartzite": [
        "What is the difference between quartz and quartzite?", "Is quartz or quartzite better for a kitchen?",
        "Is quartzite natural stone?", "Does quartz need sealing?", "Is quartzite harder than quartz?",
        "Can I put hot pans on quartz?", "Which is more expensive quartz or quartzite?"],
    "granite-vs-quartz-countertops": [
        "Is granite or quartz better for countertops?", "Which is more durable granite or quartz?",
        "Does granite need to be sealed?", "Can granite or quartz go outside?", "Does quartz stain?",
        "Which is easier to clean granite or quartz?", "Can I put a hot pot on granite?"],
    "porcelain-vs-sintered-stone": [
        "What is the difference between porcelain and sintered stone?", "Is porcelain good for countertops?",
        "What is sintered stone?", "Can porcelain slabs be used for shower walls?",
        "Which is better for an outdoor kitchen?", "What are large format slabs?"],
    "choosing-a-countertop-edge-profile": [
        "Which countertop edge should I choose?", "What edge profiles are there?", "What is a bullnose edge?",
        "What is an eased edge?", "What is an ogee edge?", "What is a bevel edge?", "What edge is best for kids?"],
    "choosing-a-waterfall-kitchen-island": [
        "What is a waterfall island?", "How do I choose a waterfall kitchen island?",
        "How much overhang do I need for island seating?", "Can a waterfall island have a sink?",
        "What stone is best for a waterfall island?", "Does veining match on a waterfall edge?"],
    "full-height-stone-backsplashes": [
        "What is a full height backsplash?", "Can my backsplash match my countertop?",
        "What material is best for a backsplash behind the stove?", "Should a backsplash go to the ceiling?",
        "How do you plan a backsplash around windows and outlets?"],
    "matching-countertops-with-kitchen-cabinets": [
        "What countertop goes with white cabinets?", "What countertop goes with dark cabinets?",
        "How do I match countertops to cabinets?", "What colour countertop goes with navy or green cabinets?",
        "Should countertops be lighter or darker than cabinets?", "What hardware goes with my countertop?"],
    "how-countertop-templating-works": [
        "What is countertop templating?", "How long does fabrication and installation take?",
        "When is the template appointment?", "What do I need ready for a template?",
        "How does countertop measuring work?", "Do I need cabinets installed before measuring?"],
    "caring-for-natural-stone": [
        "How do I care for natural stone countertops?", "How often should I seal granite or marble?",
        "How do I clean marble?", "Do countertops need sealing?", "Will lemon juice damage marble?",
        "What cleaner is safe for stone countertops?", "Can I use vinegar on granite?"],
}

PAGE_KEYWORDS["stone-slab-fabrication-toronto.html"] = "slab fabrication customer supplied slab selected elsewhere another supplier cut template install quartz ciot caesarstone"


def _add_city_keywords():
    import importlib.util
    spec = importlib.util.spec_from_file_location("city_pages_data", pathlib.Path(__file__).with_name("city_pages_data.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    names = {}
    for c in mod.CITIES:
        f = mod.city_file(c)
        PAGE_KEYWORDS[f] = (f"countertops {c['name']} quartz kitchen countertop replacement fabrication installation " + " ".join(c["nbh_list"])).lower()
        names[f] = f"Countertops in {c['name']}"
    return names


CITY_NAMES = _add_city_keywords()

# Home page FAQ -> the guide that goes deeper.
FAQ_GUIDE = {
    "Which stone is best for a kitchen?": "journal/granite-vs-quartz-countertops.html",
    "What's the difference between quartz and quartzite?": "journal/quartz-vs-quartzite.html",
    "Do countertops need sealing?": "journal/caring-for-natural-stone.html",
    "Can my backsplash match my countertops?": "journal/full-height-stone-backsplashes.html",
    "Can you make a waterfall island?": "journal/choosing-a-waterfall-kitchen-island.html",
    "How long does fabrication and installation take?": "journal/how-countertop-templating-works.html",
    "What's the difference between porcelain and sintered stone?": "journal/porcelain-vs-sintered-stone.html",
    "Can cabinets and countertops be coordinated?": "journal/matching-countertops-with-kitchen-cabinets.html",
}

COLOURS = "white black grey gray beige cream gold brown blue green red pink purple taupe ivory silver charcoal".split()


def clean(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def meta(h):
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    d = re.search(r'<meta name="description" content="(.*?)"', h, re.S)
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S)
    title = clean(t.group(1)) if t else ""
    title = re.split(r"\s+\|\s+", title)[0]
    return clean(h1.group(1)) if h1 else title, title, clean(d.group(1)) if d else ""


def short_title(s):
    s = re.sub(r"\s*(Engineered Quartz|Pandora Porcelain and Quartz|Quartzite|Quartz|Granite|Marble|Porcelain|Sintered Stone|Travertine|Natural Stone|Onyx and Gemstone|Onyx|Gemstone)?\s*(Slab|Tile)s?$", "", s).strip()
    return s or "Slab"


def main():
    entries = []
    # root pages
    for f in sorted(ROOT.glob("*.html")):
        if f.name in SKIP_ROOT or f.name == "index.html":
            continue
        h = f.read_text(encoding="utf-8")
        h1, title, desc = meta(h)
        kind = "m" if f.name in {"quartz-slabs.html", "quartzite-slabs.html", "marble-slabs.html", "granite-slabs.html",
                                 "porcelain-slabs.html", "sintered-stone-slabs.html", "natural-stone-slabs.html",
                                 "onyx-gemstone-slabs.html", "travertine-slabs.html", "sinks.html", "materials.html"} else "p"
        if f.name in {"kitchen-countertops.html", "waterfall-islands.html", "kitchen-cabinets.html", "kitchen-cabinet-styles.html", "bathroom-vanities.html",
                      "kitchen-backsplashes.html", "porcelain-shower-walls.html", "fireplace-surrounds.html", "feature-walls.html",
                      "tile-flooring.html", "outdoor-kitchens.html", "our-services.html", "stone-slab-fabrication-toronto.html"}:
            kind = "v"
        name = {**CITY_NAMES, "stone-slab-fabrication-toronto.html": "Slab fabrication (slabs from another supplier)", "materials.html": "All materials", "our-services.html": "All services", "kitchen-cabinets.html": "Kitchen cabinets", "kitchen-cabinet-styles.html": "Kitchen cabinet styles",
                "quartz-slabs.html": "Quartz slabs", "quartzite-slabs.html": "Quartzite slabs", "marble-slabs.html": "Marble slabs",
                "granite-slabs.html": "Granite slabs", "porcelain-slabs.html": "Porcelain slabs and tiles",
                "sintered-stone-slabs.html": "Sintered stone slabs", "natural-stone-slabs.html": "Natural stone slabs",
                "onyx-gemstone-slabs.html": "Onyx and gemstone slabs", "travertine-slabs.html": "Travertine slabs",
                "sinks.html": "Sinks and accessories", "the-stone-journal.html": "The Stone Journal (blog)",
                "gallery.html": "Project gallery", "edge-profiles.html": "Edge profile guide", "our-process.html": "Our process",
                "areas-we-service.html": "Areas we service",
                "kitchen-countertops.html": "Kitchen countertops", "waterfall-islands.html": "Waterfall islands",
                "bathroom-vanities.html": "Bathroom vanities", "kitchen-backsplashes.html": "Kitchen backsplashes",
                "porcelain-shower-walls.html": "Porcelain shower walls", "fireplace-surrounds.html": "Fireplace surrounds",
                "feature-walls.html": "Feature walls and cladding", "tile-flooring.html": "Tile flooring",
                "outdoor-kitchens.html": "Outdoor kitchens", "trade-partners.html": "Trade partners",
                "commercial-tenders.html": "Commercial tenders", "why-builders-work-with-us.html": "Why builders work with us",
                "partner-apply.html": "Become a partner"}.get(f.name, h1)
        entries.append([kind, name, f.name, desc, "", PAGE_KEYWORDS.get(f.name, "")])

    # home page sections + FAQ
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    entries.append(["p", "Get a quote", "index.html#quote", "Tell us about your project and we will send a quote.", "", "quote estimate price pricing cost free project start form measurements photos drawings"])
    entries.append(["p", "Contact and private showroom appointments", "index.html#contact", "Book a private showroom viewing or a complimentary in-home consultation. The showroom location is shared when you book. Call +1 (905) 512-5163.", "", "contact phone call email showroom appointment private viewing in-home consultation hours toronto scarborough gta"])
    entries.append(["p", "Commercial division", "index.html#commercial", "Stone supply, fabrication and installation for builders and commercial projects.", "", "commercial builders contractors condos developers trade"])
    entries.append(["p", "Frequently asked questions", "index.html#faq", "Quick answers on materials, sealing, timing, sinks and cabinets.", "", "faq questions answers help"])
    for m in re.finditer(r'<details class="q"><summary>(.*?)</summary>\s*<p>(.*?)</p>', home, re.S):
        q, a = clean(m.group(1)), clean(m.group(2))
        if q.startswith("Add more"):
            continue
        entries.append(["q", q, "index.html#faq", a[:260], FAQ_GUIDE.get(q, "")])

    # guides (blog)
    for f in sorted((ROOT / "journal").glob("*.html")):
        h = f.read_text(encoding="utf-8")
        h1, title, desc = meta(h)
        art = re.search(r"<article.*?</article>", h, re.S)
        heads = " ".join(clean(x) for x in re.findall(r"<h[23][^>]*>(.*?)</h[23]>", art.group(0) if art else "", re.S) if "Keep reading" not in x)
        qs = GUIDE_QUESTIONS.get(f.stem, [])
        entries.append(["g", h1, "journal/" + f.name, desc, qs, heads + " blog article guide journal advice"])

    # cabinets
    for f in sorted((ROOT / "cabinets").glob("*.html")):
        h = f.read_text(encoding="utf-8")
        h1, title, desc = meta(h)
        entries.append(["c", re.sub(r"\s*Kitchen Cabinets$", "", h1), "cabinets/" + f.name, "kitchen cabinets cabinetry " + desc])

    # slabs and sinks
    for d, mat in {**MATERIAL_DIRS, "sinks": "Sinks"}.items():
        for f in sorted((ROOT / d).glob("*.html")):
            h = f.read_text(encoding="utf-8")
            if "<!-- st-redirect-stub -->" in h[:400]:   # redirect stub for a renamed URL
                continue
            h1, title, desc = meta(h)
            name = short_title(h1) if d != "sinks" else h1
            text = f"{mat} {desc}"
            entries.append(["s" if d != "sinks" else "k", f"{name} ({mat})" if d != "sinks" else name, f"{d}/{f.name}", text[:230]])

    OUT.write_text(json.dumps({"v": 1, "colours": COLOURS, "e": entries}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    kinds = {}
    for e in entries:
        kinds[e[0]] = kinds.get(e[0], 0) + 1
    print("search index:", len(entries), "entries", kinds, "->", OUT.relative_to(ROOT), f"{OUT.stat().st_size/1024:.0f} KB")


if __name__ == "__main__":
    main()
