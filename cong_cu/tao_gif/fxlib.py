"""Thu vien hieu ung (fx) cho facekit. Moi ham: fn(ctx, p, **kw), p = tien do 0..1 trong khoang thoi gian cua fx."""
import math
from PIL import Image, ImageDraw, ImageChops, ImageFilter
from facekit import *

def fx(layer='under'):
    def deco(f): f.layer = layer; return f
    return deco

def _fade(p, a=0.1, b=0.1):
    return clamp(p / a if a > 0 else 1) * clamp((1 - p) / b if b > 0 else 1)

def _geom(ctx): return face_geom(ctx.st)

def _star(d, x, y, r, col, rot=0.0):
    pts = []
    for i in range(8):
        rr = r if i % 2 == 0 else r * 0.3
        a = rot + i * math.pi / 4
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=col)

def _heart(d, x, y, r, col):
    d.ellipse([x - r * 1.05, y - r * .85, x + r * .05, y + r * .25], fill=col)
    d.ellipse([x - r * .05, y - r * .85, x + r * 1.05, y + r * .25], fill=col)
    d.polygon([(x - r, y - r * .15), (x + r, y - r * .15), (x, y + r * 1.15)], fill=col)

import facekit as _fk
def _text(ctx, xy, s, col, size, kind='latin', layer='L', outline=None, anchor='mm'):
    if _fk.MONO: size = max(size, 40); outline = None
    d = ctx.dL if layer == 'L' else ctx.dB
    f = font(int(size), kind)
    if outline:
        d.text(xy, s, font=f, fill=outline, anchor=anchor, stroke_width=max(3, int(size / 10)), stroke_fill=outline)
    d.text(xy, s, font=f, fill=col, anchor=anchor)

# ---------------------------------------------------------------- nho, quanh mat
@fx('over')
def tears(ctx, p, strength=1.0):
    cxL, cxR, cy, mx, my, sc = _geom(ctx); d = ctx.dL; a = _fade(p, .08, .1) * strength
    for cx in (cxL, cxR):
        w = 34 * sc
        top = cy + 10 * sc
        col = lerpc((0, 0, 0), (90, 200, 255), a)
        d.rectangle([cx - w, top, cx + w, H], fill=col)
        for k in range(6):
            y = top + ((ctx.t * 260 + k * 55) % (H - top))
            d.rectangle([cx - w + 6, y, cx + w - 6, y + 10], fill=lerpc((0, 0, 0), (200, 240, 255), a))

@fx('over')
def tear_drop(ctx, p, side=1):
    cxL, cxR, cy, mx, my, sc = _geom(ctx)
    x = (cxR if side > 0 else cxL) + 30 * side * sc; y = cy + 40 * sc + p * 120
    ctx.dL.ellipse([x - 9, y - 9, x + 9, y + 14], fill=(110, 210, 255)); ctx.dL.polygon([(x - 8, y), (x + 8, y), (x, y - 20)], fill=(110, 210, 255))

@fx('over')
def sweat(ctx, p, side=1):
    cxL, cxR, cy, mx, my, sc = _geom(ctx)
    x = (cxR if side > 0 else cxL) + 75 * side * sc; y = cy - 60 * sc + p * 25
    d = ctx.dL; c = (120, 200, 255)
    d.ellipse([x - 13, y - 5, x + 13, y + 24], fill=c); d.polygon([(x - 12, y + 6), (x + 12, y + 6), (x, y - 24)], fill=c)

@fx('over')
def vein(ctx, p, x=None, y=None, size=1.0):
    cxL, cxR, cy, mx, my, sc = _geom(ctx)
    x = x or cxR + 70 * sc; y = y or cy - 85 * sc
    r = 40 * size * (1 + .15 * math.sin(ctx.t * 20)) * clamp(p * 6)
    d = ctx.dL; c = (255, 70, 70)
    for ax, ay in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        d.arc([x + ax * r * .25 - r * .6, y + ay * r * .25 - r * .6, x + ax * r * .25 + r * .6, y + ay * r * .25 + r * .6],
              {(1, 1): 180, (-1, 1): 270, (1, -1): 90, (-1, -1): 0}[(ax, ay)],
              {(1, 1): 270, (-1, 1): 360, (1, -1): 180, (-1, -1): 90}[(ax, ay)], fill=c, width=11)

@fx('over')
def sparkles(ctx, p, n=6, area=(40, 20, 600, 300), col=(255, 250, 210), seed=3, size=22):
    import random as _r
    R = _r.Random(seed); d = ctx.dL
    for i in range(n):
        x = R.uniform(area[0], area[2]); y = R.uniform(area[1], area[3]); ph = R.uniform(0, 1)
        k = math.sin(math.pi * ((ctx.t * 1.6 + ph) % 1))
        if k > 0.1: _star(d, x, y, size * k, col, ctx.t)

@fx('over')
def hearts_float(ctx, p, n=6, seed=5):
    import random as _r
    R = _r.Random(seed); d = ctx.dL
    for i in range(n):
        x0 = R.uniform(60, 580); ph = R.uniform(0, 1); sp = R.uniform(.5, .9)
        q = (p * 1.8 * sp + ph) % 1
        y = H + 30 - q * (H + 80); x = x0 + 18 * math.sin(q * 9 + i)
        _heart(d, x, y, 14 + 10 * R.random(), lerpc((255, 90, 140), (255, 160, 200), R.random()))

@fx('over')
def zzz(ctx, p):
    cxL, cxR, cy, mx, my, sc = _geom(ctx)
    for i in range(3):
        q = (ctx.t * .5 + i / 3) % 1
        x = cxR + 70 + q * 90; y = cy - 30 - q * 120
        _text(ctx, (x, y), 'z', lerpc((0, 0, 0), (170, 200, 255), math.sin(q * math.pi)), 28 + 30 * q)

@fx('over')
def bubble(ctx, p, r0=10, r1=48, cycles=(), pop_at=None):
    """bong bong mui: cycles = list (t_start, t_end) phong-xep"""
    cxL, cxR, cy, mx, my, sc = _geom(ctx); t = ctx.t
    r = r0
    for (a, b) in cycles:
        if a <= t <= b: r = r0 + (r1 - r0) * math.sin(math.pi * (t - a) / (b - a))
    if pop_at and t >= pop_at:
        q = (t - pop_at) / 0.25
        if q < 1:
            for i in range(8):
                a = i * math.pi / 4
                ctx.dL.line([(mx - 50 + math.cos(a) * 30 * (1 + q), my - 30 + math.sin(a) * 30 * (1 + q)),
                             (mx - 50 + math.cos(a) * 45 * (1 + q), my - 30 + math.sin(a) * 45 * (1 + q))], fill=(170, 220, 255), width=5)
        return
    x, y = mx - 50, my - 30
    ctx.dL.ellipse([x - r, y - r, x + r, y + r], outline=(140, 200, 255), width=5)
    ctx.dL.ellipse([x - r * .5, y - r * .6, x - r * .2, y - r * .3], fill=(220, 240, 255))

