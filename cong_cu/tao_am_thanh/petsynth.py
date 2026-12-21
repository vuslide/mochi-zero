"""Bo tong hop am thanh pet ao (giong sinh vat nho + hieu ung hien dai).
Chi dung numpy + scipy. 44.1 kHz mono.
"""
import re
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
rng = np.random.default_rng(7)

def T(sec): return int(round(sec * SR))
def tt(n): return np.arange(n) / SR

# ======================================================================
#                           GIONG PET (formant)
# ======================================================================
# Formant (F1,F2,F3) cua giong nho, de thuong (da nang ~1.3 lan so voi nguoi lon)
VOW = {
    'a': (1050, 1650, 3400), 'i': (420, 3000, 3900), 'u': (440, 1150, 3000),
    'e': (650, 2400, 3400), 'o': (650, 1100, 3100),
    'n': (330, 1500, 3000), 'm': (300, 1100, 2900),
}
FBW = (320, 380, 500)
FGAIN = (1.0, 0.75, 0.35)

CONS = ['ch', 'sh', 'ts', 'ky', 'ny', 'hy', 'k', 't', 'p', 's', 'h', 'n', 'm', 'w', 'y',
        'r', 'b', 'd', 'g', 'f', 'z', 'j']

def _parse(text):
    """'mo-chi!' -> list of dict(cons, vowels, mod). Khoang trang = nghi ngan."""
    out = []
    for tok in re.split(r'(\s+|-)', text):
        if tok is None or tok == '' or tok == '-':
            continue
        if tok.isspace():
            out.append(dict(pause=True)); continue
        mods = ''.join(c for c in tok if c in '~!?.')
        core = ''.join(c for c in tok if c not in '~!?.')
        if core == 'n':  # chu ん
            out.append(dict(cons='', vowels='n', mod=mods)); continue
        cons = ''
        for c in CONS:
            if core.startswith(c) and len(core) > len(c):
                cons = c; break
        out.append(dict(cons=cons, vowels=core[len(cons):] or 'a', mod=mods))
    return out

def _bandnoise(n, fc, bw, order=2):
    lo, hi = max(60, fc - bw / 2), min(SR / 2 - 200, fc + bw / 2)
    sos = butter(order, [lo, hi], btype='band', fs=SR, output='sos')
    return sosfilt(sos, rng.standard_normal(n))

