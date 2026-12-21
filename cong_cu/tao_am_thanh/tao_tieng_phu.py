"""Tao TIENG PHU (096 tro di) cho Mochi: ban khac cua giat_minh / buoi_sang / giu_lau + tieng menu.
Dung lai giong AI (cac ban (1)..(4) chua dung) + hieu ung trong petsynth.
Chay:  python tao_tieng_phu.py      (can numpy + ffmpeg)
Ket qua: ../../am_thanh/the_nho/01/096.mp3 ... 102.mp3
Firmware doc so file tu bang TIENG_PHU trong MochiZero_FW.ino — doi so o day thi doi ca ben do.
"""
import os, subprocess, tempfile
import numpy as np
from petsynth import *          # Track, SR, write_wav, pop, boing, chime, tweets, melody, sparkles, pluck, swish ...
if os.environ.get('MOCHI_CAM_XUC', '1') != '0':   # hiệu ứng giòn hơn (pyfxr) giống build.py
    import cam_xuc; cam_xuc.va(globals())

HERE = os.path.dirname(os.path.abspath(__file__))
AIDIR = os.environ.get('MOCHI_AI_DIR') or os.path.join(HERE, 'giong_robot')
_OUT = os.environ.get('MOCHI_OUT')
OUT_NUM = os.path.join(_OUT or os.path.join(HERE, '..', '..', 'am_thanh', 'the_nho'), '01')
OUT_NAME = os.path.join(_OUT or os.path.join(HERE, '..', '..', 'am_thanh'), 'ban_ten_chu') if os.environ.get('MOCHI_TEN_CHU') else None
WAVD = os.path.join(tempfile.gettempdir(), 'petwav_phu'); os.makedirs(WAVD, exist_ok=True)

def vua(x, cho):
    """Cho tieng vua cho trong `cho` giay: nen thoi gian toi da 1.35 lan roi giam dan o cuoi (giong build.py)."""
    d = len(x) / SR
    if cho is None or d <= cho: return x
    r = min(1.35, d / cho)
    if r > 1.03:
        p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-',
                            '-af', f'atempo={r:.3f}', '-f', 'f64le', '-'], input=x.astype(np.float64).tobytes(),
                           capture_output=True, check=True)
        x = np.frombuffer(p.stdout, np.float64).copy()
    n = int(cho * SR)
    if len(x) > n:
        x = x[:n].copy(); f = min(int(0.12 * SR), n // 3); x[-f:] *= np.linspace(1, 0, f) ** 1.5
    return x

def ai(name, take, cho=None):
    """Doc 1 ban giong AI, cat khoang lang, chuan hoa am luong (giong build.py). cho = do dai toi da (giay)."""
    fn = os.path.join(AIDIR, f'v_{name} ({take}).mp3')
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', fn, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64)
    e = np.sqrt(np.convolve(x ** 2, np.ones(441) / 441, 'same'))
    act = np.where(e > e.max() * 0.04)[0]
    if len(act): x = x[max(0, act[0] - 441):min(len(x), act[-1] + 4410)]
    f = min(len(x) // 4, 441); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    a = x[np.abs(x) > np.abs(x).max() * 0.05]
    return vua(x / (np.sqrt((a ** 2).mean()) + 1e-9) * 0.25, cho)

# (so file, ten, do dai giay, ham tao, mo ta)
def giat_minh_2(tr):   # ban 2: pop cao hon + "a!" ban 3 + boing cao
    tr.add(pop(820, .7), 0.06, .6).add(ai('ngac_nhien', 3, 1.65), 0.10, 1).add(boing(620, .4, .5), 0.55, .4)
def giat_minh_3(tr):   # ban 3: vut nhanh + ban 4 + lap lanh
    tr.add(swish(.15, True, .5), 0.02, .5).add(ai('ngac_nhien', 4, 1.63), 0.12, 1).add(sparkles(.6, 5), 0.5, .35)
def buoi_sang_2(tr):   # chim hot it hon + ngap ban 1 + chao ban 3 + chuong khac not
    tr.add(tweets(3), 0.3, .35).add(ai('ngap', 1, 1.86), 1.0, 1).add(ai('chao_vui', 3, 1.57), 2.9, 1).add(chime(1760, 1, .5), 3.0, .35)
def buoi_sang_3(tr):   # nhac don sang + ngap ban 2 + chao ban 4
    tr.add(melody([72, 76, 79, 84], .16, 'chime', .4), 0.2, .35).add(ai('ngap', 2, 1.76), 1.1, 1).add(ai('chao_vui', 4, 1.57), 2.9, 1)
def giu_lau_2(tr):     # bi bop ban 3 + bat ra "vui" ban 2
    tr.add(ai('so_hai', 3, 1.94), 0.3, 1).add(pop(560, .7), 2.28, .6).add(ai('vui_ngan', 2, 0.67), 2.3, 1).add(boing(460, .5, .5), 2.35, .45)
def menu_tich(tr):     # chuyen muc menu: tich ngan
    tr.add(pluck(1320, .12, .6), 0.0, .7)
def menu_luu(tr):      # luu & thoat: ting-ting di len
    tr.add(pluck(1320, .15, .6), 0.0, .6).add(chime(1976, .5, .5), 0.12, .45)

def gif_dur(name):
    from PIL import Image
    p = os.path.join(HERE, '..', '..', 'firmware', 'MochiZero_FW', 'data', name + '.gif')
    im = Image.open(p); d = 0
    for i in range(im.n_frames): im.seek(i); d += im.info.get('duration', 60)
    return d / 1000

DS = [
    (96,  'giat_minh_2', 'giat_minh', giat_minh_2, 'Giật mình bản 2: pop cao + "a!" khác + boing cao'),
    (97,  'giat_minh_3', 'giat_minh', giat_minh_3, 'Giật mình bản 3: vút + "a!" khác + lấp lánh'),
    (98,  'buoi_sang_2', 'buoi_sang', buoi_sang_2, 'Buổi sáng bản 2: chim hót + ngáp + chào khác'),
    (99,  'buoi_sang_3', 'buoi_sang', buoi_sang_3, 'Buổi sáng bản 3: nhạc chuông + ngáp + chào khác'),
    (100, 'giu_lau_2',   'giu_lau',   giu_lau_2,   'Giữ lâu bản 2: bị bóp + bật ra vui (giọng khác)'),
    (101, 'menu_tich',   None,        menu_tich,   'Menu: tích khi chuyển mục'),
    (102, 'menu_luu',    None,        menu_luu,    'Menu: ting-ting khi lưu & thoát'),
]

if __name__ == '__main__':
    os.makedirs(OUT_NUM, exist_ok=True)
    if OUT_NAME: os.makedirs(OUT_NAME, exist_ok=True)
    for stt, ten, gif, fn, mota in DS:
        total = gif_dur(gif) if gif else 0.6
        tr = Track(total); fn(tr); x = tr.render(max_dur=total)
        wav = os.path.join(WAVD, f'{stt:03d}.wav'); write_wav(wav, x)
        import hoan_thien; hoan_thien.xuat(wav, [os.path.join(OUT_NUM, f'{stt:03d}.mp3')] + ([os.path.join(OUT_NAME, f'{ten}.mp3')] if OUT_NAME else []))   # nén nhẹ + đẩy độ to cho loa nhỏ
        print(f'{stt:03d} {ten:12s} {len(x)/SR:5.2f}s (GIF {total:.2f}s) peak={np.abs(x).max():.2f}  {mota}')
