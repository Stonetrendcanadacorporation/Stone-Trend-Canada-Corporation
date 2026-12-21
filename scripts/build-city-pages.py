#!/usr/bin/env python3
"""
Builds the ten city service pages (stone-countertops-<city>.html) from scripts/city_data_*.py and links them from
the Areas We Service page (the only place they are linked; they are not in the main navigation or the homepage).

Content rules: commercially useful service content only. No history, population figures or Wikipedia-style description of a
city. No invented projects, testimonials, offices, past installs, timelines, guarantees or statistics. Neighbourhood names are
used to say who we serve and what a homeowner there might plan, never to describe how a neighbourhood developed. Example photos
are labelled as examples of our work, not as local installs.

Page order: intro, neighbourhoods, services, materials, example photos, quotation checklist, one city-specific feature
section, pricing, showroom and consultation cards, FAQs, trade note, nearby cities, call to action.

Tokens usable inside data strings: [[quote]] [[consult]] [[viewing]] [[estimate]] are replaced by prefilled links.

Idempotent. Usage: python3 -I scripts/build-city-pages.py
"""
import importlib.util
import pathlib
import re
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bnp = _load(HERE / "build-new-pages.py", "bnp")
data = _load(HERE / "city_pages_data.py", "city_pages_data")

GALLERY = (ROOT / "gallery.html").read_text(encoding="utf-8")

ESTIMATE = "countertop-cost-toronto.html#pricing"

PRICE_BASE = (
    'Starting rates are $<span data-cfg="rate.essential">45</span>, $<span data-cfg="rate.signature">55</span> and '
    '$<span data-cfg="rate.prestige">65</span> per square foot for the Essential, Signature and Prestige collections, in Canadian dollars, for select materials.'
)


def gallery_alt(rel):
    m = re.search(r'src="images/gallery/' + re.escape(rel) + r'"[^>]*?alt="([^"]*)"', GALLERY)
    if m:
        return m.group(1)
    m = re.search(r'alt="([^"]*)"[^>]*?src="images/gallery/' + re.escape(rel) + r'"', GALLERY)
    return m.group(1) if m else "Stone countertop project by Stone Trend"


def prefill(kind, city, extra=""):
    text = f"Request type: {kind}\nProject location: {city}\n{extra}"
    return "index.html?details=" + urllib.parse.quote(text) + "#quote"


def join_names(names):
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + " and " + names[-1]


def cards(items):
    return "\n".join(f'            <div class="info-card"><h3>{t}</h3><p>{d}</p></div>' for t, d in items)


