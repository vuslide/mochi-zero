"""facekit - khung ve GIF cam xuc kieu moi cho MOCHI ZERO (160x80, 60ms/khung).
Mot GIF = danh sach keyframe trang thai mat/mieng + danh sach hieu ung (fx) theo thoi gian.
"""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

OUT_W, OUT_H = 160, 80
S = 4
W, H = OUT_W * S, OUT_H * S
FRAME_MS = 60
MONO = False          # True: xuat ban don sac 128x64 cho OLED (khong anh huong ban mau)
MONO_W, MONO_H = 128, 64

EYE = (150, 185, 253)
GD = (190, 255, 120)
RED = (255, 60, 60)
YEL = (255, 210, 40)
PINK = (255, 120, 170)
CYAN = (80, 230, 255)
WHITE = (235, 240, 255)
ORANGE = (255, 140, 50)
BG_TOP = (30, 37, 58)
BG_BOT = (11, 14, 23)

_F = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"
_FJ = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
_FJB = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
_fonts = {}
def font(size, kind='latin'):
    key = (size, kind)
    if key not in _fonts:
        path = {'latin': _F, 'jp': _FJ, 'jpb': _FJB}[kind]
        try:
            _fonts[key] = ImageFont.truetype(path, size, index=0) if path.endswith('ttc') else ImageFont.truetype(path, size)
        except Exception:
            _fonts[key] = ImageFont.truetype(_F, size)
    return _fonts[key]

LCX, RCX, ECY = 200, 440, 140
EA, EB = 56, 70
MOUTH_Y = 232

def lerp(a, b, t): return a + (b - a) * t
def lerpc(c1, c2, t): return tuple(int(round(lerp(a, b, t))) for a, b in zip(c1, c2))
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def back(q, c1=1.3):
    q = max(0.0, min(1.0, q)); c3 = c1 + 1
    return 1 + c3 * (q - 1) ** 3 + c1 * (q - 1) ** 2
BACK = ('dx', 'dy', 'scale', 'mscale', 'rot')
def scalec(c, k): return tuple(int(clamp(x * k, 0, 255)) for x in c)

# ---------------------------------------------------------------- state
NEUTRAL = dict(L='round', R='round', mouth='smile',
               open=1.0, dx=0.0, dy=0.0, scale=1.0, tilt=0.0, mscale=1.0, mdy=0.0, mdx=0.0,
               blush=0.0, shake=0.0, glow=1.0, morph=0.0, bga=0.0, face=1.0, rot=0.0, sep=0.0,
               spin=0.0, color=EYE, bgc=(120, 0, 0), mcolor=EYE)
NUM = ['open', 'dx', 'dy', 'scale', 'tilt', 'mscale', 'mdy', 'mdx', 'blush', 'shake', 'glow', 'morph',
       'bga', 'face', 'rot', 'sep', 'spin']
COL = ['color', 'bgc', 'mcolor']
DISC = ['L', 'R', 'mouth']

def St(**kw):
    s = dict(NEUTRAL); s.update(kw)
    if 'eyes' in kw: s['L'] = s['R'] = kw['eyes']; del s['eyes']
    return s
N0 = St()

def state_at(keys, t):
    if t <= keys[0][0]: return dict(keys[0][1]), 1.0
    # thoi diem doi hinh dang -> tao nhip "chop" mem
    # lo xo: bep truoc khi doi (lay da), nay vuot qua roi on dinh sau khi doi
    dip = 1.0; best = 9
    for i in range(1, len(keys)):
        a, b = keys[i - 1][1], keys[i][1]
        if any(a[k] != b[k] for k in DISC):
            d = t - keys[i][0]
            if -0.09 <= d < 0 and abs(d) < best:
                best = abs(d); dip = 1 - 0.65 * (d + 0.09) / 0.09
            elif 0 <= d < 0.4 and d < best:
                best = d; dip = 1 - 0.65 * math.exp(-13 * d) * math.cos(26 * d)
    for (t0, s0), (t1, s1) in zip(keys, keys[1:]):
        if t0 <= t < t1:
            q = (t - t0) / (t1 - t0) if t1 > t0 else 1.0
            p = ease(q); pb = back(q) if (t1 - t0) > 0.12 else p
            st = dict(s0)
            for k in NUM: st[k] = lerp(s0[k], s1[k], pb if k in BACK else p)
            for k in COL: st[k] = lerpc(s0[k], s1[k], p)
            return st, dip
    return dict(keys[-1][1]), dip