def speak(text, pitch=520, tempo=1.0, breath=0.10, rough=0.0, vib=0.025,
          pitch_list=None, amp=1.0, formant_shift=1.0, gap=0.035):
    """Tao 1 cau 'noi' de thuong. pitch: Hz goc. Mod: ~ keo dai, ! nhan, ? hoi, . ngan."""
    syl = _parse(text)
    base = 0.15 / tempo
    f0 = []; amps = []; F = [[], [], []]; noise_ev = []
    cur = [x * formant_shift for x in VOW['a']]
    t_cursor = 0
    si = 0
    for s in syl:
        if s.get('pause'):
            n = T(0.09 / tempo)
            f0 += [f0[-1] if f0 else pitch] * n; amps += [0.0] * n
            for k in range(3): F[k] += [cur[k]] * n
            t_cursor += n; continue
        p = pitch_list[si] if pitch_list and si < len(pitch_list) else pitch
        si += 1
        mod = s['mod']
        dur = base * (2.8 if '~' in mod else 1) * (0.6 if '.' in mod else 1) * (1.2 if '!' in mod else 1)
        c = s['cons']
        # ---------- phu am ----------
        cn = 0; c_amp = None; c_form = None
        if c in ('k', 't', 'p', 'ky'):
            cn = T(0.035); c_amp = 0.0
            fc, bw, bd = {'k': (2400, 1800, .025), 'ky': (3000, 2000, .03), 't': (4800, 3500, .02),
                          'p': (1100, 1400, .015)}[c]
            noise_ev.append((t_cursor + T(0.02), fc, bw, bd, 0.55))
        elif c in ('ch', 'j', 'ts', 'z'):
            cn = T(0.07); c_amp = 0.25 if c in ('j', 'z') else 0.0
            fc = 4600 if c in ('ch', 'j') else 6800
            noise_ev.append((t_cursor + T(0.01), fc, 3000, 0.06, 0.45))
        elif c in ('s', 'sh'):
            cn = T(0.09); c_amp = 0.0
            noise_ev.append((t_cursor, 7000 if c == 's' else 3900, 3500 if c == 's' else 2400, 0.09, 0.4))
        elif c in ('h', 'f', 'hy'):
            cn = T(0.06); c_amp = 0.0
            tv = VOW.get(s['vowels'][0], VOW['a'])
            noise_ev.append((t_cursor, tv[1] * formant_shift, 2200, 0.06, 0.35))
        elif c in ('n', 'm', 'ny'):
            cn = T(0.055); c_amp = 0.55; c_form = VOW['n' if c != 'm' else 'm']
        elif c in ('w', 'y'):
            cn = T(0.04); c_amp = 0.6; c_form = VOW['u' if c == 'w' else 'i']
        elif c == 'r':
            cn = T(0.02); c_amp = 0.35
        elif c in ('b', 'd', 'g'):
            cn = T(0.025); c_amp = 0.3; c_form = VOW['m']
            noise_ev.append((t_cursor + cn - T(.005), {'b': 900, 'd': 3500, 'g': 2200}[c], 1500, 0.012, 0.3))
        # ---------- nguyen am ----------
        vn = T(dur)
        n = cn + vn
        # cao do
        if '!' in mod:
            pc = np.interp(np.arange(n), [0, n * .25, n], [p * 1.12, p * 1.22, p * 0.85])
        elif '?' in mod:
            pc = np.interp(np.arange(n), [0, n * .4, n], [p * 0.95, p * 0.97, p * 1.38])
        elif '~' in mod:
            pc = np.interp(np.arange(n), [0, n * .3, n], [p * 1.04, p * 1.08, p * 0.86])
        else:
            pc = np.interp(np.arange(n), [0, n], [p * 1.06, p * 0.94])
        f0 += list(pc)
        # bien do
        a = np.ones(n)
        if c_amp is not None and cn > 0:
            a[:cn] = c_amp
        a[cn:cn + T(0.012)] *= np.linspace(0.3, 1, len(a[cn:cn + T(0.012)]))
        rel = min(T(gap), vn // 2)
        if rel > 0: a[-rel:] *= np.linspace(1, 0.15, rel)
        a *= (1.25 if '!' in mod else 1.0)
        amps += list(a)
        # formant
        targets = [VOW.get(v, VOW['a']) for v in s['vowels']]
        start = [x * formant_shift for x in (c_form or cur)]
        seg_pts = [0, cn]
        vals = [start, start]
        per = vn / len(targets)
        for j, tv in enumerate(targets):
            tv = [x * formant_shift for x in tv]
            seg_pts += [cn + per * j + min(T(0.04), per * .5), cn + per * (j + 1)]
            vals += [tv, tv]
        for k in range(3):
            F[k] += list(np.interp(np.arange(n), seg_pts, [v[k] for v in vals]))
        cur = [vals[-1][k] for k in range(3)]
        t_cursor += n
    N = len(f0)
    f0 = np.array(f0); amps = np.array(amps); F = [np.array(x) for x in F]
    # lam muot cao do (portamento) + rung + jitter
    k = np.exp(-1 / (0.018 * SR))
    from scipy.signal import lfilter
    f0 = lfilter([1 - k], [1, -k], f0, zi=[f0[0] * k])[0]
    tvec = tt(N)
    f0 = f0 * (1 + vib * np.sin(2 * np.pi * 5.8 * tvec) * np.clip(tvec * 3, 0, 1))
    jit = lfilter([0.002], [1, -0.998], rng.standard_normal(N)) * 0.6
    f0 = f0 * (1 + jit)
    amps = lfilter([1 - np.exp(-1 / (0.006 * SR))], [1, -np.exp(-1 / (0.006 * SR))], amps)
    # tong hop cong huong
    phase = 2 * np.pi * np.cumsum(f0) / SR
    out = np.zeros(N)
    K = int(9000 / max(80, f0.min()))
    for h in range(1, K + 1):
        fh = h * f0
        env = np.zeros(N)
        for i in range(3):
            env += FGAIN[i] / (1 + ((fh - F[i]) / (FBW[i] / 2)) ** 2)
        env = env * h ** -0.45 + 0.015
        env[fh > 9000] = 0
        out += env * np.sin(h * phase)
    if rough > 0:
        sub = np.sin(phase / 2) * 0.5
        am = 1 + rough * np.sin(2 * np.pi * 33 * tvec + np.cumsum(rng.standard_normal(N)) * 0.02)
        out = out * am + sub * rough * out.std() * 2
    out = out / (np.abs(out).max() + 1e-9)
    # hoi tho
    br = _bandnoise(N, 3500, 5000) * breath * 0.6
    out = (out + br) * amps
    for (pos, fc, bw, d, ga) in noise_ev:
        n = T(d)
        if pos + n > N: n = N - pos
        if n <= 0: continue
        e = np.exp(-np.arange(n) / (n / 3)) * np.minimum(1, np.arange(n) / (SR * .002))
        out[pos:pos + n] += _bandnoise(n, fc, bw) * e * ga * 2.2
    return out / (np.abs(out).max() + 1e-9) * amp

def laugh(n=4, pitch=600, syl='ha', step=0.11, amp=1.0, desc=0.06):
    """Tieng cuoi 'ahaha' - cac am tiet ngan, cao do giam dan"""
    parts = [speak(syl + '.', pitch=pitch * (1 - desc * i), tempo=1.4, breath=0.18) for i in range(n)]
    L = T(step * (n - 1)) + max(len(p) for p in parts)
    out = np.zeros(L)
    for i, p in enumerate(parts):
        out[T(step * i):T(step * i) + len(p)] += p * (1 - 0.08 * i)
    return out / np.abs(out).max() * amp

# ======================================================================
#                           HIEU UNG
# ======================================================================
def env_ad(n, a=0.005, d=None):
    t = tt(n)
    e = np.minimum(1, t / max(a, 1e-4))
    if d: e *= np.exp(-t / d)
    return e

def chime(f=1320, dur=1.2, amp=0.6, bright=1.0):
    n = T(dur); t = tt(n)
    parts = [(1, 1, 1.0), (2.76, .45 * bright, 2.2), (5.40, .22 * bright, 3.5), (8.93, .1 * bright, 5)]
    out = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k * 3 / dur) for r, a, k in parts)
    return out * env_ad(n, .002) * np.minimum(1, (dur - t) / (0.35 * dur)) * amp / 1.5

