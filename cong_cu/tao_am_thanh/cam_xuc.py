# -*- coding: utf-8 -*-
"""
LỚP CẢM XÚC cho âm thanh Mochi (bật bằng biến môi trường MOCHI_CAM_XUC=1 khi chạy build.py / tao_tieng_phu.py).

1. CHỮ KÝ CẢM XÚC: mỗi cảm xúc có một motif 8-bit ngắn riêng (vui: 3 nốt đi lên, buồn: 2 nốt đi xuống,
   giận: rè trầm...). Motif đặt vào khoảng lặng sau tiếng giọng đầu tiên, để nghe là nhận ra cảm xúc.
2. KHỚP CHUYỂN ĐỘNG: đọc khung hình GIF, tìm lúc hình thay đổi mạnh (nảy, chớp, nổ...). Chỗ nào đang lặng
   thì thêm một tiếng nhấn nhỏ cùng "màu" cảm xúc, đúng khung hình đó.
3. HIỆU ỨNG GIÒN HƠN: pop / click / zap / power-up / power-down / nổ làm lại bằng pyfxr (sfxr, BSD-3),
   tham số cố định nên lần nào chạy cũng ra y hệt.
4. TIẾNG KHỞI ĐỘNG / TẮT MÁY riêng của Mochi (GIF intro và tat_may).

Không dùng âm thanh của ai khác. Thư viện: numpy, scipy (BSD-3), pyfxr (BSD-3), Pillow. Mã: MIT.
"""
import numpy as np
from PIL import Image

SR = 44100

# ------------------------------------------------------------------ cảm xúc của từng GIF (theo tiếng giọng chính)
NHOM = {
    'vui': {'chao_vui', 'vui_ngan', 'cuoi_khuc_khich', 'an_ngon', 't_mochi', 't_konnichiwa', 't_oishii'},
    'yeu': {'yeu', 'hon'},
    'buon': {'khoc', 'sut_sit'},
    'gian': {'bat_man', 'gam_nho', 'gam_khong_lo'},
    'ranh': {'cuoi_gian'},
    'bat_ngo': {'ngac_nhien', 'so_hai'},
    'to_mo': {'to_mo'},
    'ngu': {'ngap', 'ngay'},
    'ngau': {'ngau'},
    'hang_hai': {'ho_hao', 't_ikuzo', 't_ganbare'},
}
GHI_DE = {'sleepy': 'ngu', 'buoi_toi': 'ngu', 'pin_yeu': 'ngu', 'buon_chan': 'buon', 'mat_ket_noi': 'buon',
          'rain': 'buon', 'chong_mat': 'bat_ngo', 'gam_khong_lo': 'gian', 'glitch': 'ranh', 'intro': 'khoi_dong',
          'tat_may': 'tat_may', 'gd_khoi_dong': 'hang_hai', 'gd_het_nang_luong': 'ngu', 'love': 'yeu', 'love2': 'yeu',
          'UwU': 'yeu', 'vuot_ve': 'yeu', 'sac_day': 'vui', 'cam_sac': 'vui', 'ket_noi': 'vui'}


def cam_xuc_cua(name, ai_items):
    if name in GHI_DE: return GHI_DE[name]
    for it in ai_items or []:
        for k, s in NHOM.items():
            if it[0] in s: return k
    return None


# ------------------------------------------------------------------ bộ dao động 8-bit mềm
def _osc(f, n, kind='sq', duty=0.5):
    t = np.arange(n) / SR; ph = 2 * np.pi * np.cumsum(np.broadcast_to(f, (n,))) / SR
    if kind == 'tri':
        return sum(((-1) ** k) / (2 * k + 1) ** 2 * np.sin((2 * k + 1) * ph) for k in range(5)) * 0.8
    if kind == 'saw':
        return sum(np.sin(k * ph) / k for k in range(1, 9)) * 0.55
    # vuông mềm (ít hoạ âm cho đỡ chói trên loa nhỏ)
    return sum(np.sin((2 * k + 1) * ph) / (2 * k + 1) for k in range(5)) * 0.9


def _env(n, a=0.004, r=None):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    nr = int((r if r is not None else n / SR * 0.7) * SR); nr = max(1, min(nr, n))
    e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def note(m, dur, kind='sq', amp=1.0, glide=0.0, vib=0.0):
    n = int(dur * SR); f0 = 440 * 2 ** ((m - 69) / 12)
    f = f0 * 2 ** (np.linspace(0, glide, n) / 12)
    if vib: f = f * (1 + vib * np.sin(2 * np.pi * 6 * np.arange(n) / SR))
    return _osc(f, n, kind) * _env(n) * amp