# ---------------------------------------------------------------- eye shapes
NP = 64
def _superellipse(a, b, n=4.5):
    pts = []
    for i in range(NP):
        th = 2 * math.pi * i / NP
        c, s = math.cos(th), math.sin(th)
        r = (abs(c / a) ** n + abs(s / b) ** n) ** (-1 / n)
        pts.append((r * c, r * s))
    return pts

def _ray_poly(verts):
    pts = []
    for i in range(NP):
        th = 2 * math.pi * i / NP
        dx, dy = math.cos(th), math.sin(th); best = None
        for j in range(len(verts)):
            (x1, y1), (x2, y2) = verts[j], verts[(j + 1) % len(verts)]
            ex, ey = x2 - x1, y2 - y1
            den = dx * ey - dy * ex
            if abs(den) < 1e-9: continue
            tt = (x1 * ey - y1 * ex) / den; u = (x1 * dy - y1 * dx) / den
            if tt > 0 and -1e-6 <= u <= 1 + 1e-6: best = tt if best is None else min(best, tt)
        pts.append((best * dx, best * dy))
    return pts

ROUND = _superellipse(EA, EB)
ANG = _ray_poly([(-EA * 1.15, -EB * 0.55), (EA * 0.95, -EB * 0.05), (EA * 0.85, EB * 0.40), (-EA * 0.75, EB * 0.30)])

def _eye_round(F, cx, cy, sc, sy, side, st, outline=False, width=12):
    d = ImageDraw.Draw(F)
    m = st['morph']; mir = 1 if side < 0 else -1
    pts = [(cx + lerp(x1, x2, m) * mir * sc, cy + lerp(y1, y2, m) * sc * sy)
           for (x1, y1), (x2, y2) in zip(ROUND, ANG)]
    col = st['color']
    if outline:
        d.line(pts + [pts[0]], fill=col, width=width, joint='curve'); return
    d.polygon(pts, fill=col)
    ys = [p[1] for p in pts]; top, bot = min(ys), max(ys)
    if bot - top > 45 and st['morph'] < 0.5 and st['tilt'] < 0.45:  # dom sang rieng cua Mochi: sao 4 canh + cham nho, troi nhe
        tt_ = getattr(F, '_t', 0.0); hl = (0, 0, 0) if MONO else (252, 253, 255)
        hx = cx - EA * 0.34 * sc + 4 * sc * math.sin(tt_ * 1.3); hy = top + (bot - top) * 0.24 + 3 * sc * math.cos(tt_ * 1.1)
        r = 21 * sc
        d.polygon([(hx, hy - r), (hx + r * .28, hy - r * .28), (hx + r, hy), (hx + r * .28, hy + r * .28),
                   (hx, hy + r), (hx - r * .28, hy + r * .28), (hx - r, hy), (hx - r * .28, hy - r * .28)], fill=hl)
        r2 = 8 * sc; hx2 = cx + EA * 0.30 * sc; hy2 = top + (bot - top) * 0.62
        d.ellipse([hx2 - r2, hy2 - r2, hx2 + r2, hy2 + r2], fill=(0, 0, 0) if MONO else lerpc(col, hl, .7))
    tl = st['tilt']
    if abs(tl) > 0.01:  # mi mat: >0 gian (trong thap), <0 buon
        slope = -side * tl * 0.9
        ytop = top + (bot - top) * (0.18 + 0.25 * min(1, abs(tl)))
        def yl(x): return ytop + slope * (x - cx) * sc
        x0, x1 = cx - 2.2 * EA * sc, cx + 2.2 * EA * sc
        d.polygon([(x0, -50), (x1, -50), (x1, yl(x1)), (x0, yl(x0))], fill=(0, 0, 0))