def pluck(f=660, dur=0.35, amp=0.6):
    n = T(dur); t = tt(n)
    out = (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .12 * np.sin(6 * np.pi * f * t))
    return out * env_ad(n, .002, dur / 4) * amp

def sparkles(dur=1.0, count=8, fmin=2600, fmax=6500, amp=0.35):
    out = np.zeros(T(dur) + T(0.5))
    for i in range(count):
        p = T(rng.uniform(0, dur)); c = chime(rng.uniform(fmin, fmax), 0.35, 1, bright=0.4)
        out[p:p + len(c)] += c * rng.uniform(.5, 1)
    return out / (np.abs(out).max() + 1e-9) * amp

def sweep_noise(dur, f_start, f_end, bw_ratio=0.6, amp=0.5, shape='bell'):
    """whoosh: nhieu qua bo loc bang thong di chuyen"""
    n = T(dur); blk = 256
    src = rng.standard_normal(n + blk)
    out = np.zeros(n + blk); zi = None
    for b in range(0, n, blk):
        fr = b / n
        fc = f_start * (f_end / f_start) ** fr
        bw = fc * bw_ratio
        lo, hi = max(40, fc - bw / 2), min(SR / 2 - 300, fc + bw / 2)
        sos = butter(2, [lo, hi], btype='band', fs=SR, output='sos')
        if zi is None: zi = np.zeros((sos.shape[0], 2))
        out[b:b + blk], zi = sosfilt(sos, src[b:b + blk], zi=zi)
    out = out[:n]
    t = np.linspace(0, 1, n)
    e = {'bell': np.sin(np.pi * t) ** 1.5, 'in': t ** 2, 'out': (1 - t) ** 2,
         'hit': np.minimum(1, t * 30) * (1 - t) ** 3}[shape]
    out = out * e
    return out / (np.abs(out).max() + 1e-9) * amp