@fx('over')
def birds(ctx, p):
    cxL, cxR, cy, mx, my, sc = _geom(ctx)
    for i in range(4):
        a = ctx.t * 4 + i * math.pi / 2
        x = 320 + 170 * math.cos(a); y = cy - 105 + 22 * math.sin(a)
        _star(ctx.dL, x, y, 15, (255, 230, 120), a)

@fx('over')
def horns(ctx, p):
    cxL, cxR, cy, mx, my, sc = _geom(ctx); a = clamp(p * 8)
    for cx, s in ((cxL, -1), (cxR, 1)):
        b = cx + s * 10
        ctx.dL.polygon([(b - 26, cy - 70 * sc), (b + 26, cy - 70 * sc), (b + s * 40, cy - 70 * sc - 60 * a)], fill=(255, 70, 90))

# ---------------------------------------------------------------- nen / moi truong
@fx('under')
def flames(ctx, p, col1=(255, 80, 30), col2=(255, 200, 60), h=150, n=14, bottom=True, alpha=1.0):
    d = ctx.dL; a = _fade(p, .1, .12) * alpha
    for i in range(n):
        x = (i + .5) * W / n
        hh = h * (0.6 + 0.4 * math.sin(ctx.t * 13 + i * 1.7)) * a
        y0 = H if bottom else 0
        sgn = -1 if bottom else 1
        w = W / n * .75
        d.polygon([(x - w, y0), (x + w, y0), (x + 8 * math.sin(ctx.t * 9 + i), y0 + sgn * hh)], fill=lerpc((0, 0, 0), col1, a))
        d.polygon([(x - w * .5, y0), (x + w * .5, y0), (x + 6 * math.sin(ctx.t * 11 + i), y0 + sgn * hh * .6)], fill=lerpc((0, 0, 0), col2, a))

@fx('under')
def aura(ctx, p, col=(70, 150, 255)):
    cxL, cxR, cy, mx, my, sc = _geom(ctx); d = ctx.dL; a = _fade(p, .1, .1)
    for cx in (cxL, cxR):
        for j in range(7):
            x = cx - 70 + j * 23
            hh = (70 + 40 * math.sin(ctx.t * 12 + j * 1.3)) * a
            d.polygon([(x - 14, cy + 70), (x + 14, cy + 70), (x + 10 * math.sin(ctx.t * 8 + j), cy - 60 - hh)], fill=lerpc((0, 0, 0), col, a * .8))

@fx('bg')
def rain(ctx, p):
    import random as _r
    R = _r.Random(11); d = ctx.dB; a = _fade(p, .15, .15)
    for i in range(70):
        x = R.uniform(0, W); sp = R.uniform(500, 800); ph = R.uniform(0, H)
        y = (ph + ctx.t * sp) % (H + 40) - 20
        d.line([(x, y), (x - 4, y + 22)], fill=lerpc((0, 0, 0), (130, 160, 210), a), width=3)

@fx('bg')
def starfield(ctx, p):
    import random as _r
    R = _r.Random(4); d = ctx.dB; a = _fade(p, .15, .15)
    for i in range(60):
        x = R.uniform(0, W); y = R.uniform(0, H); k = .5 + .5 * math.sin(ctx.t * R.uniform(2, 6) + i)
        r = R.uniform(1.5, 3.5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=lerpc((0, 0, 0), (220, 230, 255), a * k))

@fx('over')
def shooting_stars(ctx, p, times=(0.0, 0.35, 0.7)):
    d = ctx.dL
    for k, t0 in enumerate(times):
        q = (p - t0) / 0.3
        if 0 <= q <= 1:
            x = W + 40 - q * (W + 200); y = 20 + k * 40 + q * 120
            d.line([(x, y), (x + 120, y - 50)], fill=(150, 200, 255), width=5)
            _star(d, x, y, 18, (255, 255, 230), q * 6)

@fx('bg')
def rainbow(ctx, p):
    d = ctx.dB; a = _fade(p, .3, .2)
    cols = [(255, 80, 80), (255, 160, 60), (255, 230, 80), (90, 220, 120), (80, 170, 255), (160, 110, 255)]
    for i, c in enumerate(cols):
        r = 300 - i * 16
        d.arc([320 - r, 330 - r, 320 + r, 330 + r], 180, 360, fill=lerpc((15, 18, 30), c, a * .7), width=16)

@fx('over')
def petals(ctx, p, n=14):
    import random as _r
    R = _r.Random(8); d = ctx.dL; a = _fade(p, .08, .15)
    for i in range(n):
        x0 = R.uniform(0, W); sp = R.uniform(90, 160); ph = R.uniform(0, H)
        y = (ph + ctx.t * sp) % (H + 40) - 20; x = x0 + 30 * math.sin(ctx.t * 2 + i)
        ang = ctx.t * 3 + i
        dx, dy = 12 * math.cos(ang), 7 * math.sin(ang)
        d.ellipse([x - 12, y - 7 + dy * .3, x + 12, y + 7], fill=lerpc((0, 0, 0), (255, 170, 200), a))

@fx('over')
def music_bars(ctx, p, n=16):
    d = ctx.dL; a = _fade(p, .06, .08)
    for i in range(n):
        x = 40 + i * (W - 80) / n
        h = (30 + 95 * abs(math.sin(ctx.t * (5 + i % 4) + i * 1.3))) * a
        for yy in range(int(H - 20), int(H - 20 - h), -12):
            c = (90, 230, 120) if yy > H - 140 else (255, 220, 80)
            d.rectangle([x, yy - 8, x + (W - 80) / n - 8, yy], fill=c)
        pk = H - 20 - h - 14
        d.rectangle([x, pk - 6, x + (W - 80) / n - 8, pk], fill=(255, 80, 80))

@fx('over')
def notes(ctx, p):
    for i in range(3):
        q = (ctx.t * .45 + i / 3) % 1
        x = 80 + i * 210 + 30 * math.sin(q * 6); y = H - 60 - q * 180
        _text(ctx, (x, y), '♪' if i % 2 else '♫', lerpc((0, 0, 0), (255, 220, 120), math.sin(q * math.pi)), 46, 'jp')

