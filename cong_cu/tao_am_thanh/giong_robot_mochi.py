# -*- coding: utf-8 -*-
"""
GIỌNG ROBOT MOCHI — tạo 25 tiếng giọng theo cảm xúc, 100% bằng mã (không dùng giọng AI nào).

Ý tưởng: Mochi là sinh vật-robot nhỏ. Giọng = dao động "bíp mềm" có màu nguyên âm (2–3 formant),
đường cao độ kể cảm xúc (vui: vút lên; buồn: chùng xuống, run; giận: trầm, rè; sợ: run nhanh...),
phụ âm bằng nhiễu ngắn (k, ch, s, h...), chút "máy" (điều chế vòng + giảm bit nhẹ).
Câu tiếng Nhật được "hát" theo đúng số âm tiết và nguyên âm (kiểu giọng nhân vật game), không đọc rõ chữ.

Đầu ra: ../giong_robot/v_<tên> (1..4).mp3 , t_<tên> (1..4).mp3   (đúng dạng build.py đọc)
        4 bản mỗi tiếng = 4 biến thể ngẫu nhiên nhẹ (cao độ, nhịp, đường giọng).
Chạy:   python giong_robot_mochi.py
Ghép 102 file (PowerShell), kèm lớp cảm xúc (cam_xuc.py):
  python build.py; python tao_tieng_phu.py

Thư viện: numpy, scipy (BSD-3). Giấy phép mã: MIT. Âm thanh tạo ra: của dự án (CC BY-NC theo gói GitHub).
"""
import os, subprocess, tempfile, zlib
import numpy as np
from scipy.signal import iirpeak, lfilter, butter
from scipy.io import wavfile

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('ROBOT_OUT') or os.path.join(HERE, 'giong_robot')
BASE = 640.0   # cao độ gốc của Mochi (Hz)

# Formant (F1, F2, F3) cho nguyên âm — dời lên cho "sinh vật nhỏ"
VOW = {'a': (1050, 1750, 3400), 'i': (430, 3000, 4100), 'u': (470, 1150, 3000), 'e': (650, 2500, 3700),
       'o': (760, 1250, 3200), 'n': (330, 1600, 3000), 'm': (300, 1300, 2800)}


def st(x): return 2 ** (x / 12)


def curve(pts, n):
    t = np.linspace(0, 1, n); xs = np.array([p[0] for p in pts]); ys = np.array([p[1] for p in pts], float)
    out = np.empty(n)
    for i in range(len(xs) - 1):
        m = (t >= xs[i]) & (t <= xs[i + 1]); u = (t[m] - xs[i]) / max(xs[i + 1] - xs[i], 1e-9)
        u = (1 - np.cos(np.pi * u)) / 2; out[m] = ys[i] + (ys[i + 1] - ys[i]) * u
    return out


