#!/usr/bin/env python3
"""
Moves inline <script> code into files under js/ so the Content-Security-Policy in vercel.json can refuse every inline script
except the one-line theme snippet (allowed by its hash). Injected code then does not run, even if some reached a page.
Runs last in build-site.sh, is safe to re-run, and stops with an error if an unknown inline script or event handler is left.
Usage: python3 -I scripts/externalize-scripts.py
"""
import base64, glob, hashlib, html, json, os, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
os.chdir(ROOT)
THEME = 'try{if(localStorage.getItem("st-theme")==="light")document.documentElement.setAttribute("data-theme","light")}catch(e){}'
HASH = "'sha256-" + base64.b64encode(hashlib.sha256(THEME.encode()).digest()).decode() + "'"
INLINE = re.compile(r"<script(?P<a>(?![^>]*\bsrc=)[^>]*)>(?P<b>.*?)</script>", re.S)
SLIDE = re.compile(r'\{ src: ("(?:[^"\\]|\\.)*"), alt: ("(?:[^"\\]|\\.)*") \}')
problems, changed = [], 0

for f in sorted(glob.glob("*.html") + glob.glob("*/*.html")):
    t = open(f, encoding="utf-8", newline="").read()
    if "st-redirect-stub" in t[:400]:
        continue
    up = "../" * f.count("/")
    n, slider = [0], []

    def move(m):
        if "json" in m["a"] or m["b"] == THEME:
            return m[0]
        code = m["b"]
        if "[data-slab-carousel]" in code:
            if not re.search(r"<div\b[^>]*\bdata-slab-carousel", t):
                return ""          # a page with a single photo: the code had nothing to do
            start = re.search(r"var index = (\d+);", code)[1]
            slides = [{"src": json.loads(a), "alt": json.loads(b)} for a, b in SLIDE.findall(re.search(r"var slides = \[(.*?)\];", code, re.S)[1])]
            slider.append((slides, start))
            return f'<script src="{up}js/sink-carousel.js"></script>'
        if f.startswith("cabinets/") and "data-cab-back" in code:
            name = "js/cabinet-back.js"
        elif "/" not in f:
            n[0] += 1
            name = f"js/pages/{f[:-5]}{'' if n[0] == 1 else '-' + str(n[0])}.js"
        else:
            problems.append(f"{f}: unknown inline script {code.strip()[:80]!r}")
            return m[0]
        os.makedirs(os.path.dirname(name), exist_ok=True)
        body = code.strip("\n").rstrip() + "\n"
        if not os.path.exists(name) or open(name, encoding="utf-8").read() != body:
            open(name, "w", encoding="utf-8").write(body)
        return f'<script src="{up}{name}"></script>'

    new = INLINE.sub(move, t)
    for slides, start in slider:
        data = html.escape(json.dumps(slides, ensure_ascii=False))
        new, k = re.subn(r"(<div\b[^>]*\bdata-slab-carousel)(?=[\s>])", lambda m: f'{m[1]} data-start="{start}" data-slides="{data}"', new, count=1)
        assert k == 1, f
    if re.search(r"<[a-z][^>]*\son[a-z]+\s*=\s*[\"']", re.sub(r"<script\b.*?</script>", "", new, flags=re.S)) or 'href="javascript:' in new:
        problems.append(f"{f}: inline event handler")
    if new != t:
        open(f, "w", encoding="utf-8", newline="").write(new)
        changed += 1

if HASH not in open("vercel.json", encoding="utf-8").read():
    problems.append(f"vercel.json: script-src is missing {HASH}")
print(f"{changed} pages changed")
if problems:
    sys.exit("\n".join(problems[:20]))