@fx('under')
def gauge(ctx, p, rpm=((0, 900), (1, 900)), maxrpm=8000, label='km/h'):
    d = ctx.dL; a = _fade(p, .08, .08); col = lerpc((0, 0, 0), (170, 205, 255), a)
    cx, cy, R = 320, 205, 175
    for i in range(0, 9):
        ang = math.radians(210 - i * 30)
        x1, y1 = cx + R * math.cos(ang), cy - R * math.sin(ang)
        x2, y2 = cx + (R - 30) * math.cos(ang), cy - (R - 30) * math.sin(ang)
        d.line([(x1, y1), (x2, y2)], fill=(lerpc((0, 0, 0), (255, 80, 80), a) if i >= 7 else col), width=9)
        for j in range(1, 3):
            if i == 8: break
            ang2 = math.radians(210 - i * 30 - j * 10)
            d.line([(cx + R * math.cos(ang2), cy - R * math.sin(ang2)), (cx + (R - 14) * math.cos(ang2), cy - (R - 14) * math.sin(ang2))], fill=col, width=4)
    d.arc([cx - R, cy - R, cx + R, cy + R], -30 - 60, -30, fill=lerpc((0, 0, 0), (255, 60, 60), a), width=10)
    xs = [q for q, _ in rpm]; ys = [r for _, r in rpm]
    v = 0
    import numpy as _np
    v = float(_np.interp(p, xs, ys)) + 60 * math.sin(ctx.t * 40) * (p > 0.05)
    ang = math.radians(210 - 240 * clamp(v / maxrpm))
    d.line([(cx - 20 * math.cos(ang), cy + 20 * math.sin(ang)), (cx + (R - 20) * math.cos(ang), cy - (R - 20) * math.sin(ang))],
           fill=lerpc((0, 0, 0), (255, 70, 70), a), width=9)
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=col)
    _text(ctx, (cx, cy + 62), f'{int(v / 8000 * 260):3d}', lerpc((0, 0, 0), (255, 255, 255), a), 68)
    _text(ctx, (cx, cy + 108), label, col, 34)

@fx('under')
def wheel(ctx, p, enter=0.15, leave=0.85):
    d = ctx.dL
    q_in = ease(p / enter) if p < enter else 1; q_out = ease((p - leave) / (1 - leave)) if p > leave else 0
    cx = lerp(-200, 320, q_in) + lerp(0, 560, q_out); cy = 165; R = 130
    rot = ctx.t * (8 + 14 * p)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(45, 50, 62), outline=(150, 160, 180), width=6)
    d.ellipse([cx - R * .72, cy - R * .72, cx + R * .72, cy + R * .72], fill=(20, 24, 34), outline=EYE, width=8)
    for i in range(5):
        a = rot + i * 2 * math.pi / 5
        d.polygon([(cx + 18 * math.cos(a - .5), cy + 18 * math.sin(a - .5)), (cx + R * .68 * math.cos(a - .12), cy + R * .68 * math.sin(a - .12)),
                   (cx + R * .68 * math.cos(a + .12), cy + R * .68 * math.sin(a + .12)), (cx + 18 * math.cos(a + .5), cy + 18 * math.sin(a + .5))], fill=EYE)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(210, 225, 255))
    for k in range(4):
        y = cy - 90 + k * 60
        d.line([(cx - R - 40 - k * 20, y), (cx - R - 160 - k * 30, y)], fill=(90, 110, 160), width=6)

@fx('over')
def puffs(ctx, p, origin=(560, 60), col=(190, 195, 210), n=6, spread=1.0):
    d = ctx.dL; a = _fade(p, .05, .3)
    for i in range(n):
        q = clamp(p * 1.4 - i * .06)
        r = 20 + 60 * q
        x = origin[0] + (i - n / 2) * 18 * spread + 40 * q * math.cos(i); y = origin[1] - 40 * q + 15 * math.sin(i * 2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=lerpc((0, 0, 0), col, a * (1 - q * .4)))

@fx('over')
def nose_jets(ctx, p, col=(200, 200, 215), fire=False):
    cxL, cxR, cy, mx, my, sc = _geom(ctx); d = ctx.dL; a = _fade(p, .05, .2)
    ox, oy = mx, my - 25
    for s in (-1, 1):
        for i in range(10):
            q = clamp(p * 2.2 - i * .1)
            if q <= 0: continue
            x = ox + s * (20 + q * 260); y = oy + q * 70
            r = 16 + q * 70 * (1 + .2 * math.sin(i))
            c = lerpc((255, 230, 120), (255, 80, 30), q) if fire else col
            d.ellipse([x - r, y - r * .7, x + r, y + r * .7], fill=lerpc((0, 0, 0), c, a * (1 - .4 * q)))

@fx('over')
def droplets(ctx, p, origin=None, n=14, col=(150, 220, 255), spread=300, seed=2):
    import random as _r
    R = _r.Random(seed); d = ctx.dL
    cxL, cxR, cy, mx, my, sc = _geom(ctx)
    ox, oy = origin or (mx, my)
    for i in range(n):
        ang = R.uniform(-math.pi, 0); sp = R.uniform(.4, 1) * spread
        x = ox + math.cos(ang) * sp * p; y = oy + math.sin(ang) * sp * p + 300 * p * p
        r = R.uniform(5, 10) * (1 - p * .5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)

@fx('over')
def water_stream(ctx, p, x0=600, y0=230, x1=60, y1=150, gun=True):
    d = ctx.dL
    if gun:
        d.rounded_rectangle([x0 - 10, y0 - 20, x0 + 70, y0 + 14], radius=8, fill=(70, 160, 255))
        d.rectangle([x0 + 30, y0 + 10, x0 + 52, y0 + 60], fill=(60, 140, 230))
        d.rectangle([x0 - 30, y0 - 10, x0 - 10, y0 + 4], fill=(255, 200, 60))
    reach = clamp(p * 4)
    for k in range(18):
        q = (k / 18 + ctx.t * 2.5) % 1
        if q > reach: continue
        x = lerp(x0 - 30, x1, q); y = lerp(y0, y1, q) - 40 * math.sin(math.pi * q)
        d.ellipse([x - 9, y - 6, x + 9, y + 6], fill=(140, 220, 255))

@fx('over')
def ring_swing(ctx, p, col=(255, 70, 80)):
    d = ctx.dL; a = _fade(p, .1, .1)
    ang = math.sin(ctx.t * 2 * math.pi / 1.15) * 0.55 * (1 - .4 * p)
    px_, py_ = 320, -20; Lr = 190
    x = px_ + Lr * math.sin(ang); y = py_ + Lr * math.cos(ang)
    d.line([(px_, py_), (x, y - 50)], fill=lerpc((0, 0, 0), (230, 230, 240), a), width=18)
    for k in range(4):
        t_ = k / 4
        d.line([(lerp(px_, x, t_) - 9, lerp(py_, y - 50, t_)), (lerp(px_, x, t_) + 9, lerp(py_, y - 50, t_) + 12)], fill=lerpc((0, 0, 0), col, a), width=6)
    d.ellipse([x - 55, y - 55, x + 55, y + 55], outline=lerpc((0, 0, 0), col, a), width=16)
    ctx.ring_x = x

