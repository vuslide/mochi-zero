"""MOCHI ZERO - robot chien dau tu thiet ke (khong phai nhan vat co ban quyen).
Dau nho + vai to + eo thon + chan dai; 2 mat xanh la; 1 mao luoi kiem; long nguc phat sang xanh; kiem nang luong cyan.
Ky thuat: giap 3 tong (sang/giua/toi) theo huong sang, vien sang nguoc (rim light), ghost afterimage, impact frame."""
import math, random
from PIL import Image, ImageChops, ImageOps
from facekit import *
from fxlib import fx, _star, _text

T_WHITE = ((214, 220, 234), (252, 253, 255), (128, 138, 165))
T_METAL = ((108, 116, 138), (170, 178, 198), (52, 57, 75))
T_BLUE = ((45, 95, 205), (115, 165, 255), (22, 45, 112))
T_ORG = ((240, 130, 40), (255, 192, 115), (150, 70, 20))
T_DARK = ((34, 38, 52), (72, 78, 98), (14, 15, 22))
EYEG = (120, 255, 150)
CORE = (90, 200, 255)
LIGHT = (-0.55, -0.83)

class Pen:
    def __init__(self, ctx, ox, oy, s=1.0, deg=0.0, flip=1, rim=None, rimdir=(0.85, -0.5), ghost=None):
        self.ctx, self.ox, self.oy, self.s, self.deg, self.flip = ctx, ox, oy, s, deg, flip
        self.rim, self.rimdir, self.ghost = rim, rimdir, ghost
        self.c, self.sn = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    def P(self, x, y):
        x *= self.s * self.flip; y *= self.s
        return (self.ox + x * self.c - y * self.sn, self.oy + x * self.sn + y * self.c)
    def child(self, x, y, s=1.0, deg=0.0, flip=None):
        X, Y = self.P(x, y)
        return Pen(self.ctx, X, Y, self.s * s, self.deg + deg * self.flip, self.flip if flip is None else flip, self.rim, self.rimdir, self.ghost)
    def w(self, k=3): return max(1, int(round(k * self.s)))

import facekit as _fk
def plate(pen, pts, tone, bevel=True):
    W_ = [pen.P(x, y) for x, y in pts]
    d = pen.ctx.dB
    if _fk.MONO and not pen.ghost:   # don sac: ruot cham nhe + vien trang (net ve mecha)
        d.polygon(W_, fill=scalec(tone[0], 0.55))
        if tone[0][0] + tone[0][1] + tone[0][2] > 150:
            pen.ctx.dL.line(W_ + [W_[0]], fill=(255, 255, 255), width=max(3, pen.w(4)))
        return
    if pen.ghost:
        pen.ctx.dL.polygon(W_, fill=pen.ghost); return
    d.polygon(W_, fill=tone[0])
    if not bevel: return
    cx = sum(p[0] for p in W_) / len(W_); cy = sum(p[1] for p in W_) / len(W_)
    area = sum(W_[i][0] * W_[(i + 1) % len(W_)][1] - W_[(i + 1) % len(W_)][0] * W_[i][1] for i in range(len(W_)))
    sg = 1 if area > 0 else -1
    wd = pen.w(3)
    for i in range(len(W_)):
        a, b = W_[i], W_[(i + 1) % len(W_)]
        ex, ey = b[0] - a[0], b[1] - a[1]; L = math.hypot(ex, ey) or 1
        nx, ny = ey / L * sg, -ex / L * sg
        dot = nx * LIGHT[0] + ny * LIGHT[1]
        ia = (a[0] + (cx - a[0]) * .07, a[1] + (cy - a[1]) * .07); ib = (b[0] + (cx - b[0]) * .07, b[1] + (cy - b[1]) * .07)
        if dot > 0.3: d.line([ia, ib], fill=tone[1], width=wd)
        elif dot < -0.3: d.line([ia, ib], fill=tone[2], width=wd)
        if pen.rim and nx * pen.rimdir[0] + ny * pen.rimdir[1] > 0.55:
            pen.ctx.dL.line([a, b], fill=pen.rim, width=max(1, pen.w(2.5)))