def chuoi(notes, step, kind='sq', amp=1.0, dur=None, **kw):
    out = np.zeros(int((step * (len(notes) - 1) + (dur or step * 1.6)) * SR) + 10)
    for i, m in enumerate(notes):
        x = note(m, dur or step * 1.6, kind, amp, **kw); p = int(i * step * SR); out[p:p + len(x)] += x
    return out


# ------------------------------------------------------------------ chữ ký cảm xúc
def motif(k):
    if k == 'vui':      return chuoi([84, 88, 91], 0.07, 'sq', .5)
    if k == 'yeu':      return chuoi([88, 92, 95, 100], 0.065, 'tri', .55, vib=.006)
    if k == 'buon':     return chuoi([76, 72], 0.2, 'tri', .55, dur=.32, vib=.01)
    if k == 'gian':     return chuoi([43, 42], 0.13, 'saw', .6, dur=.18)
    if k == 'ranh':     return chuoi([67, 70, 67], 0.1, 'sq', .4, dur=.12)
    if k == 'bat_ngo':  return note(74, 0.14, 'sq', .5, glide=14)
    if k == 'to_mo':    return chuoi([79, 81], 0.12, 'tri', .55, dur=.16, glide=1.5)
    if k == 'ngu':      return chuoi([79, 76, 72], 0.2, 'tri', .45, dur=.3)
    if k == 'ngau':     return np.concatenate([note(48, .09, 'saw', .6), chuoi([96, 103], .05, 'tri', .35)])
    if k == 'hang_hai': return chuoi([72, 76, 79, 84], 0.055, 'sq', .5)
    if k == 'khoi_dong':return np.concatenate([chuoi([72, 79, 84, 91], .06, 'sq', .45, dur=.08), note(96, .16, 'tri', .4, vib=.004)])   # ~0.45 s, vừa trước tiếng "Mochi!"
    if k == 'tat_may':  return chuoi([84, 79, 72, 67], 0.09, 'tri', .45, dur=.2)
    return None


NHAN = {'vui': (96, 'tri'), 'yeu': (100, 'tri'), 'buon': (79, 'tri'), 'gian': (48, 'saw'), 'ranh': (70, 'sq'),
        'bat_ngo': (91, 'sq'), 'to_mo': (88, 'tri'), 'ngu': (84, 'tri'), 'ngau': (91, 'tri'), 'hang_hai': (91, 'sq')}


def nhan(k):
    m, kind = NHAN.get(k, (91, 'tri'))
    return note(m, 0.06, kind, .5)


# ------------------------------------------------------------------ chuyển động GIF
def su_kien_gif(path):
    im = Image.open(path); t = 0; prev = None; tl = []
    for i in range(im.n_frames):
        im.seek(i); d = im.info.get('duration', 60) / 1000
        a = np.asarray(im.convert('L'), dtype=float) / 255
        tl.append((t, 0 if prev is None else float(np.abs(a - prev).mean()))); prev = a; t += d
    ch = np.array([c for _, c in tl]); thr = max(ch.mean() + 1.5 * ch.std(), 0.02); ev = []
    for i in range(1, len(tl)):
        if ch[i] > thr and ch[i] >= ch[i - 1] and (i + 1 >= len(ch) or ch[i] >= ch[i + 1]):
            if not ev or tl[i][0] - ev[-1] > 0.25: ev.append(tl[i][0])
    return ev


def _yen(buf, t, w=0.18, nguong=0.08):
    """Đoạn quanh thời điểm t có đang lặng không (so với tiếng to nhất của track)."""
    a = int(max(0, t - 0.03) * SR); b = int((t + w) * SR)
    seg = buf[a:b]; ref = np.abs(buf).max() + 1e-9
    return len(seg) > 0 and np.sqrt((seg ** 2).mean()) / ref < nguong


BAO = []   # nhật ký: đã thêm gì vào GIF nào