def swish(dur=0.22, up=True, amp=0.5):
    return sweep_noise(dur, 700 if up else 4000, 4000 if up else 700, 0.7, amp)

def pop(f=520, amp=0.6):
    n = T(0.12); t = tt(n)
    fr = f * (1.8 * np.exp(-t / .01) + 0.7)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env_ad(n, .001, .035) * amp

def bloop(f1=300, f2=900, dur=0.18, amp=0.6):
    n = T(dur); fr = np.geomspace(f1, f2, n)
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) + 0.2 * np.sin(4 * np.pi * np.cumsum(fr) / SR)
    return s * np.sin(np.pi * np.linspace(0, 1, n)) ** 0.6 * amp

def boing(f=380, dur=0.5, amp=0.55):
    n = T(dur); t = tt(n)
    fr = f * (1 + 0.25 * np.sin(2 * np.pi * 14 * t) * np.exp(-t / .15)) * (1 + t * .4)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env_ad(n, .002, dur / 3) * amp

def thump(f=150, amp=0.8, dur=0.25):
    n = T(dur); t = tt(n)
    fr = f * (1 + 1.5 * np.exp(-t / .015))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) + .3 * np.sin(4 * np.pi * np.cumsum(fr) / SR)
    s = s * env_ad(n, .001, .07)
    s[:T(.01)] += rng.standard_normal(T(.01)) * np.linspace(.6, 0, T(.01))
    return s * amp

def heartbeat(beats=2, gap=0.55, amp=0.7):
    out = np.zeros(T(gap * beats + .3))
    for b in range(beats):
        for off, g in ((0, 1), (.16, .7)):
            th = thump(170, g)
            p = T(b * gap + off); out[p:p + len(th)] += th
    return out * amp

def impact(amp=0.9):
    th = thump(140, 1, 0.4)
    nz = sweep_noise(0.35, 3000, 300, 1.2, 0.5, 'hit')
    out = np.zeros(max(len(th), len(nz))); out[:len(th)] += th; out[:len(nz)] += nz
    return out / np.abs(out).max() * amp

def shing(amp=0.5, dur=1.0):
    n = T(dur); t = tt(n)
    out = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / d) * a for f, d, a in
              ((2950, .5, 1), (4130, .35, .7), (5270, .25, .5), (6900, .2, .35), (8400, .12, .25)))
    out = out * (1 + .2 * np.sin(2 * np.pi * 7 * t))
    nz = sweep_noise(.12, 3000, 9000, .5, .6, 'hit')
    out[:len(nz)] += nz
    return out * env_ad(n, .001) / np.abs(out).max() * amp

