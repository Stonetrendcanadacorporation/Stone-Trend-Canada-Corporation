#!/usr/bin/env python3
"""
Links the city pages from the homepage answer and from the "Where we work" part of the service pages. Before this, only the
city pages themselves and two service pages linked to them, so Google had little reason to treat them as important.
Safe to re-run. Usage: python3 -I scripts/add-area-links.py
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CITY = lambda n: f'<a href="stone-countertops-{n.lower().replace(" ", "-")}.html">{n}</a>'
OLD = "We work with homeowners across Toronto, the GTA and the rest of Ontario."
WORK = {
    "kitchen-countertops.html": ("We measure and install kitchen countertops in", ["Toronto", "Scarborough", "Markham", "Richmond Hill", "Vaughan", "Mississauga", "Brampton", "Pickering", "Ajax", "Whitby"]),
    "kitchen-backsplashes.html": ("We install backsplashes in", ["Toronto", "Scarborough", "Markham", "Richmond Hill", "Vaughan"]),
    "bathroom-vanities.html": ("We fit vanity tops in homes across", ["Toronto", "Mississauga", "Brampton", "Pickering", "Ajax", "Whitby"]),
    "fireplace-surrounds.html": ("We install fireplace surrounds in", ["Vaughan", "Richmond Hill", "Markham", "Mississauga", "Toronto"]),
    "porcelain-shower-walls.html": ("We install porcelain shower walls in", ["Toronto", "Scarborough", "Pickering", "Ajax", "Whitby", "Brampton"]),
}
done = 0


def save(p, new, old):
    global done
    if new != old:
        p.write_bytes(new.encode())
        done += 1


p = ROOT / "index.html"
t = p.read_bytes().decode()
answer = re.search(r"<p>Toronto and the GTA, including [^<]*, plus communities across Ontario\.", t)
if answer:
    new = answer[0].replace("<p>Toronto and", "<p>" + CITY("Toronto") + " and", 1)
    for n in ("Richmond Hill", "Markham", "Vaughan", "Mississauga", "Brampton", "Scarborough", "Pickering", "Whitby"):
        assert n in new, n
        new = new.replace(n, CITY(n), 1)
    save(p, t.replace(answer[0], new, 1), t)
elif 'href="stone-countertops-toronto.html"' not in t:
    raise SystemExit("index.html: service area answer not found")

for name, (lead, cities) in WORK.items():
    p = ROOT / name
    t = p.read_bytes().decode()
    if OLD in t:
        save(p, t.replace(OLD, f"{lead} {', '.join(map(CITY, cities[:-1]))} and {CITY(cities[-1])}, and across the rest of the GTA and Ontario."), t)
    elif lead not in t:
        raise SystemExit(f"{name}: service area sentence not found")
print(f"area links: {done} pages changed")
