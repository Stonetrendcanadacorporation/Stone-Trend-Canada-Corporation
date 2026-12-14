#!/usr/bin/env python3
"""
Builds the new pages added in the redesign:

  our-process.html, edge-profiles.html, waterfall-islands.html, outdoor-kitchens.html,
  the-stone-journal.html, our-services.html and journal/*.html (educational articles)

Only facts already published on the original Stone Trend site or supplied by the owner are used.
No prices, timelines, warranties, statistics, certifications or invented offerings.
Safe to re-run (files are overwritten with identical output).
Usage:  python3 -I scripts/build-new-pages.py
"""
import importlib.util
import pathlib
import re
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("site_shell", pathlib.Path(__file__).with_name("site_shell.py"))
shell = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(shell)

PUBLISHED = "2026-12-12"   # date these pages were first built


def quote_url(p, qtype=None):
    q = ("?type=" + urllib.parse.quote(qtype)) if qtype else ""
    return f"{p}index.html{q}#quote"


def breadcrumb(p, trail):
    parts = []
    for i, (label, href) in enumerate(trail):
        if href:
            parts.append(f'<a href="{p}{href}">{label}</a>')
        else:
            parts.append(f"<span>{label}</span>")
        if i < len(trail) - 1:
            parts.append('<span aria-hidden="true">/</span>')
    return '<nav class="slab-breadcrumb" aria-label="Breadcrumb">\n          ' + "\n          ".join(parts) + "\n        </nav>"


def page(fname, title, desc, body, p="", section_id="", ptype="page", light_header=False, extra_head="", extra_main_attrs="", extra_scripts=""):
    html = f'''<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
  <link rel="stylesheet" href="{p}css/styles.css" />
  <link rel="preload" href="{p}fonts/heading.woff" as="font" type="font/woff" crossorigin />
  <link rel="stylesheet" href="{p}css/redesign.css" />
  <script>try{{if(localStorage.getItem("st-theme")==="light")document.documentElement.setAttribute("data-theme","light")}}catch(e){{}}</script>
  <script src="{p}js/theme.js" defer></script>
  <script src="{p}js/swipe-nav.js" defer></script>
  <script src="{p}js/site-search.js" defer></script>
  {shell.track_script(p)}{extra_head}
</head>

<body>
  {shell.header_html(p, light_header)}

  <main id="page-main">
    <section class="section section-light service-page" data-section-id="{section_id}" data-section-type="{ptype}">
      <div class="container">
{body}
      </div>
    </section>
  </main>

  {shell.footer_html(p)}

  <script src="{p}js/main.js"></script>{extra_scripts}
</body>

</html>
'''
    out = ROOT / fname
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return out


def cta_band(p, heading, text, qtype=None, label="Request a quote", extra=""):
    return f'''        <div class="cta-band">
          <h2>{heading}</h2>
          <p>{text}</p>
          <div class="btn-row">
            <a href="{quote_url(p, qtype)}" class="btn btn-cta">{label}</a>
            <a href="tel:+1-905-512-5163" class="btn btn-ghost">Call +1 (905) 512-5163</a>
            {extra}
          </div>
        </div>'''


def img(p, src, alt, w, h, cls="", lazy=True):
    try:  # use the real pixel size so layout never shifts
        from PIL import Image
        w, h = Image.open(ROOT / src).size
    except Exception:
        pass
    c = f' class="{cls}"' if cls else ""
    l = ' loading="lazy" decoding="async"' if lazy else ""
    return f'<img src="{p}{src}" alt="{alt}"{c}{l} width="{w}" height="{h}">'


K = "images/gallery/kitchen/"
# (file, alt, caption, w, h)
WF_PHOTOS = [
    (K + "black-white-veined-waterfall-island.png", "Black waterfall island with white veining continuing down the side panel", "Veining that runs from the top down the side panel", 1024, 771),
    (K + "long-white-waterfall-island-grey-veining.png", "Long white waterfall island with grey veining", "A long white island with soft grey veining", 1024, 768),
    (K + "grey-natural-stone-waterfall-island.png", "Grey natural stone waterfall island", "Natural stone waterfall island", 1024, 768),
    (K + "grey-white-veined-waterfall-island-undermount-sink.png", "Grey and white veined waterfall island with an undermount sink", "Waterfall island with an undermount sink cutout", 1024, 768),
]


def photo_grid(p, photos, first_eager=False):
    items = []
    for f, alt, cap, w, h in photos:
        items.append(f'            <li><figure>{img(p, f, alt, w, h)}<figcaption>{cap}</figcaption></figure></li>')
    return '<ul class="photo-grid">\n' + "\n".join(items) + "\n          </ul>"


# ---------------------------------------------------------------------------------------------------------------------
# CABINETRY
# ---------------------------------------------------------------------------------------------------------------------
# ---------------------------------------------------------------------------------------------------------------------
# PROCESS
# ---------------------------------------------------------------------------------------------------------------------
def build_process():
    p = ""
    body = f'''        {breadcrumb(p, [("Home", "index.html"), ("Company", None), ("Our Process", None)])}
        <div class="section-header" data-animate="fade-up">
          <p class="eyebrow">Our process</p>
          <h1 class="catalogue-title">How Stone Trend Works, From Slab to Installation</h1>
          <p class="page-lede">Four steps to a new counter. Here is what happens inside each one, so you know what to expect before you start.</p>
          <div class="btn-row"><a href="{quote_url(p)}" class="btn btn-cta">Get a Free Estimate</a></div>
        </div>

        <div class="material-guide service-guide">
          <ol class="process-list">
            <li>
              <h3>Pick your stone</h3>
              <p>Browse the collections, see the actual slab, and tell us what you like. A photo or a rough idea is enough to start. Estimates are free, and a complimentary in-home consultation is available.</p>
              <ul>
                <li><strong>Material selection.</strong> Compare quartz, quartzite, marble, granite, porcelain, sintered stone, natural stone, onyx and travertine on our <a href="materials.html">materials page</a>. We help you weigh looks, care and where the stone will be used.</li>
                <li><strong>Slab viewing.</strong> With natural stone we recommend seeing the actual slab, because colour and veining vary from slab to slab. Private showroom viewings are arranged by appointment, and we can also bring selected samples to your home. <a href="index.html?details=Request%20type%3A%20Private%20showroom%20viewing%0A#quote">Book a private viewing</a> or <a href="index.html?details=Request%20type%3A%20Complimentary%20in-home%20consultation%0A#quote">schedule a consultation</a>.</li>
              </ul>
            </li>
            <li>
              <h3>Measure</h3>
              <p>We review your layout and send a transparent quotation. Before fabrication, we digitally template your space on site, and a dedicated project coordinator keeps you informed.</p>
              <ul>
                <li><strong>Quotation.</strong> Share your plans or drawings and tell us the material and the rooms involved. Your quotation is personalized and transparent, and it comes with a schedule.</li>
                <li><strong>Measurements and templating.</strong> Once the cabinets are installed, we measure on site and use digital templating to create an accurate template of your countertops. We also confirm the details that make a countertop feel custom: edge profile, sink and cooktop cutouts, thickness, and where the seams fall.</li>
              </ul>
            </li>
            <li>
              <h3>Cut and finish</h3>
              <p>Fabricated in-house: your slab is laid out digitally, cut on CNC and waterjet machines, and finished by hand.</p>
              <ul>
                <li><strong>Digital slab layout.</strong> We plan seam locations and vein direction before any cutting, so the finished countertop flows naturally.</li>
                <li><strong>CNC fabrication and waterjet cutting.</strong> Each piece is cut to your template, with cutouts for sinks, cooktops and faucets made to your fixture specifications.</li>
                <li><strong>Edge and hand finishing.</strong> Edges are shaped to the <a href="edge-profiles.html">profile you chose</a>, then finished by hand.</li>
              </ul>
            </li>
            <li>
              <h3>Install</h3>
              <p>Our professional installers deliver and install, then review the finished work with you. Then you cook.</p>
              <ul>
                <li><strong>Delivery and installation.</strong> Our installers set and level the countertops and seal them where the material requires it.</li>
                <li><strong>Final review.</strong> We walk through the finished work with you, and explain how to care for your stone.</li>
              </ul>
            </li>
          </ol>

          <h2>What to have ready</h2>
          <ul>
            <li>Photos, drawings or a rough layout of the room</li>
            <li>The material or look you have in mind, if you have one (<a href="quartz-slabs.html">quartz</a>, <a href="marble-slabs.html">marble</a>, <a href="porcelain-slabs.html">porcelain</a> and so on)</li>
            <li>Sink, faucet and cooktop specifications, if you have chosen them</li>
            <li>Any questions about care, edges or seams. We are happy to go through them.</li>
          </ul>

          <h2>Related</h2>
          <ul class="related-list">
            <li><a href="kitchen-countertops.html">Kitchen countertops</a></li>
            <li><a href="kitchen-cabinet-styles.html">Kitchen cabinet styles and colours</a></li>
            <li><a href="journal/how-countertop-templating-works.html">How countertop templating works</a></li>
            <li><a href="index.html#faq">Frequently asked questions</a></li>
          </ul>
{cta_band(p, "Ready to start?", "Send us your layout or drawings for a free estimate, and we will help you choose the right material and prepare a proposal for supply, fabrication and installation.", label="Get a Free Estimate")}
        </div>'''
    return page("our-process.html",
                "Our Process: From Slab Selection to Installation | Stone Trend",
                "How Stone Trend works: pick your stone, measure and template on site, digital layout, CNC and waterjet cutting, hand finishing and installation across Toronto and the GTA.",
                body, p, "our-process", "process")


# ---------------------------------------------------------------------------------------------------------------------
# EDGE PROFILES
# ---------------------------------------------------------------------------------------------------------------------
EDGES = [
    ("Eased", "Square, softened corners",
     '<line x1="-4" y1="12" x2="88" y2="12"/><path d="M0 12H76Q80 12 80 16V44Q80 48 76 48H0Z"/>',
     "A square edge with the sharp corner taken off. It reads clean and modern and keeps the slab looking thin and crisp.",
     "Contemporary kitchens, minimal designs, waterfall islands."),
    ("Bevel", "A clean angled cut",
     '<line x1="-4" y1="12" x2="88" y2="12"/><path d="M0 12H68L80 24V48H0Z"/>',
     "A straight angled cut along the top edge. It adds a fine shadow line without softening the look.",
     "Modern and transitional spaces where you want a defined edge."),
    ("Half Bullnose", "Rounded on top",
     '<line x1="-4" y1="12" x2="88" y2="12"/><path d="M0 12H60A20 20 0 0 1 80 32V48H0Z"/>',
     "The top edge is rounded over while the bottom stays square. It feels softer to the touch and is a familiar, forgiving choice.",
     "Family kitchens, islands with seating, vanities."),
    ("Full Bullnose", "Rounded top and bottom",
     '<line x1="-4" y1="12" x2="88" y2="12"/><path d="M0 12H62A18 18 0 0 1 62 48H0Z"/>',
     "Fully rounded from top to bottom for a soft, substantial look.",
     "Traditional and transitional kitchens, thicker-looking countertops."),
    ("Ogee", "A carved S-curve",
     '<line x1="-4" y1="12" x2="88" y2="12"/><path d="M0 12H62C72 12 70 24 76 27C82 30 80 37 80 40V48H0Z"/>',
     "A carved S-shaped profile with a decorative, layered shadow line.",
     "Traditional and classic interiors, fireplace surrounds."),
]


def build_edges():
    p = ""
    cards = []
    for name, tag, svg, desc, suits in EDGES:
        cards.append(f'''          <article class="edge-card">
            <svg viewBox="-4 4 92 52" role="img" aria-label="{name} edge cross-section">{svg}</svg>
            <h3>{name}</h3>
            <p><em>{tag}</em></p>
            <p>{desc}</p>
            <p class="suits"><b>Often chosen for:</b> {suits}</p>
          </article>''')
    body = f'''        {breadcrumb(p, [("Home", "index.html"), ("Services", "index.html#services"), ("Edge Profiles", None)])}
        <div class="section-header" data-animate="fade-up">
          <p class="eyebrow">Edge profiles</p>
          <h1 class="catalogue-title">Countertop Edge Profiles: A Plain-English Guide</h1>
          <p class="page-lede">The edge changes the whole look. Here are the profiles shown in cross-section, with a straightforward note on what each one looks and feels like. This page is the visual reference. For help deciding between them, read <a href="journal/choosing-a-countertop-edge-profile.html">Choosing a countertop edge profile</a>.</p>
          <div class="btn-row"><a href="{quote_url(p)}" class="btn btn-cta">Request a quote</a></div>
        </div>

        <div class="material-guide service-guide">
          <h2>The five profiles</h2>
          <p>Drawn side-on, with the countertop surface along the top.</p>
          <div class="edge-guide">
{chr(10).join(cards)}
          </div>

          <h2>Mitred edges</h2>
          <p>A mitred edge joins two pieces at an angle so the stone looks thicker and the veining wraps around the corner. It is the technique behind a <a href="waterfall-islands.html">waterfall island</a>, where the slab continues down the side to the floor.</p>

          <h2>How to choose</h2>
          <ul>
            <li><strong>Think about the room.</strong> Square and clean edges suit modern kitchens. Rounded and carved edges suit softer or more traditional ones.</li>
            <li><strong>Think about use.</strong> Edges that are rounded over feel gentler on an island where people lean or sit.</li>
            <li><strong>Check material and thickness.</strong> Which edges suit a slab depends on the material and the thickness you choose, so ask us before you decide.</li>
            <li><strong>Custom profiles.</strong> If you want something that is not shown here, ask. We can discuss custom edge profiles for your project.</li>
          </ul>
          <p>We confirm your edge with you before fabrication. For more on choosing, read <a href="journal/choosing-a-countertop-edge-profile.html">Choosing a countertop edge profile</a> in The Stone Journal.</p>

          <h2>Related</h2>
          <ul class="related-list">
            <li><a href="kitchen-countertops.html">Kitchen countertops</a></li>
            <li><a href="bathroom-vanities.html">Bathroom vanities</a></li>
            <li><a href="fireplace-surrounds.html">Fireplace surrounds</a></li>
            <li><a href="our-process.html">Our process</a></li>
          </ul>
{cta_band(p, "Not sure which edge suits your kitchen?", "Tell us about the room and the material you like, and we will talk you through the options before anything is cut.")}
        </div>'''
    return page("edge-profiles.html",
                "Countertop Edge Profiles: Eased, Bevel, Bullnose, Ogee | Stone Trend",
                "Compare countertop edge profiles: eased, bevel, half bullnose, full bullnose and ogee. A plain-English guide from Stone Trend in Toronto, serving Toronto and the GTA.",
                body, p, "edge-profiles", "guide")