def build(c):
    n = c["name"]
    p = ""
    fname = data.city_file(c)
    quote = prefill("Countertop quote", n, "Neighbourhood:\nProject (for example kitchen, island, vanity):\n")
    consult = prefill("Complimentary in-home consultation", n)
    viewing = prefill("Private showroom viewing", n)

    def tok(s):
        return (s.replace("[[quote]]", quote).replace("[[consult]]", consult)
                 .replace("[[viewing]]", viewing).replace("[[estimate]]", ESTIMATE))

    photos = [rel for rel in c["photos"] if (ROOT / "images" / "gallery" / rel).exists()]
    hero = ""
    grid = ""
    if photos:
        hero = f'''        <figure class="hero-photo">
          {bnp.img(p, "images/gallery/" + photos[0], gallery_alt(photos[0]), 1024, 768, lazy=False)}
        </figure>
'''
        items = "\n".join(
            f'            <li><figure>{bnp.img(p, "images/gallery/" + rel, gallery_alt(rel), 1024, 768)}<figcaption>Example of our fabrication work</figcaption></figure></li>'
            for rel in photos[1:])
        grid = f'''          <h2>Examples of our work</h2>
          <ul class="photo-grid">
{items}
          </ul>
          <p class="small">These photos show examples of our fabrication work and are not specific to {n}. See the full <a href="gallery.html">project gallery</a>.</p>
'''

    intro = "\n          ".join(f"<p>{t}</p>" for t in c["intro"])
    local = "\n          ".join(f"<p>{t}</p>" for t in c["local"])
    names = join_names(c["nbh_list"])
    quote_items = "\n".join(f"            <li>{t}</li>" for t in c["quote_items"])
    feature = "\n          ".join(f"<p>{t}</p>" for t in c["feature"])
    faqs = "\n".join(f"            <details><summary>{q}</summary><p>{a}</p></details>" for q, a in c["faqs"])
    nearby = "\n".join(
        f'            <li><a href="{data.city_file(data.BY_SLUG[s])}">Countertops in {data.BY_SLUG[s]["name"]}</a></li>' for s in c["nearby"])

    body = f'''        {bnp.breadcrumb(p, [("Home", "index.html"), ("Areas We Service", "areas-we-service.html"), (n, None)])}
        <div class="section-header" data-animate="fade-up">
          <p class="eyebrow">{c["eyebrow"]}</p>
          <h1 class="catalogue-title">{c["h1"]}</h1>
          <p class="page-lede">{c["lede"]}</p>
          <div class="btn-row"><a href="{quote}" class="btn btn-cta">Request a quote</a><a href="{ESTIMATE}" class="btn btn-ghost">Estimate your cost</a></div>
        </div>
{hero}
        <div class="material-guide service-guide">
          <h2>Countertop fabrication and installation in {n}</h2>
          {intro}

          <h2>{c["local_heading"]}</h2>
          {local}
          <p class="small">Communities we serve in {n} include {names}. If yours is not listed, ask us: our service area is wider than any list.</p>

          <h2>{c["services_heading"]}</h2>
          <div class="services-grid material-guide-grid">
{cards(c["services"])}
          </div>

          <h2>{c["materials_heading"]}</h2>
          <div class="services-grid material-guide-grid">
{cards(c["materials"])}
          </div>
          <p>Browse all <a href="materials.html">materials</a>, ask about a specific <a href="index.html#brands">brand or supplier</a>, or send us a slab you have already chosen: we can <a href="stone-slab-fabrication-toronto.html">fabricate slabs selected from another supplier</a>.</p>

{grid}
          <h2>{c["quote_heading"]}</h2>
          <ul>
{quote_items}
          </ul>
          <p>{c["quote_note"]}</p>

          <h2>{c["feature_heading"]}</h2>
          {feature}

          <h2>Countertop pricing in {n}</h2>
          <p>{c["pricing"]}</p>
          <p>{PRICE_BASE} Try the <a href="{ESTIMATE}">cost estimator</a> for a starting figure, then <a href="{quote}">request a personalized quotation</a>. See also <a href="quartz-countertops.html">quartz countertops</a> and, for apartments, <a href="journal/condo-countertop-installation.html">condo countertop installation</a>.</p>

          <h2>Private showroom appointments and in-home consultations</h2>
          <div class="services-grid material-guide-grid">
            <div class="info-card"><h3>Private showroom appointments</h3><p>Experience our stone collections in person through a personalized showroom appointment. Our team will coordinate your visit and assist with slab selection. Our office is at Unit 3, 795 Middlefield Rd, Scarborough, in association with Pandora Porcelain and Quartz. Showroom visits are by appointment only. Please contact us in advance to book your visit.</p><p><a href="{viewing}">Book a Private Viewing →</a></p></div>
            <div class="info-card"><h3>Complimentary in-home consultations</h3><p>We bring selected samples to your {n} home, review your space and provide personalized recommendations for your renovation.</p><p><a href="{consult}">Schedule a Consultation →</a></p></div>
          </div>

          <h2>{n} countertop questions</h2>
          <div class="faq-lite">
{faqs}
          </div>

          <h2>{c["trade_heading"]}</h2>
          <p>{c["trade"]}</p>

          <h2>Nearby areas we serve</h2>
          <ul class="related-list">
{nearby}
            <li><a href="areas-we-service.html">All areas we service</a></li>
          </ul>
        <div class="cta-band">
          <h2>Planning a project in {n}?</h2>
          <p>Send us your layout, measurements or photos and tell us your neighbourhood. We will prepare a personalized quotation, or arrange a complimentary in-home consultation.</p>
          <div class="btn-row">
            <a href="{quote}" class="btn btn-cta">Request a quote</a>
            <a href="tel:+1-905-512-5163" class="btn btn-ghost">Call +1 (905) 512-5163</a>
          </div>
        </div>
        </div>'''
    bnp.page(fname, c["title"], c["desc"], tok(body), p, "city-" + c["slug"], "service")


def patch_areas_page():
    path = ROOT / "areas-we-service.html"
    s = path.read_text(encoding="utf-8")
    cells = []
    for c in data.CITIES:
        names = join_names(c["nbh_list"])
        f = data.city_file(c)
        cells.append(
            f'            <div><h3><a href="{f}">{c["name"]}</a></h3><p>{names}.</p>'
            f'<p class="areas-nbh-link"><a href="{f}">Countertops in {c["name"]} →</a></p></div>')
    new_grid = '<div class="areas-nbh-grid">\n' + "\n".join(cells) + "\n          </div>"
    s2, k = re.subn(r'<div class="areas-nbh-grid">.*?\n          </div>(?=\s*<p class="areas-nbh-more">)', lambda m: new_grid, s, count=1, flags=re.S)
    if not k:
        raise SystemExit("areas-we-service.html: neighbourhood grid not found")
    s2 = re.sub(r"(Our office and showroom are in Scarborough \(showroom visits are by appointment\), and we template, fabricate and install|Stone Trend is based in Scarborough, and private showroom viewings are by appointment, and we template, fabricate and install)",
                "Stone Trend is based in Scarborough, offers private showroom viewings by appointment, and templates, fabricates and installs", s2)
    if s2 != s:
        path.write_text(s2, encoding="utf-8")


def main():
    for c in data.CITIES:
        build(c)
    patch_areas_page()
    print("built: %d city pages" % len(data.CITIES))


if __name__ == "__main__":
    main()
