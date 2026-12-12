#!/usr/bin/env python3
"""
Drawing helpers for the procedural cabinet renders (noise, wood, paint, stone, metal).
Used by scripts/render-cabinets.py. Everything here is original and generated from code: no photographs and no
third-party images are used.
"""
import math

import cv2
import numpy as np

cv2.setNumThreads(2)
F = np.float32


def rng(seed):
    return np.random.default_rng(int(seed) & 0xFFFFFFFF)


def vnoise(h, w, fx, fy, seed):
    """Smooth value noise with fx cycles across the width and fy cycles down the height."""
    fx = max(float(fx), 0.05)
    fy = max(float(fy), 0.05)
    gw = int(math.ceil(fx)) + 3
    gh = int(math.ceil(fy)) + 3
    g = rng(seed).random((gh, gw)).astype(F)
    big = cv2.resize(g, (int(w * gw / fx) + 2, int(h * gh / fy) + 2), interpolation=cv2.INTER_CUBIC)
    return big[:h, :w]


def fbm(h, w, fx, fy, seed, octv=4, gain=0.5, lac=2.0):
    t = np.zeros((h, w), F)
    a = 1.0
    tot = 0.0
    for o in range(octv):
        cx, cy = fx * lac ** o, fy * lac ** o
        if cx > w * 0.7:
            break
        t += a * vnoise(h, w, cx, cy, seed * 131 + o * 7919)
        tot += a
        a *= gain
    t /= max(tot, 1e-6)
    t -= t.mean()
    return t / (t.std() + 1e-6)


