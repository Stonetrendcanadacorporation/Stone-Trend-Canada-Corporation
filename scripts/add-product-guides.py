#!/usr/bin/env python3
"""Buyer advice on every product page. Safe to run again: everything it adds sits between guide:start and guide:end markers.

Slabs and tiles: the hand-written note in product-notes.json, close look-alikes in other materials (matched from the photos),
and quick facts (sealing, what to watch for, coverage) in the specification table.
Sinks: what the real measurements mean for the cabinet and the bowl, and a comparison with the nearest sizes in the same style.
Titles say what the product looks like or how big it is, because that is how people search. Nothing here is invented:
a sink without measurements on file gets no fit advice.
Edit product-notes.json to change a note, then run scripts/build-site.sh.
"""
import html, json, os, re, sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTES = json.loads((ROOT / "scripts/product-notes.json").read_text(encoding="utf-8"))
SAME = json.loads((ROOT / "scripts/same-stone.json").read_text(encoding="utf-8"))
DIRS = ["marble", "sinks", "porcelain", "quartz", "granite", "sintered-stone", "lucent-quartz", "quartzite", "onyx-gemstone", "natural-stone", "travertine"]
KIND = {"marble": "Marble", "granite": "Granite", "quartzite": "Quartzite", "quartz": "Quartz", "lucent-quartz": "Quartz", "sintered-stone": "Sintered stone",
        "porcelain": "Porcelain", "natural-stone": "Natural stone", "travertine": "Travertine", "onyx-gemstone": "Gemstone"}
ENGINEERED = {"quartz", "lucent-quartz", "sintered-stone", "porcelain"}
e = lambda s: html.escape(s, quote=True)
text = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def pages():
    for d in DIRS:
        for p in sorted((ROOT / d).glob("*.html")):
            t = p.read_text(encoding="utf-8")
            if "st-redirect-stub" not in t[:400]:
                yield d, f"{d}/{p.name}", p, t


def h1_of(t):
    return text(re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S)[1])


def specs_of(t):
    return [(text(a), text(b)) for a, b in re.findall(r"<tr>\s*<th[^>]*>(.*?)</th>\s*<td[^>]*>(.*?)</td>\s*</tr>", t, re.S)]