@fx('under')
def pong(ctx, p, hits=()):
    d = ctx.dL; a = _fade(p, .06, .06); c = lerpc((0, 0, 0), WHITE, a)
    for y in range(10, H, 26): d.rectangle([317, y, 323, y + 13], fill=c)
    t = ctx.t; hs = list(hits)
    # bong di tu vot nay sang vot kia giua cac lan cham
    if t < hs[0]: q = 0; side = 0
    else:
        idx = max(i for i in range(len(hs)) if hs[i] <= t)
        if idx >= len(hs) - 1: q = 1; side = idx % 2
        else: q = (t - hs[idx]) / (hs[idx + 1] - hs[idx]); side = idx % 2
    xa, xb = 70, 570
    x = lerp(xa, xb, q) if side == 0 else lerp(xb, xa, q)
    y = 160 + 110 * math.sin(t * 2.3)
    d.rectangle([x - 9, y - 9, x + 9, y + 9], fill=c)
    yl = 160 + 110 * math.sin(t * 2.3 - .25); yr = 160 + 110 * math.sin(t * 2.3 + .25)
    d.rectangle([40, yl - 38, 54, yl + 38], fill=c); d.rectangle([586, yr - 38, 600, yr + 38], fill=c)
    _text(ctx, (250, 34), str(int(t * 0.6) % 10), c, 34); _text(ctx, (390, 34), str(int(t * 0.45) % 10), c, 34)

@fx('over')
def bee(ctx, p, path=None):
    d = ctx.dL; t = ctx.t
    x = 320 + 250 * math.sin(t * 1.3) ; y = 150 + 95 * math.sin(t * 2.1 + .5)
    if path == 'near': x, y = lerp(x, 420, .6), lerp(y, 200, .6)
    ctx.bee_xy = (x, y)
    wing = 10 * math.sin(t * 60)
    d.ellipse([x - 30, y - 34 - wing, x + 2, y - 6], fill=(210, 235, 255)); d.ellipse([x - 4, y - 34 + wing, x + 26, y - 6], fill=(200, 225, 255))
    d.ellipse([x - 32, y - 20, x + 32, y + 20], fill=(255, 205, 40))
    for k in (-12, 4): d.rectangle([x + k, y - 19, x + k + 9, y + 19], fill=(40, 30, 20))
    d.polygon([(x + 30, y - 4), (x + 30, y + 4), (x + 44, y)], fill=(40, 30, 20))
    d.ellipse([x - 28, y - 8, x - 18, y + 2], fill=(20, 20, 20))

@fx('over')
def food(ctx, p, kind='egg', path=((320, -80), (320, 120), (320, 120), (320, 235)), times=(0, .35, .7, 1.0), chop=False):
    import numpy as _np
    d = ctx.dL
    x = float(_np.interp(p, times, [q[0] for q in path])); y = float(_np.interp(p, times, [q[1] for q in path]))
    if p >= times[-1] - 1e-3: return
    if kind == 'egg':
        d.ellipse([x - 40, y - 52, x + 40, y + 46], fill=(250, 245, 235), outline=(220, 210, 190), width=4)
        d.ellipse([x - 22, y - 36, x - 8, y - 18], fill=(255, 255, 255))
    elif kind == 'sushi':
        d.rounded_rectangle([x - 60, y - 6, x + 60, y + 34], radius=16, fill=(245, 245, 245))
        d.rounded_rectangle([x - 66, y - 30, x + 66, y + 6], radius=18, fill=(255, 120, 80))
        for k in range(-48, 60, 24): d.line([(x + k, y - 28), (x + k + 14, y + 4)], fill=(255, 200, 170), width=5)
    if chop:
        d.line([(x + 110, y - 150), (x + 30, y - 18)], fill=(200, 150, 90), width=11)
        d.line([(x + 140, y - 140), (x + 44, y - 6)], fill=(180, 130, 80), width=11)

@fx('over')
def plate(ctx, p):
    a = _fade(p, .1, .1)
    ctx.dL.ellipse([200, 250, 440, 300], fill=lerpc((0, 0, 0), (230, 235, 245), a), outline=lerpc((0, 0, 0), (150, 170, 210), a), width=6)

@fx('over')
def charm(ctx, p):
    d = ctx.dL; a = _fade(p, .1, .1)
    y = lerp(-150, 150, ease(p / .2)) ; sw = 8 * math.sin(ctx.t * 5)
    x = 320 + sw
    d.line([(x, y - 110), (x, y - 70)], fill=lerpc((0, 0, 0), (255, 220, 120), a), width=6)
    d.ellipse([x - 16, y - 92, x + 16, y - 66], outline=lerpc((0, 0, 0), (255, 220, 120), a), width=5)
    d.rounded_rectangle([x - 48, y - 70, x + 48, y + 80], radius=14, fill=lerpc((0, 0, 0), (225, 40, 60), a))
    d.rectangle([x - 32, y - 50, x + 32, y + 60], outline=lerpc((0, 0, 0), (255, 215, 90), a), width=4)
    _text(ctx, (x, y + 5), '福', lerpc((0, 0, 0), (255, 225, 110), a), 62, 'jpb')

@fx('over')
def banner(ctx, p, line1='', line2='', col=(255, 215, 60), tcol=(30, 30, 40), font1='jpb', s1=70, s2=48):
    d = ctx.dL
    q = ease(p / .15) if p < .5 else 1 - ease((p - .85) / .15)
    x0 = lerp(-W, 0, q) if p < .5 else lerp(W, 0, q)
    pts = [(x0 + 30, 40), (x0 + W - 10, 20), (x0 + W - 30, 290), (x0 + 10, 300)]
    if _fk.MONO:   # don sac: bang ron vien kep, chu trang
        d.polygon(pts, fill=(0, 0, 0)); d.line(pts + [pts[0]], fill=(255, 255, 255), width=10)
        inner = [(x0 + 52, 60), (x0 + W - 32, 42), (x0 + W - 50, 270), (x0 + 32, 280)]
        d.line(inner + [inner[0]], fill=(255, 255, 255), width=5)
        _text(ctx, (x0 + 320, 125 if line2 else 160), line1, (255, 255, 255), max(s1, 80), font1)
        if line2: _text(ctx, (x0 + 320, 222), line2, (255, 255, 255), 56, 'latin')
        return
    d.polygon(pts, fill=col)
    _text(ctx, (x0 + 320, 120), line1, tcol, s1, font1)
    _text(ctx, (x0 + 320, 225), line2, (220, 40, 50), s2, 'latin')