def siren(dur=2.0, amp=0.4, lo=620, hi=880, rate=1.6):
    n = T(dur); t = tt(n)
    fr = lo + (hi - lo) * (0.5 + 0.5 * np.tanh(4 * np.sin(2 * np.pi * rate * t)))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    s = np.sin(ph) + .3 * np.sin(2 * ph) + .15 * np.sin(3 * ph)
    e = np.minimum(1, t / .08) * np.minimum(1, (dur - t) / .2)
    return s * e * amp

def buzz(dur=2.0, f=210, amp=0.35, wobble=True):
    n = T(dur); t = tt(n)
    fr = f * (1 + (0.06 * np.sin(2 * np.pi * 0.7 * t) + 0.02 * np.sin(2 * np.pi * 3.1 * t) if wobble else 0))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    s = sum(np.sin(k * ph) / k ** 0.8 for k in range(1, 18))
    s *= 1 + .5 * np.sin(2 * np.pi * 26 * t)
    e = np.minimum(1, t / .15) * np.minimum(1, (dur - t) / .25) * (0.7 + 0.3 * np.sin(2 * np.pi * .7 * t))
    return s / np.abs(s).max() * e * amp

def zap(dur=0.15, amp=0.4):
    n = T(dur); t = tt(n)
    fr = 1800 * np.exp(-t / .04) + 200
    s = np.sign(np.sin(2 * np.pi * np.cumsum(fr) / SR)) * 0.6 + rng.standard_normal(n) * .4
    return s * env_ad(n, .001, dur / 3) * amp

def glitch(dur=0.6, amp=0.35):
    out = np.zeros(T(dur)); p = 0
    while p < len(out):
        L = T(rng.uniform(.015, .06)); f = rng.choice([220, 440, 880, 1760, 3520]) * rng.uniform(.9, 1.1)
        seg = np.sign(np.sin(2 * np.pi * f * tt(L))) if rng.random() < .6 else rng.standard_normal(L) * .7
        seg = np.round(seg * 4) / 4
        out[p:p + L] = seg[:len(out) - p] * (rng.random() < .8)
        p += L
    return out * amp

def neon_hum(dur=2.0, amp=0.25):
    n = T(dur); t = tt(n)
    s = sum(np.sin(2 * np.pi * 120 * k * t) / k for k in (1, 2, 3, 5, 7, 9))
    s = s / np.abs(s).max() * (0.8 + .2 * np.sin(2 * np.pi * 3 * t))
    return s * np.minimum(1, t / .1) * np.minimum(1, (dur - t) / .2) * amp

def click(amp=0.5, f=2200):
    n = T(.03); s = np.sin(2 * np.pi * f * tt(n)) * env_ad(n, .0005, .004)
    s[:T(.002)] += rng.standard_normal(T(.002)) * .8
    return s * amp

def tweets(n=4, amp=0.35):
    out = np.zeros(T(0.13 * n + .2))
    for i in range(n):
        L = T(.09); t = tt(L)
        fr = 3200 + 1400 * np.sin(np.pi * t / .09) * (1 if i % 2 else -0.6)
        s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / .09)
        out[T(.13 * i):T(.13 * i) + L] += s
    return out * amp

def engine(dur, rpm_pts, amp=0.6, cyl=4):
    """rpm_pts: [(thoi diem 0..1, rpm)]"""
    n = T(dur); x = np.linspace(0, 1, n)
    rpm = np.interp(x, [p[0] for p in rpm_pts], [p[1] for p in rpm_pts])
    ff = rpm / 60 * cyl / 2
    ph = 2 * np.pi * np.cumsum(ff) / SR
    s = np.zeros(n)
    for k in range(1, 26):
        s += np.sin(k * ph + rng.uniform(0, 6.28)) * (1 / k ** 0.7) * (1.4 if k in (2, 4, 6) else 1)
    rough = 1 + 0.35 * np.sin(ph * 0.5) + 0.2 * rng.standard_normal(n)
    s = s * rough
    exh = _bandnoise(n, 900, 1400) * (0.6 + 0.4 * np.sin(ph))
    s = s / np.abs(s).max() + exh / np.abs(exh).max() * 0.35
    e = np.minimum(1, x * dur / .1) * np.minimum(1, (1 - x) * dur / .3)
    return s / np.abs(s).max() * e * amp