def them(name, tr, total, gif_path, ai_items, voice_spans):
    """Thêm motif cảm xúc + tiếng nhấn theo chuyển động vào Track tr (sau khi đã có hiệu ứng và giọng)."""
    k = cam_xuc_cua(name, ai_items)
    if not k: return
    buf = tr.buf
    m = motif(k)
    if m is not None:
        L = len(m) / SR
        cands = ([0.02] if k in ('khoi_dong',) else []) + ([max(0, total - L - 0.1)] if k == 'tat_may' else [])
        if voice_spans:
            s0, e0 = voice_spans[0]
            nxt = voice_spans[1][0] if len(voice_spans) > 1 else total
            cands += [e0 + 0.05] if nxt - (e0 + 0.05) > L + 0.05 else []
            cands += [max(0.0, s0 - L - 0.05)] if s0 - L - 0.05 > 0 else []
        else:
            cands += [0.1]
        for c in cands:
            if c + L < total - 0.05 and _yen(buf, c, L, 0.12):
                tr.add(m, c, 0.42); BAO.append((name, k, 'motif', round(c, 2))); break
    # tiếng nhấn theo chuyển động: tối đa 3, chỉ ở chỗ đang lặng, tránh xa đầu tiếng giọng
    n = 0
    for t in su_kien_gif(gif_path):
        if n >= 3 or t > total - 0.15: break
        if any(abs(t - s) < 0.35 for s, _ in voice_spans): continue
        if _yen(tr.buf, t, 0.15, 0.06):
            tr.add(nhan(k), t, 0.3); n += 1; BAO.append((name, k, 'nhan', round(t, 2)))


# ------------------------------------------------------------------ hiệu ứng giòn hơn bằng pyfxr
def _fxr(**kw):
    import pyfxr
    x = np.asarray(pyfxr.SFX(**kw)).astype(np.float64) / 32768
    return x / (np.abs(x).max() + 1e-9)


def _wt(name):
    import pyfxr
    return getattr(pyfxr.WaveType, name)


def fx_pop(f=520, amp=0.6):
    return _fxr(wave_type=_wt('SQUARE'), base_freq=min(0.9, 0.18 + f / 2600), freq_ramp=0.25, duty=0.4,
                env_attack=0.0, env_sustain=0.05, env_decay=0.2, env_punch=0.4, lpf_freq=0.8) * amp * 0.8


def fx_click(amp=0.5, f=2200):
    return _fxr(wave_type=_wt('SQUARE'), base_freq=min(0.95, 0.4 + f / 8000), freq_ramp=-0.1, duty=0.2,
                env_attack=0.0, env_sustain=0.01, env_decay=0.05, lpf_freq=0.9) * amp * 0.7


def fx_zap(dur=0.15, amp=0.4):
    return _fxr(wave_type=_wt('SAW'), base_freq=0.7, freq_ramp=-0.35, env_attack=0.0,
                env_sustain=min(0.3, dur), env_decay=0.15, lpf_freq=0.75) * amp * 0.8


def fx_power_up(dur=0.8, amp=0.45):
    return _fxr(wave_type=_wt('SQUARE'), base_freq=0.3, freq_ramp=0.18, duty=0.35, arp_mod=0.3, arp_speed=0.6,
                env_attack=0.0, env_sustain=min(0.6, dur * 0.7), env_decay=0.25, repeat_speed=0.55, lpf_freq=0.85) * amp * 0.8


def fx_power_down(dur=1.2, amp=0.45):
    return _fxr(wave_type=_wt('SQUARE'), base_freq=0.45, freq_ramp=-0.18, duty=0.4,
                env_attack=0.0, env_sustain=min(0.7, dur * 0.6), env_decay=0.4, lpf_freq=0.7) * amp * 0.8


def fx_explosion(amp=0.8, dur=1.2):
    return _fxr(wave_type=_wt('NOISE'), base_freq=0.12, freq_ramp=-0.05, env_attack=0.0,
                env_sustain=min(0.5, dur * 0.4), env_decay=0.55, env_punch=0.5, lpf_freq=0.6) * amp


def va(ns):
    """Thay hiệu ứng trong không gian tên ns (module recipes hoặc tao_tieng_phu) bằng bản pyfxr."""
    try:
        import pyfxr  # noqa
    except ImportError:
        print('  (chưa cài pyfxr: pip install pyfxr — giữ hiệu ứng cũ)'); return
    for k, f in (('pop', fx_pop), ('click', fx_click), ('zap', fx_zap), ('power_up', fx_power_up),
                 ('power_down', fx_power_down), ('explosion', fx_explosion)):
        if k in ns: ns[k] = f
