"""Ghép 95 file âm thanh 001–095.mp3 cho từng GIF: hiệu ứng (recipes.py) + giọng robot (giong_robot/)
+ lớp cảm xúc (cam_xuc.py), đặt đúng thời điểm GIF, chống chồng tiếng, chỉnh cho loa nhỏ, cân âm lượng.
Chạy:  python giong_robot_mochi.py   (chỉ cần nếu muốn tạo lại giọng)
       python build.py               -> ra ../../am_thanh/the_nho/01/001–095.mp3
       python build.py smile cuoi    -> chỉ tạo lại vài GIF
       python tao_tieng_phu.py       -> 096–102.mp3
Tuỳ chọn: MOCHI_CAM_XUC=0 (tắt lớp cảm xúc), MOCHI_OUT=<thư mục> (xuất chỗ khác), MOCHI_AI_DIR=<thư mục giọng khác>.
"""
import os, sys, json, subprocess
import numpy as np
from PIL import Image
from petsynth import Track, write_wav, SR
import petsynth
import recipes
from ai_map import AI
CAM_XUC = os.environ.get('MOCHI_CAM_XUC', '1') != '0'
SNAP = set(filter(None, os.environ.get('MOCHI_SNAP', 't_mochi,t_konnichiwa,t_ganbare,t_oishii,t_ikuzo').split(',')))   # canh theo chuyển động GIF
_ev = {}   # MOCHI_CAM_XUC=1: thêm lớp cảm xúc (cam_xuc.py)
if CAM_XUC or SNAP:
    import cam_xuc
if CAM_XUC:
    cam_xuc.va(vars(recipes))

# ---------------- giọng ----------------
AIDIR = os.environ.get('MOCHI_AI_DIR') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giong_robot')   # tạo bằng giong_robot_mochi.py
GEMDIR = None if os.environ.get('MOCHI_GEMINI', '1') == '0' else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'giong_gemini')   # MOCHI_GEMINI=0: chỉ giọng robot
_chon = {}
_cf = os.environ.get('MOCHI_CHON') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chon_ban.txt')   # tuỳ chọn: chọn bản 1–4 cho từng tiếng   # MOCHI_CHON: file chon ban khac (vd bo Gemini)
if os.path.exists(_cf):
    for ln in open(_cf, encoding='utf-8'):
        if '=' in ln and not ln.startswith('#'):
            k, v = ln.split('=', 1); _chon[k.strip()] = v.strip()