def draw_eye(F, kind, cx, cy, sc, sy, side, st, t):
    d = ImageDraw.Draw(F)
    col = st['color']; w = max(6, int(16 * sc))
    if kind == 'round':
        _eye_round(F, cx, cy, sc, st['open'] * sy, side, st)
    elif kind == 'ring':
        _eye_round(F, cx, cy, sc, st['open'] * sy, side, st, outline=True, width=max(6, int(13 * sc)))
    elif kind == 'arc':      # ^ ^
        d.arc([cx - 50 * sc, cy - 28 * sc * sy, cx + 50 * sc, cy + 62 * sc * sy], 200, 340, fill=col, width=w)
    elif kind == 'arcd':     # ‿ ‿ nham mat hien
        d.arc([cx - 50 * sc, cy - 55 * sc * sy, cx + 50 * sc, cy + 20 * sc * sy], 25, 155, fill=col, width=w)
    elif kind == 'line':
        d.line([(cx - 48 * sc, cy), (cx + 48 * sc, cy)], fill=col, width=w)
    elif kind == 'sadline':  # nham mat buon / khoc
        k = 1 if side < 0 else -1
        d.line([(cx - 46 * sc * k, cy + 8 * sc), (cx + 40 * sc * k, cy - 16 * sc)], fill=col, width=w)
    elif kind == 'chev':     # > <
        k = 1 if side < 0 else -1
        d.line([(cx - 42 * sc * k, cy - 38 * sc * sy), (cx + 38 * sc * k, cy), (cx - 42 * sc * k, cy + 38 * sc * sy)],
               fill=col, width=w, joint='curve')
    elif kind == 'x':
        for a in (1, -1):
            d.line([(cx - 38 * sc, cy - 38 * sc * a), (cx + 38 * sc, cy + 38 * sc * a)], fill=col, width=w)
    elif kind == 'spiral':
        pts = []; rot = t * 9 * (1 if side < 0 else -1)
        for i in range(90):
            a = i * 0.24 + rot; r = 3 + i * 0.55 * sc
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a) * 0.95))
        d.line(pts, fill=col, width=max(5, int(9 * sc)))
    elif kind == 'heart':
        pul = 1 + 0.12 * math.sin(t * 2 * math.pi * 2.2)
        r = 34 * sc * pul
        c2 = (255, 70, 110)
        d.ellipse([cx - r * 1.05, cy - r * 0.85, cx + r * 0.05, cy + r * 0.25], fill=c2)
        d.ellipse([cx - r * 0.05, cy - r * 0.85, cx + r * 1.05, cy + r * 0.25], fill=c2)
        d.polygon([(cx - r * 1.0, cy - r * 0.15), (cx + r * 1.0, cy - r * 0.15), (cx, cy + r * 1.15)], fill=c2)
        d.ellipse([cx - r * 0.7, cy - r * 0.6, cx - r * 0.35, cy - r * 0.3], fill=(255, 200, 215))
    elif kind == 'star':
        r = 46 * sc * (1 + 0.1 * math.sin(t * 12)); a0 = t * 1.5
        pts = []
        for i in range(8):
            rr = r if i % 2 == 0 else r * 0.32
            a = a0 + i * math.pi / 4
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        d.polygon(pts, fill=(255, 240, 150))
        d.ellipse([cx - 8 * sc, cy - 8 * sc, cx + 8 * sc, cy + 8 * sc], fill=(255, 255, 255))
    elif kind == 'dot':
        r = 24 * sc * sy
        d.ellipse([cx - 24 * sc, cy - r, cx + 24 * sc, cy + r], fill=col)
    elif kind == 'U':
        d.line([(cx - 36 * sc, cy - 40 * sc), (cx - 36 * sc, cy + 5 * sc)], fill=col, width=w)
        d.line([(cx + 36 * sc, cy - 40 * sc), (cx + 36 * sc, cy + 5 * sc)], fill=col, width=w)
        d.arc([cx - 36 * sc, cy - 35 * sc, cx + 36 * sc, cy + 40 * sc], 0, 180, fill=col, width=w)
    elif kind == 'turbo':
        R = 62 * sc
        d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=col, width=max(6, int(11 * sc)))
        d.ellipse([cx - R * .78, cy - R * .78, cx + R * .78, cy + R * .78], outline=scalec(col, .6), width=4)
        ph = st['spin']
        for i in range(7):
            a = ph + i * 2 * math.pi / 7
            p1 = (cx + R * .2 * math.cos(a), cy + R * .2 * math.sin(a))
            p2 = (cx + R * .74 * math.cos(a + .55), cy + R * .74 * math.sin(a + .55))
            p3 = (cx + R * .74 * math.cos(a + .2), cy + R * .74 * math.sin(a + .2))
            d.polygon([p1, p2, p3], fill=col)
        d.ellipse([cx - R * .18, cy - R * .18, cx + R * .18, cy + R * .18], fill=(255, 255, 255))
    elif kind == 'light':    # den giao thong / den pha: khung + luoi diem
        x0, y0, x1, y1 = cx - 52 * sc, cy - 66 * sc * sy, cx + 52 * sc, cy + 66 * sc * sy
        d.rounded_rectangle([x0 - 10, y0 - 10, x1 + 10, y1 + 10], radius=22, outline=(110, 115, 130), width=6)
        d.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=col)
        for gx in range(int(x0) + 8, int(x1) - 4, 14):
            for gy in range(int(y0) + 8, int(y1) - 4, 14):
                d.rectangle([gx, gy, gx + 5, gy + 5], fill=scalec(col, 1.25))
    elif kind == 'beacon':   # den canh sat: trai do, phai xanh, nhay xen ke
        on = int(t * 3.2) % 2
        col = (255, 60, 60) if side < 0 else (70, 140, 255)
        col = col if (side < 0) == bool(on) else scalec(col, .35)
        r = 50 * sc
        d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=col)
        d.rectangle([cx - r - 8, cy, cx + r + 8, cy + 22], fill=(170, 175, 190))
        d.ellipse([cx - r * .55, cy - r * .8, cx - r * .25, cy - r * .45], fill=(255, 255, 255))
    elif kind == 'redring':
        R = 46 * sc; c2 = (255, 50, 60)
        d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=c2, width=8)
        for i in range(12):
            a = i * math.pi / 6 + t
            x, y = cx + R * .62 * math.cos(a), cy + R * .62 * math.sin(a)
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=c2)
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(255, 150, 150))
    elif kind == 'none':
        pass