# ---------------------------------------------------------------------------------------------------------------------
# WATERFALL ISLANDS
# ---------------------------------------------------------------------------------------------------------------------
def build_waterfall():
    p = ""
    body = f'''        {breadcrumb(p, [("Home", "index.html"), ("Services", "index.html#services"), ("Waterfall Islands", None)])}
        <div class="section-header" data-animate="fade-up">
          <p class="eyebrow">Waterfall islands</p>
          <h1 class="catalogue-title">Custom Waterfall Kitchen Islands in Toronto and the GTA</h1>
          <p class="page-lede">We fabricate mitred waterfall edges that carry the slab down to the floor, with the veining continuing down the side panels.</p>
          <div class="btn-row"><a href="{quote_url(p, "Waterfall island")}" class="btn btn-cta">Request a quote</a></div>
        </div>
        <figure class="hero-photo">
          {img(p, "images/redesign/white-gold-veined-waterfall-island.webp", "White waterfall island with gold veining carried over the edge and down both side panels to the floor", 1080, 856, lazy=False)}
        </figure>

        <div class="material-guide service-guide">
          <h2>What makes it a waterfall island</h2>
          <p>On a waterfall island the countertop does not stop at the edge. The stone turns the corner and continues down to the floor as one or two side panels, so the island looks like a single block of stone. The corner is a mitred joint, cut so the veining carries around it.</p>

          <h2>Choosing the stone</h2>
          <p>Veining is the star of a waterfall, so look closely at the slab itself.</p>
          <ul>
            <li><strong>Bold or soft veining.</strong> Dramatic veining makes a strong statement down the side. Quieter patterns give a calmer, more uniform island.</li>
            <li><strong>Natural or engineered.</strong> <a href="quartzite-slabs.html">Quartzite</a> is a popular choice for statement islands and waterfall edges. <a href="marble-slabs.html">Marble</a> brings classic character but is softer. <a href="quartz-slabs.html">Quartz</a>, <a href="porcelain-slabs.html">porcelain</a> and <a href="sintered-stone-slabs.html">sintered stone</a> offer more consistent patterns.</li>
            <li><strong>See the slab.</strong> With natural stone, colour and veining vary from slab to slab, so we recommend viewing the actual slab.</li>
          </ul>

          <h2>Planning details</h2>
          <div class="services-grid material-guide-grid">
            <div class="info-card"><h3>Vein matching</h3><p>We lay the slab out digitally and plan seams and vein direction so the pattern flows from the top onto the side panel.</p></div>
            <div class="info-card"><h3>Seating overhang</h3><p>Tell us if the island will have stools. We plan the overhang for seating and breakfast bars as part of the layout.</p></div>
            <div class="info-card"><h3>Sinks and cooktops</h3><p>Cutouts are made to your fixture specifications. Browse the <a href="sinks.html">sink catalogue</a> or tell us what you have chosen.</p></div>
            <div class="info-card"><h3>Templating</h3><p>Once your cabinets are installed we measure on site, so the stone fits the finished island exactly.</p></div>
          </div>

          <h2>Waterfall islands we have fabricated</h2>
          {photo_grid(p, WF_PHOTOS)}

          <h2>Related</h2>
          <ul class="related-list">
            <li><a href="kitchen-countertops.html">Kitchen countertops</a></li>
            <li><a href="kitchen-backsplashes.html">Full-height backsplashes</a> cut from the same slab</li>
            <li><a href="kitchen-cabinet-styles.html">Kitchen cabinet styles and colours</a></li>
            <li><a href="journal/choosing-a-waterfall-kitchen-island.html">Choosing a waterfall kitchen island</a></li>
            <li><a href="edge-profiles.html">Edge profiles</a></li>
          </ul>
          <h2>Waterfall island questions</h2>
          <div class="faq-lite">
            <details><summary>What affects the cost of a waterfall island?</summary><p>The size of the island, your slab selection, the number of waterfall panels, the mitred joints and how the veining is matched across them all play a part, along with the edge profile, cutouts and installation requirements. Each island is quoted individually. See <a href="kitchen-countertops.html#pricing">kitchen countertop pricing</a> for starting prices on the countertop itself.</p></details>
            <details><summary>Can the veining match around the corner?</summary><p>That is the aim of a mitred waterfall. We plan how the slab is laid out so the veining continues from the top onto the side panels. How closely it matches depends on the slab, and we review the layout with you before fabrication.</p></details>
            <details><summary>Which materials work for a waterfall island?</summary><p>Quartz, quartzite, marble, granite, porcelain and sintered stone are all used. Each behaves differently, so see <a href="journal/choosing-a-waterfall-kitchen-island.html">choosing a waterfall kitchen island</a> or browse our <a href="materials.html">materials</a>.</p></details>
            <details><summary>Do you also make the backsplash and the rest of the countertops?</summary><p>Yes. Full-height <a href="kitchen-backsplashes.html">backsplashes</a> and perimeter <a href="kitchen-countertops.html">countertops</a> can be cut from the same slab or chosen to coordinate with the island.</p></details>
          </div>
{cta_band(p, "Planning a waterfall island?", "Send us your layout or a photo of the room and we will help you choose the slab and prepare a quote for supply, fabrication and installation.", "Waterfall island")}
        </div>'''
    return page("waterfall-islands.html",
                "Custom Waterfall Kitchen Islands in Toronto &amp; the GTA | Stone Trend",
                "Mitred waterfall islands with veining that flows down the side panels, fabricated and installed across Toronto and the GTA in quartz, quartzite, marble and porcelain.",
                body, p, "waterfall-islands", "service")


# ---------------------------------------------------------------------------------------------------------------------
# QUOTE PREPARATION BLOCK (shared by the new service pages and injected into the other service pages by
# scripts/add-service-quote-prep.py). One source of truth for: what we handle, how to prepare, the complimentary in-home
# consultation, showroom by appointment, and slabs sourced elsewhere.
# ---------------------------------------------------------------------------------------------------------------------
CONSULT_KIND = "Complimentary in-home consultation"
QP_MARK = "<!-- st-quote-prep -->"
CITIES = [("Toronto", "toronto"), ("Scarborough", "scarborough"), ("Mississauga", "mississauga"), ("Brampton", "brampton"),
          ("Vaughan", "vaughan"), ("Markham", "markham"), ("Richmond Hill", "richmond-hill"), ("Pickering", "pickering"),
          ("Ajax", "ajax"), ("Whitby", "whitby")]


def consult_url(p, qtype=None, material=None, kind=CONSULT_KIND):
    q = []
    if qtype:
        q.append("type=" + urllib.parse.quote(qtype))
    if material:
        q.append("material=" + urllib.parse.quote(material))
    q.append("details=" + urllib.parse.quote(f"Request type: {kind}\n"))
    return f"{p}index.html?" + "&".join(q) + "#quote"


def city_links(p):
    return ", ".join(f'<a href="{p}stone-countertops-{s}.html">{n}</a>' for n, s in CITIES)


# service key -> (quote type, what we handle, extra preparation point, mention the estimator, mention other-supplier slabs)
QP = {
    "waterfall-islands": ("Waterfall island",
        "We plan the slab layout, seams and vein direction across the mitred joints, measure on site once your cabinets are installed, fabricate in-house, cut for your sink and cooktop, and install.",
        "Tell us if the island will have stools, and how far you want the overhang to reach.", True, True),
    "kitchen-backsplashes": ("Backsplash",
        "We plan the backsplash together with your countertop selection, measure on site, fabricate in-house and install.",
        "Note the height you want: a short splash, or the stone carried up the full wall.", True, True),
    "bathroom-vanities": ("Bathroom vanity",
        "We help you choose the material and finish, make the sink and faucet cutouts to your fixture specifications, fabricate to fit your vanity and install.",
        "Send the vanity width, the sink type (undermount, drop-in or vessel) and where the faucet goes.", False, True),
    "porcelain-shower-walls": ("Shower walls",
        "We review your layout, help you choose slabs or tiles, measure once the shower area is prepared, then fabricate and install.",
        "Send a sketch of the shower with rough wall sizes, and tell us where any niche, bench or fixtures go.", False, True),
    "kitchen-cabinets": ("Cabinetry",
        "We help you choose the door style, finish and colour, then plan the countertop around them so the cabinets and stone work as one design.",
        "Photos of your current kitchen and a rough layout of the one you want help us suggest styles that fit.", False, False),
    "quartz-countertops": ("Kitchen countertops",
        "We help you choose the slab, plan the layout and seams, measure on site once your cabinets are installed, fabricate in-house, cut for your sink and cooktop, and install.",
        "If you have a colour in mind, send the name or a photo. If you are not sure yet, tell us the look you want.", True, True),
}


def quote_prep_block(p, key):
    qtype, handles, extra, est, other = QP[key]
    mat = "Quartz" if key == "quartz-countertops" else None
    prep = [
        "A few photos of the space, taken from two or three angles. You can attach them to the quote form.",
        f'A rough layout with approximate measurements. A sketch is fine, and exact sizes are taken on site at templating. See <a href="{p}journal/how-to-measure-kitchen-countertops.html">how to measure your kitchen</a>.',
        "The slab or colour you like, or the supplier name and product reference if you have chosen one elsewhere.",
        "Sink, cooktop and faucet models if you already have them.",
        extra,
        f'For a condo or apartment, the floor, elevator and delivery rules. See <a href="{p}journal/condo-countertop-installation.html">condo countertop installation</a>.',
    ]
    prep_html = "\n".join(f"              <li>{x}</li>" for x in prep)
    est_html = (f'<p>Want a number first? Try the <a href="{p}countertop-cost-toronto.html#pricing">countertop cost estimator</a>, '
                "then send the estimate with your quote request.</p>") if est else ""
    other_html = (f'<p>Already chosen a slab from another supplier, showroom or manufacturer? We can fabricate and install it. '
                  f'See <a href="{p}stone-slab-fabrication-toronto.html">fabricating slabs from other suppliers</a>.</p>') if other else ""
    return f'''{QP_MARK}
          <section class="quote-prep" aria-labelledby="qp-h">
          <h2 id="qp-h">Getting your quote</h2>
          <div class="services-grid material-guide-grid">
            <div class="info-card"><h3>What Stone Trend handles</h3><p>{handles}</p></div>
            <div class="info-card"><h3>Free in-home consultation</h3><p>A complimentary in-home consultation lets us see the space and talk through materials, layout and details with you before you decide on anything.</p>
            <p><a class="btn btn-cta btn-small" href="{consult_url(p, qtype, mat)}">Book an in-home consultation</a></p></div>
            <div class="info-card"><h3>How to prepare</h3>
            <ul>
{prep_html}
            </ul></div>
            <div class="info-card"><h3>Slabs and showroom</h3><p>Private showroom viewings are by appointment only, and the showroom location is shared when you book.</p>
            {other_html}{est_html}</div>
          </div>
          </section>'''


# ---------------------------------------------------------------------------------------------------------------------
# QUARTZ COUNTERTOPS (service page). quartz-slabs.html stays the browse-the-collection page.
# ---------------------------------------------------------------------------------------------------------------------
def build_quartz_service():
    p = ""
    body = f'''        {breadcrumb(p, [("Home", "index.html"), ("Services", "our-services.html"), ("Quartz Countertops", None)])}
        <div class="section-header" data-animate="fade-up">
          <p class="eyebrow">Quartz countertops</p>
          <h1 class="catalogue-title">Quartz Countertops in Toronto and the GTA</h1>
          <p class="page-lede">Quartz countertops, templated, fabricated and installed by one team for kitchens, islands, bathroom vanities and backsplashes across Toronto and the GTA.</p>
          <div class="btn-row"><a href="{p}index.html?type=Kitchen%20countertops&amp;material=Quartz#quote" class="btn btn-cta">Request a quote</a><a href="quartz-slabs.html" class="btn btn-ghost">Browse quartz slabs</a></div>
        </div>
        <figure class="hero-photo" style="max-width:640px">
          {img(p, "images/redesign/bright-ivory-quartz-slab-champagne-gold-veining.webp", "Light ivory slab with soft champagne veining", 800, 600, lazy=False)}
        </figure>

        <div class="material-guide service-guide">
          <h2>What you can order</h2>
          <p>Choose a slab and we make it into the pieces your room needs.</p>
          <ul>
            <li>Perimeter <a href="kitchen-countertops.html">kitchen countertops</a> for L-shaped, U-shaped and galley kitchens</li>
            <li>Kitchen islands, including seating overhangs, and <a href="waterfall-islands.html">waterfall islands</a> with side panels</li>
            <li><a href="kitchen-backsplashes.html">Full-height backsplashes</a> cut from the same slab as the countertop</li>
            <li><a href="bathroom-vanities.html">Bathroom vanity tops</a>, with sink and faucet cutouts</li>
            <li>Sink and cooktop cutouts to your fixture specifications, and your choice of <a href="edge-profiles.html">edge profile</a></li>
          </ul>

          <h2>Why homeowners choose quartz</h2>
          <p>Quartz is an engineered stone: roughly 90% natural quartz crystals bound with resins and pigments. Because it is made rather than quarried, colour and pattern stay consistent from slab to slab.</p>
          <ul>
            <li><strong>Practical.</strong> It is non-porous, resists stains and does not need sealing, which suits busy kitchens and bathrooms.</li>
            <li><strong>Consistent.</strong> The slab you see is very close to the slab you get, which helps when you are planning an island and backsplash cut from the same pattern.</li>
            <li><strong>A wide range of looks.</strong> From plain whites and concrete tones to marble-look veining and bold colours.</li>
            <li><strong>One thing to watch.</strong> Sudden high heat can damage the resin, so use trivets under hot pans.</li>
          </ul>
          <p>Weighing quartz against another surface? Read <a href="journal/granite-vs-quartz-countertops.html">granite vs quartz</a> and <a href="journal/quartz-vs-quartzite.html">quartz vs quartzite</a>. They are different materials with different strengths.</p>

          <h2>Choose your slab</h2>
          <p>Browse the full <a href="quartz-slabs.html">quartz slab collection</a> by colour, collection and thickness, save favourites to your <a href="my-board.html">material board</a> and send them with your quote request. If you have already chosen a slab elsewhere, we can <a href="stone-slab-fabrication-toronto.html">fabricate and install it</a>.</p>

          {quote_prep_block(p, "quartz-countertops")}

          <h2>Where we work</h2>
          <p>We fabricate and install quartz countertops for homeowners in {city_links(p)} and across the rest of the GTA. See all the <a href="areas-we-service.html">areas we service</a>.</p>

          <h2>Quartz countertop questions</h2>
          <div class="faq-lite">
            <details><summary>Is quartz a good choice for a kitchen countertop?</summary><p>Quartz is non-porous, resists stains and does not need sealing, so it suits busy kitchens. It is an engineered stone, so colour and pattern are consistent. Sudden high heat can damage the resin, so use trivets under hot pans.</p></details>
            <details><summary>Is quartz the same as quartzite?</summary><p>No. Quartz is engineered from ground quartz and resin, while quartzite is a natural stone. They look similar in name only. See <a href="journal/quartz-vs-quartzite.html">quartz vs quartzite</a> for how they differ in look, care and where each works best.</p></details>
            <details><summary>{SLAB_FAQ_Q}</summary><p>{SLAB_FAQ_A}</p></details>
            <details><summary>How much do quartz countertops cost?</summary><p>Starting prices depend on the collection you choose and the size of your project. Try the <a href="countertop-cost-toronto.html#pricing">countertop cost estimator</a> for a starting figure. Your final quotation depends on the slab, cutouts, edge profile, any waterfall panels or backsplash, and installation details, and it is itemized in writing.</p></details>
            <details><summary>Can I see quartz slabs before I decide?</summary><p>Yes. Browse the <a href="quartz-slabs.html">quartz slab collection</a> online. Private showroom viewings are by appointment only, and the showroom location is shared when you book. A complimentary in-home consultation is also available.</p></details>
          </div>
{cta_band(p, "Planning quartz countertops?", "Send us your layout or a few photos of the room and we will help you choose the slab and prepare a quote for fabrication and installation.", "Kitchen countertops")}
        </div>'''
    return page("quartz-countertops.html",
                "Quartz Countertops in Toronto &amp; the GTA | Stone Trend",
                "Quartz countertops templated, fabricated and installed across Toronto and the GTA: kitchens, islands, vanities and backsplashes. Browse slabs, then request a quote.",
                body, p, "quartz-countertops", "service")