def pline(pen, pts, col, k=2):
    if pen.ghost: return
    pen.ctx.dB.line([pen.P(x, y) for x, y in pts], fill=col, width=pen.w(k))

def glow_poly(pen, pts, col):
    pen.ctx.dL.polygon([pen.P(x, y) for x, y in pts], fill=col)

def glow_circ(pen, x, y, r, col):
    X, Y = pen.P(x, y); r *= pen.s
    pen.ctx.dL.ellipse([X - r, Y - r, X + r, Y + r], fill=col)

def mirror(pts): return [(-x, y) for x, y in pts]

# ======================================================================= DAU
def head(pen, eye=1.0, crest=1.0, t=0.0):
    """dau ~ +-70 ngang, -60..45 doc (don vi local)"""
    # tai cam bien
    for sx in (1, -1):
        plate(pen, [(sx * 60, -14), (sx * 80, -10), (sx * 80, 14), (sx * 60, 18)], T_METAL)
        plate(pen, [(sx * 80, -8), (sx * 88, -6), (sx * 88, 10), (sx * 80, 12)], T_ORG)
    # mao luoi kiem (mot luoi, vuot thang len)
    h = 30 + 55 * crest
    plate(pen, [(-7, -40), (7, -40), (5, -55 - h * .7), (0, -62 - h), (-4, -55 - h * .7)], T_WHITE)
    pline(pen, [(0, -44), (0, -55 - h * .8)], T_BLUE[0], 2)
    # vo mu
    plate(pen, [(-62, -28), (-48, -56), (48, -56), (62, -28), (66, 10), (52, 38), (-52, 38), (-66, 10)], T_WHITE)
    pline(pen, [(-30, -54), (-38, -26)], T_WHITE[2], 1.5); pline(pen, [(30, -54), (38, -26)], T_WHITE[2], 1.5)
    # vanh tran che mat (tao bong)
    plate(pen, [(-66, -24), (66, -24), (58, -9), (-58, -9)], T_WHITE)
    # hoc mat toi
    plate(pen, [(-54, -9), (54, -9), (47, 9), (-47, 9)], T_DARK, bevel=False)
    # mat sac nghieng vao trong (hung)
    for sx in (1, -1):
        e = [(sx * 46, -6), (sx * 12, -1), (sx * 14, 6), (sx * 41, 6)]
        if eye > 0.02:
            glow_poly(pen, e, lerpc((0, 0, 0), EYEG, eye))
            glow_poly(pen, [(sx * 40, -3), (sx * 18, 0), (sx * 19, 2), (sx * 39, 1)], lerpc((0, 0, 0), (235, 255, 240), eye))
    # da quy tran
    gx, gy = 0, -28
    plate(pen, [(-10, -32), (10, -32), (14, -24), (10, -17), (-10, -17), (-14, -24)], T_METAL)
    glow_poly(pen, [(-7, -30), (7, -30), (10, -24), (7, -19), (-7, -19), (-10, -24)], lerpc((0, 0, 0), CORE, max(.3, eye)))
    # tam mat na (khong ranh, khong do)
    plate(pen, [(-30, 9), (30, 9), (22, 36), (-22, 36)], T_METAL)
    pline(pen, [(0, 12), (0, 33)], T_METAL[2], 1.5)
    glow_circ(pen, -12, 22, 2.5, lerpc((0, 0, 0), CORE, eye)); glow_circ(pen, 12, 22, 2.5, lerpc((0, 0, 0), CORE, eye))
    # giap ma goc canh
    for sx in (1, -1):
        plate(pen, [(sx * 66, 0), (sx * 46, 8), (sx * 40, 38), (sx * 58, 46), (sx * 72, 20)], T_WHITE)
        pline(pen, [(sx * 52, 18), (sx * 62, 16)], T_BLUE[0], 2)

