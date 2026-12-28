#!/usr/bin/env python3
"""
Serves each product photo at the size it is really shown. Makes small WebP copies in images/w320, images/w640 and
images/w1200, then adds srcset + sizes to the <img> tags. The original file stays in src, so image search, the zoom view
and older browsers keep using it. Safe to re-run: only missing copies are made, so delete a photo's copies after replacing the photo.
Usage: python3 -I scripts/optimize-images.py            (make copies and update the pages)
       python3 -I scripts/optimize-images.py --strip    (take srcset + sizes back out, before the other build steps)
"""
import concurrent.futures as cf, glob, html, io, os, pathlib, re, sys
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
os.chdir(ROOT)
WIDTHS = {320: 74, 640: 76, 1200: 78}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
# shown size on phones and on larger screens, in CSS pixels (width, height); measured in a browser
SHOWN = {
    "slab-thumb": ((84, 84), (285, 285)), "sink-slab-thumb": ((176, 176), (285, 285)),
    "gallery-media": ((177, 190), (386, 240)), "related-product": ((86, 86), (140, 140)), "prod-alike": ((72, 72), (72, 72)),
    "cab-card": ((175, 219), (285, 356)), "photo-grid": ((348, 261), (223, 167)), "cab-figure": ((367, 458), (707, 883)),
    "slab-carousel-image": ((367, 367), (707, 707)), "slab-detail-image": ((367, 367), (707, 707)),
    "slab-detail-image--sink": ((367, 367), (707, 707)), "hero-photo": ((367, 206), (1200, 675)),
    "service-figure": ((367, 520), (960, 520)), "mat": ((168, 126), (398, 299)), "sw": ((36, 36), (61, 61)),
    "pc": ((115, 115), (386, 217)), "gal": ((351, 354), (613, 652)), "wrap": ((351, 263), (691, 518)),
}


def context(cls, parents):
    for c in cls:
        if c in SHOWN:
            return c
        if c.endswith("-slab-thumb"):
            return "slab-thumb"
    for p in parents:
        for c in p:
            if c in SHOWN:
                return c
        if p:
            return None
    return None


class Images(HTMLParser):
    """Finds every <img> with the classes of the elements around it."""
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack, self.found = [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        if tag == "img":
            self.found.append((self.getpos(), self.get_starttag_text(), a, context(cls, [c for _, c in reversed(self.stack[-4:])])))
        if tag not in VOID:
            self.stack.append((tag, cls))

    def handle_startendtag(self, tag, attrs):
        if tag == "img":
            self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break


def copy_path(rel, w):
    return f"images/w{w}/" + re.sub(r"\.\w+$", ".webp", rel[len("images/"):])


def make(rel):
    """Makes the copies of one photo; returns (rel, width, height, [(w, path)])."""
    from PIL import Image, ImageCms, ImageOps
    src = pathlib.Path(rel)
    size = src.stat().st_size
    with Image.open(src) as im:
        profile = im.info.get("icc_profile")
        im = ImageOps.exif_transpose(im)
        ow, oh = im.size
        todo = [w for w in WIDTHS if w < ow * .92]
        if ow <= 1300 and not rel.endswith(".webp"):
            todo.append(ow)          # a WebP at the photo's own size
        out, pic = [], None
        for w in todo:
            folder = next((k for k in WIDTHS if k >= w), 1200)
            dest = pathlib.Path(copy_path(rel, folder))
            if not dest.exists():
                if pic is None:
                    pic = im.convert("RGBA" if im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info else "RGB")
                    if profile:
                        try:
                            pic = ImageCms.profileToProfile(pic, ImageCms.ImageCmsProfile(io.BytesIO(profile)), ImageCms.createProfile("sRGB"), outputMode=pic.mode)
                        except Exception:
                            pass
                small = pic if w == ow else pic.resize((w, round(oh * w / ow)), Image.LANCZOS)
                buf = io.BytesIO()
                small.save(buf, "WEBP", quality=WIDTHS[folder], method=5)
                if buf.tell() > size * .8:      # not worth a second file
                    continue
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(buf.getvalue())
            out.append((w, str(dest)))
    return rel, ow, oh, out


def clean(tag):
    return re.sub(r'\s+(?:srcset|sizes)="[^"]*"', "", tag) if "images/w" in tag else tag


def pages():
    for f in sorted(glob.glob("*.html") + glob.glob("*/*.html")):
        t = open(f, encoding="utf-8", newline="").read()
        if "st-redirect-stub" not in t[:400]:
            yield f, t


def main():
    strip = "--strip" in sys.argv
    work, need = [], set()
    for f, t in pages():
        t2 = re.sub(r"<img\b[^>]*>", lambda m: clean(m[0]), t)
        if strip:
            if t2 != t:
                open(f, "w", encoding="utf-8", newline="").write(t2)
            continue
        p = Images()
        p.feed(t2)
        found = []
        for (line, col), raw, a, ctx in p.found:
            src = html.unescape(a.get("src") or "")
            rel = os.path.normpath(src.lstrip("/") if src.startswith("/") else os.path.join(os.path.dirname(f), src)) if src else ""
            if ctx and "srcset" not in a and re.match(r"images/.+\.(jpe?g|png|webp)$", rel, re.I) and os.path.exists(rel):
                found.append((line, col, raw, src, rel, ctx))
                need.add(rel)
        work.append((f, t, t2, found))
    if strip:
        return
    with cf.ProcessPoolExecutor() as ex:
        info = {r[0]: r[1:] for r in ex.map(make, sorted(need), chunksize=8)}
    changed = tags = 0
    for f, t, t2, found in work:
        starts = [0]
        for m in re.finditer("\n", t2):
            starts.append(m.end())
        for line, col, raw, src, rel, ctx in reversed(found):
            ow, oh, out = info[rel]
            if not out:
                continue
            up = src[: len(src) - len(rel)] if src.endswith(rel) else ""
            parts = [f"{up}{p} {w}w" for w, p in out]
            if out[-1][0] < ow * .92 and out[-1][0] < 1200:
                parts.append(f"{src} {ow}w")
            contain = ctx.startswith("sink") or ctx.endswith("--sink")
            phone, wide = [round(w if contain else max(w, h * ow / oh)) for w, h in SHOWN[ctx]]
            sizes = f"{phone}px" if phone == wide else f"(max-width: 640px) {phone}px, {wide}px"
            at = starts[line - 1] + col
            assert t2[at:at + len(raw)] == raw, (f, raw)
            end = "/>" if raw.endswith("/>") else ">"
            new = raw[: -len(end)].rstrip() + f' srcset="{html.escape(", ".join(parts))}" sizes="{sizes}"' + end
            t2 = t2[:at] + new + t2[at + len(raw):]
            tags += 1
        if t2 != t:
            open(f, "w", encoding="utf-8", newline="").write(t2)
            changed += 1
    made = [p for v in info.values() for _, p in v[2]]
    print(f"{len(need)} photos, {len(set(made))} copies ({sum(os.path.getsize(p) for p in set(made)) / 1e6:.0f} MB), {tags} tags on {changed} pages")


main()