def draw_mouth(F, kind, mx, my, ms, st, t):
    ms *= 1.3 if kind in ('smile', 'frown', 'flat', 'o', 'small_o', 'wave', 'w', 'kiss', 'smirk', 'tongue') else (1.15 if kind in ('open', 'tongue_open') else 1.0)
    d = ImageDraw.Draw(F); col = st['mcolor']; w = max(5, int(9 * ms))
    if kind == 'smile':
        r = 22 * ms; d.arc([mx - r, my - r, mx + r, my + r * .6], 20, 160, fill=col, width=w)
    elif kind == 'frown':
        r = 20 * ms; d.arc([mx - r, my - 4, mx + r, my + r * 1.4], 205, 335, fill=col, width=w)
    elif kind == 'flat':
        d.line([(mx - 22 * ms, my), (mx + 22 * ms, my)], fill=col, width=w)
    elif kind == 'o':
        r = 13 * ms; d.ellipse([mx - r, my - r, mx + r, my + r], outline=col, width=w)
    elif kind == 'small_o':
        r = 9 * ms; d.ellipse([mx - r, my - r * 1.2, mx + r, my + r * 1.2], fill=col)
    elif kind == 'wave':
        pts = [(mx - 30 * ms + i * 4 * ms, my + 6 * ms * math.sin(i * .9 + t * 14)) for i in range(16)]
        d.line(pts, fill=col, width=w)
    elif kind == 'grit':
        d.rounded_rectangle([mx - 34 * ms, my - 12 * ms, mx + 34 * ms, my + 12 * ms], radius=6, outline=col, width=w)
        for k in (-12, 12): d.line([(mx + k * ms, my - 12 * ms), (mx + k * ms, my + 12 * ms)], fill=col, width=max(4, w - 3))
    elif kind == 'w':
        r = 14 * ms
        d.arc([mx - 2 * r, my - r, mx, my + r], 0, 180, fill=col, width=w)
        d.arc([mx, my - r, mx + 2 * r, my + r], 0, 180, fill=col, width=w)
    elif kind in ('open', 'tongue_open'):
        rw, rh = 36 * ms, 34 * ms
        d.pieslice([mx - rw, my - rh - 8, mx + rw, my + rh - 8], 0, 180, fill=(120, 25, 55), outline=col, width=w)
        d.chord([mx - rw * .55, my + rh * .25 - 8, mx + rw * .55, my + rh * 1.0 - 8], 180, 360, fill=(255, 110, 140))
    elif kind == 'tongue':
        r = 22 * ms; d.arc([mx - r, my - r, mx + r, my + r * .6], 20, 160, fill=col, width=w)
        sway = 6 * math.sin(t * 18)
        d.rounded_rectangle([mx - 14 * ms + sway, my + r * .35, mx + 14 * ms + sway, my + r * .35 + 34 * ms], radius=12,
                            fill=(255, 90, 120))
        d.line([(mx + sway, my + r * .5), (mx + sway, my + r * .35 + 22 * ms)], fill=(200, 50, 80), width=4)
    elif kind == 'kiss':
        c2 = (255, 130, 170)
        d.arc([mx - 6, my - 26 * ms, mx + 22 * ms, my], 270, 90, fill=c2, width=w)
        d.arc([mx - 6, my, mx + 22 * ms, my + 26 * ms], 270, 90, fill=c2, width=w)
    elif kind == 'smirk':
        d.arc([mx - 30 * ms, my - 30 * ms, mx + 26 * ms, my + 6 * ms], 40, 140, fill=col, width=w)
        d.line([(mx + 22 * ms, my - 2 * ms), (mx + 34 * ms, my - 12 * ms)], fill=col, width=w)
    elif kind in ('teeth', 'grin'):
        big = kind == 'teeth'
        rw = (70 if big else 90) * ms; rh = (46 if big else 26) * ms
        top = my - rh * (0.6 if big else 0.2)
        poly = [(mx - rw, top)] + [(mx + rw * math.cos(math.pi - a * math.pi / 20), top + rh * math.sin(a * math.pi / 20) * 1.6)
                                   for a in range(21)]
        d.polygon(poly, fill=(90, 10, 25) if big else col)
        n = 9; c2 = (240, 240, 250)
        for i in range(n):
            x0 = mx - rw + i * 2 * rw / n; x1 = x0 + 2 * rw / n
            if big:
                d.polygon([(x0, top), (x1, top), ((x0 + x1) / 2, top + 26 * ms)], fill=c2)
            else:
                d.polygon([(x0, top + 2), (x1, top + 2), ((x0 + x1) / 2, top + 14 * ms)], fill=(20, 20, 30))
    elif kind == 'none':
        pass