# ======================================================================= THAN (nhin thang)
def arm(pen, sw=0.0, t=0.0):
    plate(pen, [(-18, 0), (18, 0), (16, 72), (-16, 72)], T_METAL)
    for k in (20, 40, 58): pline(pen, [(-16, k), (16, k)], T_METAL[2], 1.5)
    plate(pen, [(-22, 62), (22, 62), (22, 82), (-22, 82)], T_DARK)
    plate(pen, [(-28, 74), (28, 70), (32, 140), (-24, 148)], T_WHITE)
    plate(pen, [(-28, 96), (-12, 94), (-10, 128), (-26, 132)], T_BLUE)
    plate(pen, [(-16, 144), (16, 142), (18, 172), (-14, 174)], T_METAL)
    if sw > 0:
        L = 230 * sw
        X0, Y0 = pen.P(0, 160); X1, Y1 = pen.P(0, 160 + L)
        d = pen.ctx.dL
        d.line([(X0, Y0), (X1, Y1)], fill=(70, 200, 255), width=pen.w(30))
        d.line([(X0, Y0), (X1, Y1)], fill=(170, 235, 255), width=pen.w(16))
        d.line([(X0, Y0), (X1, Y1)], fill=(255, 255, 255), width=pen.w(6))
        plate(pen, [(-9, 150), (9, 150), (9, 185), (-9, 185)], T_METAL)

def robot(pen, t, eye=1.0, crest=1.0, thrust=1.0, armL=10.0, armR=10.0, saber=0.0, lean=0.0):
    """armL/armR: goc tay (do) so voi buong thang; duong = vung ra ngoai"""
    # canh day sau vai
    for sx in (1, -1):
        plate(pen, [(sx * 60, -196), (sx * 205, -232), (sx * 215, -214), (sx * 90, -180)], T_METAL)
        plate(pen, [(sx * 200, -236), (sx * 232, -242), (sx * 234, -222), (sx * 210, -214)], T_BLUE)
        if thrust > 0 and not pen.ghost:
            f = (30 + 18 * math.sin(t * 50 + sx)) * thrust
            glow_poly(pen, [(sx * 120, -192), (sx * 150, -198), (sx * 140, -198 + f)], (90, 170, 255))
    # chan
    for sx in (1, -1):
        plate(pen, [(sx * 18, 10), (sx * 66, 10), (sx * 60, 112), (sx * 22, 112)], T_METAL)
        plate(pen, [(sx * 12, 104), (sx * 72, 100), (sx * 78, 140), (sx * 44, 152), (sx * 10, 140)], T_WHITE)
        plate(pen, [(sx * 36, 112), (sx * 52, 112), (sx * 50, 130), (sx * 38, 130)], T_ORG)
        plate(pen, [(sx * 12, 140), (sx * 76, 138), (sx * 86, 252), (sx * 8, 256)], T_WHITE)
        plate(pen, [(sx * 64, 160), (sx * 80, 166), (sx * 84, 230), (sx * 68, 230)], T_BLUE)
        for k in (180, 200, 220): pline(pen, [(sx * 20, k), (sx * 58, k)], T_WHITE[2], 1.5)
        plate(pen, [(sx * 2, 248), (sx * 96, 246), (sx * 104, 288), (sx * 0, 290)], T_WHITE)
        plate(pen, [(sx * 20, 276), (sx * 90, 274), (sx * 92, 290), (sx * 18, 292)], T_METAL)
    # vay giap + eo
    plate(pen, [(-45, -95), (45, -95), (38, -48), (-38, -48)], T_METAL)
    for k in (-82, -70, -58): pline(pen, [(-40, k), (40, k)], T_METAL[2], 1.5)
    for sx in (1, -1):
        plate(pen, [(sx * 38, -52), (sx * 88, -46), (sx * 92, 22), (sx * 52, 30)], T_WHITE)
    plate(pen, [(-32, -52), (32, -52), (24, 14), (-24, 14)], T_WHITE)
    plate(pen, [(-8, -40), (8, -40), (8, -26), (-8, -26)], T_ORG)
    # nguc
    plate(pen, [(-106, -192), (106, -192), (120, -150), (96, -95), (-96, -95), (-120, -150)], T_WHITE)
    plate(pen, [(-36, -188), (36, -188), (30, -118), (-30, -118)], T_BLUE)
    for sx in (1, -1):
        plate(pen, [(sx * 92, -180), (sx * 46, -180), (sx * 50, -164), (sx * 94, -164)], T_DARK, bevel=False)
        for k in range(3): pline(pen, [(sx * 52, -176 + k * 5), (sx * 90, -176 + k * 5)], T_METAL[0], 1.2)
        pline(pen, [(sx * 40, -112), (sx * 92, -140)], T_WHITE[2], 1.5)
    # long nguc nang luong
    cx_, cy_ = 0, -152
    plate(pen, [(-20, -164), (20, -164), (26, -152), (20, -140), (-20, -140), (-26, -152)], T_DARK, bevel=False)
    pul = .75 + .25 * math.sin(t * 6)
    glow_poly(pen, [(-14, -160), (14, -160), (19, -152), (14, -144), (-14, -144), (-19, -152)], lerpc((0, 0, 0), CORE, eye * pul))
    # co + dau
    plate(pen, [(-18, -212), (18, -212), (20, -188), (-20, -188)], T_METAL)
    head(pen.child(0, -236, .5, lean * .5), eye, crest, t)
    # tay
    for sx, ang in ((-1, armL), (1, armR)):
        ap = pen.child(sx * 128, -170, 1.0, -sx * ang)
        arm(ap, saber if sx > 0 else 0.0, t)
    # giap vai (ve sau cung)
    for sx in (1, -1):
        plate(pen, [(sx * 104, -206), (sx * 178, -198), (sx * 196, -142), (sx * 152, -108), (sx * 106, -128)], T_WHITE)
        plate(pen, [(sx * 120, -200), (sx * 170, -194), (sx * 174, -180), (sx * 122, -186)], T_BLUE)
        plate(pen, [(sx * 182, -168), (sx * 196, -142), (sx * 186, -132), (sx * 174, -156)], T_ORG)
        pline(pen, [(sx * 130, -170), (sx * 160, -124)], T_WHITE[2], 1.5)