def sstep(a, e0, e1):
    t = np.clip((a - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def cmap(t, stops):
    t = np.clip(t, 0, 1)
    pos = [s[0] for s in stops]
    return np.stack([np.interp(t, pos, [s[1][c] for s in stops]) for c in range(3)], -1).astype(F)


def blur(a, s):
    return cv2.GaussianBlur(a, (0, 0), s)


# ----------------------------------------------------------------------------------------------------------------
# Painted finishes and woods
# ----------------------------------------------------------------------------------------------------------------
PAINT = {
    "white": (.955, .950, .935), "warm_white": (.945, .918, .866), "cream": (.918, .872, .772),
    "dove": (.800, .806, .796), "greige": (.722, .686, .632), "taupe": (.600, .552, .492),
    "warm_grey": (.585, .578, .562), "charcoal": (.222, .236, .252), "graphite": (.150, .158, .170),
    "black": (.078, .080, .084), "navy": (.108, .168, .268), "slate": (.318, .405, .475),
    "fog": (.760, .775, .778), "teal": (.096, .302, .322), "sage": (.600, .662, .560),
    "olive": (.425, .432, .285), "forest": (.130, .252, .192), "clay": (.665, .470, .360),
    "blush": (.832, .692, .664), "mist": (.842, .858, .852),
}

SHEEN = {"matte": (0.08, 9), "satin": (0.20, 20), "gloss": (0.50, 46)}

WOODS = {
    "oak": dict(stops=[(0, (.47, .35, .22)), (.5, (.72, .59, .42)), (1, (.87, .77, .60))], period=10, warp=0.7, contrast=1.10, pore=1.0, dark=.55),
    "oak_pale": dict(stops=[(0, (.60, .52, .40)), (.5, (.79, .71, .57)), (1, (.92, .86, .74))], period=10, warp=0.65, contrast=.95, pore=.9, dark=.40),
    "rift_oak": dict(stops=[(0, (.54, .43, .29)), (.5, (.77, .65, .49)), (1, (.89, .80, .66))], period=6.5, warp=0.22, contrast=1.0, pore=.8, dark=.42),
    "honey_oak": dict(stops=[(0, (.45, .30, .14)), (.5, (.69, .51, .29)), (1, (.84, .68, .46))], period=11, warp=0.75, contrast=1.15, pore=1.0, dark=.60),
    "walnut": dict(stops=[(0, (.11, .062, .040)), (.5, (.29, .165, .098)), (1, (.46, .295, .19))], period=9, warp=0.6, contrast=1.25, pore=.7, dark=.70),
    "walnut_dark": dict(stops=[(0, (.045, .030, .024)), (.5, (.125, .080, .058)), (1, (.23, .155, .115))], period=9, warp=0.55, contrast=1.2, pore=.6, dark=.60),
    "ash": dict(stops=[(0, (.60, .50, .35)), (.5, (.82, .74, .57)), (1, (.93, .88, .74))], period=8, warp=0.65, contrast=1.2, pore=.6, dark=.65),
    "ash_grey": dict(stops=[(0, (.40, .39, .36)), (.5, (.63, .62, .58)), (1, (.80, .79, .75))], period=8, warp=0.6, contrast=1.1, pore=.6, dark=.55),
    "smoked_oak": dict(stops=[(0, (.075, .062, .052)), (.5, (.18, .15, .12)), (1, (.32, .265, .21))], period=9, warp=0.6, contrast=1.15, pore=1.0, dark=.50),
    "cherry": dict(stops=[(0, (.24, .105, .070)), (.5, (.44, .235, .160)), (1, (.60, .36, .26))], period=11, warp=0.5, contrast=.95, pore=.4, dark=.40),
    "maple": dict(stops=[(0, (.74, .62, .46)), (.5, (.87, .77, .60)), (1, (.95, .89, .77))], period=14, warp=0.45, contrast=.75, pore=.25, dark=.25),
}


def wood_v(h, w, seed, sp, tint=(1, 1, 1)):
    """Vertical-grain wood texture, shape (h, w, 3). The grain runs down the height."""
    S = int(seed) * 37
    per = sp["period"]
    X = np.arange(w, dtype=F)[None, :]
    # growth lines: uneven spacing, gently arched rather than looping
    rate = 1.0 + 0.55 * np.clip(fbm(1, w, max(w / 22.0, 2), 1.0, S + 21, 2), -2, 2)[0]
    rate = np.clip(rate, 0.35, 2.2)
    base_u = np.cumsum(rate)[None, :] / per
    warp = fbm(h, w, 1.1, 1.3, S + 1, 3) * sp["warp"]            # in units of rings
    warp += fbm(h, w, 4.0, 2.2, S + 9, 2) * sp["warp"] * 0.25
    u = base_u + warp
    tri = np.abs((u - np.floor(u)) - .5) * 2
    dark = np.power(1 - tri, 2.6)
    mod = 0.60 + 0.40 * np.clip(fbm(h, w, max(w / 50.0, 2), 2.2, S + 2, 2), -1.6, 1.6) / 1.6
    tone = 1 - sp["dark"] * dark * mod
    tone += 0.10 * fbm(h, w, max(w / 2.6, 4), max(h / 120.0, 2), S + 3, 3)
    tone += 0.06 * fbm(h, w, 2.2, 1.5, S + 4, 2)
    r = rng(S + 5)
    pores = (r.random((h, w)) < 0.028 * sp["pore"]).astype(F)
    pores = np.clip(cv2.GaussianBlur(pores, (0, 0), sigmaX=0.6, sigmaY=3.0) * 8, 0, 1)
    tone -= 0.17 * pores
    lo, hi = np.percentile(tone, [2, 98])
    t = np.clip((tone - lo) / (hi - lo + 1e-6), 0, 1)
    t = np.clip(0.5 + (t - 0.5) * sp["contrast"], 0, 1)
    img = cmap(t, sp["stops"])
    return np.clip(img * np.array(tint, F)[None, None, :], 0, 1)


def wood(h, w, seed, sp, orient="v", tint=(1, 1, 1)):
    if orient == "v":
        return wood_v(h, w, seed, sp, tint)
    return np.ascontiguousarray(np.transpose(wood_v(w, h, seed, sp, tint), (1, 0, 2)))


def paint_tex(h, w, seed, col, amt=0.012):
    n = fbm(h, w, 3, 4, seed, 2) * amt + vnoise(h, w, w / 1.5, h / 1.5, seed + 5) * amt * 0.8
    return np.clip(np.array(col, F)[None, None, :] * (1 + n[..., None]), 0, 1)


# ----------------------------------------------------------------------------------------------------------------
# Stone (countertop and backsplash)
# ----------------------------------------------------------------------------------------------------------------
STONES = {
    "white_grey": dict(base=[(0, (.885, .885, .880)), (1, (.975, .975, .970))], vein=(.46, .48, .52), vw=.055, va=.80),
    "white_gold": dict(base=[(0, (.905, .895, .865)), (1, (.980, .970, .940))], vein=(.78, .62, .36), vw=.045, va=.85),
    "carrara": dict(base=[(0, (.84, .845, .85)), (1, (.95, .95, .95))], vein=(.38, .40, .44), vw=.07, va=.7),
    "grey": dict(base=[(0, (.50, .50, .50)), (1, (.68, .68, .67))], vein=None, speck=True),
    "charcoal_gold": dict(base=[(0, (.085, .085, .095)), (1, (.18, .18, .19))], vein=(.82, .66, .38), vw=.05, va=.85),
    "black_white": dict(base=[(0, (.05, .05, .06)), (1, (.12, .12, .13))], vein=(.90, .90, .88), vw=.06, va=.85),
    "cream": dict(base=[(0, (.89, .865, .80)), (1, (.95, .93, .88))], vein=(.70, .62, .48), vw=.05, va=.7),
    "beige": dict(base=[(0, (.76, .72, .65)), (1, (.87, .84, .78))], vein=None, speck=True),
}


def _vein_field(h, w, seed, fx, fy, ang):
    big = int(max(h, w) * 1.45) + 8
    f = fbm(big, big, fx, fy, seed, 5)
    M = cv2.getRotationMatrix2D((big / 2.0, big / 2.0), ang, 1.0)
    f = cv2.warpAffine(f, M, (big, big), borderMode=cv2.BORDER_REFLECT)
    y0, x0 = (big - h) // 2, (big - w) // 2
    return f[y0:y0 + h, x0:x0 + w]


def stone(h, w, seed, key):
    p = STONES[key]
    t = 0.5 + 0.13 * fbm(h, w, 2.0, 2.5, seed, 4)
    img = cmap(t, p["base"])
    yy, xx = np.mgrid[0:h, 0:w].astype(F)
    if p.get("vein") is not None:
        r = rng(seed + 5)
        ang = -32 + 14 * (r.random() - .5)
        vcol = np.array(p["vein"], F)
        # a few strong veins, then hairlines that follow roughly the same direction
        f1 = _vein_field(h, w, seed + 1, 0.8, 3.2, ang)
        wx = fbm(h, w, 1.6, 1.6, seed + 2, 3) * 0.035 * max(h, w)
        wy = fbm(h, w, 1.6, 1.6, seed + 3, 3) * 0.035 * max(h, w)
        f1 = cv2.remap(f1, xx + wx, yy + wy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        ln1 = np.exp(-(f1 / (p["vw"] * 0.62)) ** 2)
        gate = sstep(fbm(h, w, 2.2, 2.2, seed + 4, 3), -0.8, 0.8)
        ln1 *= 0.20 + 0.80 * gate
        f1b = _vein_field(h, w, seed + 21, 0.9, 3.0, ang + 5)
        f1b = cv2.remap(f1b, xx + wx, yy + wy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        ln1b = np.exp(-(f1b / (p["vw"] * 0.50)) ** 2) * (0.15 + 0.85 * sstep(fbm(h, w, 2.4, 2.4, seed + 24, 3), -0.6, 0.9))
        ln1 = np.maximum(ln1, ln1b * 0.9)
        f2 = _vein_field(h, w, seed + 11, 1.4, 7.5, ang + 8)
        f2 = cv2.remap(f2, xx + wx * 0.6, yy + wy * 0.6, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        ln2 = np.exp(-(f2 / (p["vw"] * 0.40)) ** 2) * (0.15 + 0.85 * sstep(fbm(h, w, 3.0, 3.0, seed + 12, 3), -0.4, 1.0))
        a = np.clip(ln1 * p["va"] + ln2 * p["va"] * 0.38, 0, 1)[..., None]
        img = img * (1 - a) + vcol * a
        soft = blur(ln1, 3)[..., None] * 0.10
        img = img * (1 - soft) + vcol * soft
    if p.get("speck"):
        r = rng(seed + 7).random((h, w)).astype(F)
        sp = np.clip(blur((r < 0.02).astype(F), .8) * 4, 0, 1)
        img = img * (1 - sp[..., None] * .22)
        sp2 = np.clip(blur((r > 0.985).astype(F), .8) * 4, 0, 1)
        img = img + sp2[..., None] * .10
    return np.clip(img, 0, 1)


# ----------------------------------------------------------------------------------------------------------------
# Metals (hardware)
# ----------------------------------------------------------------------------------------------------------------
METALS = {
    "brass": (.80, .64, .36), "matte_black": (.075, .078, .082), "nickel": (.74, .75, .76),
    "bronze": (.30, .21, .15), "chrome": (.86, .88, .90), "gold": (.84, .68, .40),
}