@fx('over')
def text_pop(ctx, p, s='', col=(255, 70, 70), size=110, kind='latin', y=160, outline=(60, 0, 0), wobble=True):
    q = ease(p / .12); out = 1 - ease((p - .88) / .12) if p > .88 else 1
    sz = size * (0.3 + 0.7 * q) * (1 + (0.06 * math.sin(ctx.t * 30) if wobble else 0))
    a = min(q, out)
    _text(ctx, (320, y), s, lerpc((0, 0, 0), col, a), sz, kind, outline=lerpc((0, 0, 0), outline, a) if outline else None)

@fx('over')
def brush_text(ctx, p, s='もち!', col=(235, 40, 50), size=170):
    """viet chu bang co: hien dan tu trai sang phai"""
    tmp = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(tmp)
    d.text((320, 160), s, font=font(size, 'jpb'), fill=col, anchor='mm', stroke_width=6, stroke_fill=col)
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rectangle([0, 0, int(W * clamp(p * 1.15)), H], fill=255)
    ctx.L.paste(tmp, (0, 0), ImageChops.multiply(m, tmp.convert('L').point(lambda v: 255 if v > 10 else 0)))
    x = W * clamp(p * 1.15)
    if p < .87: ctx.dL.ellipse([x - 10, 150 + 40 * math.sin(p * 30) - 10, x + 10, 150 + 40 * math.sin(p * 30) + 10], fill=(255, 120, 120))

@fx('over')
def neon_sign(ctx, p, flick=()):
    t = ctx.t; on = 1.0
    for (a, b) in flick:
        if a <= t <= b: on = 0.15 if int(t * 40) % 2 else 1
    d = ctx.dL; c1 = lerpc((0, 0, 0), (255, 120, 190), on); c2 = lerpc((0, 0, 0), (255, 80, 80), on)
    d.rounded_rectangle([90, 40, 250, 200], radius=70, outline=c1, width=10)
    d.ellipse([130, 100, 146, 116], fill=c1); d.ellipse([194, 100, 210, 116], fill=c1)
    d.arc([150, 115, 190, 145], 20, 160, fill=c1, width=6)
    _text(ctx, (430, 120), 'MOCHI', c2, 92, outline=None)
    _text(ctx, (430, 215), 'もち', c1, 64, 'jp')
    d.rounded_rectangle([40, 15, 600, 295], radius=20, outline=lerpc((0, 0, 0), (90, 120, 255), on * .7), width=5)

@fx('over')
def gift(ctx, p):
    d = ctx.dL; q = ease(p / .1); y = lerp(380, 190, q); a = _fade(p, .05, .12)
    c = lerpc((0, 0, 0), (90, 170, 255), a); r = lerpc((0, 0, 0), (255, 80, 110), a)
    lid = clamp((p - .12) / .1) * 80
    d.rectangle([240, y - 50, 400, y + 70], fill=c); d.rectangle([310, y - 50, 330, y + 70], fill=r)
    d.rectangle([230, y - 80 - lid, 410, y - 50 - lid], fill=c); d.rectangle([310, y - 80 - lid, 330, y - 50 - lid], fill=r)
    if p > .15:
        import random as _r
        R = _r.Random(5)
        for i in range(30):
            ang = R.uniform(-math.pi * .9, -math.pi * .1); sp = R.uniform(150, 330); q2 = clamp((p - .15) * 2.5)
            x = 320 + math.cos(ang) * sp * q2; yy = y - 60 + math.sin(ang) * sp * q2 + 200 * q2 * q2
            col = [(255, 90, 90), (255, 220, 80), (100, 220, 140), (120, 180, 255), (255, 140, 220)][i % 5]
            d.rectangle([x - 6, yy - 4, x + 6, yy + 4], fill=lerpc((0, 0, 0), col, a))
        _text(ctx, (320, 44), 'TA-DA!', lerpc((0, 0, 0), (255, 230, 120), a * clamp((p - .15) * 6)), 64)

@fx('over')
def hair_flip(ctx, p):
    d = ctx.dL; cxL, cxR, cy, mx, my, sc = _geom(ctx)
    q = ease(clamp(p / .5)); a = _fade(p, .05, .15)
    c = lerpc((0, 0, 0), (120, 160, 255), a)
    x0 = lerp(560, 150, q)
    for k in range(4):
        d.arc([x0 - 200 + k * 30, cy - 200 - k * 8, x0 + 140 + k * 20, cy - 30 - k * 8], 190, 330, fill=c, width=14 - k * 2)

@fx('over')
def glasses(ctx, p, drop_at=0.8):
    d = ctx.dL; cxL, cxR, cy, mx, my, sc = _geom(ctx)
    q_in = ease(clamp(p / .15)); q_out = ease(clamp((p - drop_at) / (1 - drop_at)))
    y = lerp(-120, cy - 5, q_in) + q_out * 300; rot = q_out * 25
    c = (25, 25, 35); rim = (255, 150, 60)
    for cx in (cxL, cxR):
        d.rounded_rectangle([cx - 70, y - 40, cx + 70, y + 45 + rot], radius=26, fill=c, outline=rim, width=7)
        d.line([(cx - 40, y - 20), (cx - 10, y - 30)], fill=(255, 190, 120), width=6)
    d.line([(cxL + 70, y - 10), (cxR - 70, y - 10)], fill=rim, width=8)

@fx('over')
def katana(ctx, p):
    d = ctx.dL; q = ease(clamp(p / .2)); a = _fade(p, .05, .1)
    x0, y0, x1, y1 = lerp(700, 40, q), lerp(330, 290, q), lerp(1100, 600, q), lerp(150, 60, q)
    d.line([(x0, y0), (x1, y1)], fill=lerpc((0, 0, 0), (220, 230, 245), a), width=16)
    d.line([(x0 - 60, y0 + 22), (x0 + 10, y0 - 6)], fill=lerpc((0, 0, 0), (60, 40, 30), a), width=22)
    d.line([(x0 + 8, y0 - 30), (x0 - 6, y0 + 22)], fill=lerpc((0, 0, 0), (230, 190, 80), a), width=10)
    gx = lerp(x0, x1, (ctx.t * 1.5) % 1); gy = lerp(y0, y1, (ctx.t * 1.5) % 1)
    _star(d, gx, gy, 20, (255, 255, 255), ctx.t * 4)