# ======================================================================= HIEU UNG
def glint(ctx, x, y, k, col=(200, 255, 210)):
    if k <= 0: return
    d = ctx.dL
    d.line([(x - 260 * k, y), (x + 260 * k, y)], fill=lerpc((0, 0, 0), col, k), width=3)
    d.line([(x, y - 70 * k), (x, y + 70 * k)], fill=lerpc((0, 0, 0), col, k), width=3)
    _star(d, x, y, 34 * k, (255, 255, 255), math.pi / 4)

def rays(ctx, cx, top, col, k=1.0):
    d = ctx.dL
    for i in range(7):
        a = -0.75 + i * 0.25; w = 26
        d.polygon([(cx + a * 40 - w * .3, top), (cx + a * 40 + w * .3, top), (cx + a * 520 + w * 2, H), (cx + a * 520 - w * 2, H)],
                  fill=lerpc((0, 0, 0), col, k * (.35 + .15 * math.sin(i * 2.1))))

def _sky(d, top, bot):
    if _fk.MONO: top, bot = scalec(top, .25), scalec(bot, .25)
    for y in range(0, H, 4): d.rectangle([0, y, W, y + 4], fill=lerpc(top, bot, y / H))

@fx('bg')
def z_hangar(ctx, p, ign=0.45, full=0.9, crest_at=1.6):
    t = ctx.t; dB = ctx.dB
    _sky(dB, (14, 18, 30), (5, 6, 10))
    for x in (60, 580):
        dB.rectangle([x - 30, 0, x + 30, H], fill=(22, 26, 38))
        for y in range(10, H, 40): dB.rectangle([x - 26, y, x + 26, y + 6], fill=(36, 42, 58))
    rays(ctx, 320, -20, (60, 90, 140), 1.0)
    eye = 0 if t < ign else clamp((t - ign) / (full - ign)) * (1 if int(t * 30) % 4 or t > full else .25)
    crest = .15 + .85 * ease((t - crest_at) / .3)
    push = 1 + .08 * ease((t - crest_at) / .7)
    for i in range(5):  # hoi nuoc
        q = (t * .6 + i / 5) % 1
        x = 80 + i * 120 + 30 * math.sin(i + t); y = H - q * 140
        r = 20 + q * 40
        dB.ellipse([x - r, y - r * .6, x + r, y + r * .6], fill=lerpc((5, 6, 10), (60, 66, 84), (1 - q) * .8))
    pen = Pen(ctx, 320, 190, 1.85 * push, -3 * ease((t - crest_at) / .5), rim=(120, 170, 255))
    # vai + nguc tren (cat canh can mat)
    plate(pen.child(0, 0), [(-140, 40), (140, 40), (170, 120), (-170, 120)], T_WHITE)
    plate(pen.child(0, 0), [(-40, 40), (40, 40), (36, 120), (-36, 120)], T_BLUE)
    head(pen, eye, crest, t)
    X, Y = pen.P(-29, -1)
    glint(ctx, X, Y, max(0, 1 - abs(t - full - .05) / .25))
    X2, Y2 = pen.P(29, -1)
    glint(ctx, X2, Y2, max(0, 1 - abs(t - full - .12) / .25) * .7)
    if t > ign:
        _text(ctx, (112, 26), 'MOCHI ZERO', (130, 190, 255), 24)
        _text(ctx, (540, 26), 'IGNITION' if t < crest_at else 'COMBAT MODE', (120, 255, 160), 22)