# ---- facts for the specification table -------------------------------------------------------------------------------
def fact_rows(d, sp):
    s = dict(sp)
    fmt = s.get("Format", "Slab")
    rows = []
    m = re.search(r"([\d.]+)\s*[\"″]?\s*×\s*([\d.]+)\s*[\"″]", s.get("Slab size", "")) if '"' in s.get("Slab size", "") else None
    mm = re.search(r"([\d.]+)\s*×\s*([\d.]+)\s*mm", s.get("Slab size", ""))
    sq = float(mm[1]) * float(mm[2]) / 92903.04 if mm else float(m[1]) * float(m[2]) / 144 if m else 0
    if fmt == "Slab" and 15 < sq < 90:
        rows.append(("Coverage", f"About {sq:.0f} sq. ft. per slab"))
    tm = re.fullmatch(r'([\d.]+)" × ([\d.]+)"', s.get("Tile size", ""))
    if fmt == "Tile" and tm:
        a = float(tm[1]) * float(tm[2]) / 144
        n = -(-10 * 1.1 // a) if a < 10 else 0
        rows.append(("Coverage", f"{a:.1f} sq. ft. per tile" + (f", so about {n:.0f} tiles for 10 sq. ft. with 10% extra for cuts" if a < 3 else "")))
    if d in ENGINEERED:
        rows.append(("Sealing", "Not needed"))
    elif d == "travertine":
        rows.append(("Sealing", "Needed, because travertine is porous"))
    elif d != "onyx-gemstone":
        rows.append(("Sealing", "Recommended"))
    watch = {"marble": "Lemon, wine and vinegar can leave dull marks", "travertine": "Lemon, wine and vinegar can leave dull marks",
             "granite": "Wipe up oil, which can stain unsealed stone", "quartzite": "Slabs vary, so test a sample with lemon juice first",
             "quartz": "Hot pans: always use a trivet", "lucent-quartz": "Hot pans: always use a trivet"}.get(d)
    if watch and fmt in ("Slab", "Tile"):
        rows.append(("Watch for", watch))
    return rows


# ---- sinks -----------------------------------------------------------------------------------------------------------
def inches(v):
    out = []
    for part in re.split(r"×", v):
        m = re.match(r'\s*(\d+)?(?:\s*(\d+)/(\d+))?\s*"', part)
        if not m or not (m[1] or m[2]):
            break
        out.append(float(Fraction(int(m[1] or 0)) + (Fraction(int(m[2]), int(m[3])) if m[2] else 0)))
    return out


def nice(x):
    w, f = int(x), Fraction(x - int(x)).limit_denominator(16)
    return f'{w}{" " + str(f) if f else ""}"'


def sink(rel, t):
    sp = specs_of(t)
    s = dict(sp)
    name = h1_of(t)
    num, kind = re.match(r"(#\S+)\s+(.*)", name).groups()
    out = inches(s.get("Outside", ""))
    ins = inches(s.get("Inside", ""))
    bowls = []
    for k, v in sp:
        if k in ("Bowl size", "Bowl"):
            for piece in re.findall(r'\d[\d /]*"\s*×\s*\d[\d /]*"(?:\s*×\s*\d[\d /]*")?', v):
                b = inches(piece)
                if len(b) >= 2:
                    bowls.append(b)
    if not bowls and len(ins) >= 2 and "Double" not in kind and "Triple" not in kind:
        bowls = [ins]
    cab = s.get("Minimum cabinet size", "")
    c = re.search(r'(\d+)(?:\s*(\d+)/(\d+))?"', cab)
    cabv = (int(c[1]) + (int(c[2]) / int(c[3]) if c[2] else 0)) if c else None
    depth = ins[2] if len(ins) > 2 else next((b[2] for b in bowls if len(b) > 2), None)
    return dict(rel=rel, num=num, kind=kind, out=out, bowls=bowls, cab=cabv, inside=("inside" in cab), depth=depth)


STANDARD = [24, 27, 30, 33, 36, 39, 42, 45, 48]


def sink_block(x, family):
    if len(x["out"]) < 2:
        return ""
    pts = []
    if x["cab"]:
        need = x["cab"] + (1.5 if x["inside"] else 0)
        std = next((c for c in STANDARD if c >= need), None)
        if std:
            why = f'Its {nice(x["cab"])} minimum is an inside measurement, so plan on' if x["inside"] else f'It needs {nice(x["cab"])}, so' + (" it suits" if std == x["cab"] else " the next standard size up is")
            pts.append(("Cabinet", f'{why} a {std}" sink base.'))
    b = sorted((sorted(q[:2], reverse=True) + [q[2] if len(q) > 2 else 0] for q in x["bowls"]), key=lambda q: -q[0] * q[1])
    if b:
        L, W = b[0][0], b[0][1]
        many = len(b) > 1
        where = "the larger bowl" if many and abs(b[0][0] * b[0][1] - b[1][0] * b[1][1]) > 6 else "each bowl" if many else "the bowl"
        size = f'{nice(L)} × {nice(W)}'
        if L >= 18.5 and W >= 13.5:
            fit = f'At {size}, {where} takes an 18" × 13" baking sheet lying flat.'
        elif L >= 13.5 and W >= 12.5:
            fit = f'At {size}, {where} fits a 12" frying pan, but an 18" × 13" baking sheet has to stand up.'
        elif L >= 11.5 and W >= 11:
            fit = f'At {size}, {where} fits dinner plates and small pots, but not a 12" frying pan with its handle.'
        else:
            fit = f'At {size}, {where} is best for rinsing, bar or prep use.'
        pts.append(("What fits", fit))
        if len(b) == 2:
            r = b[0][0] * b[0][1] / (b[0][0] * b[0][1] + b[1][0] * b[1][1])
            pts.append(("Bowls", "Two equal bowls, so washing and rinsing stay separate." if r < .53 else
                        f"A {round(r * 20) * 5}/{100 - round(r * 20) * 5} split: the larger bowl for pots, the smaller for rinsing or a disposal."))
    if x["depth"]:
        dp = x["depth"]
        pts.append(("Depth", f'{nice(dp)} deep. ' + ("Deep enough to hide a stack of dishes, but check the reach if you are shorter." if dp >= 9.75 else
                                                     "Holds tall pots without a long reach to the bottom." if dp >= 8.75 else
                                                     "Easy to reach into, and it leaves more room in the cabinet below.")))
    if x["out"][1] >= 20:
        pts.append(("Faucet", f'{nice(x["out"][1])} front to back is generous, so confirm faucet space on a standard 25 1/2" deep counter.'))
    near = sorted((y for y in family if y is not x and len(y["out"]) > 1), key=lambda y: (abs(y["out"][0] - x["out"][0]) + .6 * abs(y["out"][1] - x["out"][1]), y["num"]))
    pick, seen = [], {(x["out"][0], x["out"][1], x["depth"])}
    for y in near:
        k = (y["out"][0], y["out"][1], y["depth"])
        if k not in seen:
            seen.add(k)
            pick.append(y)
        if len(pick) == 3:
            break
    h = ['<div class="prod-guide">', '  <div>', '    <h2 class="prod-guide-title">Will it fit your kitchen?</h2>', '    <dl class="prod-fit">']
    h += [f"      <div><dt>{e(a)}</dt><dd>{e(v)}</dd></div>" for a, v in pts] + ["    </dl>", "  </div>"]
    if pick:
        cell = lambda y: f'<td>{e(nice(y["out"][0]) + " × " + nice(y["out"][1]))}</td><td>{e(nice(y["depth"])) if y["depth"] else "–"}</td><td>{e(nice(y["cab"]) + (" inside" if y["inside"] else "")) if y["cab"] else "–"}</td>'
        h += ['  <div>', '    <h2 class="prod-guide-title">Compare nearby sizes</h2>', '    <div class="prod-compare-wrap"><table class="prod-compare">',
              f'      <caption class="visually-hidden">{e(x["kind"])}: this model and the closest sizes</caption>',
              '      <thead><tr><th scope="col">Model</th><th scope="col">Outside</th><th scope="col">Depth</th><th scope="col">Min. cabinet</th></tr></thead>', '      <tbody>',
              f'        <tr class="is-this"><th scope="row">{e(x["num"])} (this one)</th>{cell(x)}</tr>']
        h += [f'        <tr><th scope="row"><a href="../{y["rel"]}">{e(y["num"])}</a></th>{cell(y)}</tr>' for y in pick]
        h += ["      </tbody>", "    </table></div>", "  </div>"]
    return "\n".join(h + ["</div>"])


# ---- titles ----------------------------------------------------------------------------------------------------------
SMALL = {"and", "with", "on", "in", "of", "to", "a"}


def cap(s):
    w = s.split(" ")
    return " ".join(x if (i and x in SMALL) or re.match(r"\d", x) else re.sub(r"(^|[-(])([a-z])", lambda m: m[1] + m[2].upper(), x) for i, x in enumerate(w))


def slab_title(h1, look):
    look = re.sub(r"\b(tile|mosaic)\b", "", look) if re.search(r"Tile|Mosaic|Panel|Trim", h1) else look
    look = re.sub(r"\s*,\s*(?=,|$)", "", re.sub(r"\s+", " ", look)).strip(" ,")
    base = h1.split(", ")[0] if len(h1) > 44 else h1
    parts = look.split(", ")
    for n in range(len(parts), 0, -1):          # the full look matters more than the longer brand name
        for brand in (" | Stone Trend Canada", " | Stone Trend"):
            x = f"{base}: {cap(', '.join(parts[:n]))}{brand}"
            if len(x) <= 68:
                return x
    return f"{h1} | Stone Trend Canada"


def sink_title(x):
    if len(x["out"]) < 2:
        return None
    w = x["out"][0]
    size = f"{w:g}-Inch " if (w * 100) % 25 == 0 else ""
    for brand in (" | Stone Trend Canada", " | Stone Trend", ""):
        v = f'{size}{x["kind"]} {x["num"]}{brand}'
        if len(v) <= 68:
            return v
    return v


# ---- write -----------------------------------------------------------------------------------------------------------
def main():
    allp = list(pages())
    names = {rel: h1_of(t) for d, rel, p, t in allp}
    imgs = {}
    for d, rel, p, t in allp:
        m = re.search(r'<img[^>]*class="slab-carousel-image[^>]*src="([^"]+)"', t) or re.search(r'<main.*?<img[^>]*src="([^"]+)"', t, re.S)
        if m:
            src = os.path.normpath(os.path.join(d, m[1]))
            th = os.path.join(os.path.dirname(src), "thumbs", os.path.basename(src))
            imgs[rel] = th if (ROOT / th).exists() else src
    sinks = [sink(rel, t) for d, rel, p, t in allp if d == "sinks"]
    byrel = {x["rel"]: x for x in sinks}
    fam = {}
    for x in sinks:
        fam.setdefault(x["kind"], []).append(x)
    n = {"changed": 0, "same": 0, "notes": 0, "sinks": 0, "alike": 0, "same_stone": 0}
    for d, rel, p, t in allp:
        o = t
        t = re.sub(r"\n?[ \t]*<!-- guide:start -->.*?<!-- guide:end -->", "", t, flags=re.S)
        t = re.sub(r"\n[ \t]*<tr data-guide>.*?</tr>", "", t, flags=re.S)
        block, title = "", None
        if d == "sinks":
            x = byrel[rel]
            block, title = sink_block(x, fam[x["kind"]]), sink_title(x)
            n["sinks"] += bool(block)
        elif rel in SAME:
            n["same_stone"] += 1
        elif rel in NOTES:
            v = NOTES[rel]
            h1 = names[rel]
            short = re.sub(r"\s+(Marble|Granite|Quartzite|Porcelain|Engineered Quartz|Quartz|Sintered Stone|Natural Stone|Gemstone)?\s*(Slab|Tile|Mosaic|Ledger Panel|Trim)\b.*$", "", h1).strip() or h1
            b = ['<div class="prod-guide">', "  <div>", f'    <h2 class="prod-guide-title">Where {e(short)} works best</h2>', f"    <p>{e(v['note'])}</p>", "  </div>"]
            al = [r for r in v.get("alike", []) if r in names and r in NOTES]
            if al:
                n["alike"] += 1
                b += ["  <div>", '    <h2 class="prod-guide-title">A similar look in other materials</h2>', '    <ul class="prod-alike">']
                for r in al:
                    kind = KIND[r.split("/")[0]]
                    nm = re.sub(r"\s+(Marble|Granite|Quartzite|Porcelain|Engineered Quartz|Quartz|Sintered Stone|Natural Stone)?\s*Slab\b.*$", "", names[r])
                    b.append(f'      <li><a href="../{r}"><img src="../{e(imgs[r])}" alt="" width="72" height="72" loading="lazy"><span><strong>{e(nm)}</strong> <em>{e(kind)}: {e(NOTES[r]["look"])}</em></span></a></li>')
                b += ["    </ul>", "  </div>"]
            block = "\n".join(b + ["</div>"])
            title = slab_title(h1, v["look"])
            n["notes"] += 1
        if block:
            ind = " " * 8
            anchor = re.search(r'\n[ \t]*<p class="small"[^>]*>\s*<a href="[^"]*">\s*←', t)
            if not anchor:
                print("no place for the guide:", rel)
                continue
            t = t[:anchor.start()] + "\n" + ind + "<!-- guide:start -->\n" + "\n".join(ind + l for l in block.split("\n")) + "\n" + ind + "<!-- guide:end -->" + t[anchor.start():]
        rows = fact_rows(d, specs_of(t)) if d != "sinks" else []
        if rows:
            m = re.search(r"\n[ \t]*</tbody>", t)
            if m:
                t = t[:m.start()] + "".join(f'\n                <tr data-guide><th>{e(a)}</th><td>{e(v)}</td></tr>' for a, v in rows) + t[m.start():]
        if title:
            t = re.sub(r"<title>.*?</title>", lambda m: f"<title>{html.escape(title, quote=False)}</title>", t, count=1, flags=re.S)
        if t != o:
            p.write_text(t, encoding="utf-8")
            n["changed"] += 1
        else:
            n["same"] += 1
    print(n)


if __name__ == "__main__":
    main()