# ---------------------------------------------------------------- render
_bg = None
def background():
    global _bg
    if MONO: return Image.new('RGB', (W, H), (0, 0, 0))
    if _bg is None:
        _bg = Image.new('RGB', (W, H)); d = ImageDraw.Draw(_bg)
        for y in range(H): d.line([(0, y), (W, y)], fill=lerpc(BG_TOP, BG_BOT, y / H))
    return _bg.copy()

_vig = None
def vignette_mask():
    global _vig
    if _vig is None:
        m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
        d.rectangle([0, 0, W, H], fill=255); d.ellipse([80, 40, W - 80, H - 40], fill=90)
        _vig = m.filter(ImageFilter.GaussianBlur(50))
    return _vig

class Ctx:
    def __init__(self, B, L, st, t, rnd):
        self.B = B; self.L = L; self.st = st; self.t = t; self.rnd = rnd
        self.dB = ImageDraw.Draw(B); self.dL = ImageDraw.Draw(L)
        self.top = []      # ham ve sau khi ghep (khong glow)
        self.post = []     # ham xu ly anh nho cuoi cung

def face_geom(st):
    sc = st['scale']; k = 0.4 + 0.6 * sc
    cxL = 320 + (LCX - 320) * k + st['dx'] - st['sep']
    cxR = 320 + (RCX - 320) * k + st['dx'] + st['sep']
    cy = 160 + (ECY - 160) * k + st['dy']
    my = 160 + (MOUTH_Y - 160) * k + st['dy'] + st['mdy']
    mx = 320 + st['dx'] + st['mdx']
    return cxL, cxR, cy, mx, my, sc

