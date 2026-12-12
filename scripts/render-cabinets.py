#!/usr/bin/env python3
"""
Procedural renders for the Stone Trend cabinet catalogue.

Each cabinet is drawn from code: a front elevation lit by a height-field (so shaker frames, flutes, bevels and
hardware catch light the way real ones do), with generated wood grain, paint and stone. Nothing is traced from, or
copied from, any photograph or another company's artwork.

Usage:
  python3 -I scripts/render-cabinets.py            # render every cabinet in scripts/cabinet_data.py
  python3 -I scripts/render-cabinets.py slug ...   # only these slugs
Output: images/cabinets/<slug>.webp (900x1125) and <slug>-sm.webp (440x550).
"""
import importlib.util
import math
import os
import pathlib
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(name, HERE / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


L = _load("render_lib", "render_lib.py")
F = np.float32
W, H = 1000, 1250
SC = 13.4          # pixels per inch for wall runs


# ----------------------------------------------------------------------------------------------------------------
# Scene buffer and lighting
# ----------------------------------------------------------------------------------------------------------------
class Scene:
    def __init__(self, wall):
        self.alb = np.empty((H, W, 3), F)
        self.alb[:] = np.array(wall, F)
        self.ht = np.zeros((H, W), F)
        self.spec = np.zeros((H, W), F)
        self.shin = np.full((H, W), 10, F)
        self.metal = np.zeros((H, W), F)
        self.mcol = np.zeros((H, W, 3), F)
        self.occ = np.ones((H, W), F)
        self.glow = np.zeros((H, W, 3), F)

    def clipbox(self, x0, y0, w, h):
        x0, y0 = int(round(x0)), int(round(y0))
        cx0, cy0 = max(x0, 0), max(y0, 0)
        cx1, cy1 = min(x0 + w, W), min(y0 + h, H)
        if cx1 <= cx0 or cy1 <= cy0:
            return None
        return x0, y0, cx0, cy0, cx1, cy1

    def put(self, x0, y0, alb=None, ht=None, spec=None, shin=None, mask=None, shadow=None, metal=None, mcol=None, ht_mode="set", w=None, h=None):
        ref = alb if alb is not None else (ht if ht is not None else mask)
        hh, ww = ref.shape[:2]
        box = self.clipbox(x0, y0, ww, hh)
        if box is None:
            return
        x0, y0, cx0, cy0, cx1, cy1 = box
        sl = (slice(cy0 - y0, cy1 - y0), slice(cx0 - x0, cx1 - x0))
        tg = (slice(cy0, cy1), slice(cx0, cx1))
        m = np.ones((cy1 - cy0, cx1 - cx0), F) if mask is None else mask[sl]
        if shadow is not None:
            self.cast(cx0, cy0, m, **shadow)
        m3 = m[..., None]
        if alb is not None:
            self.alb[tg] = self.alb[tg] * (1 - m3) + alb[sl] * m3
        if ht is not None:
            if ht_mode == "add":
                self.ht[tg] = self.ht[tg] + ht[sl] * m
            else:
                self.ht[tg] = self.ht[tg] * (1 - m) + ht[sl] * m
        if spec is not None:
            self.spec[tg] = self.spec[tg] * (1 - m) + (spec[sl] if hasattr(spec, "shape") else spec) * m
        if shin is not None:
            self.shin[tg] = self.shin[tg] * (1 - m) + (shin[sl] if hasattr(shin, "shape") else shin) * m
        mt = 0.0 if metal is None else float(metal)
        self.metal[tg] = self.metal[tg] * (1 - m) + mt * m
        if mcol is not None:
            mc = mcol[sl] if hasattr(mcol, "shape") and mcol.ndim == 3 else np.array(mcol, F)
            self.mcol[tg] = self.mcol[tg] * (1 - m3) + mc * m3
        self.occ[tg] = self.occ[tg] * (1 - m) + m

    def cast(self, x0, y0, m, dx=0, dy=0, blur=6, k=0.5):
        """Darken what is already painted, as if the shape in mask m (at x0,y0) stood in front of it."""
        h, w = m.shape
        pad = int(blur * 3 + abs(dx) + abs(dy) + 2)
        bx0, by0 = max(x0 - pad, 0), max(y0 - pad, 0)
        bx1, by1 = min(x0 + w + pad, W), min(y0 + h + pad, H)
        big = np.zeros((by1 - by0, bx1 - bx0), F)
        big[y0 - by0:y0 - by0 + h, x0 - bx0:x0 - bx0 + w] = m
        sh = cv2.warpAffine(big, np.float32([[1, 0, dx], [0, 1, dy]]), (bx1 - bx0, by1 - by0))
        sh = cv2.GaussianBlur(sh, (0, 0), blur) * (1 - big)
        self.occ[by0:by1, bx0:bx1] *= (1 - k * np.clip(sh, 0, 1))


def render_light(S):
    ht = cv2.GaussianBlur(S.ht, (0, 0), 0.85)
    gy, gx = np.gradient(ht)
    gx = np.clip(gx, -2.6, 2.6)
    gy = np.clip(gy, -2.6, 2.6)
    nx, ny = -gx, -gy
    inv = 1.0 / np.sqrt(nx * nx + ny * ny + 1.0)
    nx, ny, nz = nx * inv, ny * inv, inv
    Lv = np.array([-.46, -.62, .64], F)
    Lv /= np.linalg.norm(Lv)
    ndl = nx * Lv[0] + ny * Lv[1] + nz * Lv[2]
    lam = np.clip(1.0 + 1.0 * (ndl / Lv[2] - 1.0), 0.30, 1.60)
    ao = 1 - np.clip((cv2.GaussianBlur(S.ht, (0, 0), 5) - S.ht) * 0.065, 0, 0.5)
    base = S.alb * (lam * ao * S.occ)[..., None]
    Hh = Lv + np.array([0, 0, 1], F)
    Hh /= np.linalg.norm(Hh)
    nh = np.clip(nx * Hh[0] + ny * Hh[1] + nz * Hh[2], 0, 1)
    base += (np.power(nh, S.shin) * S.spec * ao * S.occ)[..., None]
    m = S.metal[..., None]
    env = np.clip(0.50 - 0.95 * ny + 0.18 * nx, 0.06, 1.0)
    mc = S.mcol * (0.30 + 0.86 * env[..., None]) * (0.55 + 0.45 * S.occ[..., None])
    mc += (np.power(nh, 34) * 0.85)[..., None]
    out = base * (1 - m) + mc * m + S.glow
    return np.clip(out, 0, 1)


# ----------------------------------------------------------------------------------------------------------------
# Finishes and cabinet fronts
# ----------------------------------------------------------------------------------------------------------------
def fin_spec(fin):
    if fin["k"] == "paint":
        return L.SHEEN[fin.get("sheen", "satin")]
    return (0.16, 16)


def ftex(fin, w, h, seed, orient=None):
    if fin["k"] == "wood":
        img = L.wood(h, w, seed, L.WOODS[fin["w"]], orient or fin.get("o", "v"), fin.get("tint", (1, 1, 1)))
        return np.clip(img * (1 + 0.035 * (L.rng(seed + 99).random() - .5)), 0, 1)
    return L.paint_tex(h, w, seed, L.PAINT[fin["c"]], 0.010)


STY = {
    "slab": {},
    "shaker": dict(fw=2.5, rec=4.2, bev=2.4),
    "slim": dict(fw=1.35, rec=3.4, bev=2.2),
    "raised": dict(fw=2.8, rise=4.6),
    "cathedral": dict(fw=2.7, rise=4.2, arch=True),
    "mission": dict(fw=2.5, rec=2.8, bev=1.4),
    "beadboard": dict(fw=2.5, rec=2.2, bev=1.6, beads=True),
    "fluted": {},
    "inset": dict(fw=2.0, rec=3.0, bev=2.0),
}


def edge_roll(w, h, depth=2.2, size=3.2):
    yy, xx = np.mgrid[0:h, 0:w].astype(F)
    e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    return -depth * (1 - L.sstep(e, 0, size))


def make_front(s, w, h, style, fin, seed, groove=None, glass=None, interior=None, glass_fin=None):
    """Return (alb, ht, spec, shin) for a w x h door or drawer front."""
    sp_s, sp_n = fin_spec(fin)
    st = STY[style if style in STY else "slab"]
    ht = np.zeros((h, w), F)
    alb = None
    if style in ("slab",):
        alb = ftex(fin, w, h, seed)
        ht = edge_roll(w, h)
    elif style == "fluted":
        alb = ftex(fin, w, h, seed)
        pitch = max(8, int(round(0.95 * s)))
        xc = np.arange(w, dtype=F) - w / 2.0
        f = (xc / pitch) % 1.0
        prof = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1))
        amp = 6.5
        ht = np.tile((amp * prof)[None, :], (h, 1)) + edge_roll(w, h, 1.2, 2.5)
        vall = np.exp(-(np.minimum(f, 1 - f) / 0.07) ** 2)
        alb = alb * (0.86 + 0.14 * np.tile(prof[None, :], (h, 1)) - 0.30 * np.tile(vall[None, :], (h, 1)))[..., None]
    else:
        fw = int(round(st["fw"] * s))
        fw = min(fw, w // 2 - 4, h // 2 - 4)
        pm = np.zeros((h, w), F)
        top = fw
        if st.get("arch"):
            arc = int(round(1.6 * s))
            xs = np.arange(w, dtype=F)
            cx, hw = (w - 1) / 2.0, max((w - 1) / 2.0 - fw, 1)
            ytop = top + arc * np.clip(((xs - cx) / hw) ** 2, 0, 1) ** 1.0
            yy = np.arange(h, dtype=F)[:, None]
            pm = ((yy >= ytop[None, :]) & (yy < h - fw) & (np.arange(w)[None, :] >= fw) & (np.arange(w)[None, :] < w - fw)).astype(F)
        else:
            pm[top:h - fw, fw:w - fw] = 1
        pmb = (pm > 0.5).astype(np.uint8)
        d_in = cv2.distanceTransform(pmb, cv2.DIST_L2, 3)
        d_out = cv2.distanceTransform(1 - pmb, cv2.DIST_L2, 3)
        stile = np.zeros((h, w), F)
        stile[:, :fw] = 1
        stile[:, w - fw:] = 1
        rail = np.clip(1 - pm - stile, 0, 1)
        panel_o = fin.get("po", fin.get("o", "v"))
        a_p = ftex(fin, w, h, seed + 2, panel_o)
        if fin["k"] == "wood":
            a_s = ftex(fin, w, h, seed + 3, "v")
            a_r = ftex(fin, w, h, seed + 4, "h")
        else:
            a_s = a_r = a_p
        alb = a_p * pm[..., None] + a_s * stile[..., None] + a_r * rail[..., None]
        # joint lines where the rails meet the stiles
        seam = np.zeros((h, w), F)
        for yy_ in (top, h - fw):
            seam[max(yy_ - 1, 0):yy_ + 1, :fw] = 1
            seam[max(yy_ - 1, 0):yy_ + 1, w - fw:] = 1
        seam = cv2.GaussianBlur(seam, (0, 0), 0.6)
        if "rise" in st:
            rs = st["rise"]
            ht = rs * L.sstep(d_in, 0, 11.0) - 1.6 * np.exp(-(d_out / 2.6) ** 2) * (1 - pm)
            ht -= 1.0 * np.exp(-(np.minimum(d_in, 6) / 2.0) ** 2) * pm * 0
        else:
            ht = -st["rec"] * L.sstep(d_in, 0, st["bev"] + 0.2) * 1.0
            ht = np.where(pm > 0.5, ht, 0)
        ht = ht + edge_roll(w, h, 1.8, 3.0) - 1.3 * seam
        alb = alb * (1 - 0.16 * seam[..., None])
        if st.get("beads"):
            plank = max(10, int(round(2.4 * s)))
            xc = np.arange(w, dtype=F)
            g = np.abs(((xc / plank) % 1.0) - 0.5) * 2
            groove_p = 2.4 * L.sstep(g, 0.80, 1.0) - 0.9 * np.exp(-((g - .70) / .07) ** 2)
            ht = ht - np.tile(groove_p[None, :], (h, 1)) * pm
            alb = alb * (1 - 0.16 * np.tile(L.sstep(g, 0.88, 1.0)[None, :], (h, 1)) * pm)[..., None]
        if glass:
            pane_ht = -3.0 * L.sstep(d_in, 0, 2.0)
            ht = np.where(pm > 0.5, pane_ht, ht)
            gl = glass_pane(w, h, pm, d_in, seed, glass, interior, s, glass_fin or fin)
            alb = alb * (1 - pm[..., None]) + gl[0] * pm[..., None]
            ht = np.where(gl[1] > 0.5, 0.6 + edge_roll(w, h, 0, 1) * 0, ht)
            alb = np.where(gl[1][..., None] > 0.5, a_s * 0.97, alb)
            sp = np.full((h, w), sp_s, F)
            sh = np.full((h, w), sp_n, F)
            sp = np.where(pm > 0.5, 0.75, sp)
            sh = np.where(pm > 0.5, 70, sh)
            sp = np.where(gl[1] > 0.5, sp_s, sp)
            sh = np.where(gl[1] > 0.5, sp_n, sh)
            return np.clip(alb, 0, 1), ht, sp, sh
    if groove:
        g = int(round(1.0 * s))
        gm = np.zeros((h, w), F)
        if groove == "top":
            gm[:g, :] = 1
            lip = np.zeros((h, w), F)
            lip[g:g + 4, :] = 1
        else:
            gm[h - g:, :] = 1
            lip = np.zeros((h, w), F)
            lip[h - g - 4:h - g, :] = 1
        gm = cv2.GaussianBlur(gm, (0, 0), 0.7)
        ht = ht * (1 - gm) + (-9) * gm
        alb = alb * (1 - 0.72 * gm[..., None])
        ht = ht - 1.5 * cv2.GaussianBlur(lip, (0, 0), 1.0)
    sp = np.full((h, w), sp_s, F)
    sh = np.full((h, w), sp_n, F)
    return np.clip(alb, 0, 1), ht, sp, sh


def interior_tex(w, h, seed, kind="white"):
    r = L.rng(seed)
    base = {"white": (.90, .90, .88), "wood": (.72, .60, .44), "dark": (.20, .20, .21), "sage": (.74, .78, .70)}[kind]
    img = np.empty((h, w, 3), F)
    img[:] = np.array(base, F)
    img *= (0.94 + 0.06 * L.vnoise(h, w, 2, 3, seed))[..., None]
    n = 2
    for k in range(n):
        y = int(h * (0.34 + 0.34 * k)) + int(r.integers(-4, 5))
        t = 5
        img[y:y + t, :] = np.array(base, F) * 1.07
        img[y + t:y + t + 18, :] *= np.linspace(0.62, 1.0, 18)[:, None, None]
        # things on the shelf
        x = int(w * 0.07)
        while x < w * 0.88:
            kind_o = int(r.integers(0, 4))
            cw = int(r.integers(int(w * .10), int(w * .20)))
            tone = [(.95, .94, .91), (.86, .87, .86), (.70, .72, .72), (.58, .42, .34), (.30, .36, .45), (.62, .68, .58)][int(r.integers(0, 6))]
            if kind_o == 0:       # stack of plates
                for j in range(int(r.integers(3, 6))):
                    yy0 = y - 6 * (j + 1)
                    cv2.ellipse(img, (x + cw // 2, yy0), (cw // 2, 4), 0, 0, 360, tuple(float(v * (1 - 0.02 * j)) for v in tone), -1, cv2.LINE_AA)
            elif kind_o == 1:     # mugs
                for j in range(int(r.integers(2, 4))):
                    mx = x + j * int(cw * .42)
                    cv2.rectangle(img, (mx, y - 22), (mx + int(cw * .32), y), tuple(float(v) for v in tone), -1, cv2.LINE_AA)
                    cv2.ellipse(img, (mx + int(cw * .32), y - 12), (5, 7), 0, -90, 90, tuple(float(v) for v in tone), 2, cv2.LINE_AA)
            elif kind_o == 2:     # glasses
                for j in range(int(r.integers(2, 5))):
                    gx = x + j * int(cw * .26)
                    cv2.rectangle(img, (gx, y - 30), (gx + int(cw * .18), y), (.82, .88, .90), -1, cv2.LINE_AA)
            else:                 # bowl
                cv2.ellipse(img, (x + cw // 2, y - 6), (cw // 2, 12), 0, 0, 180, tuple(float(v) for v in tone), -1, cv2.LINE_AA)
            x += cw + int(r.integers(6, int(w * .08) + 7))
    return np.clip(img, 0, 1)


def glass_pane(w, h, pm, d_in, seed, mode, interior, s, fin):
    """Return (albedo, bar_mask) for the glass area. mode: clear | grid | reeded."""
    inner = interior_tex(w, h, seed + 11, interior or "white")
    bars = np.zeros((h, w), F)
    ys, xs = np.where(pm > 0.5)
    if mode == "grid" and len(xs):
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        bw = max(5, int(round(0.62 * s)))
        for k in (1, 2):
            cx = int(x0 + (x1 - x0) * k / 3)
            bars[y0:y1 + 1, cx - bw // 2:cx - bw // 2 + bw] = 1
        for k in (1,):
            cy = int(y0 + (y1 - y0) * k / 2)
            bars[cy - bw // 2:cy - bw // 2 + bw, x0:x1 + 1] = 1
        bars *= pm
    if mode == "reeded":
        inner = cv2.GaussianBlur(inner, (0, 0), sigmaX=7, sigmaY=1.2)
        inner = inner * 0.55 + 0.45 * np.array([.93, .95, .95], F)
        pitch = max(6, int(round(0.62 * s)))
        xs_ = np.arange(w, dtype=F)
        stripe = 0.5 + 0.5 * np.cos(2 * np.pi * xs_ / pitch)
        inner = inner * (0.90 + 0.10 * stripe)[None, :, None]
    else:
        inner = inner * np.array([.95, .97, .98], F) * 0.93 + 0.04
    # soft diagonal reflection
    yy, xx = np.mgrid[0:h, 0:w].astype(F)
    diag = (xx * 0.55 + yy * 0.35) / max(w, 1)
    streak = np.exp(-((diag - 0.42) / 0.07) ** 2) * 0.13 + np.exp(-((diag - 0.75) / 0.03) ** 2) * 0.08
    inner = inner + streak[..., None]
    inner = inner * (1 - 0.22 * np.exp(-(np.minimum(d_in, 12) / 5.0) ** 2))[..., None]   # shadow inside the frame
    return np.clip(inner, 0, 1), bars


# ----------------------------------------------------------------------------------------------------------------
# Hardware
# ----------------------------------------------------------------------------------------------------------------
def _mask_patch(w, h, draw_fn, ss=4):
    im = Image.new("L", (w * ss, h * ss), 0)
    draw_fn(ImageDraw.Draw(im), ss)
    im = im.resize((w, h), Image.LANCZOS)
    return np.asarray(im, F) / 255.0


def hardware(S, kind, metal, cx, cy, length=None, orient="h", s=SC, seed=0):
    col = L.METALS[metal]
    pad = 8
    if kind == "bar":
        th = 0.52 * s
        if orient == "h":
            pw, ph = int(length + 2 * pad), int(th + 2 * pad)
        else:
            pw, ph = int(th + 2 * pad), int(length + 2 * pad)

        def dr(d, ss):
            r = th * ss / 2
            d.rounded_rectangle([pad * ss, pad * ss, (pw - pad) * ss, (ph - pad) * ss], radius=r, fill=255)
        m = _mask_patch(pw, ph, dr)
        R = th / 2
    elif kind == "knob":
        dia = 1.25 * s
        pw = ph = int(dia + 2 * pad)

        def dr(d, ss):
            d.ellipse([pad * ss, pad * ss, (pw - pad) * ss, (ph - pad) * ss], fill=255)
        m = _mask_patch(pw, ph, dr)
        R = dia / 2
    elif kind == "cup":
        wd, hd = 3.4 * s, 1.55 * s
        pw, ph = int(wd + 2 * pad), int(hd + 2 * pad)

        def dr(d, ss):
            d.pieslice([pad * ss, (pad - hd) * ss, (pw - pad) * ss, (pad + hd) * ss], 0, 180, fill=255)
        m = _mask_patch(pw, ph, dr)
        R = 3.2
    elif kind == "edge":
        th = 0.62 * s
        if orient == "h":
            pw, ph = int(length + 2 * pad), int(th + 2 * pad)
        else:
            pw, ph = int(th + 2 * pad), int(length + 2 * pad)

        def dr(d, ss):
            d.rounded_rectangle([pad * ss, pad * ss, (pw - pad) * ss, (ph - pad) * ss], radius=2 * ss, fill=255)
        m = _mask_patch(pw, ph, dr)
        R = 3.0
    else:
        return
    mb = (m > 0.5).astype(np.uint8)
    dt = cv2.distanceTransform(mb, cv2.DIST_L2, 3)
    prof = np.sqrt(np.clip(R * R - (R - np.minimum(dt, R)) ** 2, 0, None)) if kind in ("bar", "knob", "cup") else 3.0 * L.sstep(dt, 0, 3.0)
    ht = (prof + 9.0).astype(F)
    if kind == "cup":
        inner = cv2.erode(mb, np.ones((3, 3), np.uint8), iterations=4).astype(F)
        inner = np.roll(inner, -3, axis=0)
        ht = ht - 7.0 * cv2.GaussianBlur(inner, (0, 0), 1.2)
    mc = np.empty((ph, pw, 3), F)
    mc[:] = np.array(col, F)
    streak = L.vnoise(ph, pw, max(pw / 18.0, 1.5), ph * 2.0, seed + 3)
    mc *= (1 + 0.07 * (streak - .5))[..., None]
    if kind == "cup":
        mc *= (1 - 0.55 * cv2.GaussianBlur(inner, (0, 0), 1.2))[..., None]
    x0, y0 = int(round(cx - pw / 2)), int(round(cy - ph / 2))
    sh = dict(dx=3, dy=5, blur=2.6, k=0.55)
    S.put(x0, y0, ht=ht, mask=m, shadow=sh, metal=1.0, mcol=mc, spec=0, ht_mode="set")


def place_hw(S, hw, fr, s=SC, seed=0):
    if not hw:
        return
    kind, metal = hw
    x0, y0, x1, y1 = fr["rect"]
    w, h = x1 - x0, y1 - y0
    role, hinge = fr["role"], fr.get("hinge", "R")
    cx_mid, cy_mid = (x0 + x1) / 2, (y0 + y1) / 2
    if role == "drawer":
        if kind == "bar":
            hardware(S, "bar", metal, cx_mid, cy_mid, np.clip(0.40 * w, 6 * s, 13 * s), "h", s, seed)
        elif kind == "knob":
            hardware(S, "knob", metal, cx_mid, cy_mid, None, "h", s, seed)
        elif kind == "cup":
            hardware(S, "cup", metal, cx_mid, y0 + 0.20 * h + 3, None, "h", s, seed)
        elif kind == "edge":
            hardware(S, "edge", metal, cx_mid, y0 + 0.32 * s, np.clip(0.34 * w, 5 * s, 10 * s), "h", s, seed)
        return
    px = x1 - 2.1 * s if hinge == "L" else x0 + 2.1 * s
    if role == "door_base":
        if kind == "bar":
            ln = float(np.clip(0.26 * h, 5 * s, 8.5 * s))
            hardware(S, "bar", metal, px, y0 + 2.2 * s + ln / 2, ln, "v", s, seed)
        elif kind in ("knob", "cup"):
            hardware(S, "knob", metal, px, y0 + 2.6 * s, None, "h", s, seed)
        elif kind == "edge":
            hardware(S, "edge", metal, px, y0 + 0.32 * s + 2, 5.5 * s, "h", s, seed)
    elif role == "door_upper":
        if kind == "bar":
            ln = float(np.clip(0.20 * h, 5 * s, 8.5 * s))
            hardware(S, "bar", metal, px, y1 - 2.2 * s - ln / 2, ln, "v", s, seed)
        elif kind in ("knob", "cup"):
            hardware(S, "knob", metal, px, y1 - 2.6 * s, None, "h", s, seed)
        elif kind == "edge":
            hardware(S, "edge", metal, px, y1 - 0.32 * s - 2, 5.5 * s, "h", s, seed)


# ----------------------------------------------------------------------------------------------------------------
# Layout helpers
# ----------------------------------------------------------------------------------------------------------------
def split_bay(kind, xa, xb, ya, yb, s, gap, edges=(0, 0, 0, 0)):
    """Return front rects (x0,y0,x1,y1,role,hinge) filling a bay. ya is the top edge, yb the bottom edge.
    edges = (left, top, right, bottom): 1 when a gap should also be left on that outer side of the bay."""
    g = gap / 2.0
    out = []
    el, et, er, eb = edges

    def R(x0, y0, x1, y1, role, hinge="R"):
        gl = g if (x0 > xa + 0.5 or el) else 0
        gr = g if (x1 < xb - 0.5 or er) else 0
        gt = g if (y0 > ya + 0.5 or et) else 0
        gb = g if (y1 < yb - 0.5 or eb) else 0
        out.append(dict(rect=(int(round(x0 + gl)), int(round(y0 + gt)), int(round(x1 - gr)), int(round(y1 - gb))), role=role, hinge=hinge))
    wmid = (xa + xb) / 2
    if kind == "dd":         # one drawer over a pair of doors
        dh = 6.0 * s
        R(xa, ya, xb, ya + dh, "drawer")
        R(xa, ya + dh, wmid, yb, "door_base", "L")
        R(wmid, ya + dh, xb, yb, "door_base", "R")
    elif kind == "ddd":      # three drawers
        tot = yb - ya
        h1, h2 = 0.215 * tot, 0.30 * tot
        R(xa, ya, xb, ya + h1, "drawer")
        R(xa, ya + h1, xb, ya + h1 + h2, "drawer")
        R(xa, ya + h1 + h2, xb, yb, "drawer")
    elif kind == "dd2":      # two drawers
        tot = yb - ya
        R(xa, ya, xb, ya + 0.38 * tot, "drawer")
        R(xa, ya + 0.38 * tot, xb, yb, "drawer")
    elif kind == "pair":     # two full height doors
        R(xa, ya, wmid, yb, "door_base", "L")
        R(wmid, ya, xb, yb, "door_base", "R")
    elif kind == "uu":       # upper pair
        R(xa, ya, wmid, yb, "door_upper", "L")
        R(wmid, ya, xb, yb, "door_upper", "R")
    elif kind == "d":
        R(xa, ya, xb, yb, "door_base", "R")
    return out


def bg_color(lum):
    return (0.905, 0.895, 0.870) if lum < 0.55 else (0.848, 0.838, 0.812)


def fin_lum(fin):
    if fin["k"] == "paint":
        c = L.PAINT[fin["c"]]
    else:
        c = L.WOODS[fin["w"]]["stops"][1][1]
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def paint_fronts(S, fronts, style, fin, seed, groove, hw, s, glass=None, interior=None, glass_fin=None, inset=False, role_groove=None):
    for i, fr in enumerate(fronts):
        x0, y0, x1, y1 = fr["rect"]
        w, h = x1 - x0, y1 - y0
        gr = None
        if groove:
            gr = "top" if fr["role"] in ("drawer", "door_base") else "bottom"
        use_style = style
        if fr["role"] == "drawer" and style in ("raised", "cathedral", "beadboard", "mission", "shaker", "slim", "inset") and h < 9 * s:
            use_style = "slab" if style in ("raised", "cathedral", "beadboard") else style
        if fr["role"] == "drawer" and style in ("shaker", "slim", "mission", "inset") and h < 8 * s:
            use_style = style   # shaker drawer fronts are normal shaker, just short
        gl = glass if fr["role"] == "door_upper" else None
        a, ht, sp, sh = make_front(s, w, h, use_style, fin, seed * 17 + i * 5 + 1, gr, gl, interior, glass_fin)
        S.put(x0, y0, a, ht, sp, sh, shadow=dict(dx=1, dy=2, blur=1.8, k=0.30), metal=0.0)
        place_hw(S, hw, fr, s, seed + i)


def toe_and_carcass(S, x0, y0, x1, y1):
    h, w = int(y1 - y0), int(x1 - x0)
    a = np.empty((h, w, 3), F)
    a[:] = (.055, .055, .058)
    S.put(int(x0), int(y0), a, np.full((h, w), 10, F), 0.0, 8)


def stone_block(S, x0, y0, x1, y1, key, seed, ht=0.0, shadow=None, lighten=1.0):
    w, h = int(x1 - x0), int(y1 - y0)
    if w <= 0 or h <= 0:
        return
    a = L.stone(h, w, seed, key) * lighten
    S.put(int(x0), int(y0), np.clip(a, 0, 1), np.full((h, w), ht, F), 0.30, 40, shadow=shadow)


def counter(S, x0, x1, ytop, stone_key, seed, s):
    th = int(round(1.5 * s))
    w = int(x1 - x0)
    a = L.stone(th, w, seed + 40, stone_key)
    prof = (5.0 * L.sstep(np.arange(th, dtype=F), 0, 3.5))[:, None] * np.ones((1, w), F)
    ht = prof + 14
    ht -= 4.0 * L.sstep(np.arange(th, dtype=F)[::-1], 0, 3.0)[:, None]
    S.put(int(x0), int(ytop), a, ht, 0.55, 55, shadow=dict(dx=0, dy=14, blur=8, k=0.62))
    # the sliver of worktop you see from standing height
    sl = 8
    t = np.clip(L.stone(sl, w, seed + 41, stone_key) * 1.035 + 0.018, 0, 1)
    S.put(int(x0), int(ytop) - sl, t, np.full((sl, w), 15.0, F), 0.30, 40)


def finish_image(S, out_path, lite=True):
    img = render_light(S)
    # gentle studio grading + grain
    r = L.rng(12345)
    img = img + (r.random((H, W, 1)).astype(F) - .5) * 0.010
    img = np.clip(img, 0, 1)
    u8 = (img * 255 + .5).astype(np.uint8)
    big = cv2.resize(u8, (900, 1125), interpolation=cv2.INTER_AREA)
    sm = cv2.resize(u8, (440, 550), interpolation=cv2.INTER_AREA)
    Image.fromarray(big).save(out_path, "WEBP", quality=84, method=6)
    Image.fromarray(sm).save(str(out_path).replace(".webp", "-sm.webp"), "WEBP", quality=80, method=6)


# ----------------------------------------------------------------------------------------------------------------
# Scenes
# ----------------------------------------------------------------------------------------------------------------
def scene_run(cfg, pantry=False):
    s = SC
    lower = cfg["lower"]
    upper = cfg.get("upper") or lower
    wall = bg_color(min(fin_lum(lower), fin_lum(upper)) if not cfg.get("wall_dark") else 0.2)
    S = Scene(wall)
    seed = cfg.get("seed", 1)
    ox = (W - 60 * s) / 2.0
    fy = H - 66
    X = lambda i: ox + i * s
    Y = lambda i: fy - i * s
    gap = max(3, int(round(0.22 * s)))
    inset = cfg.get("inset", False)
    # floor
    fl = np.empty((H - int(fy), W, 3), F)
    fl[:] = np.array((.79, .765, .73), F) * np.linspace(1.0, .88, H - int(fy))[:, None, None]
    S.put(0, int(fy), fl, np.zeros((H - int(fy), W), F), 0.06, 12, metal=0.0)
    layout = cfg.get("layout", "A")
    uppers = cfg.get("upper_mode", "doors")
    xl, xr = X(0), X(60)
    if pantry:
        xl2 = X(30)
    else:
        xl2 = xl
    # backsplash slab
    bs_top = Y(84) if uppers in ("open", "none") else Y(54)
    bs_bot = Y(36)
    if uppers != "none" or True:
        stone_block(S, xl2, bs_top, xr, bs_bot, cfg.get("stone", "white_grey"), seed + 3, ht=0.0)
    if uppers in ("open", "none") and cfg.get("shelf") is not False and uppers == "open":
        # two floating shelves
        for k, yi in enumerate((50, 66)):
            sx0, sx1 = (xl2 + 3 * s), xr - 3 * s
            hh = int(round(1.6 * s))
            a = ftex(cfg.get("shelf_fin", cfg["lower"]), int(sx1 - sx0), hh, seed + 70 + k, "h")
            S.put(int(sx0), int(Y(yi)), a, np.full((hh, int(sx1 - sx0)), 18, F), 0.18, 18, shadow=dict(dx=4, dy=16, blur=10, k=0.55))
    # --- base run
    toe_and_carcass(S, xl, Y(34.5), xr, Y(4.5))
    kick = np.empty((int(4.5 * s), int(xr - xl), 3), F)
    kick[:] = (.11, .105, .10)
    S.put(int(xl), int(Y(4.5)), kick, np.full((kick.shape[0], kick.shape[1]), 2, F), 0.0, 8)
    # the fronts
    seed_b = seed * 3
    bays = []
    if pantry:
        bays_base = [("dd", 30, 60)]
    else:
        bays_base = [("dd", 0, 30), ("ddd", 30, 60)] if layout == "A" else (
            [("ddd", 0, 30), ("ddd", 30, 60)] if layout == "B" else [("dd", 0, 30), ("dd", 30, 60)])
    fronts = []
    for kind, a, b in bays_base:
        fronts += split_bay(kind, X(a), X(b), Y(34.5), Y(4.5), s, gap, (a > 0, 0, b < 60, 1))
    gr = cfg.get("groove", False)
    glass_mode = cfg.get("glass")
    paint_fronts(S, fronts, cfg["style"], lower, seed_b, gr, cfg.get("hw"), s)
    # tall unit (pantry)
    if pantry:
        toe_and_carcass(S, X(0), Y(84), X(30), Y(4.5))
        S.put(int(X(0)), int(Y(4.5)), kick[:, :int(30 * s)], np.full((kick.shape[0], int(30 * s)), 2, F), 0.0, 8)
        tf = split_bay("pair", X(0), X(30), Y(32), Y(4.5), s, gap, (0, 1, 1, 1))
        for f in tf:
            f["role"] = "door_base"
        tu = split_bay("uu", X(0), X(30), Y(84), Y(32), s, gap, (0, 0, 1, 1))
        for f in tu:
            f["role"] = "door_upper"
        tall = tf + tu
        paint_fronts(S, tall, cfg.get("tall_style", cfg["style"]), upper if cfg.get("tall_fin_upper") else lower, seed_b + 91, gr, cfg.get("hw_upper") or cfg.get("hw"), s,
                     glass=cfg.get("tall_glass"), interior=cfg.get("interior"), glass_fin=cfg.get("glass_fin"))
    # worktop
    cx0 = X(30) - 0.8 * s if pantry else X(0) - 0.8 * s
    counter(S, cx0, X(60) + 0.8 * s, Y(36), cfg.get("stone", "white_grey"), seed + 5, s)
    # --- uppers
    if uppers in ("doors", "glass"):
        ux0 = X(30) if pantry else X(0)
        toe_and_carcass(S, ux0, Y(84), X(60), Y(54))
        up = []
        bays_u = [(30, 60)] if pantry else [(0, 30), (30, 60)]
        for a, b in bays_u:
            up += split_bay("uu", X(a), X(b), Y(84), Y(54), s, gap, (a > 0, 0, b < 60, 0))
        ustyle = cfg.get("upper_style") or cfg["style"]
        paint_fronts(S, up, ustyle, upper, seed_b + 55, gr, cfg.get("hw_upper") or cfg.get("hw"), s,
                     glass=glass_mode if uppers == "glass" else None, interior=cfg.get("interior"), glass_fin=cfg.get("glass_fin"))
        # shadow of the uppers on the backsplash
        m = np.ones((int(Y(54) - Y(84)), int(X(60) - ux0)), F)
        S.cast(int(ux0), int(Y(84)), m, dx=5, dy=18, blur=14, k=0.52)
    return S


def scene_island(cfg):
    s = 17.0
    lower = cfg["lower"]
    wall = bg_color(fin_lum(lower))
    S = Scene(wall)
    seed = cfg.get("seed", 1)
    iw = 54.0
    ox = (W - iw * s) / 2.0
    fy = H - 120
    X = lambda i: ox + i * s
    Y = lambda i: fy - i * s
    gap = max(3, int(round(0.2 * s)))
    fl = np.empty((H - int(fy), W, 3), F)
    fl[:] = np.array((.79, .765, .73), F) * np.linspace(1.0, .88, H - int(fy))[:, None, None]
    S.put(0, int(fy), fl, np.zeros((H - int(fy), W), F), 0.06, 12, metal=0.0)
    # wall panel: a slab of stone behind
    # pendants
    pm = cfg.get("pendant", "brass")
    for cxi in (iw * 0.27, iw * 0.73):
        cx = X(cxi)
        top_y = int(fy - (36 + 30) * s * 0.0 + 0)
        pend(S, cx, 0, 300, 250, pm)
    toe_and_carcass(S, X(0), Y(34.5), X(iw), Y(4.5))
    kick = np.empty((int(4.5 * s), int(iw * s), 3), F)
    kick[:] = (.11, .105, .10)
    S.put(int(X(0)), int(Y(4.5)), kick, np.full((kick.shape[0], kick.shape[1]), 2, F), 0.0, 8)
    layout = cfg.get("layout", "A")
    fronts = []
    if layout == "A":
        fronts += split_bay("pair", X(0), X(27), Y(34.5), Y(4.5), s, gap, (0, 0, 1, 1))
        fronts += split_bay("pair", X(27), X(54), Y(34.5), Y(4.5), s, gap, (1, 0, 0, 1))
    else:
        fronts += split_bay("dd", X(0), X(27), Y(34.5), Y(4.5), s, gap, (0, 0, 1, 1))
        fronts += split_bay("ddd", X(27), X(54), Y(34.5), Y(4.5), s, gap, (1, 0, 0, 1))
    paint_fronts(S, fronts, cfg["style"], lower, seed * 3, cfg.get("groove", False), cfg.get("hw"), s)
    counter(S, X(-1.5), X(iw + 1.5), Y(36), cfg.get("counter", "white_grey"), seed + 5, s)
    return S


def pend(S, cx, y0, y1, w, kind):
    # a simple dome pendant on a cord
    col = L.METALS["brass"] if kind == "brass" else L.METALS["matte_black"]
    cord_w = 4
    cord = np.ones((y1 - y0, cord_w), F)
    mc = np.empty((y1 - y0, cord_w, 3), F)
    mc[:] = (.05, .05, .05)
    S.put(int(cx - cord_w / 2), y0, ht=np.full((y1 - y0, cord_w), 14, F), mask=cord, metal=1.0, mcol=mc, spec=0)
    hh = int(w * 0.46)
    pw, ph = int(w + 16), int(hh + 20)

    def dr(d, ss):
        d.pieslice([8 * ss, 8 * ss, (pw - 8) * ss, (8 + 2 * hh) * ss], 180, 360, fill=255)
        d.rectangle([8 * ss, (8 + hh - 3) * ss, (pw - 8) * ss, (8 + hh + 3) * ss], fill=255)
    m = _mask_patch(pw, ph, dr)
    mb = (m > 0.5).astype(np.uint8)
    dt = cv2.distanceTransform(mb, cv2.DIST_L2, 3)
    yy, xx = np.mgrid[0:ph, 0:pw].astype(F)
    u = (xx - pw / 2) / (w / 2)
    v = (yy - 8) / hh
    dome = np.sqrt(np.clip(1 - u * u, 0, 1)) * np.sqrt(np.clip(1 - np.clip(v, 0, 1) ** 2 * 0.0, 0, 1))
    ht = (dome * 46 + 8).astype(F)
    mc2 = np.empty((ph, pw, 3), F)
    mc2[:] = np.array(col, F)
    S.put(int(cx - pw / 2), y1 - 8, ht=ht, mask=m, shadow=dict(dx=6, dy=14, blur=12, k=0.35), metal=1.0, mcol=mc2, spec=0)
    # warm glow under the shade
    gy, gx = np.mgrid[0:260, 0:int(w * 1.6)].astype(F)
    gg = np.exp(-(((gx - w * 0.8) / (w * 0.55)) ** 2 + ((gy - 0) / 170.0) ** 2))
    x0 = int(cx - w * 0.8)
    y_0 = y1 - 8 + hh
    hh_, ww_ = gg.shape
    tgt = (slice(y_0, min(y_0 + hh_, H)), slice(max(x0, 0), min(x0 + ww_, W)))
    gsl = gg[:tgt[0].stop - tgt[0].start, (tgt[1].start - x0):(tgt[1].start - x0) + (tgt[1].stop - tgt[1].start)]
    S.glow[tgt] += gsl[..., None] * np.array([.30, .22, .11], F)


def scene_vanity(cfg):
    s = SC
    lower = cfg["lower"]
    wall = (0.835, 0.825, 0.800) if fin_lum(lower) > 0.5 else (0.875, 0.865, 0.840)
    S = Scene(wall)
    seed = cfg.get("seed", 1)
    vw = 48.0
    ox = (W - vw * s) / 2.0
    fy = H - 66
    X = lambda i: ox + i * s
    Y = lambda i: fy - i * s
    gap = max(3, int(round(0.22 * s)))
    # tile wall (vertical stack)
    tw, th = 38, 152
    hh, ww = int(fy), W
    yy, xx = np.mgrid[0:hh, 0:ww]
    tid = (yy // th) * 100 + (xx // tw)
    r = L.rng(seed + 31)
    var = r.random(tid.max() + 1 if tid.max() < 10 ** 6 else 1)
    rnd_t = np.zeros((hh, ww), F)
    ids = (yy // th) * (ww // tw + 1) + (xx // tw)
    var = r.random(int(ids.max()) + 1).astype(F)
    rnd_t = var[ids]
    grout = ((yy % th) < 3) | ((xx % tw) < 3)
    ta = np.empty((hh, ww, 3), F)
    tc = np.array(cfg.get("tile", (.88, .875, .85)), F)
    ta[:] = tc
    ta *= (0.965 + 0.05 * rnd_t)[..., None]
    ta *= (0.94 + 0.06 * L.vnoise(hh, ww, 3, 4, seed + 32))[..., None]
    ta[grout] *= 0.80
    tht = np.where(grout, -2.0, 0.0).astype(F)
    S.put(0, 0, ta, tht, 0.35, 38)
    fl = np.empty((H - int(fy), W, 3), F)
    fl[:] = np.array((.74, .715, .685), F) * np.linspace(1.0, .86, H - int(fy))[:, None, None]
    S.put(0, int(fy), fl, np.zeros((H - int(fy), W), F), 0.06, 12, metal=0.0)
    # mirror
    mir = cfg.get("mirror", "oval")
    mw, mh = int(30 * s), int(40 * s)
    mx, my = int(X(vw / 2) - mw / 2), int(Y(86))
    frame_col = L.METALS[cfg.get("metal", "brass")]

    def mdr(d, ss):
        if mir == "oval":
            d.ellipse([6 * ss, 6 * ss, (mw + 6) * ss, (mh + 6) * ss], fill=255)
        else:
            d.rounded_rectangle([6 * ss, 6 * ss, (mw + 6) * ss, (mh + 6) * ss], radius=int(2.2 * s) * ss, fill=255)
    m_out = _mask_patch(mw + 12, mh + 12, mdr)

    def mdr_in(d, ss):
        if mir == "oval":
            d.ellipse([12 * ss, 12 * ss, (mw) * ss, (mh) * ss], fill=255)
        else:
            d.rounded_rectangle([12 * ss, 12 * ss, mw * ss, mh * ss], radius=int(1.9 * s) * ss, fill=255)
    m_in = _mask_patch(mw + 12, mh + 12, mdr_in)
    ring = np.clip(m_out - m_in, 0, 1)
    mrg = np.empty((mh + 12, mw + 12, 3), F)
    yyy, xxx = np.mgrid[0:mh + 12, 0:mw + 12].astype(F)
    gradm = 0.88 + 0.10 * (1 - yyy / (mh + 12.0)) - 0.04 * (xxx / (mw + 12.0))
    mrg[:] = np.array((.80, .83, .85), F)
    mrg *= gradm[..., None]
    diag = (xxx * .6 + yyy * .4) / (mw + 12.0)
    mrg += (np.exp(-((diag - .42) / .06) ** 2) * .12 + np.exp(-((diag - .66) / .025) ** 2) * .07)[..., None]
    S.put(mx - 6, my - 6, mrg, np.full((mh + 12, mw + 12), 2, F), 0.55, 60, mask=m_in, shadow=dict(dx=6, dy=10, blur=9, k=0.35))
    dt = cv2.distanceTransform((ring > 0.5).astype(np.uint8), cv2.DIST_L2, 3)
    Rr = 4.0
    rht = (np.sqrt(np.clip(Rr * Rr - (Rr - np.minimum(dt, Rr)) ** 2, 0, None)) + 6).astype(F)
    mcr = np.empty((mh + 12, mw + 12, 3), F)
    mcr[:] = np.array(frame_col, F)
    S.put(mx - 6, my - 6, ht=rht, mask=ring, metal=1.0, mcol=mcr, spec=0)
    # vanity carcass (floating) and fronts
    top_i, bot_i = 33.0, 12.0
    toe_and_carcass(S, X(0), Y(top_i), X(vw), Y(bot_i))
    layout = cfg.get("layout", "A")
    fronts = []
    if layout == "A":
        fronts += split_bay("dd2", X(0), X(vw / 2), Y(top_i), Y(bot_i), s, gap, (0, 0, 1, 0))
        fronts += split_bay("dd2", X(vw / 2), X(vw), Y(top_i), Y(bot_i), s, gap, (1, 0, 0, 0))
    else:
        fronts += split_bay("dd", X(0), X(vw / 2), Y(top_i), Y(bot_i), s, gap, (0, 0, 1, 0))
        fronts += split_bay("dd", X(vw / 2), X(vw), Y(top_i), Y(bot_i), s, gap, (1, 0, 0, 0))
    paint_fronts(S, fronts, cfg["style"], lower, seed * 3, cfg.get("groove", False), cfg.get("hw"), s)
    # shadow under the floating vanity
    m = np.ones((int(Y(bot_i) - Y(top_i)), int(vw * s)), F)
    S.cast(int(X(0)), int(Y(top_i)), m, dx=6, dy=26, blur=18, k=0.50)
    # stone top and splash
    counter(S, X(-0.8), X(vw + 0.8), Y(34.5), cfg.get("stone", "white_grey"), seed + 5, s)
    stone_block(S, X(-0.8), Y(40.5), X(vw + 0.8), Y(34.5) - 8, cfg.get("stone", "white_grey"), seed + 6, ht=3.0, shadow=dict(dx=3, dy=8, blur=6, k=0.4))
    # faucet seen from the front: base, column, lever and the end of the spout
    fm = cfg.get("metal", "brass")
    fx, fyb = X(vw / 2), Y(40.5)
    pw_, ph_ = 150, 260
    ox_, oy_ = int(fx - 75), int(fyb - 215)

    def fdr(d, ss):
        d.rounded_rectangle([48 * ss, 192 * ss, 102 * ss, 212 * ss], radius=6 * ss, fill=255)     # base plate
        d.rounded_rectangle([60 * ss, 70 * ss, 90 * ss, 198 * ss], radius=10 * ss, fill=255)       # column
        d.rounded_rectangle([54 * ss, 56 * ss, 96 * ss, 86 * ss], radius=14 * ss, fill=255)        # head
        d.rounded_rectangle([88 * ss, 40 * ss, 138 * ss, 54 * ss], radius=6 * ss, fill=255)        # lever
    fmk = _mask_patch(pw_, ph_, fdr)
    fdt = cv2.distanceTransform((fmk > 0.5).astype(np.uint8), cv2.DIST_L2, 3)
    Rf = 11.0
    fht = (np.sqrt(np.clip(Rf * Rf - (Rf - np.minimum(fdt, Rf)) ** 2, 0, None)) + 12).astype(F)
    fmc = np.empty((ph_, pw_, 3), F)
    fmc[:] = np.array(L.METALS[fm], F)
    S.put(ox_, oy_, ht=fht, mask=fmk, shadow=dict(dx=5, dy=8, blur=5, k=0.4), metal=1.0, mcol=fmc, spec=0)
    # soft light under the vanity
    g = np.exp(-((np.arange(0, 170, dtype=F)) / 55.0))[:, None] * np.ones((1, int(vw * s)), F)
    x0, y0 = int(X(0)), int(Y(bot_i)) + 4
    S.glow[y0:y0 + g.shape[0], x0:x0 + g.shape[1]] += g[..., None] * np.array([.10, .075, .04], F)
    return S


def render(cfg, out_path):
    sc = cfg.get("scene", "run")
    if sc == "run":
        S = scene_run(cfg)
    elif sc == "pantry":
        S = scene_run(cfg, pantry=True)
    elif sc == "island":
        S = scene_island(cfg)
    elif sc == "vanity":
        S = scene_vanity(cfg)
    else:
        raise ValueError(sc)
    # warm light under wall cabinets
    if cfg.get("upper_mode", "doors") in ("doors", "glass") and sc in ("run", "pantry"):
        s = SC
        ox = (W - 60 * s) / 2.0
        fy = H - 66
        x0 = int(ox + (30 * s if sc == "pantry" else 0))
        x1 = int(ox + 60 * s)
        y0 = int(fy - 54 * s)
        g = np.exp(-((np.arange(0, 190, dtype=F)) / 70.0))[:, None] * np.ones((1, x1 - x0), F)
        S.glow[y0:y0 + g.shape[0], x0:x1] += g[..., None] * np.array([.115, .085, .045], F)
    finish_image(S, out_path)


# ----------------------------------------------------------------------------------------------------------------
if __name__ == "__main__":
    args = sys.argv[1:]
    data = _load("cabinet_data", "cabinet_data.py")
    outdir = ROOT / "images" / "cabinets"
    outdir.mkdir(parents=True, exist_ok=True)
    only = set(a for a in args if not a.startswith("-"))
    for c in data.CABINETS:
        if only and c["slug"] not in only:
            continue
        render(dict(c["r"], seed=c.get("seed", 1)), outdir / f"{c['slug']}.webp")
        print("ok", c["slug"], flush=True)