# ---------------------------------------------------------------------------------------------------------------------
# COUNTERTOP COST (Toronto and the GTA). Uses the SAME estimator as kitchen-countertops.html: the block is copied from that page at
# build time, and js/pricing-config.js + js/cost-estimator.js drive it, so rates can never differ between the two pages.
# ---------------------------------------------------------------------------------------------------------------------
def _estimator_block():
    h = (ROOT / "kitchen-countertops.html").read_text(encoding="utf-8")
    i = h.index('<div class="pricing" id="pricing">')
    depth = 0
    for m in re.finditer(r"<div\b|</div>", h[i:]):
        depth += 1 if m.group(0) == "<div" else -1
        if depth == 0:
            return h[i:i + m.end()]
    raise SystemExit("estimator block not closed in kitchen-countertops.html")


def build_cost_page():
    p = ""
    est = _estimator_block()
    body = f'''        {breadcrumb(p, [("Home", "index.html"), ("Services", "our-services.html"), ("Countertop Cost Estimator", None)])}
        <div class="section-header" data-animate="fade-up">
          <p class="eyebrow">Countertop cost</p>
          <h1 class="catalogue-title">Countertop Cost in Toronto and the GTA</h1>
          <p class="page-lede">Estimate your countertop cost from your square footage and the collection you like, then see what can change the final quote.</p>
        </div>

        <div class="material-guide service-guide">
          <h2>The short answer</h2>
          <p>Our custom countertops start from $<span data-cfg="rate.essential">45</span> per square foot for select materials, with the Signature and Prestige collections starting from $<span data-cfg="rate.signature">55</span> and $<span data-cfg="rate.prestige">65</span>. Prices are in Canadian dollars, before any applicable minimums or mandatory charges. For example, a 40 sq. ft. kitchen starts from $<span data-cfg="calc.40.essential">1,800</span> in the Essential collection. A starting price is not a quote. Your final price depends on the project details below.</p>
        </div>

        {est}

        <div class="material-guide service-guide">
          <h2>What the estimate covers</h2>
          <p>The estimator multiplies your countertop area by the starting rate of the collection you choose, and that is all it calculates. Nothing is sent anywhere until you choose to continue: "Get My Personalized Estimate" only opens our quote form with your numbers filled in, and you can edit them first.</p>
          <p><span data-cfg="text.inclusions">Your written quotation itemizes exactly what is included for your project, including any applicable minimum project size.</span></p>

          <h2>What changes the final quote</h2>
          <p>These items are priced individually in your personalized quotation and are not part of the estimate above.</p>
          <div class="services-grid material-guide-grid">
            <div class="info-card"><h3>Material and slab</h3><p>The estimate uses a collection's starting rate. The actual slab you choose sets the price, and premium designer slabs can sit above a collection's starting rate. Browse <a href="materials.html">all materials</a> or <a href="quartz-countertops.html">quartz countertops</a>.</p></div>
            <div class="info-card"><h3>Cutouts</h3><p>Undermount and integrated sinks, extra sink cutouts and cooktop cutouts are planned to your fixture specifications. See the <a href="sinks.html">sink catalogue</a>.</p></div>
            <div class="info-card"><h3>Edge profiles</h3><p>A simple edge and a decorative edge are not the same job. See the <a href="edge-profiles.html">edge profiles</a> and <a href="journal/choosing-a-countertop-edge-profile.html">how to choose one</a>.</p></div>
            <div class="info-card"><h3>Waterfall panels</h3><p>Each side panel and mitred joint adds material and fabrication. See <a href="waterfall-islands.html">waterfall islands</a>.</p></div>
            <div class="info-card"><h3>Full-height backsplash</h3><p>Carrying the stone up the wall adds area and cutouts. See <a href="kitchen-backsplashes.html">kitchen backsplashes</a>.</p></div>
            <div class="info-card"><h3>Installation details</h3><p>Removing existing countertops, the layout, the number of seams and access to the room all affect the work. For apartments, see <a href="journal/condo-countertop-installation.html">condo countertop installation</a>.</p></div>
          </div>

          <h2>How to get a more accurate number</h2>
          <ul>
            <li><strong>Measure what you have.</strong> The estimator has a measuring helper, and <a href="journal/how-to-measure-kitchen-countertops.html">this guide</a> walks through it. Exact sizes are taken on site at templating.</li>
            <li><strong>Send photos and a rough layout</strong> with your quote request. A photo or drawing can be attached to the form.</li>
            <li><strong>Book a complimentary in-home consultation.</strong> <a href="{consult_url(p, "Kitchen countertops")}">Request one here</a>. Private showroom viewings are by appointment only, and the location is shared when you book.</li>
            <li><strong>Already chosen a slab elsewhere?</strong> We can <a href="stone-slab-fabrication-toronto.html">fabricate and install slabs from other suppliers</a>.</li>
          </ul>

          <h2>Where we work</h2>
          <p>Countertop pricing is the same approach across the GTA. See the pages for {city_links(p)}, or all the <a href="areas-we-service.html">areas we service</a>.</p>

          <h2>Countertop cost questions</h2>
          <div class="faq-lite">
            <details><summary>How much do kitchen countertops cost in Toronto and the GTA?</summary><p>Custom countertops start from $<span data-cfg="rate.essential">45</span> per square foot for select materials, with the Signature and Prestige collections starting from $<span data-cfg="rate.signature">55</span> and $<span data-cfg="rate.prestige">65</span>, in Canadian dollars. Your final price depends on the slab, cutouts, edges, any waterfall panels or backsplash, and installation details.</p></details>
            <details><summary>What does the estimate include?</summary><p>The estimator is area times the collection's starting rate, before any applicable minimums or mandatory charges. What each rate includes is itemized in your written quotation, so you can see exactly what you are paying for.</p></details>
            <details><summary>Why are there no prices on individual slab pages?</summary><p>The price of a countertop depends on the project as well as the stone: its size, cutouts, edges and installation. Choose the slab you like, then request a quote with it and we will price your project.</p></details>
            <details><summary>{SLAB_FAQ_Q}</summary><p>{SLAB_FAQ_A}</p></details>
          </div>
{cta_band(p, "Ready for a personalized quote?", "Send us your layout or a few photos and we will prepare an itemized quotation for your countertops.", "Kitchen countertops")}
        </div>'''
    return page("countertop-cost-toronto.html",
                "Countertop Cost in Toronto &amp; the GTA | Estimator | Stone Trend",
                "Estimate countertop cost in Toronto and the GTA by size and collection, and see what changes your final quote: cutouts, edges, waterfall panels and installation.",
                body, p, "countertop-cost", "service",
                extra_scripts='\n  <script src="js/pricing-config.js" defer></script>\n  <script src="js/cost-estimator.js" defer></script>')


# ---------------------------------------------------------------------------------------------------------------------
# SLAB FABRICATION (customer-supplied / selected-elsewhere slabs)
# ---------------------------------------------------------------------------------------------------------------------
SLAB_FAQ_Q = "Can you fabricate a slab I selected from another supplier?"
SLAB_FAQ_A = ("Absolutely. If you have already selected a slab through a stone supplier, showroom or manufacturer, our team can assist with sourcing "
              "coordination, digital templating, custom fabrication and professional installation. Simply provide the supplier's name, material "
              "selection, colour or product reference, and we will review your project requirements and prepare a personalized quotation.")


def details_url(p, text):
    return f"{p}index.html?details={urllib.parse.quote(text)}#quote"


def build_slab_fabrication():
    p = ""
    prefill = details_url(p, "Request type: Fabricate a slab selected from another supplier\nSupplier name:\nMaterial and colour or product reference:\nProject (for example kitchen, island, vanity):\n")
    body = f'''        {breadcrumb(p, [("Home", "index.html"), ("Services", "our-services.html"), ("Slab fabrication", None)])}
        <div class="section-header" data-animate="fade-up">
          <p class="eyebrow">Selected a slab elsewhere?</p>
          <h1 class="catalogue-title">Stone Slab Fabrication in Toronto and the GTA</h1>
          <p class="page-lede">Chosen your slab at a showroom, stone supplier or manufacturer? Stone Trend can template, fabricate and install it, from quartz slab cutting to custom stone fabrication for kitchens, islands, vanities and feature walls.</p>
          <div class="btn-row"><a href="{prefill}" class="btn btn-cta">Request a quotation</a><a href="tel:+1-905-512-5163" class="btn btn-ghost">Call +1 (905) 512-5163</a></div>
        </div>

        <div class="material-guide service-guide">
          <h2>{SLAB_FAQ_Q}</h2>
          <p>{SLAB_FAQ_A}</p>
          <p>Acceptance depends on the suitability and condition of the material, its availability and our assessment of the project, so we confirm those with you before fabrication is booked.</p>

          <h2>How it works</h2>
          <div class="services-grid material-guide-grid">
            <div class="info-card"><h3>1. Share the details</h3><p>Tell us the supplier's name, the material, and the colour or product reference. Add your layout, drawings or photos if you have them.</p></div>
            <div class="info-card"><h3>2. We review the project</h3><p>We look at the material, the slab size, your layout and the application, and tell you plainly if anything needs attention.</p></div>
            <div class="info-card"><h3>3. Personalized quotation</h3><p>You receive a quotation for fabrication and installation written around your project, with the options explained.</p></div>
            <div class="info-card"><h3>4. Sourcing and templating</h3><p>We coordinate with the supplier where needed. Once your cabinets are in, we measure on site and prepare a digital template.</p></div>
            <div class="info-card"><h3>5. Fabrication and installation</h3><p>The slab is cut, edged and finished to your template, then installed by our team.</p></div>
          </div>

          <h2>What we fabricate from a selected slab</h2>
          <ul>
            <li><a href="kitchen-countertops.html">Kitchen countertops</a> and <a href="waterfall-islands.html">waterfall islands</a></li>
            <li><a href="kitchen-backsplashes.html">Full-height backsplashes</a> cut from the same slab as the counter</li>
            <li><a href="bathroom-vanities.html">Bathroom vanity tops</a> and <a href="porcelain-shower-walls.html">shower walls</a></li>
            <li><a href="fireplace-surrounds.html">Fireplace surrounds</a> and <a href="feature-walls.html">feature walls</a></li>
            <li>Countertop fabrication from selected slabs for <a href="commercial-tenders.html">commercial projects</a></li>
          </ul>

          <h2>Slabs from brands and suppliers we know</h2>
          <p>We regularly work with slabs from leading Canadian and international manufacturers and suppliers. If your slab comes from one of them, we are already familiar with how it is supplied, and we can often help source it, subject to availability.</p>
          <div class="services-grid material-guide-grid">
            <div class="info-card"><h3>Quartz</h3><p>Caesarstone, Cambria, Silestone, HanStone, MSI Q Quartz, Vicostone, TCE Stone, Quartex Surfaces, Unistone, Viatera, Wilsonart and Lucent Quartz. For <a href="quartz-slabs.html">quartz slab cutting and installation</a>, including Caesarstone fabrication and installation.</p></div>
            <div class="info-card"><h3>Natural stone</h3><p>Ciot, Marble Trend, Olympia Tile + Stone and Stone Tile International. We fabricate <a href="marble-slabs.html">marble</a>, <a href="granite-slabs.html">granite</a> and <a href="quartzite-slabs.html">quartzite</a>, including Ciot slab fabrication.</p></div>
            <div class="info-card"><h3>Porcelain and sintered stone</h3><p>Neolith, Laminam, SapienStone, Florim, Anatolia, K Stone, Ikonyx, Caesarstone Porcelain and Pandora Porcelain and Quartz. See <a href="porcelain-slabs.html">porcelain</a> and <a href="sintered-stone-slabs.html">sintered stone</a>.</p></div>
            <div class="info-card"><h3>Solid surface</h3><p>Corian and Wilsonart surfaces, subject to availability and the suitability of the product for your project.</p></div>
          </div>
          <p class="small">Stone Trend is an independent stone fabricator and installer. Brand names belong to their respective owners. Slab availability varies by supplier and project.</p>

          <h2>What we assess before we accept a slab</h2>
          <ul>
            <li><strong>Suitability.</strong> Whether the material suits the application. A thin porcelain sheet, a soft marble and a dense quartz each need different handling.</li>
            <li><strong>Condition.</strong> Chips, cracks, fissures and finish, checked before cutting begins. Natural stone in particular varies from slab to slab.</li>
            <li><strong>Quantity and size.</strong> Whether the slab or slabs cover your layout, with seams and veining planned in advance.</li>
            <li><strong>Availability.</strong> Whether the slab is reserved for you and when it can be delivered to our shop.</li>
            <li><strong>Project requirements.</strong> Edge profile, cutouts, waterfall panels and building or site access.</li>
          </ul>

          <h2>Slab fabrication questions</h2>
          <div class="faq-lite">
            <details><summary>{SLAB_FAQ_Q}</summary><p>{SLAB_FAQ_A} Acceptance depends on the suitability and condition of the material, its availability and our assessment of the project.</p></details>
            <details><summary>What do I need to send you?</summary><p>The supplier's name, the material, the colour or product reference, and the type of project. A layout, drawings or photos of your space help us quote accurately. If you only have a photo of the slab, send that and we will help you identify it.</p></details>
            <details><summary>Can you source the slab for me instead?</summary><p>Yes. If you have not bought yet, we can help you choose and source a slab through suppliers we work with, subject to availability. See our <a href="materials.html">material catalogues</a> and <a href="index.html#brands">brands and suppliers</a>.</p></details>
            <details><summary>What if my slab has a crack or flaw?</summary><p>Tell us before fabrication. We inspect the slab, explain what we see, and discuss options with you, which may include planning cuts around the flaw or speaking to the supplier. Some defects mean a slab is not suitable, and we will say so.</p></details>
            <details><summary>How many slabs do I need?</summary><p>It depends on your layout, the slab size, the pattern and how many seams you are comfortable with. Send us your measurements and we will review the layout before you buy, so you do not order too little or too much.</p></details>
            <details><summary>Does the manufacturer warranty still apply?</summary><p>Manufacturer warranties are set by the manufacturer, and their terms may depend on who fabricates and installs the product. Check the warranty with your supplier before you proceed. Stone Trend offers written warranty agreements for residential projects, and the terms are outlined in your individual agreement.</p></details>
            <details><summary>Can I see slabs in person first?</summary><p>Yes. We arrange <a href="{details_url(p, "Request type: Private showroom viewing\n")}">private showroom viewings by appointment</a>, and we can bring samples to your home with a <a href="{details_url(p, "Request type: Complimentary in-home consultation\n")}">complimentary in-home consultation</a>.</p></details>
          </div>

          <h2>Related</h2>
          <ul class="related-list">
            <li><a href="kitchen-countertops.html">Kitchen countertops and the cost estimator</a></li>
            <li><a href="materials.html">All materials</a></li>
            <li><a href="our-process.html">Our process</a></li>
            <li><a href="areas-we-service.html">Areas we service</a></li>
          </ul>
{cta_band(p, "Bring us your slab selection", "Send the supplier, the material and the colour or product reference. We will review your project and prepare a personalized quotation.", None, "Request a quotation").replace(quote_url(p, None), prefill)}
        </div>'''
    return page("stone-slab-fabrication-toronto.html",
                "Stone Slab Fabrication Toronto | Customer-Supplied Slabs | Stone Trend",
                "Selected a slab elsewhere? Stone Trend offers stone slab fabrication in Toronto and the GTA: sourcing coordination, digital templating, cutting and installation.",
                body, p, "slab-fabrication", "service")


