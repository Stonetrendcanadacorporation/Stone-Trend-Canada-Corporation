#!/usr/bin/env python3
"""
Adds one short, accurate supplier / customer-supplied-slab note to the catalogue pages that have no brand text yet
(marble, granite, quartzite). Idempotent: the note sits between marker comments and is replaced on every run.

Wording rules (owner instruction): suppliers are ones the company works with and can source through, subject to availability.
Never describe any supplier as an exclusive partner, authorized dealer, or manufacturer-certified relationship.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
START, END = "<!-- supplier-note:start -->", "<!-- supplier-note:end -->"
SLAB = '<a href="stone-slab-fabrication-toronto.html">fabricate a slab you selected through another supplier</a>'

NOTES = {
    "marble-slabs.html": (
        "Beyond the slabs shown, Stone Trend can source marble through suppliers including Marble Trend, Olympia Tile + Stone, "
        "Stone Tile International and Ciot, subject to availability. Already chose a marble slab at a showroom or supplier? We can " + SLAB +
        ", with sourcing coordination, digital templating, fabrication and installation."
    ),
    "granite-slabs.html": (
        "Beyond the slabs shown, Stone Trend can source granite through suppliers including Marble Trend, Olympia Tile + Stone, "
        "Stone Tile International and Ciot, subject to availability. Already selected a granite slab elsewhere? We can " + SLAB +
        ", with digital templating, custom fabrication and installation."
    ),
    "quartzite-slabs.html": (
        "Beyond the slabs shown, Stone Trend can source quartzite through suppliers including Marble Trend, Olympia Tile + Stone, "
        "Stone Tile International and Ciot, subject to availability. Already selected a quartzite slab elsewhere? We can " + SLAB +
        ", with digital templating, custom fabrication and installation."
    ),
}


def main():
    done = 0
    for fname, text in NOTES.items():
        path = ROOT / fname
        s = path.read_text(encoding="utf-8")
        block = f'{START}\n          <p class="supplier-note">{text}</p>\n          {END}'
        s = re.sub(r"[ \t]*\n[ \t]*" + re.escape(START) + r".*?" + re.escape(END), "", s, flags=re.S)  # also drops the line break in front, so a rerun adds nothing
        m = re.search(r'<div class="section-header"[^>]*>.*?(\n\s*)</div>', s, re.S)
        if not m:
            print("no section-header in", fname)
            continue
        i = m.start(1)
        s = s[:i] + "\n          " + block + s[i:]
        path.write_text(s, encoding="utf-8")
        done += 1
    print("supplier notes:", done)


if __name__ == "__main__":
    main()