def render_frame(spec, t, rnd):
    st, dip = state_at(spec['keys'], t)
    if st['shake'] > 0:
        st['dx'] += rnd.uniform(-1, 1) * st['shake']; st['dy'] += rnd.uniform(-1, 1) * st['shake'] * .6
    st['dy'] += 5 * math.sin(2 * math.pi * t / 2.6)   # nhun tho nhe
    B = background()
    if st['bga'] > 0.01:
        ov = Image.new('RGB', (W, H), st['bgc'])
        B.paste(ov, (0, 0), vignette_mask().point(lambda v: int(v * st['bga'])))
    L = Image.new('RGB', (W, H), (0, 0, 0))
    ctx = Ctx(B, L, st, t, rnd)
    act = [(t0, t1, fn, kw) for (t0, t1, fn, kw) in spec.get('fx', []) if t0 <= t <= t1]
    for (t0, t1, fn, kw) in act:
        if getattr(fn, 'layer', 'under') in ('bg', 'under'): fn(ctx, (t - t0) / max(1e-6, t1 - t0), **kw)
    if st['face'] > 0.02 and st['scale'] > 0.03:
        F = Image.new('RGB', (W, H), (0, 0, 0))
        cxL, cxR, cy, mx, my, sc = face_geom(st)
        if st['blush'] > 0.01:
            dF = ImageDraw.Draw(F); bc = lerpc((0, 0, 0), (255, 110, 160), st['blush'] * .8)
            for cx in (cxL - 20 * sc, cxR + 20 * sc):
                dF.ellipse([cx - 30 * sc, cy + 58 * sc, cx + 30 * sc, cy + 76 * sc], fill=bc)
        E = Image.new('RGB', (W, H), (0, 0, 0)); E._t = t
        draw_eye(E, st['L'], cxL, cy, sc, 1.0, -1, st, t)
        draw_eye(E, st['R'], cxR, cy, sc, 1.0, 1, st, t)
        if abs(dip - 1) > 0.01:
            sy_ = max(0.2, dip); sx_ = clamp(1 + (1 - sy_) * 0.4, 0.8, 1.3)
            E = E.transform((W, H), Image.AFFINE, (1 / sx_, 0, 320 * (1 - 1 / sx_), 0, 1 / sy_, cy * (1 - 1 / sy_)), resample=Image.BILINEAR)
        F.paste(E, (0, 0), E.convert('L').point(lambda v: 255 if v > 6 else 0))
        draw_mouth(F, st['mouth'], mx, my, sc * st['mscale'], st, t)
        if abs(st['rot']) > 0.2: F = F.rotate(st['rot'], resample=Image.BICUBIC, center=(320, 170))
        if st['face'] < 0.98: F = F.point(lambda v: int(v * st['face']))
        m = F.convert('L').point(lambda v: 255 if v > 6 else 0)
        L.paste(F, (0, 0), m)
    for (t0, t1, fn, kw) in act:
        if getattr(fn, 'layer', 'under') == 'over': fn(ctx, (t - t0) / max(1e-6, t1 - t0), **kw)
    if MONO: return _mono_finish(ctx, B, L, act, t)
    g = L.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
    img = ImageChops.add(B, g.point(lambda v: int(v * 0.6 * st['glow'])))
    img = ImageChops.lighter(img, L)
    for (t0, t1, fn, kw) in act:
        if getattr(fn, 'layer', 'under') == 'top':
            ctx.img = img; fn(ctx, (t - t0) / max(1e-6, t1 - t0), **kw); img = ctx.img
    small = img.resize((OUT_W, OUT_H), Image.LANCZOS)
    px = small.load()
    for y in range(0, OUT_H, 2):
        for x in range(OUT_W):
            r, g_, b = px[x, y]; px[x, y] = (int(r * .88), int(g_ * .88), int(b * .88))
    for (t0, t1, fn, kw) in act:
        if getattr(fn, 'layer', 'under') == 'post':
            ctx.small = small; fn(ctx, (t - t0) / max(1e-6, t1 - t0), **kw); small = ctx.small
    return small