# ---------------------------------------------------------------------------------------------------------------------
# OUTDOOR KITCHENS
# ---------------------------------------------------------------------------------------------------------------------
def build_outdoor():
    p = ""
    body = f'''        {breadcrumb(p, [("Home", "index.html"), ("Services", "index.html#services"), ("Outdoor Kitchens", None)])}
        <div class="section-header" data-animate="fade-up">
          <p class="eyebrow">Outdoor kitchens</p>
          <h1 class="catalogue-title">Outdoor Kitchen Countertops in Toronto and the GTA</h1>
          <p class="page-lede">Outdoor kitchens need a surface that can handle sun, weather and heavy use. We supply and fabricate stone countertops for outdoor kitchens across Toronto and the GTA.</p>
          <div class="btn-row"><a href="{quote_url(p, "Outdoor kitchen")}" class="btn btn-cta">Request a quote</a></div>
        </div>

        <div class="material-guide service-guide">
          <h2>Choosing a material for outdoors</h2>
          <p>Not every countertop material is made for the outdoors. Quartz is made for indoor use, so for outdoor kitchens or sunny spots we point homeowners to the options below.</p>
          <div class="services-grid material-guide-grid">
            <div class="info-card">
              <figure class="service-figure">{img(p, "images/redesign/black-polished-granite-slab-silver-gold-flecks.webp", "Sample of granite, a hard-wearing natural stone", 800, 600)}</figure>
              <h3>Granite</h3>
              <p>A hard-wearing natural stone with a wide range of colours and movement. A common choice for high-use kitchens, indoors and out. Seal it from time to time. <a href="granite-slabs.html">View granite slabs</a>.</p>
            </div>
            <div class="info-card">
              <figure class="service-figure">{img(p, "images/redesign/light-grey-sintered-stone-slab-soft-charcoal-veining.webp", "Sample of sintered stone, a resin-free large-format surface", 800, 600)}</figure>
              <h3>Sintered stone</h3>
              <p>A resin-free surface made by fusing natural minerals under extreme heat and pressure, with high heat, scratch and UV resistance. <a href="sintered-stone-slabs.html">View sintered stone slabs</a>.</p>
            </div>
          </div>

          <h2>What we plan with you</h2>
          <ul>
            <li>Countertop layout for your outdoor cabinetry or masonry base</li>
            <li>Cutouts for sinks and cooktops, made to your fixture specifications</li>
            <li>Edge profile and thickness, confirmed before fabrication (see <a href="edge-profiles.html">edge profiles</a>)</li>
            <li>On-site measurements and templating before the stone is cut</li>
          </ul>
          <p>Tell us what you have in mind and we will go through the material options for your space.</p>

          <h2>Related</h2>
          <ul class="related-list">
            <li><a href="kitchen-countertops.html">Kitchen countertops</a></li>
            <li><a href="materials.html">All materials</a></li>
            <li><a href="our-process.html">Our process</a></li>
          </ul>
{cta_band(p, "Planning an outdoor kitchen?", "Send us a photo or sketch of the space and the look you want, and we will help you choose a suitable stone and prepare a quote.", "Outdoor kitchen")}
        </div>'''
    return page("outdoor-kitchens.html",
                "Outdoor Kitchen Countertops in Toronto &amp; the GTA | Stone Trend",
                "Granite and sintered stone countertops for outdoor kitchens, supplied, fabricated and installed by Stone Trend across Toronto and the GTA.",
                body, p, "outdoor-kitchens", "service")


# ---------------------------------------------------------------------------------------------------------------------
# KITCHEN CABINETS (service page; the 50-style catalogue lives under Cabinets in the menu)
# ---------------------------------------------------------------------------------------------------------------------
FEATURED_CABS = ["collingwood-warm-white-shaker-cabinets", "muskoka-rift-white-oak-slab-cabinets",
                 "annex-walnut-fluted-island-cabinets", "credit-navy-blue-shaker-cabinets"]


def build_cabinet_service():
    p = ""
    by_slug = {c["slug"]: c for c in CABS}
    cards = "\n            ".join(cab_card(p, by_slug[s], data=False) for s in FEATURED_CABS if s in by_slug)
    n = len(CABS)
    body = f'''        {breadcrumb(p, [("Home", "index.html"), ("Services", "index.html#services"), ("Kitchen Cabinets", None)])}
        <div class="section-header" data-animate="fade-up">
          <p class="eyebrow">Kitchen cabinets</p>
          <h1 class="catalogue-title">Kitchen Cabinets in Toronto and the GTA</h1>
          <p class="page-lede">Complete your kitchen with cabinetry and stone surfaces designed to work together. We help you choose the door style, finish and colour, then plan the countertop around them.</p>
          <div class="btn-row"><a href="{quote_url(p, "Cabinetry")}" class="btn btn-cta">Request a quote</a><a href="kitchen-cabinet-styles.html" class="btn btn-outline">Browse cabinet styles</a></div>
        </div>
        <figure class="hero-photo">
          {img(p, "images/redesign/white-kitchen-cabinets-black-zebra-quartz-countertop.webp", "White high-gloss kitchen cabinets with a black zebra quartz island countertop veined in white", 768, 576, lazy=False)}
        </figure>

        <div class="material-guide service-guide">
          <h2>Cabinets and stone, planned together</h2>
          <p>Cabinets and countertops are the two largest surfaces in a kitchen, and people notice them together. Choosing them at the same time means colour, veining and hardware work as one design, instead of being matched afterwards.</p>

          <h2>Door styles</h2>
          <div class="services-grid material-guide-grid">
            <div class="info-card"><h3>Shaker and slim shaker</h3><p>A flat frame around a recessed centre panel. Slim shaker keeps the same idea with a narrower frame, so the doors look cleaner.</p></div>
            <div class="info-card"><h3>Slab</h3><p>A single flat panel with no frame. Slab doors suit modern kitchens and show off wood grain well.</p></div>
            <div class="info-card"><h3>Fluted and reeded</h3><p>Vertical rounded ridges across the door. Popular on islands, pantries and bathroom vanities.</p></div>
            <div class="info-card"><h3>Inset, glass-front and traditional</h3><p>Inset doors sit inside the frame for a furniture look. Glass-front uppers break up a long run, and raised panel or arch doors suit classic kitchens.</p></div>
          </div>

          <h2>Finishes and colours</h2>
          <p>Painted cabinets give you the widest colour choice, from white and greige to navy, green and black. Natural wood, such as white oak, walnut or ash, shows its grain and brings warmth. Two-tone kitchens mix two finishes, most often a darker colour or wood on the base and a lighter colour above.</p>

          <h2>What we plan with you</h2>
          <ul>
            <li>Door style, finish, colour and hardware, compared against your stone</li>
            <li>Layout for islands, peninsulas and appliance runs, so stone seams and cutouts fall in the right place</li>
            <li>Vanity, pantry and laundry room cabinets as well as the kitchen</li>
            <li>Countertops templated on site once the cabinets are in, so the stone fits the finished run exactly</li>
          </ul>

          <h2>A few styles to start with</h2>
          <ul class="cab-grid" role="list">
            {cards}
          </ul>
          <div class="btn-row"><a href="kitchen-cabinet-styles.html" class="btn btn-cta">Browse all {n} cabinet styles</a></div>
          <p class="note-small">Cabinet style pages show digital renders of door style, colour and hardware, not photos of finished kitchens. Final styles, materials and finishes are confirmed with you during your consultation.</p>

          <h2>Related</h2>
          <ul class="related-list">
            <li><a href="kitchen-countertops.html">Kitchen countertops</a></li>
            <li><a href="waterfall-islands.html">Waterfall islands</a></li>
            <li><a href="bathroom-vanities.html">Bathroom vanities</a></li>
            <li><a href="our-process.html">Our process</a></li>
          </ul>
          <h2>Kitchen cabinet questions</h2>
          <div class="faq-lite">
            <details><summary>Can you coordinate kitchen cabinets and countertops?</summary><p>Yes. Stone Trend offers kitchen cabinetry as well as stone surfaces, so cabinets and countertops can be designed to work together and coordinated through one team. See <a href="journal/matching-countertops-with-kitchen-cabinets.html">matching countertops with kitchen cabinets</a>.</p></details>
            <details><summary>Can I replace my countertops without replacing my cabinets?</summary><p>Often, yes, if your existing cabinets are sound, level and able to support the new stone. We check this when we measure on site. Read <a href="journal/replacing-countertops-without-replacing-cabinets.html">can you replace countertops without replacing your cabinets?</a></p></details>
            <details><summary>How do I choose a door style and colour?</summary><p>Start with our <a href="kitchen-cabinet-styles.html">cabinet styles</a>, which show digital renders of door style, colour and hardware. Final styles, materials and finishes are confirmed with you during your consultation.</p></details>
            <details><summary>How do I get a quote for cabinets and countertops together?</summary><p>Send us your layout or a photo of the room through the <a href="index.html#quote">quote form</a>. You can also <a href="kitchen-countertops.html#estimate">estimate your countertop cost online</a> first.</p></details>
          </div>
{cta_band(p, "Planning new cabinets?", "Send us a photo of your room or a rough idea. We will talk through door styles, colours, finishes and stone with you.", "Cabinetry", "Request a cabinetry consultation")}
        </div>'''
    return page("kitchen-cabinets.html",
                "Kitchen Cabinets in Toronto &amp; the GTA | Stone Trend",
                "Kitchen cabinets planned together with your countertops: shaker, slab, fluted and glass-front doors in painted and wood finishes. Serving Toronto and the GTA.",
                body, p, "kitchen-cabinets", "service")


