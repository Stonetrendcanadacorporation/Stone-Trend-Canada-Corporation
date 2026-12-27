#!/usr/bin/env python3
"""
Shared site shell (header navigation, footer, page wrapper) for the redesigned Stone Trend pages.

Used by:
  scripts/apply-redesign.py   - applies the shell to every existing inner page
  scripts/build-new-pages.py  - builds the new pages (cabinetry, process, edge profiles, journal ...)

Every function takes `p`, the relative path prefix back to the site root ("" for root pages, "../" for one level down).
"""

NAV_GROUPS = [
    ("Materials", [
        ("All Materials", "materials.html"), ("Quartz", "quartz-slabs.html"), ("Quartzite", "quartzite-slabs.html"),
        ("Marble", "marble-slabs.html"), ("Granite", "granite-slabs.html"), ("Porcelain Slabs", "porcelain-slabs.html"),
        ("Sintered Stone", "sintered-stone-slabs.html"),
        ("Natural Stone", "natural-stone-slabs.html"), ("Onyx &amp; Gemstone", "onyx-gemstone-slabs.html"),
        ("Travertine", "travertine-slabs.html"), ("Sinks &amp; Accessories", "sinks.html")]),
    ("Services", [
        ("Kitchen Countertops", "kitchen-countertops.html"), ("Quartz Countertops", "quartz-countertops.html"),
        ("Countertop Cost Estimator", "countertop-cost-toronto.html"), ("Waterfall Islands", "waterfall-islands.html"),
        ("Kitchen Cabinets", "kitchen-cabinets.html"), ("Bathroom Vanities", "bathroom-vanities.html"), ("Kitchen Backsplashes", "kitchen-backsplashes.html"),
        ("Porcelain Shower Walls", "porcelain-shower-walls.html"), ("Fireplace Surrounds", "fireplace-surrounds.html"),
        ("Feature Walls &amp; Cladding", "feature-walls.html"), ("Tile Flooring", "tile-flooring.html"),
        ("Outdoor Kitchens", "outdoor-kitchens.html"), ("All Services", "our-services.html")]),
    ("Cabinets", [
        ("All Cabinet Styles", "kitchen-cabinet-styles.html")]),
    ("Cost Calculator", "countertop-cost-toronto.html"),
    ("Projects", [
        ("Project Gallery", "gallery.html"), ("Residential Projects", "gallery.html"),
        ("Commercial Projects", "index.html#commercial")]),
    ("Company", [
        ("About Stone Trend", "index.html#about"), ("Our Process", "our-process.html"),
        ("Areas We Service", "areas-we-service.html"), ("Frequently Asked Questions", "index.html#faq"),
        ("Educational Resources", "the-stone-journal.html"), ("Contact", "index.html#contact")]),
    ("Commercial", [
        ("Commercial Division", "index.html#commercial"), ("Commercial Tenders", "commercial-tenders.html"),
        ("Why Builders Work With Us", "why-builders-work-with-us.html"),
        ("Become a Partner", "partner-apply.html")]),
]

FOOT_COLS = [
    ("Materials", [
        ("Quartz", "quartz-slabs.html"), ("Granite", "granite-slabs.html"), ("Marble", "marble-slabs.html"),
        ("Quartzite", "quartzite-slabs.html"), ("Porcelain", "porcelain-slabs.html"),
        ("Sintered Stone", "sintered-stone-slabs.html"),
        ("Natural Stone", "natural-stone-slabs.html"), ("Onyx &amp; Gemstone", "onyx-gemstone-slabs.html"),
        ("Travertine", "travertine-slabs.html"), ("Sinks", "sinks.html"), ("All Materials", "materials.html")]),
    ("Residential Services", [
        ("Kitchen Countertops", "kitchen-countertops.html"), ("Quartz Countertops", "quartz-countertops.html"),
        ("Countertop Cost Estimator", "countertop-cost-toronto.html"), ("Waterfall Islands", "waterfall-islands.html"),
        ("Bathroom Vanities", "bathroom-vanities.html"), ("Kitchen Backsplashes", "kitchen-backsplashes.html"),
        ("Porcelain Shower Walls", "porcelain-shower-walls.html"), ("Fireplaces", "fireplace-surrounds.html"),
        ("Feature Walls &amp; Cladding", "feature-walls.html"), ("Tile Flooring", "tile-flooring.html"),
        ("Outdoor Kitchens", "outdoor-kitchens.html"), ("Kitchen Cabinets", "kitchen-cabinets.html"),
        ("All Services", "our-services.html")]),
    ("Company", [
        ("About Stone Trend", "index.html#about"), ("Our Process", "our-process.html"),
        ("Edge Profile Guide", "edge-profiles.html"), ("The Stone Journal", "the-stone-journal.html"),
        ("My Material Board", "my-board.html"),
        ("Project Gallery", "gallery.html"), ("Commercial Division", "index.html#commercial"),
        ("Commercial Tenders", "commercial-tenders.html"),
        ("Contact Us", "index.html#contact")]),
]