@fx('bg')
def z_cockpit(ctx, p, hud='', hud_at=0.0, alert=False, stamp_at=None):
    t = ctx.t; dB = ctx.dB; dL = ctx.dL
    _sky(dB, (16, 22, 40), (8, 10, 20))
    for i in range(16):
        x = (i * 97 + t * 340) % W; y = 24 + (i * 53) % 150
        dB.line([(x, y), (x + 34, y)], fill=(45, 55, 90), width=3)
    cx, cy = 320, 170
    # mu phi cong mecha: navy + mang trang + khung visor xanh
    dB.ellipse([cx - 196, cy - 182, cx + 196, cy + 196], fill=(30, 40, 70))
    dB.polygon([(cx - 150, cy - 120), (cx - 60, cy - 176), (cx + 60, cy - 176), (cx + 150, cy - 120), (cx + 120, cy - 100), (cx - 120, cy - 100)], fill=(214, 220, 234))
    dB.line([(cx - 60, cy - 174), (cx + 60, cy - 174)], fill=(252, 253, 255), width=4)
    dB.rectangle([cx - 8, cy - 178, cx + 8, cy - 104], fill=(45, 95, 205))
    for sd in (-1, 1):
        dB.polygon([(cx + sd * 190, cy - 30), (cx + sd * 214, cy - 10), (cx + sd * 214, cy + 70), (cx + sd * 190, cy + 90)], fill=(108, 116, 138))
        dL.rectangle([cx + sd * 214 - (6 if sd > 0 else 0), cy + 10, cx + sd * 214 + (0 if sd > 0 else 6), cy + 40], fill=(90, 200, 255))
    dB.rounded_rectangle([cx - 170, cy - 98, cx + 170, cy + 112], radius=56, fill=(6, 8, 16), outline=(45, 95, 205), width=10)
    if _fk.MONO:
        dL.ellipse([cx - 196, cy - 182, cx + 196, cy + 196], outline=(255, 255, 255), width=6)
        dL.rounded_rectangle([cx - 170, cy - 98, cx + 170, cy + 112], radius=56, outline=(255, 255, 255), width=6)
    dL.line([(cx - 140, cy - 76), (cx - 76, cy - 88)], fill=(60, 90, 140), width=6)
    for sd in (-1, 1):
        x0 = 0 if sd < 0 else W - 80
        dB.rectangle([x0, 0, x0 + 80, H], fill=(26, 30, 44))
        for j in range(6):
            on = (int(t * 4 + j * 1.7 + sd) % 3) == 0
            c = [(90, 200, 255), (120, 255, 150), (255, 160, 60)][j % 3]
            dL.rectangle([x0 + 16, 30 + j * 46, x0 + 38, 48 + j * 46], fill=c if on else scalec(c, .22))
            dL.rectangle([x0 + 46, 34 + j * 46, x0 + 66, 44 + j * 46], fill=(70, 110, 200))
    if alert and int(t * 6) % 2:
        dL.rectangle([80, 0, W - 80, 7], fill=(255, 150, 40)); dL.rectangle([80, H - 7, W - 80, H], fill=(255, 150, 40))
    if hud and t >= hud_at:
        dB.rounded_rectangle([86, 4, 330, 40], radius=8, fill=(10, 14, 24), outline=(60, 200, 130), width=3)
        _text(ctx, (98, 22), hud[:int(len(hud) * clamp((t - hud_at) * 3))], (120, 255, 170), 22, anchor='lm')
    if stamp_at is not None and t >= stamp_at:
        q = clamp((t - stamp_at) / .15); sz = lerp(1.8, 1.0, q)
        dB.rounded_rectangle([320 - 170 * sz, 250 - 26 * sz, 320 + 170 * sz, 250 + 26 * sz], radius=10, fill=(10, 14, 24), outline=(255, 190, 80), width=5)
        _text(ctx, (320, 250), 'MISSION COMPLETE', (255, 210, 110), int(30 * sz))