def turbo_spool(dur=1.5, amp=0.35):
    n = T(dur); t = tt(n)
    fr = np.geomspace(1200, 7500, n)
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * (t / dur) ** 1.5
    s += sweep_noise(dur, 1500, 7000, 0.3, 0.4, 'in')
    return s / np.abs(s).max() * amp

def blowoff(amp=0.6):
    n = T(0.6); t = tt(n)
    nz = _bandnoise(n, 4500, 6000) * np.exp(-t / .12)
    flutter = _bandnoise(n, 900, 900) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 28 * t))) * np.exp(-t / .2) * (t > .12)
    s = nz + flutter * 0.8
    return s / np.abs(s).max() * amp

def spray(dur=0.5, amp=0.5):
    n = T(dur); t = tt(n)
    s = _bandnoise(n, 3800, 4500) * (0.7 + .3 * np.sin(2 * np.pi * 40 * t))
    e = np.minimum(1, t / .01) * np.exp(-t / (dur / 2))
    return s * e / np.abs(s).max() * amp

def rain(dur=2.5, amp=0.3, density=28):
    n = T(dur); out = _bandnoise(n, 5000, 6000) * 0.08
    for _ in range(int(density * dur)):
        p = T(rng.uniform(0, dur - .15)); d = pop(rng.uniform(1800, 4200), rng.uniform(.15, .45))
        out[p:p + len(d)] += d * 0.5
    t = tt(n); out *= np.minimum(1, t / .4) * np.minimum(1, (dur - t) / .4)
    return out / np.abs(out).max() * amp

def creak(dur=0.45, f=900, amp=0.35):
    n = T(dur); out = np.zeros(n); t = 0.0
    rate = np.linspace(55, 120, n)
    while t < dur - .01:
        p = T(t); L = T(.008)
        out[p:p + L] += np.sin(2 * np.pi * f * (1 + .2 * t / dur) * tt(L)) * np.exp(-tt(L) / .002)[:L]
        t += 1 / rate[min(p, n - 1)]
    return out * np.sin(np.pi * np.linspace(0, 1, n)) * amp

def laser(amp=0.5, f1=2600, f2=260, dur=0.28):
    n = T(dur); fr = np.geomspace(f1, f2, n)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    s = np.sin(ph) + .4 * np.sin(1.01 * ph * 2)
    return s * env_ad(n, .002, dur / 2.5) * amp

def explosion(amp=0.8, dur=1.2):
    n = T(dur); t = tt(n)
    s = _bandnoise(n, 700, 1200) * np.exp(-t / .3) + _bandnoise(n, 2500, 3000) * np.exp(-t / .08) * .5
    s = s / np.abs(s).max()
    th = thump(110, 1, .5); s[:len(th)] += th
    return s / np.abs(s).max() * amp

def servo(dur=0.4, up=True, amp=0.35):
    n = T(dur); fr = np.linspace(380, 760, n) if up else np.linspace(760, 380, n)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    s = sum(np.sin(k * ph) / k for k in range(1, 8)) + _bandnoise(n, 2500, 2000) * .2
    e = np.minimum(1, tt(n) / .03) * np.minimum(1, (dur - tt(n)) / .05)
    return s / np.abs(s).max() * e * amp

def power_up(dur=0.8, amp=0.45):
    n = T(dur); fr = np.geomspace(180, 1400, n)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    s = np.sin(ph) + .5 * np.sin(1.5 * ph) + .25 * np.sin(2 * ph)
    s *= (tt(n) / dur) ** 0.7
    return s / np.abs(s).max() * amp

