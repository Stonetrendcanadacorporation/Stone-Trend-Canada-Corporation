#!/usr/bin/env python3
"""
Idempotent launch-prep step (run after build-new-pages and build-city-pages):

  1. Adds the shared "Getting your quote" block (what we handle, how to prepare, complimentary in-home consultation, showroom by
     appointment, slabs from other suppliers) to the main service pages. The block is defined once in build-new-pages.py (QP / quote_prep_block).
  2. Points quartz-slabs.html at its own job (browse the collection) and links it to the new quartz-countertops.html service page.
  3. Links the countertop cost estimator from the material collection pages and from the kitchen countertops pricing section.

Usage: python3 -I scripts/add-service-quote-prep.py
"""
import importlib.util
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("bnp", ROOT / "scripts" / "build-new-pages.py")
bnp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bnp)

BLOCK_RE = re.compile(re.escape(bnp.QP_MARK) + r".*?</section>\s*", re.S)
changed = []


def write(path, text, label):
    old = path.read_text(encoding="utf-8")
    if text != old:
        path.write_text(text, encoding="utf-8")
        changed.append(f"{path.name}: {label}")


# ---- 1. quote-prep block on the service pages ------------------------------------------------------------------------------
for key in ("waterfall-islands", "kitchen-backsplashes", "bathroom-vanities", "porcelain-shower-walls", "kitchen-cabinets"):
    f = ROOT / f"{key}.html"
    s = f.read_text(encoding="utf-8")
    s = BLOCK_RE.sub("", s)
    block = bnp.quote_prep_block("", key)
    anchor = '<div class="cta-band">'
    if s.count(anchor) == 1:                       # generated pages: the block sits just above the call-to-action band
        s = s.replace(anchor, block + "\n          " + anchor, 1)
    else:                                          # hand-written pages: just above the closing "Ready to ...?" heading
        end = s.find("<!-- st-related -->")
        if end < 0:
            end = s.find("</main>")
        pos = s.rfind("<h2", 0, end)
        if pos < 0 or "cta-band" in s:
            raise SystemExit(f"{f.name}: could not find where to place the quote-prep block")
        s = s[:pos] + block + "\n          " + s[pos:]
    write(f, s, "quote-prep block")

# ---- 2. quartz-slabs.html = browse the collection; quartz-countertops.html = the fabricated and installed service ------------
f = ROOT / "quartz-slabs.html"
s = f.read_text(encoding="utf-8")
s = re.sub(r"<title>[^<]*</title>", "<title>Quartz Slabs: Browse Colours &amp; Collections | Stone Trend</title>", s, count=1)
s = re.sub(r'(<meta name="description" content=")[^"]*(")',
           r"\1Browse quartz slabs by colour, collection and thickness, save favourites to your board and request a quote. Fabricated and installed across Toronto and the GTA.\2", s, count=1)
s = s.replace('<h1 class="catalogue-title">Quartz Countertops in Toronto and the GTA</h1>',
              '<h1 class="catalogue-title">Quartz Slabs: Browse Colours and Collections</h1>')
s = s.replace("we template on site once your cabinets are in, fabricate the countertop",
              "we template on site once your cabinets are in, fabricate the countertop", 1)
s = s.replace("takes your <strong>quartz countertops</strong> from there:",
              'takes your <a href="quartz-countertops.html"><strong>quartz countertops</strong></a> from there:')
s = s.replace('see <a href="kitchen-countertops.html#pricing">countertop pricing and the cost estimator</a>',
              'see <a href="countertop-cost-toronto.html#pricing">countertop pricing and the cost estimator</a>')
if "quartz-countertops.html\">Quartz countertops, fabricated" not in s:
    s = s.replace('<h3 class="keep-exploring-heading">Popular applications</h3>\n                <ul class="keep-exploring-list">',
                  '<h3 class="keep-exploring-heading">Popular applications</h3>\n                <ul class="keep-exploring-list">\n                  <li><a href="quartz-countertops.html">Quartz countertops, fabricated and installed</a></li>', 1)
    if "quartz-countertops.html\">Quartz countertops, fabricated" not in s:   # different indentation: fall back to a regex
        s = re.sub(r'(<h3 class="keep-exploring-heading">Popular applications</h3>\s*<ul class="keep-exploring-list">)',
                   r'\1\n <li><a href="quartz-countertops.html">Quartz countertops, fabricated and installed</a></li>', s, count=1)
write(f, s, "browse-the-collection title and links")

# ---- 3. cost estimator links ----------------------------------------------------------------------------------------------
COST_LI = '<li><a href="countertop-cost-toronto.html#pricing">Countertop cost estimator</a></li>'
for name in ("quartz", "granite", "marble", "quartzite", "porcelain", "sintered-stone", "travertine", "natural-stone"):
    f = ROOT / f"{name}-slabs.html"
    if not f.exists():
        continue
    s = f.read_text(encoding="utf-8")
    if "countertop-cost-toronto.html#pricing\">Countertop cost estimator</a></li>" not in s:
        s2 = re.sub(r'(<h3 class="keep-exploring-heading">Popular applications</h3>\s*<ul class="keep-exploring-list">)',
                    r"\1\n " + COST_LI, s, count=1)
        s = s2
    write(f, s, "cost estimator link")

f = ROOT / "kitchen-countertops.html"
s = f.read_text(encoding="utf-8")
LINE = '<p class="pc-more">Want the full breakdown? See <a href="countertop-cost-toronto.html">what the estimate covers and what changes your final quote</a>.</p>'
if "pc-more" not in s:
    s = s.replace('<p class="pc-cta"><a href="index.html#quote" class="btn btn-cta">Get a Free Estimate</a></p>',
                  LINE + '\n          <p class="pc-cta"><a href="index.html#quote" class="btn btn-cta">Get a Free Estimate</a></p>', 1)
    if "pc-more" not in s:
        raise SystemExit("kitchen-countertops.html: pc-cta anchor not found")
write(f, s, "link to the cost page")

print({"changed": changed})