# ---------------------------------------------------------------------------------------------------------------------
# OUR SERVICES  (the original home-page copy, kept word for word, now lives here)
# ---------------------------------------------------------------------------------------------------------------------
def build_services():
    p = ""
    def card(title, lead, items):
        li = "\n".join(f"                <li>{i}</li>" for i in items)
        return f'''            <div class="info-card">
              <h3>{title}</h3>
              <p>{lead}</p>
              <ul>
{li}
              </ul>
            </div>'''
    cards = "\n".join([
        card("Residential Projects", "Natural and engineered stone fabrication for custom homes, renovations, and multi-unit residences.", [
            '<a href="kitchen-countertops.html">Kitchen countertops</a> and waterfall islands',
            '<a href="kitchen-cabinets.html">Kitchen cabinets</a> in 50 door styles and colours',
            '<a href="fireplace-surrounds.html">Fireplace surrounds</a> and <a href="feature-walls.html">accent walls</a>',
            '<a href="bathroom-vanities.html">Bathroom vanities</a> and <a href="porcelain-shower-walls.html">porcelain shower walls</a>',
            '<a href="tile-flooring.html">Flooring</a> and <a href="kitchen-backsplashes.html">backsplash</a> installations',
            'Outdoor kitchens and exterior applications',
            'Free estimates, complimentary in-home consultations and written warranty agreements for residential projects']),
        card("Commercial Projects", "Stone fabrication and installation for hospitality, retail, office, institutional, and mixed-use developments.", [
            "Restaurant kitchens and bar installations", "Lobbies, reception desks, and feature walls",
            "Amenity and back-of-house areas", "Phased and multi-site installation programs"]),
        card("Slab Supply &amp; Materials", "Direct slab sourcing, with maintained inventory and additional sourcing to support project requirements.", [
            "Quartz, quartzite, granite, marble, and porcelain selections", "Stocked slabs and custom-ordered materials",
            "Sample and mock-up coordination", "Material selection aligned with project scope",
            '<a href="stone-slab-fabrication-toronto.html">Fabrication from slabs selected through another supplier</a>']),
        card("Custom Fabrication", "Custom stone fabrication for detailed architectural applications.", [
            "Complex edge profiles and mitred waterfalls", "Integrated sinks and specialty cutouts",
            "CNC and waterjet cutting", "Hand finishing and quality review"]),
        card("Installation", "Site-ready crews familiar with construction scheduling, coordination, and safety practices.", [
            "Pre-install coordination and access planning", "Sequenced installation to align with site logistics",
            "On-site trade coordination", "Post-install review and finishing"]),
        card("Bidding &amp; Commercial Tenders", "Commercial estimating and tender support for negotiated and competitive projects.", [
            "Scope review and quote preparation", "Material alternates and substitutions",
            "Scheduling input and phasing coordination", "Tender documentation and specification review"]),
    ])
    mats = [
        ("Quartz", "quartz-slabs.html", "Engineered stone with consistent colour, durability, and low maintenance.", "View Quartz slabs"),
        ("Sintered Stone", "sintered-stone-slabs.html", "Resin-free mineral slabs with superior heat and UV resistance in large formats.", "View Sintered Stone slabs"),
        ("Natural Stones", "natural-stone-slabs.html", "Premium natural stone slabs with unique veining, movement, and character for statement installations.", "View Natural Stone slabs"),
        ("Onyx Gemstone", "onyx-gemstone-slabs.html", "Exotic onyx and gemstone slabs with translucent depth and vivid colour for luxury feature surfaces.", "View Onyx Gemstone slabs"),
        ("Marble", "marble-slabs.html", "Timeless natural stone with elegant veining and character, ideal for kitchens.", "View Marble slabs"),
        ("Granite", "granite-slabs.html", "Durable natural stone with unique movement and depth, ideal for high-use areas.", "View Granite slabs"),
        ("Quartzite", "quartzite-slabs.html", "Natural stone with marble-like veining and superior hardness for high-traffic surfaces.", "View Quartzite slabs"),
        ("Porcelain Slabs and Tiles", "porcelain-slabs.html", "Durable ceramic slabs and tiles with refined texture and strength, ideal for modern interiors.", "View Porcelain slabs and tiles"),
        ("Travertine", "travertine-slabs.html", "Natural stone with distinctive patterning and warm tones for countertops, walls, and flooring.", "View Travertine slabs"),
    ]
    mat_cards = "\n".join(f'''            <div class="info-card">
              <h3>{t}</h3>
              <p>{d}</p>
              <p><a href="{h}">{l}</a></p>
            </div>''' for t, h, d, l in mats)
    body = f'''        {breadcrumb(p, [("Home", "index.html"), ("Services", None), ("Our Services", None)])}
        <div class="section-header" data-animate="fade-up">
          <p class="eyebrow">Stone Trend Canada Corporation</p>
          <h1 class="catalogue-title">Natural &amp; Engineered Stone Fabrication &amp; Installation</h1>
          <p class="page-lede">Supporting Residential &amp; Commercial Construction Across Ontario</p>
          <p>Stone Trend fabricates and installs natural and engineered stone surfaces for builders, developers, and homeowners. From slab selection to final installation, every project is executed through our in-house fabrication process to ensure precision, durability, and refined finish quality.</p>
          <p>Working in association with Pandora Porcelain and Quartz</p>
          <div class="btn-row"><a href="{quote_url(p)}" class="btn btn-cta">Request a Quote</a><a href="index.html#about" class="btn btn-ghost-dark">Explore Stone Trend</a></div>
          <p><strong>Market Segments:</strong> Residential · Multi-family · Hospitality · Retail · Institutional<br><strong>Core Services:</strong> Design assist · Fabrication · Installation · Aftercare</p>
        </div>

        <div class="material-guide service-guide" id="services">
          <h2>Our Services</h2>
          <div class="services-grid material-guide-grid">
{cards}
          </div>

          <h2 id="materials">Stone Materials</h2>
          <div class="services-grid material-guide-grid">
{mat_cards}
          </div>

          <h2 id="commercial">Commercial Division: Large-Scale Stone Programs For Builders And Developers.</h2>
          <p>Stone Trend’s Commercial Division supports developers, general contractors, and property managers with scalable stone packages aligned to each project’s scope.</p>
          <p>Our team works alongside design and construction stakeholders to coordinate finishes, detailing, and installation sequencing prior to site execution.</p>
          <ul>
            <li>Dedicated estimating and project coordination</li>
            <li>Standardized unit types and finish packages</li>
            <li>Shop drawings and coordination documentation</li>
            <li>On-site installation oversight</li>
          </ul>
          <div class="services-grid material-guide-grid">
            <div class="info-card"><h3>Multi-Phase</h3><p>Residential &amp; mixed-use developments</p></div>
            <div class="info-card"><h3>Hospitality</h3><p>Hotels, restaurants &amp; amenity spaces</p></div>
            <div class="info-card"><h3>Institutional</h3><p>Education, healthcare &amp; civic projects</p></div>
          </div>

          <h2 id="bidding">Submit Your Project for a Quote.</h2>
          <p>Share your measurements, layouts, and project details. Our estimating team will review and provide a detailed proposal.</p>
          <h3>How Our Process Works</h3>
          <ol>
            <li>Submit your project details and any drawings.</li>
            <li>Our estimating team reviews scope and materials.</li>
            <li>We issue a detailed proposal and schedule.</li>
            <li>On approval, we move into templating and fabrication.</li>
          </ol>
          <p>For tender packages, you can also email full project documents directly to our estimating team. See contact details below.</p>

          <h2>Selected Work Across Residential And Commercial.</h2>
          <p><a href="gallery.html">View more</a></p>

          <h2 id="contact">Connect With Stone Trend.</h2>
          <p>Share upcoming work, request material information, or schedule a project review with our team.</p>
          <div class="services-grid material-guide-grid">
            <div class="info-card"><h3>General Inquiries</h3><p>Email: <a href="mailto:info@stonetrendcanada.com">info@stonetrendcanada.com</a><br>Phone: <a href="tel:+1-905-512-5163">+1 (905) 512-5163</a></p></div>
            <div class="info-card"><h3>Private Showroom Appointments</h3><p>Experience our stone collections in person through a personalized showroom appointment. Our team will coordinate your visit, assist with slab selection and help you explore materials suited to your project.</p><p>Showroom locations and appointment details are provided upon booking.</p><p><a href="index.html?details=Request%20type%3A%20Private%20showroom%20viewing%0A#quote">Book a Private Viewing &rarr;</a></p></div>
            <div class="info-card"><h3>Complimentary In-Home Consultations</h3><p>Explore our materials from the comfort of your home. We bring selected samples directly to you, review your space and provide personalized recommendations for your renovation.</p><p><a href="index.html?details=Request%20type%3A%20Complimentary%20in-home%20consultation%0A#quote">Schedule a Consultation &rarr;</a></p></div>
            <div class="info-card"><h3>Store Hours</h3><p>Monday: 10 am - 6 pm<br>Tuesday: 10 am - 6 pm<br>Wednesday: 10 am - 6 pm<br>Thursday: 10 am - 6 pm<br>Friday: 10 am - 6 pm<br>Saturday: 10 am - 5 pm<br>Sunday: Closed</p></div>
          </div>
{cta_band(p, "Ready to start your project?", "Share your measurements, layouts and project details and our team will get back to you.")}
        </div>'''
    return page("our-services.html",
                "Our Services: Stone Fabrication &amp; Installation, Ontario | Stone Trend",
                "Residential and commercial stone fabrication and installation across Ontario: countertops, waterfall islands, vanities, backsplashes, slab supply, tenders and more.",
                body, p, "our-services", "service")


# ---------------------------------------------------------------------------------------------------------------------
# JOURNAL
# ---------------------------------------------------------------------------------------------------------------------
ARTICLES = []   # (slug, category, title, summary, meta description, body html)


def art(slug, category, title, summary, desc, body):
    ARTICLES.append((slug, category, title, summary, desc, body))


art("quartz-vs-quartzite", "Materials", "Quartz vs Quartzite: What's the Difference?",
    "The names are almost identical, but the two materials are not. Here is how they differ in make-up, look, care and where they work best.",
    "Quartz vs quartzite countertops explained: how each is made, how they look, how to care for them and which suits your kitchen.",
    '''<p>Quartz and quartzite sound like the same thing, and they are often confused. They are two different materials with different strengths. Knowing the difference makes it much easier to choose.</p>
<h2>What each one is</h2>
<p><strong>Quartz</strong> is engineered. It is made from ground quartz and resin, so colour and pattern stay consistent from slab to slab. <strong>Quartzite</strong> is a natural stone formed from compressed sandstone. It often looks like marble but is harder than granite, and every slab is one of a kind.</p>
<div class="compare-wrap"><table class="compare">
<thead><tr><th></th><th>Quartz</th><th>Quartzite</th></tr></thead>
<tbody>
<tr><th>Made from</th><td>Ground quartz and resin</td><td>Natural stone, compressed sandstone</td></tr>
<tr><th>Look</th><td>Consistent colour and pattern</td><td>Natural veining, no two slabs alike</td></tr>
<tr><th>Sealing</th><td>Non-porous, no sealing needed</td><td>Should be sealed</td></tr>
<tr><th>Heat</th><td>Use trivets and keep hot pans off it</td><td>Good heat and scratch resistance</td></tr>
<tr><th>Where</th><td>Busy kitchens, islands, vanities. Made for indoor use</td><td>Kitchen countertops, waterfall islands</td></tr>
</tbody></table></div>
<h2>How to decide</h2>
<ul>
<li><strong>You want predictability.</strong> Choose quartz. What you see in the sample is very close to what you get, and day-to-day care is simple.</li>
<li><strong>You want natural character.</strong> Choose quartzite. It can give you the look of marble with more hardness, and a slab no one else will have.</li>
<li><strong>You care about sealing.</strong> Quartz does not need it. Quartzite should be sealed, and sealing needs vary by slab, so we advise on care.</li>
</ul>
<p>Because quartzite colour and veining vary, we recommend seeing the actual slab before it is cut.</p>
<p>Browse <a href="../quartz-slabs.html">quartz slabs</a> and <a href="../quartzite-slabs.html">quartzite slabs</a>, or read about <a href="../kitchen-countertops.html">kitchen countertops</a>.</p>''')

art("granite-vs-quartz-countertops", "Materials", "Granite vs Quartz Countertops: Which to Choose?",
    "A natural stone and an engineered surface, compared on appearance, care, heat and where each one works best.",
    "Granite vs quartz countertops compared on look, care, heat and use, from Stone Trend in Toronto serving Toronto and the GTA.",
    '''<p>Granite and quartz are two of the most popular countertop materials, and for good reasons. They suit different homeowners.</p>
<h2>Appearance</h2>
<p>Granite is dense natural stone with mineral depth, from solid blacks to busy, crystalline patterns. No two slabs are the same. Quartz is engineered from ground quartz and resin, so colour and pattern are consistent from slab to slab, including many marble-look designs and solid colours.</p>
<h2>Care</h2>
<p>Granite should be sealed from time to time. Quartz is non-porous and does not need sealing. With either, use a trivet for hot pans. Quartz in particular should be kept away from direct heat.</p>
<h2>Everyday durability</h2>
<p>Granite is a hard-wearing natural stone and a durable, heat-tolerant choice for busy family kitchens. Quartz is easy to live with in a busy kitchen because it is non-porous and consistent.</p>
<h2>Indoors and outdoors</h2>
<p>Quartz is made for indoor use. Granite is also used for outdoor kitchens, along with sintered stone. See <a href="../outdoor-kitchens.html">outdoor kitchens</a>.</p>
<h2>A simple way to choose</h2>
<ul>
<li>If you want a specific, consistent look, start with quartz.</li>
<li>If you want natural depth and are happy to seal occasionally, start with granite.</li>
<li>If you are drawn to a particular slab, view it in person. Natural stone varies.</li>
</ul>
<p>Browse <a href="../granite-slabs.html">granite slabs</a> and <a href="../quartz-slabs.html">quartz slabs</a>, or compare everything on the <a href="../materials.html">materials page</a>.</p>''')

art("porcelain-vs-sintered-stone", "Materials", "Porcelain vs Sintered Stone: Large Slabs Compared",
    "Both are dense, mineral-based and made in large sizes. Here is how they differ and where each is used.",
    "Porcelain vs sintered stone: how large-format slabs differ, and where each works best for countertops, shower walls, backsplashes and floors.",
    '''<p>Porcelain and sintered stone are often mentioned together. Both are dense, mineral-based surfaces made in large formats, with far fewer seams than traditional stone.</p>
<h2>Sintered stone</h2>
<p>Sintered stone is a resin-free mineral slab made by fusing natural minerals under extreme heat and pressure. It is chosen for countertops, full-height backsplashes and cladding, and is known for high heat, scratch and UV resistance. It comes in large-format slabs, in matte and polished finishes.</p>
<h2>Porcelain</h2>
<p>Porcelain comes as slabs and tiles, with stone and marble looks. It is widely used for shower walls, backsplashes and floors. It stands up to moisture and stains, and large slabs mean fewer grout lines. Slabs suit counters and walls, while tiles suit floors.</p>
<h2>Where each one fits</h2>
<div class="compare-wrap"><table class="compare">
<thead><tr><th>Project</th><th>Often a good fit</th></tr></thead>
<tbody>
<tr><td>Countertops and islands</td><td>Sintered stone or porcelain slabs</td></tr>
<tr><td>Full-height backsplashes</td><td>Either, to carry the pattern up the wall</td></tr>
<tr><td>Shower walls</td><td>Porcelain slabs</td></tr>
<tr><td>Floors</td><td>Porcelain tiles</td></tr>
<tr><td>Outdoor kitchens</td><td>Sintered stone</td></tr>
</tbody></table></div>
<p>Neither needs sealing, because both are non-porous. If you are unsure, tell us what you are building and we will recommend the better fit.</p>
<p>Browse <a href="../porcelain-slabs.html">porcelain slabs and tiles</a>, <a href="../sintered-stone-slabs.html">sintered stone slabs</a> and <a href="../porcelain-shower-walls.html">porcelain shower walls</a>.</p>''')