LOGO_SVG = ('<svg class="logo-svg logo-svg--nav" viewBox="0 0 160 160" aria-hidden="true" focusable="false">\n'
            '          <g class="logo-lines">\n'
            '            <path class="logo-path"\n'
            '              d="M22 118 V68 L56 86 V118 Z M56 118 V58 L90 72 V118 Z M90 118 V46 L138 78 V118 Z M56 86 L106 62" />\n'
            '          </g>\n'
            '        </svg>')


def nav_html(p):
    out = ['<nav class="main-nav">', "        <ul>"]
    for title, items in NAV_GROUPS:
        if isinstance(items, str):  # a plain top-level link, no dropdown
            label = ('<span><span class="nc-pre">Cost </span>' + title[5:] + '</span>') if title.startswith("Cost ") else title
            out.append(f'          <li class="nav-calc"><a href="{p}{items}">{label}</a></li>')
            continue
        out.append('          <li class="has-dropdown">')
        out.append(f"            <button>{title}</button>")
        out.append('            <div class="dropdown">')
        for label, href in items:
            out.append(f'              <a href="{p}{href}">{label}</a>')
        out.append("            </div>")
        out.append("          </li>")
    out.append("        </ul>")
    out.append("      </nav>")
    return "\n".join(out)


def footer_directory_html(p):
    out = ['<nav class="footer-directory" aria-label="Site directory">']
    for title, items in FOOT_COLS:
        out.append('        <div class="footer-col">')
        out.append(f'          <h2 class="footer-heading">{title}</h2>')
        out.append('          <ul class="footer-list">')
        for label, href in items:
            out.append(f'            <li><a href="{p}{href}">{label}</a></li>')
        out.append("          </ul>")
        out.append("        </div>")
    out.append('        <div class="footer-col footer-col--area">')
    out.append('          <h2 class="footer-heading">Service Area</h2>')
    out.append("          <p>Residential and commercial stone fabrication and installation across Toronto, Scarborough, the GTA and Ontario.</p>")
    out.append(f'          <a href="{p}areas-we-service.html" class="footer-area-link">Areas we service</a>')
    out.append('          <address class="footer-address">')
    out.append("            Stone Trend Canada Corporation<br>")
    out.append("            Unit 3, 795 Middlefield Rd<br>")
    out.append("            Scarborough, ON M1V 2T9<br>")
    out.append('            <span class="footer-appt">Showroom visits are by appointment only. Please contact us in advance to book your visit.</span>')
    out.append('            <a href="tel:+1-905-512-5163">+1 (905) 512-5163</a><br>')
    out.append('            <a href="mailto:info@stonetrendcanada.com">info@stonetrendcanada.com</a>')
    out.append("          </address>")
    out.append("        </div>")
    out.append("      </nav>")
    return "\n".join(out)


def footer_links_html(p):
    return ('<div class="footer-links">\n'
            f'          <a href="{p}index.html#quote">Start a project</a>\n'
            f'          <a href="{p}privacy-policy.html">Privacy policy</a>\n'
            f'          <a href="{p}terms-and-conditions.html">Terms &amp; conditions</a>\n'
            f'          <a href="{p}refund-policy.html">Refund policy</a>\n'
            f'          <a href="{p}cookie-policy.html">Cookie policy</a>\n'
            '          <button type="button" data-cookie-settings>Cookie settings</button>\n'
            '          <a href="https://www.instagram.com/stonetrendcanada/" rel="me noopener" target="_blank">Instagram</a>\n'
            '          <a href="https://www.tiktok.com/@stonetrendcorp" rel="me noopener" target="_blank">TikTok</a>\n'
            "        </div>")


def header_html(p, light=False):
    cls = "site-header site-header--light" if light else "site-header"
    return f'''<header class="{cls}">
    <div class="container header-inner">
      <a href="{p}index.html" class="brand">
        {LOGO_SVG}
        <span class="brand-text">STONE TREND<small>CANADA</small></span>
      </a>

      <button class="nav-toggle" aria-label="Toggle navigation">
        <span></span>
        <span></span>
      </button>

      <!-- st-nav -->{nav_html(p)}

      <div style="display:flex; align-items:center; gap:10px;">
        <a href="{p}index.html#quote" class="btn btn-cta btn-small">Get a Quote</a>
      </div>
    </div>
  </header>'''


PHONE_TEL = "tel:+1-905-512-5163"


def mbar_html(p):
    """Phone-only action bar: call, quote, materials. Plain links, so it works before any script, 3D model or animation loads."""
    return (f'<!-- st-mbar --><div class="mbar" role="navigation" aria-label="Quick actions">'
            f'<a class="mb-call" href="{PHONE_TEL}">Call</a>'
            f'<a class="mb-quote" href="{p}index.html#quote">Get a Quote</a>'
            f'<a class="mb-mat" href="{p}materials.html">Materials</a></div>')


def track_script(p):
    return f'<script src="{p}js/track.js" defer></script>'


def footer_html(p):
    return f'''<footer class="site-footer">
    <div class="container">
      {footer_directory_html(p)}
      <div class="footer-inner">
        <div>
          <p class="footer-brand">Stone Trend</p>
          <p class="footer-legal">
            &copy; <span id="year"></span> Stone Trend Canada Corporation. All rights reserved.
          </p>
        </div>
        {footer_links_html(p)}
      </div>
    </div>
  </footer>
  {mbar_html(p)}'''
