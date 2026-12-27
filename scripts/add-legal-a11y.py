#!/usr/bin/env python3
"""
Site-wide legal links and accessibility hooks. Safe to run any number of times.

On every real page (redirect stubs are skipped):
  - footer: adds "Cookie policy" and a "Cookie settings" button after "Terms & conditions"
  - inner pages: adds a "Skip to main content" link right after <body> and makes <main> its target

The cookie notice itself lives in js/track.js. When the refund policy text is final, set REFUND_LINK = True and run this again
(and take refund-policy.html out of NOINDEX in scripts/build-seo.py).
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
REFUND_LINK = False
SKIP_DIRS = {"node_modules", "docs", ".git", "scripts"}

TERMS = re.compile(r'([ \t]*)<a href="((?:\.\./)*)terms-and-conditions\.html">Terms &amp; conditions</a>[ \t]*\n'
                   r'(?:[ \t]*<a href="(?:\.\./)*(?:cookie|refund)-policy\.html">[^<]*</a>[ \t]*\n)*'
                   r'(?:[ \t]*<button type="button" data-cookie-settings>[^<]*</button>[ \t]*\n)?')


def footer(m):
    ind, p = m.group(1), m.group(2)
    rows = [f'<a href="{p}terms-and-conditions.html">Terms &amp; conditions</a>']
    if REFUND_LINK:
        rows.append(f'<a href="{p}refund-policy.html">Refund policy</a>')
    rows += [f'<a href="{p}cookie-policy.html">Cookie policy</a>',
             '<button type="button" data-cookie-settings>Cookie settings</button>']
    return "".join(f"{ind}{r}\n" for r in rows)


def fix(text):
    text, n = TERMS.subn(footer, text)
    if 'class="skip"' in text or 'class="skip-link"' in text:
        return text, n
    main = re.search(r"<main\b([^>]*)>", text)
    if not main:
        return text, n
    attrs = main.group(1)
    got = re.search(r'\bid="([^"]+)"', attrs)
    target = got.group(1) if got else "main"
    if not got:
        attrs = ' id="main"' + attrs
    if "tabindex" not in attrs:
        attrs += ' tabindex="-1"'
    text = text[:main.start()] + f"<main{attrs}>" + text[main.end():]
    text = re.sub(r"(<body[^>]*>)", rf'\1\n  <a class="skip-link" href="#{target}">Skip to main content</a>', text, count=1)
    return text, n


def main():
    changed = nofoot = 0
    for f in sorted(ROOT.rglob("*.html")):
        if SKIP_DIRS & set(f.relative_to(ROOT).parts):
            continue
        old = f.read_text(encoding="utf-8")
        if "st-redirect-stub" in old[:200]:
            continue
        new, n = fix(old)
        if n != 1:
            nofoot += 1
            print("footer matches:", n, f.relative_to(ROOT))
        if new != old:
            f.write_text(new, encoding="utf-8")
            changed += 1
    print({"changed": changed, "footer_problems": nofoot})


if __name__ == "__main__":
    main()