@fx('bg')
def z_launch(ctx, p, l1=3.6, l2=3.85, go=4.1):
    t = ctx.t; dB = ctx.dB; dL = ctx.dL
    _sky(dB, (8, 10, 18), (16, 20, 32))
    for i in range(-6, 7):  # sang cat-a-pun phoi canh
        dB.line([(320 + i * 20, 200), (320 + i * 120, H)], fill=(40, 46, 64), width=3)
    for k in range(6):
        y = 200 + ((k / 6 + t * (3 if t > go else .4)) % 1) ** 2 * 120
        dL.line([(320 - (y - 200) * 1.6 - 30, y), (320 - (y - 200) * 1.6 - 8, y)], fill=(255, 160, 60), width=4)
        dL.line([(320 + (y - 200) * 1.6 + 8, y), (320 + (y - 200) * 1.6 + 30, y)], fill=(255, 160, 60), width=4)
    if t < go:
        s = .3
        robot(Pen(ctx, 320, 205, s, rim=(120, 170, 255)), t, thrust=.4, armL=12, armR=12)
        dB.rounded_rectangle([210, 14, 430, 64], radius=12, fill=(24, 26, 36))
        for k, x in enumerate((250, 320, 390)):
            on = (t >= l1 and k == 0) or (t >= l2 and k == 1)
            dL.ellipse([x - 18, 22, x + 18, 56], fill=(255, 60, 60) if on else (50, 20, 20))
        _text(ctx, (320, 300), 'STAND BY', (255, 200, 110), 26)
    else:
        q = clamp((t - go) / (4.5 - go))
        for i in range(30):
            a = i * 2 * math.pi / 30 + .1; r0 = 40 + ((i * .37 + t * 3) % 1) * 400
            dL.line([(320 + r0 * math.cos(a), 160 + r0 * math.sin(a) * .6), (320 + (r0 + 80) * math.cos(a), 160 + (r0 + 80) * math.sin(a) * .6)], fill=(140, 180, 255), width=4)
        robot(Pen(ctx, 320, 175 + 40 * q, .3 + .55 * q, rim=(120, 170, 255)), t, thrust=1.5, armL=25, armR=25)
        dB.rounded_rectangle([210, 14, 430, 64], radius=12, fill=(24, 26, 36))
        for x in (250, 320, 390): dL.ellipse([x - 18, 22, x + 18, 56], fill=(70, 255, 120))
        _text(ctx, (320, 300), 'MOCHI ZERO, LAUNCH!', (255, 220, 120), 28)