art("choosing-a-countertop-edge-profile", "Design", "Choosing a Countertop Edge Profile",
    "Eased, bevel, half bullnose, full bullnose or ogee. A short guide to picking the edge that suits your kitchen.",
    "How to choose a countertop edge profile: eased, bevel, half bullnose, full bullnose and ogee explained in plain English.",
    '''<p>The edge is a small detail with a big effect. It changes how a countertop looks, how it feels under your hand and how it suits the room.</p>
<h2>The five profiles</h2>
<ul>
<li><strong>Eased.</strong> A square edge with softened corners. Clean and modern.</li>
<li><strong>Bevel.</strong> A clean angled cut along the top edge.</li>
<li><strong>Half bullnose.</strong> Rounded on top, square underneath. Softer to the touch.</li>
<li><strong>Full bullnose.</strong> Rounded top and bottom for a soft, substantial look.</li>
<li><strong>Ogee.</strong> A carved S-curve, traditional in feel.</li>
</ul>
<h2>Questions to ask yourself</h2>
<ul>
<li>Is the room modern, transitional or traditional? Square edges lean modern. Rounded and carved ones lean softer and more traditional.</li>
<li>Will the island have seating? Rounded-over edges are gentler where people lean or sit.</li>
<li>What is the material and thickness? These affect which edges suit the slab, so confirm them with us before you decide.</li>
</ul>
<p>We confirm your edge with you before fabrication. See all five drawn in cross-section in our <a href="../edge-profiles.html">edge profile guide</a>, or learn about mitred edges on <a href="../waterfall-islands.html">waterfall islands</a>.</p>''')

art("choosing-a-waterfall-kitchen-island", "Design", "Choosing a Waterfall Kitchen Island",
    "What to think about before you commit to a waterfall: the slab, the veining, the layout and the details.",
    "What to consider when choosing a waterfall kitchen island: slab and veining, seating, sinks and templating.",
    '''<p>A waterfall island continues the countertop down the sides to the floor, so the island looks like one piece of stone. It is a bold choice. A few decisions make it a good one.</p>
<h2>Start with the slab</h2>
<p>The veining runs down the side panel, so the pattern is visible from two directions. Bold veining makes a dramatic statement. Quieter patterns look calmer. View the actual slab, because natural stone varies from slab to slab.</p>
<h2>Pick a material that suits the job</h2>
<p>Quartzite is popular for statement islands. Marble has classic character but is softer and can etch from acids like lemon juice. Quartz, porcelain and sintered stone give more consistent patterns.</p>
<h2>Plan the layout</h2>
<ul>
<li><strong>Seating.</strong> Decide whether you want stools and plan the overhang for them.</li>
<li><strong>Sink or cooktop.</strong> Cutouts are matched to your fixture specifications.</li>
<li><strong>Seams.</strong> On large islands we plan where seams fall and how veining continues across them.</li>
</ul>
<h2>Measure at the right time</h2>
<p>We template on site once your cabinets are installed, so the stone fits the finished island.</p>
<p>See <a href="../waterfall-islands.html">waterfall islands</a> we have fabricated, or read about <a href="../kitchen-countertops.html">kitchen countertops</a>.</p>''')

art("full-height-stone-backsplashes", "Design", "Full-Height Stone Backsplashes: A Guide",
    "Carry the countertop up the wall for one continuous look. Here is what to know before you choose.",
    "Full-height stone backsplashes explained: matching your countertop, material choices and planning behind the range and under windows.",
    '''<p>A full-height backsplash runs from the countertop to the underside of the upper cabinets, or all the way to the ceiling. Cut from the same material as the countertop, it carries the stone up the wall for one continuous look.</p>
<h2>Why choose one</h2>
<ul>
<li><strong>A seamless look.</strong> The veining and colour match the counter.</li>
<li><strong>Fewer lines.</strong> Large slabs mean far fewer joints than tile and grout.</li>
<li><strong>A focal point.</strong> Behind the range, a dramatic slab can really be seen.</li>
</ul>
<h2>Materials</h2>
<p>Quartz, quartzite, marble, natural stone, porcelain and sintered stone can all be used. Large-format porcelain and sintered stone slabs are popular for walls. If you choose marble, remember acids can etch it.</p>
<h2>Planning details</h2>
<ul>
<li>Outlets, switches and range hood positions need to be marked before the stone is cut.</li>
<li>Windows and corners are templated on site.</li>
<li>Where you want a pattern to flow from counter to wall, we plan the layout digitally.</li>
</ul>
<p>See our <a href="../kitchen-backsplashes.html">kitchen backsplash</a> page, or browse <a href="../materials.html">all materials</a>.</p>''')

art("matching-countertops-with-kitchen-cabinets", "Design", "Matching Countertops with Kitchen Cabinets",
    "How to choose cabinet colour and stone as a pair, so the kitchen feels designed rather than assembled.",
    "How to match countertops with kitchen cabinets: colour, veining, hardware and finishes that work together.",
    '''<p>The most successful kitchens treat cabinets and countertops as a pair. Here are a few ways to choose them together.</p>
<h2>Balance bold and quiet</h2>
<p>If the stone has strong veining, keep the cabinets simple. If the stone is quiet, you can afford a richer cabinet colour or a wood grain.</p>
<h2>Look at undertones</h2>
<p>White is not just white. Cabinet whites and stone whites can lean warm or cool, and putting them side by side shows whether they agree.</p>
<h2>Decide on dark or light</h2>
<ul>
<li><strong>Light stone on dark cabinets</strong> gives contrast and makes the counter pop.</li>
<li><strong>Dark stone on light cabinets</strong> gives a graphic, modern look.</li>
<li><strong>Tone on tone</strong> feels calm and cohesive.</li>
</ul>
<h2>Do not forget hardware</h2>
<p>Handles, pulls and faucets set the tone. Choose the metal finish early so the rest of the room follows.</p>
<h2>See them together</h2>
<p>Colours change with light. Compare finishes and slabs side by side, in the room's light, before you decide. Our <a href="../kitchen-cabinet-styles.html">kitchen cabinet styles and colours</a> page shows 50 door styles and finishes to look through, and you can ask for a cabinetry consultation from there.</p>''')

art("how-countertop-templating-works", "Process", "How Countertop Templating Works",
    "Templating is when your space is measured on site. Here is what happens, and why it comes after your cabinets are in.",
    "How countertop templating works: on-site measurement, planning seams and cutouts, and what to prepare before your template appointment.",
    '''<p>Templating is the step that turns a plan into a countertop that fits. It happens before fabrication, in your home.</p>
<h2>Why it comes after the cabinets</h2>
<p>Once your cabinets are installed, we measure on site and create an accurate template of your countertops. Measuring the finished cabinets means the stone matches what is actually there, not what was drawn.</p>
<h2>What is decided</h2>
<ul>
<li><strong>Edges</strong> and thickness</li>
<li><strong>Cutouts</strong> for sinks, cooktops, faucets and soap dispensers, matched to your fixtures</li>
<li><strong>Seams</strong> and vein direction, which we plan so the finished countertop flows naturally</li>
</ul>
<h2>What to have ready</h2>
<ul>
<li>Your sink, faucet and cooktop specifications, if chosen</li>
<li>Your chosen material and edge, or questions about them</li>
</ul>
<h2>What happens next</h2>
<p>Your slab is laid out digitally, cut on CNC and waterjet machines and finished by hand. Then we deliver and install. See <a href="../our-process.html">our process</a> for every step.</p>''')

art("caring-for-natural-stone", "Care", "Caring for Natural Stone Countertops",
    "Marble, granite, quartzite and travertine each have their own habits. Here are the basics for keeping them looking good.",
    "How to care for natural stone countertops: sealing, spills, cleaning and everyday habits for marble, granite, quartzite and travertine.",
    '''<p>Natural stone is durable and beautiful, and it rewards a little care.</p>
<h2>Seal it from time to time</h2>
<p>Natural stones like marble, granite, quartzite and travertine should be sealed from time to time. Sealing needs vary by slab, so we advise on care when we install. Quartz, porcelain and sintered stone are non-porous and do not need sealing.</p>
<h2>Wipe up spills</h2>
<p>Marble is soft and luminous, and acids like lemon juice or wine can etch it. Wiping spills quickly helps, especially on marble and travertine.</p>
<h2>Everyday habits</h2>
<ul>
<li>Use a soft cloth and a mild, stone-safe cleaner. Avoid harsh or abrasive products.</li>
<li>Use trivets for hot pans and cutting boards for knives.</li>
<li>Use coasters under glasses with acidic drinks.</li>
</ul>
<h2>Know the stone you chose</h2>
<p>Different stones behave differently. Ask us about the specific slab you have chosen, and we will tell you how to look after it.</p>
<p>See <a href="../marble-slabs.html">marble</a>, <a href="../granite-slabs.html">granite</a>, <a href="../quartzite-slabs.html">quartzite</a> and <a href="../travertine-slabs.html">travertine</a>.</p>''')


art("how-to-measure-kitchen-countertops", "Planning", "How to Measure Your Kitchen Countertops for an Estimate",
    "A simple way to work out your square footage before you ask for a quote, and what to note down for the estimating team.",
    "How to measure kitchen countertops for an estimate: a simple square-foot method, what to note for sinks and cooktops, and how exact measurements are taken later.",
    '''<p>You do not need exact measurements to start. A rough layout is enough for an estimate, and exact dimensions are taken on site later at templating. A reasonable square footage figure simply helps you compare materials and plan a budget.</p>
<h2>Measure each section separately</h2>
<p>Break the kitchen into rectangles: each run of cabinets, the island or peninsula, and any bar top. For each one, measure the length along the front edge and the depth from the wall to the front edge, in inches. Multiply length by depth, then divide by 144 to convert square inches to square feet. Add the sections together.</p>
<p>For example, a section 96 inches long and 25 inches deep is 2,400 square inches, or about 16.7 square feet.</p>
<h2>Do not forget the extras</h2>
<ul>
<li><strong>Islands and overhangs.</strong> Measure the full top, including any seating overhang.</li>
<li><strong>Corners.</strong> For L-shaped runs, measure each leg as its own rectangle so the corner is not counted twice.</li>
<li><strong>Waterfall sides.</strong> If the stone continues down the sides of an island, note the height of each side panel. These are priced and planned separately from the top.</li>
<li><strong>Backsplash.</strong> Note the length and the height you want, whether a short splash or a full-height wall.</li>
</ul>
<h2>Note what is cut out</h2>
<p>Write down the sink type (undermount, drop-in or farmhouse), the cooktop, and any faucet or soap dispenser holes. You do not need to subtract these from your square footage. They matter for fabrication, and we confirm them with your fixture specifications.</p>
<h2>Use the online estimator</h2>
<p>Our <a href="../countertop-cost-toronto.html#pricing">countertop cost estimator</a> has a measurement helper: enter each section in inches and it adds up the square footage for you, then shows a starting estimate for each collection. See <a href="../kitchen-countertops.html#pricing">kitchen countertop pricing</a> for how the collections compare.</p>
<h2>What happens next</h2>
<p>Your estimate is based on the layout you give us. Once your cabinets are installed, we measure on site and make an accurate template, so the stone fits what is actually there. Read <a href="how-countertop-templating-works.html">how countertop templating works</a>.</p>''')

art("replacing-countertops-without-replacing-cabinets", "Planning", "Replacing Countertops Without Replacing Cabinets",
    "Often yes. Here is what to check about your existing cabinets first, and what to expect when only the stone changes.",
    "Can you replace kitchen countertops without replacing the cabinets? What to check, what to expect and when new cabinetry makes sense.",
    '''<p>In many kitchens, yes. If your cabinets are sound and you like the layout, replacing only the countertops can change the look of the whole room. A few things are worth checking first.</p>
<h2>What to check before you decide</h2>
<ul>
<li><strong>Condition.</strong> The cabinet boxes should be solid, level and securely fastened. A heavier stone surface needs a sound base.</li>
<li><strong>Layout.</strong> If you are happy with where the sink, cooktop and appliances sit, the cabinets can usually stay. A new layout may mean new cabinetry.</li>
<li><strong>Style.</strong> Consider how your existing doors and finish will look beside the stone you are choosing. A sample in your own kitchen light helps.</li>
</ul>
<h2>What changes when only the stone is replaced</h2>
<p>The existing countertops are removed, the cabinets are measured on site, and a template is made so the new stone fits what is actually there. Sinks, faucets and cooktops are matched to the new cutouts. Because the cabinets stay in place, plan for how your sink and appliances will be disconnected and reconnected during the install.</p>
<h2>Backsplash and edges</h2>
<p>A new countertop is a good moment to reconsider the <a href="full-height-stone-backsplashes.html">backsplash</a> and the <a href="choosing-a-countertop-edge-profile.html">edge profile</a>, since they are planned together with the stone.</p>
<h2>When new cabinets make sense</h2>
<p>If the boxes are damaged, the layout does not work for you, or you want a different style, it may be worth coordinating <a href="../kitchen-cabinets.html">new cabinets</a> and countertops as one project. Read about <a href="matching-countertops-with-kitchen-cabinets.html">matching countertops with kitchen cabinets</a>.</p>
<p>Not sure which applies to you? Send us photos of your kitchen through the <a href="../index.html#quote">quote form</a>, or start with the <a href="../countertop-cost-toronto.html#pricing">online estimator</a>.</p>''')


art("condo-countertop-installation", "Planning", "Condo Countertop Installation: What to Plan First",
    "Installing stone in a condo or apartment is mostly about access and building rules. Here is what to ask your building and what to tell us up front.",
    "Condo countertop installation in Toronto and the GTA: what to ask building management about elevators, delivery windows and insurance, and what to tell your installer.",
    '''<p>Installing countertops in a condo or apartment is the same craft as in a house, with extra logistics. The stone has to travel from a truck to your unit, usually through shared spaces that have their own rules. A few questions asked early prevent delays later.</p>
<h2>Ask building management first</h2>
<p>Every building is different, so ask yours rather than assuming. These are the points that most often matter.</p>
<ul>
<li><strong>Elevator or loading dock booking.</strong> Many buildings require a booking for the service elevator or loading dock. Ask how far ahead to book, how long a booking lasts and whether a deposit is taken.</li>
<li><strong>Working hours.</strong> Buildings often limit the days and hours when contractors can work and make noise.</li>
<li><strong>Insurance and paperwork.</strong> Some buildings ask contractors for proof of insurance or a signed contractor form before work starts. Ask what yours requires, then tell us so we can prepare it.</li>
<li><strong>Parking and unloading.</strong> Ask where a work vehicle can stop and how close it can get to the entrance.</li>
<li><strong>Hallway and elevator protection.</strong> Some buildings expect floors and walls to be protected along the route.</li>
</ul>
<h2>Tell us about access when you ask for a quote</h2>
<p>Include your floor, whether there is a service elevator, and anything on the route from the entrance to your unit that could be tight: narrow hallways, sharp turns, stairs or low doorways. Countertop pieces are long and heavy and are carried on edge, so the path matters. Photos of the route help. If access is tight, tell us early so we can talk through the layout and seam options with you.</p>
<h2>How the work fits around the building</h2>
<ul>
<li><strong>Templating comes first.</strong> We measure on site once your cabinets are installed and make the stone to that template. Read <a href="how-countertop-templating-works.html">how countertop templating works</a>.</li>
<li><strong>Cutting happens before delivery.</strong> Because the stone is cut to your template before it arrives, most of the cutting happens off site rather than in your unit.</li>
<li><strong>Set the date last.</strong> Elevator and loading dock bookings can fill up, so confirm the booking with the building before you fix an installation date.</li>
<li><strong>Plumbing and appliances.</strong> Check whether your building requires a licensed tradesperson to disconnect and reconnect the sink, faucet or cooktop.</li>
</ul>
<h2>Choosing a material for a condo</h2>
<p>Any material can be installed in a condo. If you are replacing only the stone, read <a href="replacing-countertops-without-replacing-cabinets.html">replacing countertops without replacing cabinets</a>. If you are comparing materials, see <a href="granite-vs-quartz-countertops.html">granite vs quartz</a> and <a href="porcelain-vs-sintered-stone.html">porcelain vs sintered stone</a>.</p>
<h2>What to send us</h2>
<p>When you <a href="../index.html?type=Kitchen%20countertops#quote">request a quote</a>, mention that it is a condo, your floor and the building's rules, and attach photos of the kitchen and the route in. We can also arrange a complimentary in-home consultation to look at the space with you.</p>''')

