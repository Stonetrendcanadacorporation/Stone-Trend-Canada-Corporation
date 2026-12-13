#!/usr/bin/env python3
"""
Prevents broken-image icons for products whose photography has not been supplied yet.

Rule (owner instruction): never invent or substitute a photo. If a product's local photo file does not exist, show a clear
"Product photography coming soon" panel instead. Product information (name, size, specifications, finishes, quote button)
is left untouched.

For every sinks.html / sinks/*.html page:
  * <img src="images/sinks/<missing file>"> inside a catalogue card   -> placeholder panel
  * a slab-carousel whose slide files are ALL missing                -> placeholder panel (no controls, no counter)
  * the inline carousel script exits by itself when the carousel is gone

Idempotent: once replaced, the page no longer references the missing file. Prints the list of products awaiting photography.
Usage: python3 -I scripts/fix-missing-product-photos.py
"""
import html
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PENDING = []


def exists(src):
    rel = src.replace("../", "").split("?")[0]
    return (ROOT / rel).exists()


def panel(alt, big=False):
    label = html.escape(re.sub(r"\s+", " ", html.unescape(alt)).strip() or "Product", quote=True)
    cls = "photo-pending photo-pending--large" if big else "photo-pending"
    return (f'<span class="{cls}" role="img" aria-label="Product photography coming soon: {label}">'
            f'<span class="photo-pending-text">Product photography coming soon</span></span>')


def fix_page(path):
    h = path.read_text(encoding="utf-8")
    orig = h

    # 1. a carousel whose slides are all missing
    def carousel(m):
        block = m.group(0)
        srcs = re.findall(r'src="([^"]+)"', block)
        if srcs and all(not exists(s) for s in srcs):
            alt = (re.search(r'alt="([^"]*)"', block) or [None, "Product"])[1]
            PENDING.append(path.name)
            return ('<div class="slab-carousel slab-carousel--pending">' + panel(alt, True) +
                    '<p class="photo-pending-note">Photography for this model is being prepared. Specifications and finishes are listed below.</p></div>')
        return block
    h = re.sub(r'<div class="slab-carousel" data-slab-carousel>.*?</div>\s*</div>', carousel, h, flags=re.S)

    # 2. a stand-alone missing image in a catalogue card
    def single(m):
        tag = m.group(0)
        s = re.search(r'src="((?:\.\./)?images/[^"]+)"', tag)
        if s and not exists(s.group(1)):
            alt = (re.search(r'alt="([^"]*)"', tag) or [None, "Product"])[1]
            PENDING.append(path.name)
            return panel(alt)
        return tag
    h = re.sub(r"<img\b[^>]*>", single, h)

    # finish swatches only switched carousel photos; with no photos they become plain, non-interactive indicators of the finishes offered
    if "slab-carousel--pending" in h:
        def swatches(m):
            blk = m.group(0)
            blk = re.sub(r'<button type="button"(?![^>]*\bdisabled\b)', '<button type="button" disabled', blk)
            blk = blk.replace(" is-active", "").replace('aria-pressed="true"', 'aria-pressed="false"')
            return blk
        h = re.sub(r'<div class="sink-finish-swatches sink-finish-swatches--detail" data-sink-finish-swatches[^>]*>.*?</div>', swatches, h, flags=re.S)

    if h != orig:
        path.write_text(h, encoding="utf-8")
        return True
    return False


def main():
    files = [ROOT / "sinks.html"] + sorted((ROOT / "sinks").glob("*.html"))
    changed = sum(fix_page(f) for f in files if f.exists())
    print({"changed": changed, "awaiting_photography": sorted(set(PENDING))})


if __name__ == "__main__":
    main()