@fx('over')
def slash(ctx, p):
    q = ease(clamp(p * 2)); a = 1 - clamp((p - .5) * 2)
    ctx.dL.polygon([(-20, 300), (lerp(-20, 680, q), lerp(300, 10, q)), (lerp(-20, 680, q), lerp(300, 30, q)), (-20, 320)], fill=lerpc((0, 0, 0), WHITE, a))

@fx('top')
def flash(ctx, p, col=(240, 245, 255)):
    a = 1 - p
    ov = Image.new('RGB', (W, H), col)
    ctx.img = Image.blend(ctx.img, ov, clamp(a))

@fx('top')
def tint(ctx, p, col=(200, 0, 0), amount=0.35):
    ov = Image.new('RGB', (W, H), col); ctx.img = Image.blend(ctx.img, ov, amount * _fade(p, .1, .1))

@fx('over')
def tape(ctx, p, fly_at=0.75):
    cxL, cxR, cy, mx, my, sc = _geom(ctx); d = ctx.dL
    q = ease(clamp((p - fly_at) / (1 - fly_at)))
    x, y = mx + q * 260, my - q * 220; r = q * 140
    c = (235, 220, 190)
    for s in (1, -1):
        a = math.radians(25 * s + r)
        dx, dy = 60 * math.cos(a), 60 * math.sin(a)
        d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=c, width=26)

@fx('over')
def beams(ctx, p, side=0):
    cxL, cxR, cy, mx, my, sc = _geom(ctx); d = ctx.dL; a = _fade(p, .08, .3)
    for cx, s in ((cxL, -1), (cxR, 1)):
        if side and s != side: continue
        d.polygon([(cx + s * 40, cy - 50), (cx + s * 40, cy + 50), (cx + s * 340, cy + 150), (cx + s * 340, cy - 150)],
                  fill=lerpc((0, 0, 0), (200, 215, 255), a * .55))

@fx('over')
def police_rays(ctx, p):
    cxL, cxR, cy, mx, my, sc = _geom(ctx); d = ctx.dL
    on = int(ctx.t * 3.2) % 2
    for cx, s, c in ((cxL, -1, (255, 60, 60)), (cxR, 1, (70, 150, 255))):
        if (s < 0) == bool(on):
            for k in range(5):
                ang = -math.pi / 2 + (k - 2) * .35
                d.line([(cx, cy - 40), (cx + 120 * math.cos(ang), cy - 40 + 120 * math.sin(ang))], fill=c, width=6)

@fx('under')
def speedlines(ctx, p, col=(120, 160, 255)):
    import random as _r
    R = _r.Random(6); d = ctx.dL; a = _fade(p, .1, .15)
    for i in range(26):
        ang = R.uniform(0, 2 * math.pi); ph = R.uniform(0, 1)
        q = (ctx.t * 2.4 + ph) % 1
        r0 = 60 + q * 380; r1 = r0 + 70
        d.line([(320 + r0 * math.cos(ang), 160 + r0 * math.sin(ang) * .6), (320 + r1 * math.cos(ang), 160 + r1 * math.sin(ang) * .6)],
               fill=lerpc((0, 0, 0), col, a), width=5)