def _ruins(dB, dL, t, glow=(255, 120, 60)):
    _sky(dB, (30, 14, 40), (70, 26, 30))
    R = random.Random(7); x = -10
    while x < W:
        w = R.randint(50, 110); h = R.randint(70, 180)
        top = H - 30 - h
        pts = [(x, H - 30), (x, top + R.randint(0, 25)), (x + w * .4, top), (x + w * .6, top + R.randint(10, 40)), (x + w, top + R.randint(0, 30)), (x + w, H - 30)]
        dB.polygon(pts, fill=(20, 14, 28))
        for k in range(3):
            if R.random() < .5:
                wx = x + R.randint(6, w - 12); dL.rectangle([wx, top + 30 + k * 30, wx + 6, top + 36 + k * 30], fill=(255, 170, 90))
        x += w + 4
    dB.rectangle([0, H - 30, W, H], fill=(28, 22, 34))
    for i in range(3):  # den pha tim kiem
        a = math.radians(-60 + i * 50 + 20 * math.sin(t * .8 + i))
        x0 = 100 + i * 220
        dL.polygon([(x0, H - 30), (x0 + 18, H - 30), (x0 + 600 * math.cos(a) + 40, H - 30 + 600 * math.sin(a)), (x0 + 600 * math.cos(a) - 40, H - 30 + 600 * math.sin(a))],
                   fill=(40, 36, 50))

@fx('bg')
def z_battle(ctx, p, dash=(4.5, 4.95), slashes=(5.0, 5.25), boom=5.4):
    t = ctx.t; dB = ctx.dB; dL = ctx.dL
    _ruins(dB, dL, t)
    a, b = dash
    q = ease((t - a) / (b - a))
    X = lerp(-140, 250, q); Y = 190
    tilt = 14 * (1 - q) if t < b else 6
    armR = 160
    sab = 1.0 if t > a + .2 else clamp((t - a) / .2)
    s1, s2 = slashes
    if s1 - .05 <= t < s2 - .05: armR = lerp(165, 35, clamp((t - s1 + .05) / .12))
    elif t >= s2 - .05: armR = lerp(35, 175, clamp((t - s2 + .05) / .12)) if t < s2 + .4 else 175
    rim = (255, 150, 80) if t >= boom else (150, 190, 255)
    # bong mo luc lao toi
    if a <= t <= b + .1:
        for k, lag in enumerate((.18, .12, .06)):
            qq = ease((t - lag - a) / (b - a))
            if qq <= 0: continue
            robot(Pen(ctx, lerp(-140, 250, qq), Y, .55, 14 * (1 - qq), ghost=lerpc((0, 0, 0), (60, 110, 220), .25 + k * .15)), t, thrust=0, armR=160, armL=40)
    robot(Pen(ctx, X, Y, .55, tilt, rim=rim), t, thrust=1.2 if t < b + .3 else .6, armL=40, armR=armR, saber=sab)
    if a <= t <= b + .35:  # tia lua truot dat
        k = clamp(1 - (t - b) / .35) if t > b else 1
        rr = random.Random(int(t * 120))
        for i in range(16):
            sx = X + rr.uniform(-60, 60); sy = Y + 160
            dL.line([(sx, sy), (sx - rr.uniform(30, 110), sy - rr.uniform(0, 50))], fill=lerpc((0, 0, 0), (255, 210, 110), k), width=4)
    for k, st in enumerate(slashes):
        q2 = (t - st) / .35
        if 0 <= q2 <= 1:
            cx_, cy_ = 470, 150; r = 120 + 50 * q2
            a0, a1 = (-120, 40) if k == 0 else (140, 300)
            for wdt, c in ((int(30 * (1 - q2)) + 3, (70, 200, 255)), (int(12 * (1 - q2)) + 1, (255, 255, 255))):
                dL.arc([cx_ - r, cy_ - r * .8, cx_ + r, cy_ + r * .8], a0, a1, fill=lerpc((0, 0, 0), c, 1 - q2), width=wdt)
    if t < boom:  # muc tieu: co may nhen tu thiet ke
        ex = 520 + 4 * math.sin(t * 7)
        dB.polygon([(ex - 60, 170), (ex + 60, 170), (ex + 40, 120), (ex - 40, 120)], fill=(60, 50, 70))
        for sd in (-1, 1):
            dB.line([(ex + sd * 50, 165), (ex + sd * 95, 240), (ex + sd * 85, 290)], fill=(70, 60, 80), width=10)
        dL.ellipse([ex - 12, 132, ex + 12, 156], fill=(255, 70, 70))
    q3 = (t - boom) / 1.0
    if 0 <= q3 <= 1:
        for rr_, c in ((170, (255, 110, 40)), (115, (255, 200, 90)), (60, (255, 255, 230))):
            r = rr_ * ease(clamp(q3 * 3))
            dL.ellipse([520 - r, 160 - r * .85, 520 + r, 160 + r * .85], fill=lerpc((0, 0, 0), c, 1 - q3))
        rr = 60 + 420 * ease(q3)
        dL.ellipse([520 - rr, 160 - rr * .35, 520 + rr, 160 + rr * .35], outline=lerpc((0, 0, 0), (255, 230, 180), 1 - q3), width=6)
        R = random.Random(9)
        for i in range(18):
            an = R.uniform(0, 2 * math.pi); sp = R.uniform(150, 380)
            x = 520 + math.cos(an) * sp * q3; y = 160 + math.sin(an) * sp * q3 * .7 + 200 * q3 * q3
            dB.rectangle([x - 6, y - 4, x + 6, y + 4], fill=(60, 50, 60))
        _text(ctx, (470, 285), 'DESTROYED', lerpc((0, 0, 0), (255, 230, 150), 1 - q3), 30)

