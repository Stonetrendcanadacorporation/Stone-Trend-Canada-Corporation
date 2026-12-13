"""Aggregates the city page data (parts A, B, C) in the order the Areas We Service page lists them."""
import importlib.util
import pathlib

_here = pathlib.Path(__file__).resolve().parent


def _load(name):
    spec = importlib.util.spec_from_file_location(name, _here / (name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_a, _b, _c = _load("city_data_a"), _load("city_data_b"), _load("city_data_c")
_all = {c["slug"]: c for c in (_a.CITIES_A + _b.CITIES_B + _c.CITIES_C)}
ORDER = ["toronto", "scarborough", "markham", "richmond-hill", "vaughan", "mississauga", "brampton", "pickering", "whitby", "ajax"]
CITIES = [_all[s] for s in ORDER]
BY_SLUG = _all


def city_file(c):
    return f"stone-countertops-{c['slug']}.html"