_cache = {}
def ai_clip(name):
    if name in _cache: return _cache[name]
    fn = None
    for d in ([GEMDIR] if GEMDIR else []) + [AIDIR]:          # 5 câu tiếng Nhật: giọng Gemini (giong_gemini/), còn lại: robot
        for pre in ('v_', 't_', ''):
            for cand in (f'{pre}{name} ({_chon.get(pre + name, "1")}).mp3', f'{pre}{name}.mp3', f'{pre}{name} (1).mp3'):
                if os.path.exists(os.path.join(d, cand)): fn = os.path.join(d, cand); break
            if fn: break
        if fn: break
    if not fn: print('  THIEU file AI:', name); _cache[name] = None; return None
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', fn, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    e = np.sqrt(np.convolve(x ** 2, np.ones(441) / 441, 'same'))
    act = np.where(e > e.max() * 0.04)[0]
    if len(act): x = x[max(0, act[0] - 441):min(len(x), act[-1] + 4410)]
    f = min(len(x) // 4, 441); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    a = x[np.abs(x) > np.abs(x).max() * 0.05]
    x = x / (np.sqrt((a ** 2).mean()) + 1e-9) * 0.25
    peak = int(np.argmax(np.convolve(x ** 2, np.ones(882), 'same')))
    _cache[name] = (x, peak, fn); return _cache[name]

PEAK_LEAD_MAX = 0.6   # tiếng canh theo chỗ to nhất: dạo đầu tối đa 0.6 s
NEN_TOI_DA = 1.35     # tiếng quá dài so với chỗ trống: nén thời gian tối đa 1.35 lần (giữ cao độ), còn dư thì giảm dần


def vua_khung(x, cho):
    """Cho tiếng giọng vừa chỗ trống `cho` giây: nén nhẹ thời gian rồi (nếu vẫn dài) giảm dần ở cuối."""
    d = len(x) / SR
    if d <= cho: return x
    r = min(NEN_TOI_DA, d / cho)
    if r > 1.03:
        p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-',
                            '-af', f'atempo={r:.3f}', '-f', 'f64le', '-'], input=x.astype(np.float64).tobytes(),
                           capture_output=True, check=True)
        x = np.frombuffer(p.stdout, np.float64).copy()
    n = int(cho * SR)
    if len(x) > n:
        x = x[:n].copy(); f = min(int(0.12 * SR), n // 3); x[-f:] *= np.linspace(1, 0, f) ** 1.5
    return x


_V, _laugh, _snore = recipes.V, recipes.laugh, recipes.snore
def mute_voice(on):
    if on:
        recipes.V = lambda *a, **k: np.zeros(10)
        recipes.laugh = lambda *a, **k: np.zeros(10)
        recipes.snore = lambda *a, **k: np.zeros(10)
    else:
        recipes.V, recipes.laugh, recipes.snore = _V, _laugh, _snore

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
GIFDIR = os.path.join(REPO, 'firmware', 'MochiZero_FW', 'data')          # 95 GIF (đơn sắc, cùng nhịp với bản màu)
_OUT = os.environ.get('MOCHI_OUT') or os.path.join(REPO, 'am_thanh', 'the_nho')
OUT_NUM = os.path.join(_OUT, '01')
OUT_NAME = os.path.join(_OUT, '..', 'ban_ten_chu') if os.environ.get('MOCHI_TEN_CHU') else None   # tuỳ chọn: bản đặt theo tên GIF
import tempfile
WAVD = os.path.join(tempfile.gettempdir(), 'petwav')
os.makedirs(OUT_NUM, exist_ok=True); os.makedirs(WAVD, exist_ok=True)
if OUT_NAME: os.makedirs(OUT_NAME, exist_ok=True)

import csv
order = []
for r in csv.DictReader(open(os.path.join(HERE, 'danh_sach_gif.csv'), encoding='utf-8')):
    order.append((int(r['so_file']), r['ten_gif'], os.path.join(GIFDIR, r['ten_gif'] + '.gif')))

def gif_dur(p):
    im = Image.open(p); d = 0
    for i in range(im.n_frames):
        im.seek(i); d += im.info.get('duration', 60)
    return d / 1000

only = sys.argv[1:]  # tuy chon: chi tao 1 vai ten
report = []
for stt, name, path in order:
    if only and name not in only: continue
    if name not in recipes.R:
        print('THIEU CONG THUC:', name); continue
    total = gif_dur(path)
    tr = Track(total)
    use_ai = name in AI and not os.environ.get('MOCHI_NO_AI')   # MOCHI_NO_AI=1: ban tu tong hop 100%, khong dung giong AI
    mute_voice(use_ai)
    recipes.R[name](tr)
    mute_voice(False)
    if use_ai:
        ds = []
        for item in AI[name]:
            c = ai_clip(item[0])
            if c is None: continue
            x, peak, fn = c
            if len(item) > 2 and item[2] == 'peak':
                lead = peak / SR
                if lead > PEAK_LEAD_MAX:          # đoạn dạo đầu trước chỗ to nhất quá dài -> cắt bớt đầu
                    x = x[int((lead - PEAK_LEAD_MAX) * SR):].copy(); lead = PEAK_LEAD_MAX
                    f = int(0.03 * SR); x[:f] *= np.linspace(0, 1, f)
                t = item[1] - lead
            else:
                t = item[1]
                if SNAP and item[0] in SNAP:      # chỗ to nhất của tiếng trùng khung hình thay đổi mạnh gần nhất (≤0,3 s)
                    if path not in _ev: _ev[path] = cam_xuc.su_kien_gif(path)
                    dinh = t + peak / SR
                    gan = [e for e in _ev[path] if abs(e - dinh) <= 0.3]
                    if gan: t += min(gan, key=lambda e: abs(e - dinh)) - dinh
            if t < 0: x = x[int(-t * SR):]; t = 0
            ds.append([t, x])
        ds.sort(key=lambda d: d[0])
        spans = []
        for i, (t, x) in enumerate(ds):
            # không chồng lên tiếng giọng kế tiếp, không tràn quá hết GIF
            end = ds[i + 1][0] - 0.04 if i + 1 < len(ds) else total - 0.03
            xx = vua_khung(x, max(0.15, end - t)); tr.add(xx, t, 1.0); spans.append((t, t + len(xx) / SR))
    if CAM_XUC:
        cam_xuc.them(name, tr, total, path, AI.get(name), spans if use_ai else [])
    x = tr.render(max_dur=total)
    wav = os.path.join(WAVD, f'{stt:03d}.wav')
    write_wav(wav, x)
    import hoan_thien; hoan_thien.xuat(wav, [os.path.join(OUT_NUM, f'{stt:03d}.mp3')] + ([os.path.join(OUT_NAME, f'{name}.mp3')] if OUT_NAME else []))   # nén nhẹ + đẩy độ to cho loa nhỏ
    peak = float(np.abs(x).max()); nan = int(np.isnan(x).sum())
    report.append(dict(ai=use_ai, stt=stt, name=name, gif=round(total, 2), snd=round(len(x) / SR, 2), peak=round(peak, 2), nan=nan,
                       desc=recipes.DESC[name]))
    print(f'{stt:03d} {name:20s} gif={total:5.2f}s am={len(x)/SR:5.2f}s peak={peak:.2f} nan={nan}')
if CAM_XUC:
    import collections
    c = collections.Counter((k, loai) for _, k, loai, _ in cam_xuc.BAO)
    print('Lop cam xuc:', len({n for n, *_ in cam_xuc.BAO}), 'GIF;', dict(c))
