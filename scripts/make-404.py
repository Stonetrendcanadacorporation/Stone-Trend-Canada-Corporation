#!/usr/bin/env python3
"""
Makes 404.html, the page Vercel shows for an address that does not exist (it still answers with status 404). Built from the
header and footer of the refund policy page, with every link made absolute because it can appear at any address.
Usage: python3 -I scripts/make-404.py
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
t = (ROOT / "refund-policy.html").read_text(encoding="utf-8")
MAIN = '''<main id="main" tabindex="-1">
    <section class="section section-dark">
      <div class="container" style="max-width: 720px;">
        <div class="section-header">
          <p class="eyebrow">Page not found</p>
          <h1 class="catalogue-title">We can't find that page</h1>
          <p>The link may be old, or the address may have a typo. Try one of these instead.</p>
        </div>
        <div class="prose prose--policy">
          <ul>
            <li><a href="/materials.html">All materials</a>: quartz, granite, marble, quartzite, porcelain and more</li>
            <li><a href="/kitchen-countertops.html">Kitchen countertops</a></li>
            <li><a href="/kitchen-cabinets.html">Kitchen cabinets</a></li>
            <li><a href="/sinks.html">Sinks</a></li>
            <li><a href="/gallery.html">Project gallery</a></li>
          </ul>
          <p>Looking for a certain slab? Call us at <a href="tel:+1-905-512-5163">905-512-5163</a> or <a href="/#quote">request a quote</a>.</p>
        </div>
      </div>
    </section>
  </main>'''
t, a = re.subn(r"<title>.*?</title>\s*<meta name=\"description\".*?/?>", '<title>Page not found | Stone Trend</title>\n  <meta name="robots" content="noindex" />', t, count=1, flags=re.S)
t, b = re.subn(r'  <link rel="canonical".*?(?=  <link rel="icon")', "", t, count=1, flags=re.S)
t, c = re.subn(r"<main\b.*?</main>", lambda m: MAIN, t, count=1, flags=re.S)
t = re.sub(r'<script type="application/ld\+json">.*?</script>\s*', "", t, flags=re.S)
t = re.sub(r'\b(href|src)="(?![a-z]+:|/|#)([^"]+)"', r'\1="/\2"', t)
assert (a, b, c) == (1, 1, 1), (a, b, c)
(ROOT / "404.html").write_text(t, encoding="utf-8")
print("404.html made")
