#!/usr/bin/env python3
"""Make every link to the homepage point at the clean address "/" instead of "index.html" or "../index.html".

Why: a link to index.html makes the browser show https://stonetrendcanada.com/index.html (a second address for the
homepage) instead of https://stonetrendcanada.com/. Section links keep their hash, so "index.html#quote" becomes "/#quote".

Path-aware: a link is only rewritten when it really resolves to the site's root index.html from the page it is on.
Idempotent: safe to run again after any generator. Run with:  python3 -I scripts/clean-home-links.py
"""
import posixpath
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r'''href=(["'])((?:\.\./|\./)*index\.html)((?:\?[^"'#]*)?(?:#[^"']*)?)\1''')


def fix(rel_dir, text, stats):
    def sub(m):
        quote, target, tail = m.group(1), m.group(2), m.group(3)
        if posixpath.normpath(posixpath.join(rel_dir, target)) != "index.html":
            stats["left_alone"] += 1  # resolves to some other folder's index.html: not the homepage
            return m.group(0)
        stats["links"] += 1
        return f"href={quote}/{tail}{quote}"

    return LINK.sub(sub, text)


def main():
    stats = {"files": 0, "links": 0, "left_alone": 0}
    for path in sorted(ROOT.rglob("*.html")):
        rel = path.relative_to(ROOT)
        if any(part.startswith(".") or part == "node_modules" for part in rel.parts):
            continue
        with open(path, encoding="utf-8", newline="") as f:
            old = f.read()
        new = fix(posixpath.dirname(rel.as_posix()), old, stats)
        if new != old:
            stats["files"] += 1
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(new)
    print(f"clean-home-links: {stats['links']} links in {stats['files']} files changed; {stats['left_alone']} left alone")
    return 0


if __name__ == "__main__":
    sys.exit(main())