# What each guide links onward to: service page, material page, estimator and a quote that carries the project type.
# (label, href from the site root). Guides link to each other through ARTICLE_SEE.
ARTICLE_NEXT = {
    "quartz-vs-quartzite": ("Kitchen countertops", [("Quartz countertops, fabricated and installed", "quartz-countertops.html"), ("Browse quartz slabs", "quartz-slabs.html"), ("Browse quartzite slabs", "quartzite-slabs.html"), ("Countertop cost estimator", "countertop-cost-toronto.html#pricing")]),
    "granite-vs-quartz-countertops": ("Kitchen countertops", [("Quartz countertops, fabricated and installed", "quartz-countertops.html"), ("Browse granite slabs", "granite-slabs.html"), ("Browse quartz slabs", "quartz-slabs.html"), ("Countertop cost estimator", "countertop-cost-toronto.html#pricing")]),
    "porcelain-vs-sintered-stone": ("Kitchen countertops", [("Browse porcelain slabs and tiles", "porcelain-slabs.html"), ("Browse sintered stone slabs", "sintered-stone-slabs.html"), ("Porcelain shower walls", "porcelain-shower-walls.html"), ("Kitchen countertops", "kitchen-countertops.html")]),
    "choosing-a-countertop-edge-profile": ("Kitchen countertops", [("See each edge profile drawn in cross-section", "edge-profiles.html"), ("Kitchen countertops", "kitchen-countertops.html"), ("Countertop cost estimator", "countertop-cost-toronto.html#pricing")]),
    "choosing-a-waterfall-kitchen-island": ("Waterfall island", [("Waterfall islands, fabricated and installed", "waterfall-islands.html"), ("Kitchen countertops", "kitchen-countertops.html"), ("Countertop cost estimator", "countertop-cost-toronto.html#pricing")]),
    "full-height-stone-backsplashes": ("Backsplash", [("Kitchen backsplashes, fabricated and installed", "kitchen-backsplashes.html"), ("Kitchen countertops", "kitchen-countertops.html"), ("Waterfall islands", "waterfall-islands.html")]),
    "matching-countertops-with-kitchen-cabinets": ("Cabinetry", [("Kitchen cabinets", "kitchen-cabinets.html"), ("Kitchen cabinet styles and colours", "kitchen-cabinet-styles.html"), ("Kitchen countertops", "kitchen-countertops.html")]),
    "how-countertop-templating-works": ("Kitchen countertops", [("Our process", "our-process.html"), ("Kitchen countertops", "kitchen-countertops.html"), ("Countertop cost estimator", "countertop-cost-toronto.html#pricing")]),
    "caring-for-natural-stone": ("Kitchen countertops", [("Browse marble slabs", "marble-slabs.html"), ("Browse granite slabs", "granite-slabs.html"), ("Browse quartzite slabs", "quartzite-slabs.html")]),
    "how-to-measure-kitchen-countertops": ("Kitchen countertops", [("Countertop cost estimator, with a measuring helper", "countertop-cost-toronto.html#pricing"), ("Kitchen countertops", "kitchen-countertops.html")]),
    "replacing-countertops-without-replacing-cabinets": ("Kitchen countertops", [("Kitchen countertops", "kitchen-countertops.html"), ("Kitchen cabinets", "kitchen-cabinets.html"), ("Countertop cost estimator", "countertop-cost-toronto.html#pricing")]),
    "condo-countertop-installation": ("Kitchen countertops", [("Kitchen countertops", "kitchen-countertops.html"), ("Quartz countertops", "quartz-countertops.html"), ("Countertop cost estimator", "countertop-cost-toronto.html#pricing"), ("Our process", "our-process.html")]),
}
ARTICLE_SEE = {
    "quartz-vs-quartzite": ["granite-vs-quartz-countertops", "caring-for-natural-stone", "porcelain-vs-sintered-stone"],
    "granite-vs-quartz-countertops": ["quartz-vs-quartzite", "caring-for-natural-stone", "matching-countertops-with-kitchen-cabinets"],
    "porcelain-vs-sintered-stone": ["quartz-vs-quartzite", "full-height-stone-backsplashes", "caring-for-natural-stone"],
    "choosing-a-countertop-edge-profile": ["choosing-a-waterfall-kitchen-island", "how-countertop-templating-works", "how-to-measure-kitchen-countertops"],
    "choosing-a-waterfall-kitchen-island": ["choosing-a-countertop-edge-profile", "full-height-stone-backsplashes", "how-countertop-templating-works"],
    "full-height-stone-backsplashes": ["choosing-a-waterfall-kitchen-island", "porcelain-vs-sintered-stone", "matching-countertops-with-kitchen-cabinets"],
    "matching-countertops-with-kitchen-cabinets": ["replacing-countertops-without-replacing-cabinets", "granite-vs-quartz-countertops", "full-height-stone-backsplashes"],
    "how-countertop-templating-works": ["how-to-measure-kitchen-countertops", "condo-countertop-installation", "replacing-countertops-without-replacing-cabinets"],
    "caring-for-natural-stone": ["quartz-vs-quartzite", "granite-vs-quartz-countertops", "porcelain-vs-sintered-stone"],
    "how-to-measure-kitchen-countertops": ["how-countertop-templating-works", "replacing-countertops-without-replacing-cabinets", "condo-countertop-installation"],
    "replacing-countertops-without-replacing-cabinets": ["how-to-measure-kitchen-countertops", "matching-countertops-with-kitchen-cabinets", "condo-countertop-installation"],
    "condo-countertop-installation": ["how-countertop-templating-works", "how-to-measure-kitchen-countertops", "replacing-countertops-without-replacing-cabinets"],
}


def build_journal():
    p_idx = ""
    cards = []
    for slug, cat, title, summary, desc, body in ARTICLES:
        cards.append(f'''            <a class="journal-card" href="journal/{slug}.html">
              <span class="cat">{cat}</span>
              <h2>{title.replace("&", "&amp;")}</h2>
              <p>{summary}</p>
              <span class="go">Read the article →</span>
            </a>''')
    idx_body = f'''        {breadcrumb(p_idx, [("Home", "index.html"), ("Company", None), ("The Stone Journal", None)])}
        <div class="section-header" data-animate="fade-up">
          <p class="eyebrow">The Stone Journal</p>
          <h1 class="catalogue-title">The Stone Journal</h1>
          <p class="page-lede">Practical guides on choosing, planning and caring for stone surfaces, written by the Stone Trend team in Toronto.</p>
        </div>
        <div class="journal-grid">
{chr(10).join(cards)}
        </div>
{cta_band(p_idx, "Have a question that is not covered here?", "Ask it in the quote form or call us. We are happy to talk through materials, edges, layouts and care.")}'''
    page("the-stone-journal.html",
         "The Stone Journal: Countertop and Stone Guides | Stone Trend",
         "Practical guides on quartz vs quartzite, granite vs quartz, edge profiles, waterfall islands, backsplashes, templating and stone care from Stone Trend in Toronto.",
         idx_body, p_idx, "journal", "journal")

    for i, (slug, cat, title, summary, desc, body) in enumerate(ARTICLES):
        p = "../"
        by_slug = {a[0]: a for a in ARTICLES}
        others = [by_slug[x] for x in ARTICLE_SEE.get(slug, []) if x in by_slug] or [a for a in ARTICLES if a[0] != slug][:3]
        more = "\n".join(f'            <li><a href="{o[0]}.html">{o[2].replace("&", "&amp;")}</a></li>' for o in others)
        qtype, nxt = ARTICLE_NEXT.get(slug, ("Kitchen countertops", [("Kitchen countertops", "kitchen-countertops.html")]))
        nxt_html = "\n".join(f'            <li><a href="{p}{h}">{l}</a></li>' for l, h in nxt)
        t = title.replace("&", "&amp;")
        a_body = f'''        {breadcrumb(p, [("Home", "index.html"), ("The Stone Journal", "the-stone-journal.html"), (t, None)])}
        <article class="article">
          <header class="section-header">
            <p class="eyebrow">{cat}</p>
            <h1 class="catalogue-title">{t}</h1>
            <p class="page-lede">{summary}</p>
          </header>
          {body}
          <h2>Plan your project</h2>
          <ul class="related-list">
{nxt_html}
            <li><a href="{quote_url(p, qtype)}">Request a quote</a></li>
          </ul>
          <h2>Keep reading</h2>
          <ul class="related-list">
{more}
            <li><a href="../the-stone-journal.html">All articles in The Stone Journal</a></li>
          </ul>
        </article>
{cta_band(p, "Planning a project?", "Send us your layout or a photo of the room and we will help you choose the right stone and prepare a quote.", qtype)}'''
        ex = (f'\n  <meta name="st:article" content="{PUBLISHED}" />')
        page(f"journal/{slug}.html", f"{t} | Stone Trend", desc.replace("&", "&amp;"), a_body, p,
             f"journal-{slug}", "article", extra_head=ex)


def build_board():
    p = ""
    body = f'''        {breadcrumb(p, [("Home", "index.html"), ("My Material Board", None)])}
        <div class="section-header" data-animate="fade-up">
          <p class="eyebrow">My Material Board</p>
          <h1 class="catalogue-title">My Material Board</h1>
          <p class="page-lede">Save the slabs you like, compare them side by side, share the board with someone, or send the whole selection with your quote request. Your board stays in this browser. No account needed.</p>
        </div>
        <div id="board-root"><noscript><p>My Material Board needs JavaScript. You can still <a href="materials.html">browse all materials</a> and <a href="index.html#quote">request a quote</a>.</p></noscript></div>'''
    return page("my-board.html", "My Material Board | Stone Trend",
                "Save favourite slabs, compare specifications and send your selection to Stone Trend with a quote request.",
                body, p, "my-board", "tool", extra_scripts='\n  <script src="js/my-board.js" defer></script>')