@fx('post')
def impact_frame(ctx, p):
    g = ImageOps.grayscale(ctx.small)
    g = ImageOps.autocontrast(ImageOps.invert(g))
    ctx.small = Image.merge('RGB', (g, g, g.point(lambda v: min(255, int(v * 1.1)))))

@fx('top')
def shake(ctx, p, amt=10):
    R = ctx.rnd
    ctx.img = ImageChops.offset(ctx.img, int(R.uniform(-amt, amt) * (1 - p)), int(R.uniform(-amt, amt) * .6 * (1 - p)))

@fx('bg')
def z_hero(ctx, p, glint_at=11.2):
    t = ctx.t; dB = ctx.dB; dL = ctx.dL
    _sky(dB, (255, 120, 70), (60, 30, 90))
    dB.ellipse([360, 150, 560, 350], fill=(255, 200, 120))
    dL.ellipse([400, 190, 520, 310], fill=(80, 50, 20))
    for i in range(5):
        x = (i * 170 - t * 40) % (W + 220) - 110; y = 70 + (i % 3) * 40
        dB.ellipse([x - 90, y - 14, x + 90, y + 14], fill=(255, 160, 130))
    dB.polygon([(0, 270), (180, 250), (300, 262), (300, H), (0, H)], fill=(40, 22, 50))   # mom da
    pen = Pen(ctx, 215, 158, .44, -4, rim=(255, 170, 90), rimdir=(0.95, -0.3))
    robot(pen, t, thrust=.5, armL=18, armR=8)
    X, Y = pen.child(0, -236, .5).P(-29, -1)
    glint(ctx, X, Y, max(0, 1 - abs(t - glint_at) / .3), (255, 230, 190))
    for i in range(4):
        y = 140 + i * 35; x0 = (t * 220 + i * 90) % (W + 200) - 100
        dL.line([(x0, y), (x0 + 60, y - 4)], fill=(255, 210, 170), width=2)