def render_gif(spec, path, seed=1):
    rnd = random.Random(seed)
    n = int(round(spec['dur'] * 1000 / FRAME_MS))
    frames = [render_frame(spec, i * FRAME_MS / 1000, rnd) for i in range(n)]
    pal = [f.convert('P', palette=Image.ADAPTIVE, colors=128) for f in frames]
    pal[0].save(path, save_all=True, append_images=pal[1:], duration=FRAME_MS, loop=0, optimize=True, disposal=1)
    return frames

# ---------------------------------------------------------------- keyframe helpers
def blink(t, base=None, dur=0.24):
    """tra ve cac key cho 1 lan chop mat quanh thoi diem t"""
    b = base or N0
    return [(t, b), (t + dur * .4, dict(b, open=0.1)), (t + dur, b)]

def bounce_keys(t0, t1, base, amp=14, period=0.36):
    ks = []; t = t0; up = True
    while t < t1:
        ks.append((t, dict(base, dy=base['dy'] - (amp if up else 0))))
        t += period / 2; up = not up
    ks.append((t1, base))
    return ks


# ---------------------------------------------------------------- che do don sac (OLED 128x64)
_BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
def _bayer(gray, k=0.9):
    px = gray.load(); w, h = gray.size
    out = Image.new('L', (w, h), 0); po = out.load()
    for y in range(h):
        row = _BAYER[y % 4]
        for x in range(w):
            if px[x, y] * k > (row[x % 4] + 0.5) * 16: po[x, y] = 255
    return out

def _mono_finish(ctx, B, L, act, t):
    """L (net, mat, chu) -> trang dac; B (nen, mang to) -> cham hat Bayer"""
    img = Image.merge('RGB', (L.convert('L'), B.convert('L'), Image.new('L', (W, H), 0)))
    for (t0, t1, fn, kw) in act:
        if getattr(fn, 'layer', 'under') == 'top':
            ctx.img = img; fn(ctx, (t - t0) / max(1e-6, t1 - t0), **kw); img = ctx.img
    sm = img.resize((MONO_W, MONO_H), Image.LANCZOS)
    r, g, _ = sm.split()
    on = r.point(lambda v: 255 if v > 70 else 0)
    g = g.point(lambda v: int(255 * (v / 255) ** 1.7))   # vung toi -> den han, chi mang sang moi co cham
    mono = ImageChops.lighter(on, _bayer(g, 0.95))
    small = Image.merge('RGB', (mono, mono, mono))
    for (t0, t1, fn, kw) in act:
        if getattr(fn, 'layer', 'under') == 'post':
            ctx.small = small; fn(ctx, (t - t0) / max(1e-6, t1 - t0), **kw); small = ctx.small
    return small.convert('L').point(lambda v: 255 if v > 110 else 0).convert('1')