# ---------------------------------------------------------------------------------------------------------------------
# CABINET CATALOGUE: kitchen-cabinet-styles.html + cabinets/<slug>.html (data in cabinet_data.py)
# ---------------------------------------------------------------------------------------------------------------------
def _load_cab_data():
    spec = importlib.util.spec_from_file_location("cabinet_data", pathlib.Path(__file__).with_name("cabinet_data.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


CAB = _load_cab_data()
CABS = CAB.CABINETS
DNAME = {
    "kingston-white-raised-panel-cabinets": "Raised Panel", "newmarket-cream-cathedral-arch-cabinets": "Cathedral Arch",
    "beausoleil-fog-grey-beadboard-cabinets": "Beadboard", "bancroft-cherry-raised-panel-cabinets": "Raised Panel",
    "bracebridge-honey-oak-flat-panel-cabinets": "Flat Panel",
}
DISP = {"Slim shaker": "Slim Shaker", "Glass-front": "Glass-Front"}
TITLE_COL = {"aurora-warm-white-and-oak-two-tone-slim-shaker-cabinets": "Warm White and Oak"}
CAB_BASE = "kitchen-cabinet-styles.html"


def cab_dname(c):
    if c["door"] == "Traditional":
        return DNAME[c["slug"]]
    if c["door"] == "Inset":
        return "Inset Beaded" if "beaded" in c["slug"] else "Inset"
    return DISP.get(c["door"], c["door"])


def cab_short_col(c):
    return c["col"].split(" with ")[0]


def cab_h1(c):
    d, n = cab_dname(c), c["noun"]
    skip = c["door"] in ("Glass-front", "Fluted") or d.lower() in n.lower()
    return f"{c['name']} {cab_short_col(c)} {'' if skip else d + ' '}{n}"


def cab_title(c):
    t = cab_h1(c) + " | Stone Trend"
    if len(t) > 64:
        d, n = cab_dname(c), c["noun"].replace("Kitchen Cabinets", "Cabinets")
        skip = c["door"] in ("Glass-front", "Fluted") or d.lower() in n.lower()
        t = f"{c['name']} {TITLE_COL.get(c['slug'], cab_short_col(c))} {'' if skip else d + ' '}{n} | Stone Trend"
    return t


def cab_alt(c):
    hw = c["hw"].lower()
    if hw.startswith("none"):
        extra = "no visible handles"
    elif "handleless" in hw:
        extra = "handleless finger-groove fronts"
    else:
        extra = hw
    return f"{cab_h1(c)} with {extra}, digital render"


def cab_card(p, c, eager=False, wrap=True, data=True):
    d = cab_dname(c)
    attrs = f' data-door="{c["door"]}" data-fin="{c["fin"]}" data-fam="{c["fam"]}"' if data else ""
    inner = (f'<a class="cab-card" href="{p}cabinets/{c["slug"]}.html">'
             f'{img(p, "images/cabinets/" + c["slug"] + "-sm.webp", cab_alt(c), 440, 550, lazy=not eager)}'
             f'<span class="cab-meta"><span class="cab-kicker">{d} &middot; {c["fin"]}</span>'
             f'<h3>{c["name"]}</h3><span class="cab-colour">{c["col"]}</span>'
             f'<span class="cab-view">View style</span></span></a>')
    return f"<li{attrs}>{inner}</li>" if wrap else inner


def cab_quote(p, c):
    prod = f"{c['name']} {cab_short_col(c)} {cab_dname(c)}"
    return f"{p}index.html?type=Cabinetry&amp;product={urllib.parse.quote(prod)}#quote"


def cab_related(c, n=4):
    others = [x for x in CABS if x["slug"] != c["slug"]]
    i = CABS.index(c)
    same_door = [x for x in others if x["door"] == c["door"]]
    same_fam = [x for x in others if x["fam"] == c["fam"] and x not in same_door]
    start = i % max(len(same_door), 1)
    ordered = same_door[start:] + same_door[:start]
    sf = same_fam[i % max(len(same_fam), 1):] + same_fam[:i % max(len(same_fam), 1)] if same_fam else []
    pool = ordered[:2] + sf[:1] + ordered[2:] + sf[1:] + others
    out = []
    for x in pool:
        if x not in out and x["slug"] != c["slug"]:
            out.append(x)
        if len(out) == n:
            break
    return out


ROOM_LINK = {"Kitchen": ("kitchen countertops", "kitchen-countertops.html"), "Kitchen island": ("waterfall islands", "waterfall-islands.html"),
             "Bathroom vanity": ("bathroom vanity countertops", "bathroom-vanities.html"), "Pantry": ("kitchen countertops", "kitchen-countertops.html"),
             "Laundry room": ("kitchen countertops", "kitchen-countertops.html")}


def build_cabinet_page(c):
    p = "../"
    h1 = cab_h1(c)
    stone_key = c["r"].get("stone") or c["r"].get("counter") or "white_grey"
    phr, links = CAB.STONE_TEXT[stone_key]
    rl_label, rl_href = ROOM_LINK[c["room"]]
    link_html = " and ".join(f'<a href="{p}{href}">{label.lower()}</a>' for label, href in links)
    desc = f'{c["hook"]} Stone Trend, Toronto.'
    spec = [("Door style", cab_dname(c)), ("Finish", c["fin"]), ("Colour", c["col"]), ("Hardware shown", c["hw"]),
            ("Suited to", c["room"]), ("Stone shown", phr[0].upper() + phr[1:])]
    spec_html = "\n".join(f'            <li><span class="k">{k}</span><span class="v">{v}</span></li>' for k, v in spec)
    rel = "\n              ".join(cab_card(p, x, wrap=True, data=False) for x in cab_related(c))
    bc = breadcrumb(p, [("Home", "index.html"), ("Kitchen cabinet styles", CAB_BASE), (c["name"], None)])
    band = cta_band(p, f"Thinking about {c['name']}?", "Tell us about your room and we will confirm the style, colour and finish for your space. A photo or a rough idea is enough to start.", "Cabinetry", "Request a quote")
    back_top = f'<p class="cab-back-row"><a class="cab-back" href="{p}{CAB_BASE}" data-cab-back><span aria-hidden="true">&larr;</span> All cabinet styles</a></p>'
    back_float = f'<a class="cab-back cab-back--float" href="{p}{CAB_BASE}" data-cab-back aria-label="Back to all cabinet styles"><span aria-hidden="true">&larr;</span> Cabinet styles</a>'
    body = f'''        {bc}
        {back_top}
        {back_float}
        <div class="cab-hero">
          <figure class="cab-figure">
            {img(p, "images/cabinets/" + c["slug"] + ".webp", cab_alt(c), 900, 1125, lazy=False)}
            <figcaption>Digital render. Colours look a little different on every screen.</figcaption>
          </figure>
          <div class="cab-body">
            <p class="eyebrow">{cab_dname(c)} &middot; {c["fin"]}</p>
            <h1 class="catalogue-title">{h1}</h1>
            <p class="page-lede">{c["lede"]}</p>
            <ul class="cab-spec">
{spec_html}
            </ul>
            <div class="btn-row">
              <a href="{cab_quote(p, c)}" class="btn btn-cta" rel="nofollow">Ask about {c["name"]}</a>
              <a href="tel:+1-905-512-5163" class="btn btn-ghost-dark">Call +1 (905) 512-5163</a>
            </div>
          </div>
        </div>

        <div class="material-guide service-guide cab-body">
          <h2>What you are looking at</h2>
          <p>{c["look"]}</p>
          <h2>Where this style works</h2>
          <p>{c["fit"]}</p>
          <h2>Stone that goes with it</h2>
          <p>The render shows {phr} with this cabinet. You can browse {link_html}, or read about our <a href="{p}{rl_href}">{rl_label}</a>. Tell us which cabinet you like when you ask for a quote, and we will talk through stone options with you.</p>
          <h2>About this picture</h2>
          <p class="note-small">This is a digital render made to show the door style, colour and hardware. It is not a photo of a finished kitchen, and colours never match exactly from one screen to another. Your final door style, material, finish and sizes are confirmed with you during your consultation. See the full range on our <a href="{p}{CAB_BASE}">kitchen cabinet styles and colours</a> page.</p>

          <h2>More cabinet styles</h2>
          <ul class="cab-grid" role="list">
              {rel}
          </ul>
{band}
        </div>'''
    return page(f"cabinets/{c['slug']}.html", cab_title(c), desc, body, p, "cabinet-" + c["slug"], "cabinet-style", extra_scripts=CAB_BACK_JS)


CAB_BACK_JS = """
  <script>
  (function(){
    // Coming from the catalogue: go back in history so the list keeps its place.
    // Anywhere else (search result, shared link, another cabinet): plain link to the catalogue.
    try{
      var r=document.referrer?new URL(document.referrer):null;
      if(r&&r.origin===location.origin&&/\/kitchen-cabinet-styles(\.html)?$/.test(r.pathname)&&history.length>1){
        [].slice.call(document.querySelectorAll('[data-cab-back]')).forEach(function(a){
          a.addEventListener('click',function(e){e.preventDefault();history.back();});
        });
      }
    }catch(e){}
    // Floating back button: show it once the one at the top has scrolled out of view.
    try{
      var top=document.querySelector('.cab-back-row'),fl=document.querySelector('.cab-back--float');
      if(top&&fl&&'IntersectionObserver' in window){
        new IntersectionObserver(function(en){fl.classList.toggle('is-on',!en[0].isIntersecting);},{rootMargin:'-60px 0px 0px 0px'}).observe(top);
      }else if(fl){fl.classList.add('is-on');}
    }catch(e){}
  })();
  </script>"""


def build_cabinet_catalogue():
    p = ""
    n = len(CABS)
    cards = "\n          ".join(cab_card(p, c, eager=(i < 4)) for i, c in enumerate(CABS))
    band = cta_band(p, "Found a style you like?", "Send us the name of the cabinet, a photo of your room or a rough idea. We will talk through colours, finishes and stone with you.", "Cabinetry", "Request a cabinetry consultation")
    bc = breadcrumb(p, [("Home", "index.html"), ("Kitchen cabinet styles", None)])
    body = f'''        {bc}
        <div class="section-header" data-animate="fade-up">
          <p class="eyebrow">Cabinet styles and colours</p>
          <h1 class="catalogue-title">Kitchen Cabinet Styles and Colours</h1>
          <p class="page-lede">{n} cabinet styles to look through before you talk to us: shaker and slim shaker, flat slab, fluted, inset and glass-front doors, in whites, greys, blues, greens, blacks and real wood tones. Pick the ones you like and we will work out what suits your kitchen. We are in Toronto and serve Toronto and the GTA.</p>
        </div>
        <p class="note-small">These are digital renders to show style, colour and hardware, not photos of finished kitchens. Final styles, materials and finishes are confirmed with you during your consultation.</p>

        <ul class="cab-grid" id="cab-grid" role="list">
          {cards}
        </ul>

        <div class="material-guide service-guide cab-body">
          <h2>Shaker, slab or fluted: how the door styles differ</h2>
          <div class="cab-guide-grid">
            <div class="info-card"><h3>Shaker and slim shaker</h3><p>A flat frame around a recessed centre panel. Standard shaker has a wider frame and suits traditional and transitional kitchens. Slim shaker keeps the same idea with a narrower frame, so the doors look cleaner.</p></div>
            <div class="info-card"><h3>Slab</h3><p>A single flat panel with no frame. Slab doors suit modern kitchens and show off wood grain well. They are often paired with bar pulls, edge pulls or a finger groove instead of handles.</p></div>
            <div class="info-card"><h3>Fluted and reeded</h3><p>Vertical rounded ridges across the door. Popular on islands, pantries and bathroom vanities, where one textured piece stands out against plainer cabinets around it.</p></div>
            <div class="info-card"><h3>Inset</h3><p>The door sits inside the cabinet frame instead of covering it. It is more detailed and has a furniture look that suits older homes.</p></div>
            <div class="info-card"><h3>Glass-front</h3><p>Wall cabinets with glass doors, either clear or reeded. Good for showing dishes or breaking up a long run of solid doors.</p></div>
            <div class="info-card"><h3>Traditional doors</h3><p>Raised panel, cathedral arch, beadboard and flat panel doors. These carry more detail and suit classic and cottage kitchens.</p></div>
          </div>

          <h2>Painted, natural wood or two-tone</h2>
          <p>Painted cabinets give you the widest colour choice, from white and greige to navy, green and black. Natural wood, such as white oak, walnut or ash, shows its grain and brings warmth. Two-tone kitchens mix two finishes, most often a darker colour or wood on the base and a lighter colour on the wall cabinets, which keeps the room bright while still adding colour.</p>

          <h2>Colours and woods that are popular right now</h2>
          <p>Warm white, greige and dove grey remain the safe neutrals. Navy, sage and forest green keep coming up in kitchen design this year, and natural wood, especially white oak and walnut, is back in a big way. Fluted fronts and slim shaker doors are the details most often paired with them.</p>

          <h2>Choosing cabinets and stone together</h2>
          <p>Cabinet colour changes how a stone slab reads, and the reverse is also true. If you are choosing a counter at the same time, look through our <a href="quartz-slabs.html">quartz</a>, <a href="quartzite-slabs.html">quartzite</a>, <a href="marble-slabs.html">marble</a>, <a href="granite-slabs.html">granite</a> and <a href="porcelain-slabs.html">porcelain</a> slabs, or read about <a href="kitchen-countertops.html">kitchen countertops</a>, <a href="waterfall-islands.html">waterfall islands</a> and <a href="bathroom-vanities.html">bathroom vanity countertops</a>. The steps for a cabinetry consultation are further down this page.</p>

          <h2>Why plan cabinets and countertops together</h2>
          <p>Cabinets and countertops are the two largest surfaces in a kitchen, and people notice them together. Choosing them at the same time means colour, veining and hardware work as one design, instead of being matched afterwards. If you are looking for kitchen cabinets and countertops in Toronto or the GTA, this is the order we suggest.</p>
          <div class="cab-guide-grid cab-guide-grid--four">
            <div class="info-card"><h3>Colour and tone</h3><p>A white, grey, navy, green or wood-grain cabinet changes how a slab reads. Seeing the finish and the stone side by side avoids surprises.</p></div>
            <div class="info-card"><h3>Veining and pattern</h3><p>A boldly veined slab usually looks calmer over simple doors, while a quiet slab can carry a richer cabinet finish.</p></div>
            <div class="info-card"><h3>Hardware and fixtures</h3><p>Pulls, handles, faucets and sinks complete the picture. Settling the metal tones early keeps the whole kitchen consistent.</p></div>
            <div class="info-card"><h3>Layout and storage</h3><p>Islands, peninsulas and appliance runs affect both the cabinet layout and the stone. Planning them together avoids awkward seams and cutouts.</p></div>
          </div>

          <h2>How a cabinetry consultation works</h2>
          <ol class="service-steps">
            <li><strong>Tell us about the room.</strong> Send a photo, a drawing or a rough idea through the quote form and choose Cabinetry as the project type.</li>
            <li><strong>Choose finishes and stone together.</strong> We compare cabinet finishes and slabs side by side so the combination works as one kitchen.</li>
            <li><strong>Measure.</strong> We review your layout and send a proposal. Your countertops are templated on site once the cabinets are in place, so the stone fits the finished run exactly.</li>
            <li><strong>Install.</strong> We deliver and install the stone, then review the finished work with you. The full workflow is on our <a href="our-process.html">process page</a>.</li>
          </ol>
          <p>Want to see stone and cabinets together in finished kitchens? Open the <a href="gallery.html?cat=cabinets">cabinets photos in our project gallery</a>.</p>

          <h2>Questions about these cabinets</h2>
          <div class="faq-lite">
            <details><summary>Are these photos of real kitchens?</summary><p>No. They are digital renders made to show door style, colour and hardware. Colours on screen are approximate, and your final choice is confirmed with you during your consultation.</p></details>
            <details><summary>Can cabinets and countertops be coordinated?</summary><p>That is the idea. Picking cabinet finishes and stone together means colours, hardware and veining work as one kitchen.</p></details>
            <details><summary>When are the countertops measured?</summary><p>Final measurements are taken on site when we template your space, once the cabinets are installed and before the stone is fabricated.</p></details>
            <details><summary>Can I get a style or colour that is not shown?</summary><p>These {n} are a starting point. Tell us what you have in mind through the quote form and we will confirm what is available for your kitchen.</p></details>
            <details><summary>Do you do cabinets for bathrooms, pantries and laundry rooms?</summary><p>The collection includes vanity, pantry and laundry room styles. Choose Cabinetry in the quote form and tell us which room you are planning.</p></details>
            <details><summary>How much do kitchen cabinets cost?</summary><p>Every kitchen is different, so we quote each project individually. We review your layout and send a proposal.</p></details>
            <details><summary>Where do you work, and can I see slabs in person?</summary><p>We serve Toronto, Scarborough, the rest of the GTA and communities across Ontario. See <a href="areas-we-service.html">areas we service</a>. Private showroom viewings and complimentary in-home consultations are arranged by appointment, and the showroom location is shared when you book. <a href="index.html?details=Request%20type%3A%20Private%20showroom%20viewing%0A#quote">Book a private viewing</a>.</p></details>
          </div>
{band}
        </div>'''
    return page(CAB_BASE,
                "Kitchen Cabinet Styles and Colours in Toronto | Stone Trend",
                f"Browse {n} kitchen cabinet styles in shaker, slab, fluted and glass-front doors, from white and navy to white oak and walnut. Stone Trend, Toronto.",
                body, p, "cabinet-styles", "cabinet-catalogue")


def build_cabinets():
    for c in CABS:
        build_cabinet_page(c)
    build_cabinet_catalogue()


def main():
    build_board()
    build_cabinets()
    build_process()
    build_edges()
    build_waterfall()
    build_quartz_service()
    build_cost_page()
    build_outdoor()
    build_slab_fabrication()
    build_cabinet_service()
    build_services()
    build_journal()
    print("built: cabinetry, %d cabinet pages + catalogue, our-process, edge-profiles, waterfall-islands, quartz-countertops, countertop-cost-toronto, outdoor-kitchens, the-stone-journal, %d articles" % (len(CABS), len(ARTICLES)))


if __name__ == "__main__":
    main()