def power_down(dur=1.2, amp=0.45):
    n = T(dur); fr = np.geomspace(1100, 120, n)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    s = np.sin(ph) + .4 * np.sin(2 * ph)
    s *= (1 - tt(n) / dur) ** 0.8
    return s / np.abs(s).max() * amp

def melody(notes, step=0.18, inst='pluck', amp=0.5):
    """notes: list so MIDI (None = nghi)"""
    out = np.zeros(T(step * len(notes) + 1.0))
    for i, m in enumerate(notes):
        if m is None: continue
        f = 440 * 2 ** ((m - 69) / 12)
        s = pluck(f, .45, 1) if inst == 'pluck' else chime(f, .9, 1, .5)
        out[T(step * i):T(step * i) + len(s)] += s
    return out / np.abs(out).max() * amp

def synth_pad_chord(notes, dur=1.0, amp=0.35):
    n = T(dur); t = tt(n); s = np.zeros(n)
    for m in notes:
        f = 440 * 2 ** ((m - 69) / 12)
        for d in (0.997, 1.003):
            ph = 2 * np.pi * f * d * t
            s += sum(np.sin(k * ph) / k ** 1.3 for k in range(1, 9))
    e = np.minimum(1, t / .04) * np.exp(-t / (dur * .6))
    return s / np.abs(s).max() * e * amp

def snore(amp=0.5):
    """hit vao (kho khe) + thoi ra 'puu'"""
    n = T(0.9); t = tt(n)
    inh = _bandnoise(n, 800, 900) * (1 + .8 * np.sign(np.sin(2 * np.pi * 32 * t))) * np.sin(np.pi * t / .9)
    inh = inh / np.abs(inh).max() * .6
    exh = speak('pu~', pitch=300, breath=.5, tempo=.8) * .5
    out = np.zeros(n + len(exh) + T(.1)); out[:n] += inh; out[n + T(.1):] += exh
    return out * amp

# ======================================================================
#                           TRON + MASTER
# ======================================================================
class Track:
    def __init__(self, dur):
        self.buf = np.zeros(T(dur) + T(3))
        self.dur = dur
    def add(self, sig, at, gain=1.0):
        p = T(at)
        if p >= len(self.buf): return self
        L = min(len(sig), len(self.buf) - p)
        self.buf[p:p + L] += sig[:L] * gain
        return self
    def render(self, max_dur=None, reverb=0.14):
        x = self.buf.copy()
        # cat duoi im lang
        nz = np.nonzero(np.abs(x) > 1e-4)[0]
        end = (nz[-1] if len(nz) else T(.2)) + T(0.35)
        x = x[:end]
        if max_dur: x = x[:T(max_dur)]
        # reverb ngan (phong nho)
        L = T(0.55)
        ir = rng.standard_normal(L) * np.exp(-tt(L) / 0.12)
        ir = sosfilt(butter(1, 4500, 'low', fs=SR, output='sos'), ir)
        ir /= np.sqrt((ir ** 2).sum())
        wet = fftconvolve(x, ir)[:len(x)]
        x = x + wet * reverb
        # loa nho: cat bass, nhan nhe dai trung-cao
        x = sosfilt(butter(2, 170, 'high', fs=SR, output='sos'), x)
        pres = sosfilt(butter(2, [1800, 4500], 'band', fs=SR, output='sos'), x)
        x = x + pres * 0.25
        # chuan hoa do to + gioi han mem
        act = x[np.abs(x) > np.abs(x).max() * 0.05]
        rms = np.sqrt((act ** 2).mean()) if len(act) else 1
        x = x * (0.20 / rms)
        x = np.tanh(x * 1.1) / np.tanh(1.1)
        x = x / max(1.0, np.abs(x).max()) * 0.92
        f = T(0.02); x[-f:] *= np.linspace(1, 0, f)
        return x.astype(np.float32)

def write_wav(path, x):
    import wave
    x16 = (np.clip(x, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x16.tobytes())