def env(n, a, r, sus=1.0):
    e = np.full(n, sus); na = max(1, min(n // 2, int(a * SR))); nr = max(1, min(n // 2, int(r * SR)))
    e[:na] = np.linspace(0, 1, na) ** 1.3 * sus; e[-nr:] *= np.linspace(1, 0, nr) ** 1.6
    return e


def noise_band(n, lo, hi, rng):
    b, a = butter(2, [lo, min(hi, SR / 2 - 200)], btype='band', fs=SR)
    return lfilter(b, a, rng.standard_normal(n))


class Giong:
    """Một cấu hình giọng (cảm xúc) + bộ sinh ngẫu nhiên cho biến thể."""

    def __init__(self, seed, base=BASE, bright=1.0, rough=0.0, robot=0.16, bits=11):
        self.rng = np.random.default_rng(seed); self.base = base; self.bright = bright
        self.rough = rough; self.robot = robot; self.bits = bits

    def am_tiet(self, dur, pitch, vowel='a', amp=1.0, vib=(6.5, 0.025), cons=None, a=0.012, r=0.06,
                tremolo=None, breath=0.04):
        """Một âm tiết. pitch: [(t 0..1, bán cung so với gốc), ...]."""
        rng = self.rng; n = int(dur * SR); t = np.arange(n) / SR
        f0 = self.base * st(curve(pitch, n))
        vr, vd = vib
        f0 *= 1 + vd * np.sin(2 * np.pi * vr * t + rng.uniform(0, 6)) * np.linspace(0.4, 1, n)
        f0 *= 1 + 0.004 * rng.standard_normal(n).cumsum() / np.sqrt(np.arange(1, n + 1))   # trôi nhẹ, tự nhiên
        ph = 2 * np.pi * np.cumsum(f0) / SR
        k = np.arange(1, 9); w = (1 / k ** (1.35 - 0.35 * self.bright))
        src = sum(wi * np.sin(ki * ph) for ki, wi in zip(k, w))
        if self.rough:      # rè: điều chế biên độ nhanh (gầm, giận)
            src *= 1 - self.rough + self.rough * np.abs(np.sin(2 * np.pi * 34 * t + rng.uniform(0, 6)))
        F = VOW[vowel]; y = 0.25 * src
        for f, q, g in zip(F, (4.0, 6.0, 7.0), (1.0, 0.75 * self.bright, 0.35 * self.bright)):
            b, aa = iirpeak(min(f, SR / 2 - 300), q, fs=SR); y = y + g * lfilter(b, aa, src)
        y += breath * noise_band(n, 1500, 7000, rng)
        y *= env(n, a, r) * amp
        if tremolo: y *= 1 - tremolo[1] + tremolo[1] * np.sin(2 * np.pi * tremolo[0] * t) ** 2
        if cons: y = np.concatenate([self.phu_am(cons, amp), y])
        return y

    def phu_am(self, c, amp=1.0):
        rng = self.rng
        spec = {'k': (0.035, 1800, 4500, .7), 'g': (0.03, 400, 2200, .6), 'ch': (0.06, 2800, 7000, .55),
                's': (0.07, 4500, 9500, .45), 'h': (0.06, 900, 5000, .35), 't': (0.02, 2500, 6000, .7),
                'b': (0.02, 150, 900, .8), 'p': (0.02, 300, 2500, .7), 'z': (0.06, 3500, 8000, .4),
                'r': (0.03, 600, 2500, .5), 'n': (0.04, 150, 600, .5), 'm': (0.04, 120, 500, .5),
                'sh': (0.07, 2500, 6500, .5), 'f': (0.08, 1500, 7000, .35)}[c]
        d, lo, hi, g = spec; n = int(d * SR)
        return noise_band(n, lo, hi, rng) * env(n, 0.004, d * 0.6) * g * amp * 0.5

    def lang(self, dur): return np.zeros(int(dur * SR))

    def hoan_thien(self, parts, tail=0.06):
        x = np.concatenate(parts + [self.lang(tail)])
        t = np.arange(len(x)) / SR
        x = x * (1 - self.robot + self.robot * np.sin(2 * np.pi * 62 * t))          # chút "máy"
        q = 2 ** (self.bits - 1); x = np.round(x / (np.abs(x).max() + 1e-9) * q) / q   # giảm bit nhẹ
        b, a = butter(2, 160, btype='high', fs=SR); x = lfilter(b, a, x)
        return x / (np.abs(x).max() + 1e-9) * 0.9


# --------------------------------------------------------------------------- công thức từng tiếng
def _j(g, s=1.0): return g.rng.uniform(-s, s)      # dao động nhỏ cho biến thể


def chao_vui(g):   # "bi–dii!": nảy lên rồi vút cao, có rung
    return [g.am_tiet(0.11, [(0, 0), (1, 3 + _j(g))], 'i', cons='b', vib=(0, 0), r=0.03), g.lang(0.04),
            g.am_tiet(0.40, [(0, 2), (0.4, 7 + _j(g)), (0.8, 9 + _j(g)), (1, 8)], 'i', vib=(8, 0.03), r=0.12)]


def vui_ngan(g):   # "yay!": một tiếng vui nảy ngắn
    return [g.am_tiet(0.30, [(0, 3), (0.35, 9 + _j(g)), (1, 7)], 'a', vib=(9, 0.02), a=0.008, r=0.09)]


def cuoi_khuc_khich(g):   # "hi-hi-hi-hi-hi": 5–6 nhịp ngắn, cả chuỗi hạ dần
    p = []; n = 6 if g.rng.random() > .4 else 5
    for k in range(n):
        top = 8 - 1.1 * k + _j(g, .4)
        p += [g.am_tiet(0.065 + 0.004 * k, [(0, top), (1, top - 2.2)], 'i' if k % 2 == 0 else 'e',
                        amp=1 - 0.07 * k, vib=(0, 0), cons='h' if k == 0 else None, a=0.004, r=0.025, breath=.08),
              g.lang(0.055 + 0.008 * k)]
    return p + [g.am_tiet(0.22, [(0, 1), (0.5, 2.5), (1, 1.5)], 'n', amp=.45, vib=(6, .03))]


def cuoi_gian(g):   # "fu-fu-fu": trầm, ranh mãnh
    g.base *= st(-7); p = []
    for k in range(3):
        p += [g.am_tiet(0.11, [(0, 2 - k * .5), (1, -1 - k * .5)], 'u', cons='f', vib=(0, 0), a=.006, r=.04, breath=.12), g.lang(0.08)]
    return p + [g.am_tiet(0.3, [(0, 0), (0.6, 2), (1, -2)], 'n', amp=.5, vib=(5, .04))]


def khoc(g):   # "u-waaan~": mếu → khóc run, chùng xuống
    return [g.am_tiet(0.16, [(0, 2), (1, 0)], 'u', amp=.7, vib=(0, 0)),
            g.am_tiet(0.95 + 0.1 * g.rng.random(), [(0, 4), (0.25, 6 + _j(g)), (0.7, 2), (1, -3)], 'a',
                      vib=(7.5, 0.05), tremolo=(9, 0.35), r=0.3),
            g.lang(0.08), g.am_tiet(0.35, [(0, 1), (1, -4)], 'u', amp=.6, vib=(8, .06), tremolo=(10, .4), r=.2)]


def sut_sit(g):   # hai lần hít mũi
    p = []
    for k in range(2):
        n = int(0.13 * SR); x = noise_band(n, 1800, 6000, g.rng) * env(n, 0.03, 0.06) * (.9 - .2 * k)
        p += [x * 0.6, g.lang(0.12)]
    return p + [g.am_tiet(0.14, [(0, 0), (1, -2)], 'n', amp=.35, vib=(0, 0))]


def bat_man(g):   # càu nhàu "mmm…" rồi "hmph!" cụt
    g.base *= st(-3)
    return [g.am_tiet(0.35, [(0, -1), (0.5, 0.5), (1, -1)], 'm', amp=.55, vib=(4, .03)), g.lang(0.07),
            g.am_tiet(0.13, [(0, 5 + _j(g)), (1, -2)], 'u', cons='h', vib=(0, 0), a=.004, r=.05)]


def gam_nho(g):   # sinh vật nhỏ cố gầm: "grrr" rè
    g.base *= st(-12); g.rough = 0.55
    return [g.am_tiet(0.9 + 0.2 * g.rng.random(), [(0, -1), (0.3, 1.5), (0.8, 0.5), (1, -2)], 'o', cons='g',
                      vib=(3, .04), a=.05, r=.15)]


def gam_khong_lo(g):   # quái vật khổng lồ: rất trầm, rè, dài
    g.base *= st(-26); g.rough = 0.7; g.bright = 0.7
    x = g.am_tiet(1.6, [(0, -2), (0.25, 3), (0.7, 1), (1, -4)], 'a', vib=(2.5, .05), a=.12, r=.5, breath=.25)
    n = len(x); x += 0.5 * noise_band(n, 80, 900, g.rng) * env(n, .2, .6)
    return [x]


def ngac_nhien(g):   # "eh?!": vút lên nhanh
    return [g.am_tiet(0.20, [(0, 1), (0.6, 10 + _j(g)), (1, 12)], 'e', vib=(0, 0), a=.004, r=.05, breath=.06)]


def to_mo(g):   # "hm?": nhỏ, cong lên ở cuối
    return [g.am_tiet(0.24, [(0, -1), (0.6, 0), (1, 5 + _j(g))], 'n', amp=.8, vib=(0, 0), r=.06)]


def so_hai(g):   # "hiii!": cao, run nhanh
    return [g.am_tiet(0.55, [(0, 9), (0.3, 12 + _j(g)), (1, 10)], 'i', cons='h', vib=(13, 0.045), tremolo=(16, .3), r=.12)]


def ngap(g):   # hít vào → "aaa" mở lên rồi chùng chậm → lẩm bẩm
    n = int(0.35 * SR); hit = noise_band(n, 900, 4000, g.rng) * curve([(0, 0), (.7, 1), (1, .3)], n) * .35
    a = g.am_tiet(1.4, [(0, -2), (0.3, 4 + _j(g)), (0.6, 2), (1, -6)], 'a', vib=(4.5, .05), a=.15, r=.45, breath=.14)
    # miệng khép dần: lọc thấp trượt
    seg = 2048; y = np.zeros_like(a); cut = curve([(0, 6000), (0.4, 5200), (1, 900)], len(a) // seg + 1)
    for i in range(0, len(a), seg):
        b, aa = butter(2, cut[i // seg], fs=SR); y[i:i + seg] = lfilter(b, aa, a[i:i + seg])
    return [hit, y, g.lang(.06), g.am_tiet(0.15, [(0, -3), (1, -5)], 'm', amp=.4, vib=(0, 0)),
            g.am_tiet(0.2, [(0, -4), (1, -7)], 'm', amp=.35, vib=(0, 0))]


def ngay(g):   # một nhịp ngáy dễ thương: hít "khò" + thở ra "pyuu"
    n = int(0.45 * SR); t = np.arange(n) / SR
    k = noise_band(n, 120, 900, g.rng) * (0.6 + 0.4 * np.sin(2 * np.pi * 28 * t)) * env(n, .12, .15) * .8
    out = g.am_tiet(0.35, [(0, 3), (1, -3)], 'u', amp=.35, vib=(0, 0), breath=.3, a=.04, r=.15)
    return [k, g.lang(0.08), out]


def hat_xi(g):   # "a… a… ACHOO!"
    return [g.am_tiet(0.16, [(0, 0), (1, 2)], 'a', amp=.5, vib=(0, 0), breath=.12), g.lang(0.12),
            g.am_tiet(0.2, [(0, 2), (1, 4.5)], 'a', amp=.65, vib=(0, 0), breath=.15), g.lang(0.08),
            g.am_tiet(0.08, [(0, 9), (1, 7)], 'a', cons='ch', vib=(0, 0), a=.003, r=.02),
            g.am_tiet(0.18, [(0, 7), (1, 0)], 'u', vib=(0, 0), a=.003, r=.1)]


def yeu(g):   # "kyuuu~": ngọt, vút lên rồi rơi mềm, rung nhiều
    return [g.am_tiet(0.75, [(0, 3), (0.35, 11 + _j(g)), (1, 6)], 'u', cons='k', vib=(7, .055), r=.25, breath=.05)]


def hon(g):   # "chu~": tiếng hôn nhỏ
    n = int(0.03 * SR); smack = noise_band(n, 800, 5000, g.rng) * env(n, .002, .02) * .9
    return [smack, g.am_tiet(0.22, [(0, 7), (1, 9 + _j(g))], 'u', cons='ch', amp=.7, vib=(6, .03), r=.1)]


def an_ngon(g):   # "nom nom nom… mmm~!"
    p = []
    for k in range(3):
        p += [g.am_tiet(0.1, [(0, 2 - k), (1, 0 - k)], 'o', cons='n', amp=.6, vib=(0, 0), a=.006, r=.03), g.lang(0.06)]
    return p + [g.lang(0.08), g.am_tiet(0.5, [(0, 2), (0.5, 7 + _j(g)), (1, 5)], 'm', vib=(7, .04), r=.15)]


def ho_hao(g):   # "hyaa!": dứt khoát, đầy năng lượng
    return [g.am_tiet(0.32, [(0, 2), (0.3, 10 + _j(g)), (1, 8)], 'a', cons='h', vib=(0, 0), a=.004, r=.08, breath=.08)]


def ngau(g):   # "fuu~" thở ra tự tin + "hm" ngắn
    g.base *= st(-5)
    n = int(0.4 * SR); fu = noise_band(n, 600, 3500, g.rng) * env(n, .03, .25) * .45
    return [fu, g.lang(0.05), g.am_tiet(0.28, [(0, 0), (0.5, 2), (1, 0)], 'm', amp=.6, vib=(5, .02))]


# tiếng Nhật: "hát" theo âm tiết (phụ âm, nguyên âm, độ dài, cao độ)
def _cau(g, am):
    p = []
    for c, v, d, pa, pb in am:
        p.append(g.am_tiet(d, [(0, pa), (1, pb)], v, cons=c, vib=(6, .02), a=.008, r=.04)); p.append(g.lang(0.02))
    return p


def t_mochi(g):     return _cau(g, [('m', 'o', .13, 3, 4), ('ch', 'i', .26, 7 + _j(g), 9)])
def t_konnichiwa(g):return _cau(g, [('k', 'o', .1, 3, 4), ('n', 'n', .08, 4, 4), ('n', 'i', .09, 6, 6), ('ch', 'i', .09, 7, 7), (None, 'a', .25, 8 + _j(g), 10)])
def t_ganbare(g):   return _cau(g, [('g', 'a', .12, 2, 3), ('b', 'a', .11, 5, 5), ('r', 'e', .26, 8 + _j(g), 10)])
def t_oishii(g):    return _cau(g, [(None, 'o', .1, 3, 4), (None, 'i', .08, 5, 5), ('sh', 'i', .32, 8 + _j(g), 11)])
def t_ikuzo(g):     return _cau(g, [(None, 'i', .08, 2, 3), ('k', 'u', .1, 5, 5), ('z', 'o', .28, 9 + _j(g), 8)])


TIENG = dict(chao_vui=chao_vui, vui_ngan=vui_ngan, cuoi_khuc_khich=cuoi_khuc_khich, cuoi_gian=cuoi_gian,
             khoc=khoc, sut_sit=sut_sit, bat_man=bat_man, gam_nho=gam_nho, gam_khong_lo=gam_khong_lo,
             ngac_nhien=ngac_nhien, to_mo=to_mo, so_hai=so_hai, ngap=ngap, ngay=ngay, hat_xi=hat_xi, yeu=yeu,
             hon=hon, an_ngon=an_ngon, ho_hao=ho_hao, ngau=ngau, t_mochi=t_mochi, t_konnichiwa=t_konnichiwa,
             t_ganbare=t_ganbare, t_oishii=t_oishii, t_ikuzo=t_ikuzo)
# độ "máy" và độ sáng theo nhóm
KIEU = dict(cuoi_gian=dict(robot=.24, bright=.8), bat_man=dict(robot=.22), gam_nho=dict(robot=.2, bits=10),
            gam_khong_lo=dict(robot=.12, bits=10), khoc=dict(robot=.12), sut_sit=dict(robot=.1), ngay=dict(robot=.1),
            ngap=dict(robot=.12), yeu=dict(robot=.12, bright=1.1), hon=dict(robot=.12))


def tao(ten, k):
    g = Giong(seed=zlib.crc32(f"{ten}{k}".encode()), **KIEU.get(ten, {}))
    g.base *= st(g.rng.uniform(-0.8, 0.8))
    return g.hoan_thien(TIENG[ten](g))


def main():
    os.makedirs(OUT, exist_ok=True); tmp = tempfile.mkdtemp()
    for ten in TIENG:
        for k in (1, 2, 3, 4):
            x = tao(ten, k)   # cả câu tiếng Nhật cũng dùng giọng robot (hát theo âm tiết)
            assert np.isfinite(x).all()
            w = os.path.join(tmp, 'x.wav'); wavfile.write(w, SR, (x * 32767).astype(np.int16))
            fn = os.path.join(OUT, f'{ten if ten.startswith("t_") else "v_" + ten} ({k}).mp3')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', w, '-b:a', '160k', fn], check=True)
        print(f'{ten:16s} {len(x) / SR:.2f}s')


if __name__ == '__main__':
    main()