@fx('over')
def eye_laser(ctx, p, col=(255, 90, 120)):
    cxL, cxR, cy, mx, my, sc = _geom(ctx); d = ctx.dL; a = 1 - p
    w = int(30 * a) + 2
    d.line([(cxL, cy), (-50, cy + 20)], fill=lerpc((0, 0, 0), col, a), width=w)
    d.line([(cxR, cy), (W + 50, cy + 20)], fill=lerpc((0, 0, 0), col, a), width=w)
    d.line([(cxL, cy), (-50, cy + 20)], fill=lerpc((0, 0, 0), (255, 255, 255), a), width=max(2, w // 3))
    d.line([(cxR, cy), (W + 50, cy + 20)], fill=lerpc((0, 0, 0), (255, 255, 255), a), width=max(2, w // 3))

@fx('over')
def burst(ctx, p, x=320, y=160, col=(255, 180, 60)):
    d = ctx.dL; a = 1 - p
    for k, (rr, c) in enumerate(((200, col), (140, (255, 230, 140)), (80, (255, 255, 230)))):
        r = rr * ease(clamp(p * 3))
        d.ellipse([x - r, y - r * .8, x + r, y + r * .8], fill=lerpc((0, 0, 0), c, a))
    for i in range(16):
        ang = i * math.pi / 8; r0 = 60 + 300 * p
        d.line([(x + r0 * math.cos(ang), y + r0 * math.sin(ang)), (x + (r0 + 40) * math.cos(ang), y + (r0 + 40) * math.sin(ang))], fill=lerpc((0, 0, 0), col, a), width=6)

@fx('over')
def hud(ctx, p, col=(90, 150, 255), text=''):
    d = ctx.dL; a = _fade(p, .08, .1); c = lerpc((0, 0, 0), col, a); L_ = 40
    i = 24
    for (x, y, sx, sy) in ((i, i, 1, 1), (W - i, i, -1, 1), (i, H - i, 1, -1), (W - i, H - i, -1, -1)):
        d.line([(x, y), (x + sx * L_, y)], fill=c, width=6); d.line([(x, y), (x, y + sy * L_)], fill=c, width=6)
    if text: _text(ctx, (320, 290), text[:max(0, int(len(text) * clamp(p * 3)))], c, 40)

@fx('post')
def glitch(ctx, p, amt=3):
    import random as _r
    img = ctx.small; R = ctx.rnd
    r, g, b = img.split()
    img = Image.merge('RGB', (ImageChops.offset(r, amt, 0), g, ImageChops.offset(b, -amt, 0)))
    for _ in range(4):
        y = R.randint(0, OUT_H - 6); sh = R.randint(-10, 10)
        band = img.crop((0, y, OUT_W, y + R.randint(2, 6))); img.paste(band, (sh, y))
    ctx.small = img

@fx('over')
def cheeks_puff(ctx, p):
    cxL, cxR, cy, mx, my, sc = _geom(ctx); d = ctx.dL
    k = abs(math.sin(ctx.t * 14))
    for s in (-1, 1):
        x = mx + s * 60; r = 20 + 8 * k
        d.arc([x - r, my - r, x + r, my + r], 90 + 90 * (s < 0), 270 + 90 * (s < 0), fill=EYE, width=6)

@fx('over')
def text_small(ctx, p, s='', xy=(320, 40), col=(170, 200, 255), size=46, kind='latin'):
    _text(ctx, xy, s, lerpc((0, 0, 0), col, _fade(p, .1, .1)), size, kind)

# ======================================================================= TRANG THAI PET
@fx('over')
def battery(ctx, p, level=1.0, col=(90, 230, 120), blink=False, bolt=False, x=320, y=150, size=1.0, fill_from=None, fill_to=None, label=True):
    d = ctx.dL; a = _fade(p, .08, .08)
    if blink and int(ctx.t * 4) % 2: a *= .25
    lv = level if fill_from is None else lerp(fill_from, fill_to, ease(p))
    w, h = 150 * size, 70 * size
    c = lerpc((0, 0, 0), (200, 210, 235), a)
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], radius=10, outline=c, width=int(7 * size))
    d.rectangle([x + w / 2, y - h * .22, x + w / 2 + 12 * size, y + h * .22], fill=c)
    fc = col if lv > .25 else (255, 70, 70)
    d.rectangle([x - w / 2 + 10 * size, y - h / 2 + 10 * size, x - w / 2 + 10 * size + (w - 20 * size) * clamp(lv), y + h / 2 - 10 * size], fill=lerpc((0, 0, 0), fc, a))
    if bolt:
        bx, by, s_ = x, y, size
        d.polygon([(bx + 8 * s_, by - 38 * s_), (bx - 20 * s_, by + 4 * s_), (bx - 2 * s_, by + 4 * s_), (bx - 10 * s_, by + 38 * s_), (bx + 22 * s_, by - 6 * s_), (bx + 4 * s_, by - 6 * s_)],
                  fill=lerpc((0, 0, 0), (255, 230, 80), a))
    if label: _text(ctx, (x, y + h / 2 + 26 * size), f'{int(round(clamp(lv) * 100))}%', lerpc((0, 0, 0), fc, a), 34 * size)

@fx('over')
def plug(ctx, p, x=320):
    d = ctx.dL; q = ease(clamp(p / .5)); y = lerp(H + 80, H - 20, q)
    c = (190, 196, 215)
    d.line([(x, y + 40), (x, H + 40)], fill=(90, 96, 120), width=14)
    d.rounded_rectangle([x - 26, y - 30, x + 26, y + 30], radius=8, fill=c)
    for k in (-10, 10): d.rectangle([x + k - 4, y - 52, x + k + 4, y - 30], fill=(230, 200, 120))
    if p > .5:
        k = (ctx.t * 6) % 1
        for i in range(3):
            r = 30 + 40 * ((k + i / 3) % 1)
            d.arc([x - r, y - 40 - r, x + r, y - 40 + r], 220, 320, fill=lerpc((0, 0, 0), (255, 230, 90), 1 - (k + i / 3) % 1), width=5)

@fx('under')
def signal_waves(ctx, p, broken=False, col=(90, 200, 255)):
    d = ctx.dL; a = _fade(p, .08, .12)
    for i in range(4):
        q = (ctx.t * .9 + i / 4) % 1; r = 40 + q * 330
        c = lerpc((0, 0, 0), col if not broken else (120, 130, 160), a * (1 - q) * .9)
        if broken:
            for k in range(6):
                a0 = k * 60 + 10 + 15 * math.sin(i + ctx.t * 3)
                d.arc([320 - r, 160 - r * .7, 320 + r, 160 + r * .7], a0, a0 + 30, fill=c, width=6)
        else:
            d.ellipse([320 - r, 160 - r * .7, 320 + r, 160 + r * .7], outline=c, width=6)

@fx('over')
def qmark(ctx, p, x=520, y=70):
    a = _fade(p, .1, .1); bob = 8 * math.sin(ctx.t * 6)
    _text(ctx, (x, y + bob), '?', lerpc((0, 0, 0), (255, 220, 120), a), 90)

@fx('over')
def dots(ctx, p, x=520, y=70):
    n = int(ctx.t * 2.5) % 4
    _text(ctx, (x, y), '.' * n, lerpc((0, 0, 0), (170, 190, 230), _fade(p, .1, .1)), 70, anchor='lm')

@fx('bg')
def sky_morning(ctx, p):
    if _fk.MONO:   # don sac: mat troi net + tia, mat dat, khong to nen
        q = ease(clamp(p * 1.4)); d = ctx.dL; sy = lerp(H + 60, 250, q)
        d.ellipse([450, sy - 50, 550, sy + 50], outline=(255, 255, 255), width=7)
        for i in range(10):
            a_ = i * math.pi / 5 + ctx.t * .5
            d.line([(500 + 66 * math.cos(a_), sy + 66 * math.sin(a_)), (500 + 92 * math.cos(a_), sy + 92 * math.sin(a_))], fill=(255, 255, 255), width=7)
        d.line([(0, 300), (W, 300)], fill=(255, 255, 255), width=5)
        return
    d = ctx.dB; q = ease(clamp(p * 1.4))
    for y in range(0, H, 4):
        d.rectangle([0, y, W, y + 4], fill=lerpc(lerpc((30, 37, 58), (11, 14, 23), y / H), lerpc((255, 190, 140), (120, 170, 230), 1 - y / H), q * .75))
    sy = lerp(H + 60, 250, q)
    d.ellipse([500 - 50, sy - 50, 500 + 50, sy + 50], fill=lerpc((30, 30, 40), (255, 220, 120), q))
    for i in range(10):
        a = i * math.pi / 5 + ctx.t * .5
        d.line([(500 + 64 * math.cos(a), sy + 64 * math.sin(a)), (500 + 86 * math.cos(a), sy + 86 * math.sin(a))], fill=lerpc((30, 30, 40), (255, 230, 150), q), width=6)

@fx('bg')
def sky_night(ctx, p):
    if _fk.MONO:   # don sac: trang luoi liem + sao nhap nhay
        import random as _r
        R = _r.Random(3); d = ctx.dL; q = ease(clamp(p * 2))
        for i in range(22):
            x, y = R.uniform(0, W), R.uniform(0, H * .55); k = math.sin(ctx.t * R.uniform(2, 5) + i)
            if k > 0.2 and q > .3: d.rectangle([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 255))
        if q > .2:
            d.ellipse([480, 30, 560, 110], fill=(255, 255, 255)); d.ellipse([500, 18, 580, 98], fill=(0, 0, 0))
        return
    d = ctx.dB; q = ease(clamp(p * 2))
    for y in range(0, H, 4):
        d.rectangle([0, y, W, y + 4], fill=lerpc(lerpc((30, 37, 58), (11, 14, 23), y / H), lerpc((10, 12, 40), (30, 20, 70), y / H), q))
    import random as _r
    R = _r.Random(3)
    for i in range(40):
        x, y = R.uniform(0, W), R.uniform(0, H * .7); k = .5 + .5 * math.sin(ctx.t * R.uniform(2, 5) + i)
        r = R.uniform(1.5, 3.5); d.ellipse([x - r, y - r, x + r, y + r], fill=lerpc((10, 12, 40), (230, 235, 255), q * k))
    d.ellipse([480, 30, 560, 110], fill=lerpc((20, 20, 40), (255, 245, 200), q))
    d.ellipse([500, 22, 580, 102], fill=lerpc((20, 20, 40), (20, 20, 55), q))

@fx('top')
def squish(ctx, p, sy=0.6, sx=1.2):
    """bop mat (giu lau): nen doc, gian ngang quanh tam"""
    k = math.sin(math.pi * clamp(p)) if p < 1 else 0
    k = min(1, k * 1.6)
    ys = lerp(1, sy, k); xs = lerp(1, sx, k)
    aff = (1 / xs, 0, 320 * (1 - 1 / xs), 0, 1 / ys, 170 * (1 - 1 / ys))
    ti = ctx.img.transform((W, H), Image.AFFINE, aff, resample=Image.BILINEAR)
    m = Image.new('L', (W, H), 255).transform((W, H), Image.AFFINE, aff, resample=Image.BILINEAR)
    bg = background(); bg.paste(ti, (0, 0), m); ctx.img = bg

@fx('post')
def crt_off(ctx, p):
    img = ctx.small; w, h = img.size
    if p < .55:
        ys = max(.02, 1 - p / .55)
        out = Image.new('RGB', (w, h), (0, 0, 0))
        sm = img.resize((w, max(1, int(h * ys))))
        out.paste(sm, (0, (h - sm.size[1]) // 2))
        if ys < .2: ImageDraw.Draw(out).line([(0, h // 2), (w, h // 2)], fill=(220, 235, 255), width=1)
    else:
        q = (p - .55) / .45; xs = max(0.0, 1 - q)
        out = Image.new('RGB', (w, h), (0, 0, 0)); dd = ImageDraw.Draw(out)
        if xs > 0.02: dd.line([(w / 2 - w / 2 * xs, h // 2), (w / 2 + w / 2 * xs, h // 2)], fill=(220, 235, 255), width=1)
        r = 2 * (1 - q)
        if q < .95: dd.ellipse([w / 2 - r, h / 2 - r, w / 2 + r, h / 2 + r], fill=(255, 255, 255))
    ctx.small = out

@fx('over')
def wave_hand(ctx, p):
    cxL, cxR, cy, mx, my, sc = _geom(ctx); d = ctx.dL; a = _fade(p, .1, .1)
    ang = math.sin(ctx.t * 12) * .45
    bx, by = cxR + 120, cy + 70
    tx, ty = bx + 70 * math.sin(ang), by - 70 * math.cos(ang)
    d.line([(bx, by + 30), (tx, ty)], fill=lerpc((0, 0, 0), EYE, a), width=18)
    d.ellipse([tx - 24, ty - 24, tx + 24, ty + 24], fill=lerpc((0, 0, 0), EYE, a))

# ======================================================================= CHE DO ZERO
ZG = (120, 255, 150)
@fx('over')
def zero_crest(ctx, p, rise=True, flash_at=None):
    """mao luoi kiem don + da quy tran (thay V-fin)"""
    cxL, cxR, cy, mx, my, sc = _geom(ctx); d = ctx.dL
    h = (ease(clamp(p / .25)) if rise else 1.0) * 95 * sc
    x0, y0 = 320 + ctx.st['dx'], cy - 82 * sc
    d.polygon([(x0 - 9, y0), (x0 + 9, y0), (x0 + 6, y0 - h * .75), (x0, y0 - h), (x0 - 4, y0 - h * .75)], fill=(225, 232, 245))
    d.line([(x0 + 1, y0 - 4), (x0 + 1, y0 - h * .8)], fill=(70, 130, 230), width=3)
    d.polygon([(x0 - 16, y0 + 4), (x0 + 16, y0 + 4), (x0 + 22, y0 + 16), (x0 + 16, y0 + 28), (x0 - 16, y0 + 28), (x0 - 22, y0 + 16)], fill=(90, 200, 255))
    if flash_at is not None:
        k = max(0, 1 - abs(ctx.t - flash_at) / .25)
        if k > 0: _star(d, x0, y0 - h, 40 * k, (255, 255, 255), math.pi / 4)

@fx('over')
def lock_reticle(ctx, p, lock_at=0.75):
    d = ctx.dL; t = ctx.t; q = ease(clamp(p / lock_at))
    half = lerp(300, 70, q); cx = 320 + 30 * math.sin(t * 5) * (1 - q); cy = 150
    locked = p >= lock_at
    col = (255, 70, 70) if (locked and int(t * 10) % 2 == 0) else (255, 200, 60)
    x0, y0, x1, y1 = cx - half, cy - half * .6, cx + half, cy + half * .6; L_ = 30
    for (x, y, sx, sy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        d.line([(x, y), (x + sx * L_, y)], fill=col, width=7); d.line([(x, y), (x, y + sy * L_)], fill=col, width=7)
    d.line([(cx - 14, cy), (cx + 14, cy)], fill=col, width=5); d.line([(cx, cy - 14), (cx, cy + 14)], fill=col, width=5)
    if locked: _text(ctx, (320, 292), 'LOCK ON', (255, 80, 80), 48)

@fx('over')
def radar_visor(ctx, p, period=1.32):
    d = ctx.dL; t = ctx.t
    op = ease(clamp(p / .1)) * (1 - ease(clamp((p - .92) / .08)))
    h = int(30 * op)
    if h < 2: return
    cy = 145
    d.rounded_rectangle([110, cy - h, 530, cy + h], radius=h, fill=(25, 35, 60), outline=(90, 140, 230), width=5)
    x = 320 + 190 * math.sin(2 * math.pi * t / period)
    for k, a in ((60, .25), (34, .5), (18, 1.0)):
        r = min(k, h); d.ellipse([x - k, cy - r, x + k, cy + r], fill=lerpc((25, 35, 60), ZG, a))
    _text(ctx, (320, 292), 'SCANNING' + '.' * (int(t * 2.5) % 4), (120, 200, 255), 40)

@fx('over')
def blink_text(ctx, p, s='', xy=(320, 40), col=(255, 80, 80), size=46, rate=3):
    if int(ctx.t * rate * 2) % 2 == 0: _text(ctx, xy, s, col, size)

@fx('over')
def hazard_bars(ctx, p):
    d = ctx.dL
    if int(ctx.t * 4) % 2: return
    for y in (4, H - 20):
        for x in range(-40, W, 60):
            d.polygon([(x, y), (x + 30, y), (x + 46, y + 16), (x + 16, y + 16)], fill=(255, 190, 0))
