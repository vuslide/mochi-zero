"""Kich ban 74 GIF kieu moi. Thoi luong + thoi diem su kien giu dung nhu GIF goc de khop am thanh."""
import math
from facekit import *
import fxlib as X

DUR = {'0': 4.47, 'UwU': 2.88, 'angry': 2.58, 'angry2': 2.7, 'angry3': 3.42, 'gam_khong_lo': 7.44, 'bee': 7.98,
       'chong_mat': 5.58, 'cry': 2.1, 'cry2': 3.84, 'cuoi': 2.55, 'cuoi_khinh_bi': 2.16, 'viet_chu': 5.88,
       'yatta': 3.9, 'chem_kiem': 4.14, 'den_giao_thong': 4.5, 'den_pha': 13.86, 'den_pha_ex': 13.88,
       'devil': 2.04, 'devil_2': 3.66, 'devil_eyes': 4.2, 'distracted': 7.23, 'egg': 7.08, 'gian_du': 2.22,
       'glitch': 3.36, 'robot_zero': 16.39, 'hand_some': 3.12, 'happy_2': 1.62, 'hat_xi': 2.52, 'hat_xi_2': 4.56,
       'hehe': 4.8, 'intro': 4.08, 'keep_it_up': 4.2, 'khoc': 4.71, 'leu_leu': 2.88, 'love': 4.02, 'love2': 3.0,
       'mochi': 7.2, 'mochidoo': 5.28, 'music': 5.34, 'neon': 4.5, 'ngac_nhien': 6.0, 'ngap': 4.98,
       'nheo_mat': 6.36, 'nhin_ben_phai': 1.95, 'nhin_ben_trai': 1.89, 'nhin_xuong': 2.79, 'noname': 4.26,
       'police': 4.08, 'bong_ban': 10.74, 'rain': 3.66, 'rainbow': 6.27, 'sakura': 4.32, 'samurai': 3.54,
       'scared': 1.86, 'sleepy': 6.72, 'smile': 1.92, 'smirk': 5.13, 'speed': 12.6, 'speed_ex': 12.64,
       'squint': 2.37, 'star': 5.34, 'sung_nuoc': 3.18, 'sung_nuoc_2': 2.88, 'sushi': 5.58, 'thong_long': 4.56,
       'thu_nho': 2.49, 'toc_do': 8.88, 'turbo': 5.94, 'up_size_down': 3.6, 'wheels': 4.5, 'xi_khoi': 2.28,
       'xi_lua': 2.04, 'yakura': 3.72}

SPEC = {}
def K(t, **kw): return (t, St(**kw))
def G(name, keys, fx=(), desc=''):
    d = DUR[name]
    keys = sorted(keys, key=lambda k: k[0])
    if keys[-1][0] < d: keys.append((d, keys[-1][1]))
    SPEC[name] = dict(dur=d, keys=keys, fx=list(fx), desc=desc)

N = N0
HAPPY = dict(eyes='arc', mouth='open', mscale=.9)

# =============================== VUI / CUOI ===============================
G('smile', [K(0), K(.2, dy=-6), K(.45, eyes='arc', mouth='smile', mscale=1.3, dy=-8), K(1.3, eyes='arc', mouth='smile', mscale=1.3, dy=-4),
            K(1.55), K(1.92)], [(.5, 1.3, X.sparkles, dict(n=3, area=(540, 20, 610, 70)))], 'Mỉm cười ^^')
G('happy_2', [K(0), K(.2, open=.6, dy=6), K(.35, eyes='chev', mouth='open', dy=-4)] +
  bounce_keys(.36, 1.3, St(eyes='chev', mouth='open', dy=-4), 12, .3) + [K(1.45)],
  [(.4, 1.35, X.sparkles, dict(n=5))], 'Vui sướng XD nảy')
G('cuoi', [K(0), K(.4, open=.5), K(.65, eyes='line', mouth='flat'), K(1.05, eyes='chev', mouth='open', mscale=1.1)] +
  bounce_keys(1.06, 1.9, St(eyes='chev', mouth='open', mscale=1.1), 10, .2) + [K(2.25)], [], 'Cười lớn >< ha ha')
G('cuoi_khinh_bi', [K(0), K(.3, eyes='arc', mouth='tongue_open', tilt=0, mscale=.9, rot=-6)] +
  bounce_keys(.32, 1.6, St(eyes='arc', mouth='tongue_open', mscale=.9, rot=-6), 6, .24) + [K(1.95)],
  [(.3, 1.7, X.sparkles, dict(n=4, col=(255, 160, 200), size=14))], 'Cười chọc "puhuhu"')
G('hehe', [K(0), K(.7, dx=-40, dy=10, open=.9), K(1.3, dx=-40, dy=12, open=.85, scale=.95), K(2.0, eyes='arc', mouth='w', blush=1, mscale=.9),
           K(3.4, eyes='arc', mouth='w', blush=1, mscale=.9), K(4.0, L='arc', R='round', mouth='smile', blush=.6), K(4.45, L='arc', R='round', mouth='smile', blush=.6), K(4.6)],
  [(4.0, 4.5, X.sparkles, dict(n=2, area=(500, 40, 580, 100)))], 'Ngại ngùng ehehe + nháy mắt')
G('UwU', [K(0), K(.35, eyes='line', mouth='flat'), K(.75, eyes='U', mouth='w', blush=1), K(2.0, eyes='U', mouth='w', blush=1, dy=-6), K(2.35)],
  [(.8, 1.9, X.sparkles, dict(n=5))], 'UwU')
G('love', [K(0), K(.5, eyes='chev', mouth='open'), K(1.4, eyes='chev', mouth='open'), K(1.7), K(2.15, eyes='heart', mouth='open', blush=1, mscale=.8),
           K(3.0, eyes='heart', mouth='open', blush=1, mscale=.8), K(3.35, eyes='arc', mouth='kiss', blush=1), K(3.8, eyes='arc', mouth='kiss', blush=1), K(4.02)],
  [(2.2, 3.0, X.hearts_float, dict(n=4)), (3.4, 4.0, X.hearts_float, dict(n=3, seed=9))], 'Yêu: XD → mắt tim → hôn')
G('love2', [K(0), K(.4, eyes='arcd', blush=.5), K(.75, eyes='arc', mouth='w', blush=1), K(2.5, eyes='arc', mouth='w', blush=1), K(2.8)],
  [(.75, 2.6, X.hearts_float, dict(n=7))], 'Tim bay quanh')
G('hand_some', [K(0), K(.4, open=.55, mouth='smirk', rot=4), K(1.25, open=.55, mouth='smirk', rot=4), K(2.6, open=.55, mouth='smirk', rot=4), K(2.95)],
  [(.35, 1.2, X.hair_flip, {}), (1.25, 2.7, X.sparkles, dict(n=4, area=(140, 60, 520, 120), size=26))], 'Vuốt tóc ngầu + lấp lánh')
G('smirk', [K(0), K(1.0, dx=30, open=.9), K(2.2, open=.45, tilt=-.2, mouth='smirk', dx=20), K(4.2, open=.45, tilt=-.2, mouth='smirk', dx=20),
            K(4.3, L='round', R='arc', open=.45, mouth='smirk'), K(4.65, L='round', R='arc', mouth='smirk'), K(4.85)],
  [(4.3, 4.8, X.sparkles, dict(n=2, area=(500, 40, 580, 110)))], 'Tự đắc + nháy mắt')
G('leu_leu', [K(0), K(.5, eyes='chev', mouth='flat'), K(1.15, eyes='chev', mouth='tongue'), K(2.2, eyes='chev', mouth='tongue'),
              K(2.35, eyes='arc', mouth='w'), K(2.65, eyes='arc', mouth='w'), K(2.85)], [], 'Lè lưỡi bleh')
G('music', [K(0), K(.6, eyes='arc', mouth='w', scale=.75, dy=-78), K(4.6, eyes='arc', mouth='w', scale=.75, dy=-78), K(5.0)],
  [(.7, 4.7, X.music_bars, dict(n=14)), (.9, 4.6, X.notes, {})], 'Nghe nhạc: cột EQ + nốt nhạc')
G('keep_it_up', [K(0), K(.5, eyes='arcd'), K(2.3, eyes='arcd'), K(2.45, eyes='arc', mouth='open'), K(2.8, eyes='arc', mouth='open'), K(2.95, face=0), K(3.9, face=0), K(4.05)],
  [(1.0, 2.4, X.charm, {}), (2.75, 3.95, X.banner, dict(line1='がんばれ!', line2='KEEP IT UP!'))], 'Bùa may mắn → băng rôn cổ vũ')
G('intro', [K(0, face=0, scale=.6), K(2.85, face=0, scale=.6), K(2.95, face=.6, scale=1, open=.3), K(3.05, face=.1), K(3.15, face=1), K(4.08)],
  [(.55, 1.35, X.text_pop, dict(s='もち', col=(120, 220, 255), size=140, kind='jp', outline=None)),
   (1.6, 2.6, X.text_pop, dict(s='こんにちは', col=(150, 230, 255), size=100, kind='jp', outline=None, wobble=False))], 'Chào: もち → こんにちは → bật mắt')
G('0', [K(0), K(1.0, glow=1.5, dy=-4), K(2.0, glow=1.0), K(2.5), K(2.6, open=.1), K(2.75), K(3.4, glow=1.5, dy=-4), K(4.2)], [], 'Chờ: thở sáng nhẹ + chớp mắt')

# =============================== BUON / SO / MET ===============================
G('cry', [K(0), K(.15, eyes='sadline', mouth='wave', shake=3), K(1.8, eyes='sadline', mouth='wave', shake=3), K(2.0)],
  [(.15, 1.85, X.tears, {})], 'Khóc nức nở')
G('cry2', [K(0), K(.4, open=.7, tilt=-.6, mouth='frown'), K(2.8, open=.7, tilt=-.6, mouth='frown'), K(2.9, open=.7, tilt=-.6, mouth='frown', dy=-8),
           K(3.05, open=.7, tilt=-.6, mouth='frown'), K(3.2, open=.7, tilt=-.6, mouth='frown', dy=-8), K(3.4, open=.7, tilt=-.6, mouth='frown'), K(3.7)],
  [(.5, 2.9, X.tears, dict(strength=.9))], 'Rưng rức')
G('khoc', [K(0), K(.7, open=.75, tilt=-.6, mouth='frown'), K(1.25, eyes='sadline', mouth='open', shake=4), K(2.75, eyes='sadline', mouth='open', shake=4),
           K(2.8, eyes='sadline', mouth='open', dy=-14), K(2.95, eyes='sadline', mouth='open'), K(3.05, eyes='sadline', mouth='open', dy=-14),
           K(3.3, eyes='sadline', mouth='wave'), K(4.0, eyes='sadline', mouth='wave'), K(4.4)],
  [(1.25, 4.1, X.tears, dict(strength=1.2))], 'Khóc to')
G('scared', [K(0), K(.2, scale=.8, tilt=-.5, mouth='wave', shake=6, mscale=.7), K(1.4, scale=.8, tilt=-.5, mouth='wave', shake=6, mscale=.7), K(1.7)],
  [(.25, 1.5, X.sweat, {})], 'Sợ run')
G('rain', [K(0), K(1.5, open=.75, tilt=-.4, mouth='flat'), K(2.0, eyes='sadline', mouth='frown'), K(3.0, eyes='sadline', mouth='frown'), K(3.45)],
  [(.9, 3.66, X.rain, {})], 'Mưa buồn')
G('ngap', [K(0), K(.7, open=.6, tilt=-.2), K(1.4, open=.4, tilt=-.3, dy=6), K(2.4, open=.35, dy=6), K(2.55, eyes='line', mouth='open', mscale=.6),
           K(3.0, eyes='line', mouth='open', mscale=1.5, dy=-6), K(3.6, eyes='line', mouth='open', mscale=1.3), K(3.9, eyes='line', mouth='flat'),
           K(4.2, eyes='arcd', mouth='wave'), K(4.55, eyes='arcd', mouth='wave'), K(4.8)], [], 'Ngáp')
G('sleepy', [K(0), K(.9, eyes='line', mouth='small_o', mscale=.8, dy=8), K(5.7, eyes='line', mouth='small_o', mscale=.8, dy=8),
             K(5.85, scale=1.15, mouth='o', dy=-6), K(6.3, scale=1.0), K(6.72)],
  [(1.2, 5.95, X.bubble, dict(cycles=[(1.9, 3.3), (3.4, 4.8), (4.9, 5.75)], pop_at=5.7)), (1.0, 5.6, X.zzz, {})], 'Ngủ ngáy + bong bóng vỡ')
G('chong_mat', [K(0), K(.8, dx=-60, open=.8), K(1.05, dx=60), K(1.3, dx=-60), K(1.55, dx=60), K(1.8, dx=-50), K(2.05, dx=40), K(2.3, dx=0),
                K(3.0, eyes='spiral', mouth='wave'), K(4.9, eyes='spiral', mouth='wave'), K(5.3)],
  [(3.0, 4.9, X.birds, {})], 'Chóng mặt: lắc → mắt xoắn')
G('ngac_nhien', [K(0), K(.8, scale=1.2, open=1.1, mouth='small_o'), K(2.4, scale=1.2, open=1.1, mouth='small_o'), K(2.5, open=.8, dx=-20),
                 K(3.4, scale=.85, mouth='small_o', dx=20), K(4.2, scale=1.25, open=1.1, mouth='o'), K(4.9, scale=1.2, mouth='o'), K(5.5)],
  [(4.2, 4.9, X.sweat, {}), (5.0, 5.3, X.glitch, {})], 'Ngạc nhiên e?!')
G('distracted', [K(0), K(1.0, eyes='chev', mouth='wave'), K(1.8, eyes='chev', mouth='wave'), K(2.1), K(3.1, dx=-50, dy=-16, mouth='flat'),
                 K(4.1, dx=50, dy=-16, mouth='flat'), K(5.1, dx=-40, dy=14, mouth='o'), K(6.0, dx=-40, dy=14, mouth='o'), K(6.3)], [], 'Lơ đãng nhìn quanh')
G('nheo_mat', [K(0), K(.9, open=.4, mouth='flat'), K(3.4, open=.4, mouth='flat'), K(3.6, open=.6, dx=35, mouth='flat'), K(4.5, open=.6, dx=-35, mouth='flat'),
               K(5.4, L='round', R='arc', open=.6, mouth='smirk'), K(5.9, L='round', R='arc', mouth='smirk'), K(6.1)], [], 'Nghi ngờ, liếc')
G('squint', [K(0), K(.95, open=.18, mouth='flat'), K(1.9, open=.18, mouth='flat'), K(2.15)], [], 'Nheo mắt')
G('nhin_ben_phai', [K(0), K(.45, dx=45, open=.9), K(1.25, dx=45), K(1.35, dx=45, open=.1), K(1.45, dx=45), K(1.75)], [], 'Liếc phải')
G('nhin_ben_trai', [K(0), K(.45, dx=-45, open=.9), K(1.25, dx=-45), K(1.35, dx=-45, open=.1), K(1.45, dx=-45), K(1.7)], [], 'Liếc trái')
G('nhin_xuong', [K(0), K(.3, dy=28, open=.5, mouth='flat'), K(1.7, dy=28, open=.5, mouth='flat'), K(2.0)], [], 'Nhìn xuống')
G('up_size_down', [K(0), K(.45, dy=-35, scale=.9), K(1.2, dy=-35, scale=.9), K(1.45, dy=30, open=.6, mouth='flat'), K(2.2, dy=30, open=.6, mouth='flat'),
                   K(2.45, dy=-35, scale=.9), K(3.0, dy=-35, scale=.9), K(3.3)], [], 'Mắt nhảy lên xuống')
G('thu_nho', [K(0), K(.65, scale=1.05), K(1.25, scale=.3, eyes='dot', mouth='small_o'), K(1.6, scale=.3, eyes='dot', mouth='small_o'),
              K(1.65, scale=1.2), K(1.85, scale=.95), K(2.0)], [], 'Thu nhỏ rồi bật lại')
G('hat_xi', [K(0), K(.6, open=.6, mouth='small_o', dy=-6), K(.95, open=.3, mouth='o', dy=-12), K(1.4, eyes='chev', mouth='open', dy=22, shake=6),
             K(1.7, eyes='chev', mouth='open', dy=10), K(1.9, open=.5, mouth='wave'), K(2.3)],
  [(1.4, 1.9, X.droplets, dict(n=16))], 'Hắt xì')
G('hat_xi_2', [K(0), K(.6, open=.55, mouth='small_o', dy=-8, rot=-5), K(1.0, open=.25, mouth='o', dy=-16, rot=5), K(1.6, open=.15, mouth='o', dy=-20),
               K(1.8, eyes='chev', mouth='open', dy=26, shake=8, mscale=1.2), K(2.4, eyes='chev', mouth='open', dy=12), K(3.0, open=.5, tilt=-.3, mouth='wave'),
               K(3.4, open=.5, tilt=-.3, mouth='frown'), K(4.2)],
  [(1.85, 2.5, X.droplets, dict(n=24, spread=380))], 'Hắt xì lớn')

# =============================== GIAN / AC ===============================
RB = dict(bgc=(150, 0, 0))
G('angry', [K(0), K(.35, tilt=.8, mouth='flat'), K(.65, tilt=.9, mouth='grit', bga=.8, shake=4, **RB), K(1.85, tilt=.9, mouth='grit', bga=.8, shake=4, **RB),
            K(1.9, tilt=.9, mouth='flat', bga=.5, **RB), K(2.3, bga=0, **RB)],
  [(.65, 1.95, X.flames, {}), (.7, 1.95, X.vein, {})], 'Giận bốc lửa')
G('angry2', [K(0), K(.45, scale=.85, mouth='small_o'), K(.8, tilt=.7, mouth='wave'), K(1.8, tilt=.7, mouth='wave'),
             K(1.85, tilt=1.0, mouth='grit', bga=.9, shake=6, scale=1.1, **RB), K(2.35, tilt=1.0, mouth='grit', bga=.9, shake=6, scale=1.1, **RB), K(2.6)],
  [(1.85, 2.4, X.vein, dict(size=1.6))], 'Bực → nổi gân')
G('angry3', [K(0), K(.45, tilt=.9, mouth='grit'), K(3.0, tilt=.9, mouth='grit'), K(3.3)], [(.45, 3.1, X.aura, {})], 'Hào quang lửa xanh')
G('gian_du', [K(0), K(.25, tilt=.6, mouth='flat'), K(1.15, tilt=1.0, mouth='grit', scale=1.15, shake=5, bga=.8, **RB), K(1.8, tilt=1.0, mouth='grit', scale=1.15, bga=.8, **RB), K(2.1)],
  [(1.15, 1.85, X.vein, dict(size=1.4))], 'Giận dữ')
EVIL = dict(morph=1.0, tilt=.5, mouth='grin', color=(150, 200, 255))
G('devil', [K(0), K(.15, **EVIL, mscale=.8), K(1.1, **EVIL, mscale=1.1), K(1.8, **EVIL, mscale=1.1), K(1.95, scale=.2), K(2.04)],
  [(.15, 1.85, X.horns, {}), (.15, 1.85, X.aura, dict(col=(80, 120, 255)))], 'Ác quỷ cười gian')
G('devil_2', [K(0), K(.45, **dict(EVIL, color=(255, 150, 150)), bga=.9, **RB), K(2.6, **dict(EVIL, color=(255, 150, 150)), bga=.9, mscale=1.2, **RB), K(3.1)],
  [(.45, 2.65, X.horns, {})], 'Cười gian đỏ')
G('devil_eyes', [K(0), K(.35, face=.1, scale=.9), K(.5, eyes='redring', mouth='none', face=1), K(3.5, eyes='redring', mouth='none'), K(3.65, face=.1), K(3.9), K(4.2)],
  [], 'Mắt đỏ trong bóng tối')
G('glitch', [K(0), K(.55, **dict(EVIL, color=(255, 170, 120)), bga=.6, bgc=(140, 60, 0)), K(2.9, **dict(EVIL, color=(255, 170, 120)), bga=.6, bgc=(140, 60, 0)), K(3.2)],
  [(.55, .95, X.glitch, {}), (1.6, 2.2, X.glitch, dict(amt=5)), (2.7, 3.0, X.glitch, {})], 'Lỗi hệ thống cười gian')
G('gam_khong_lo', [K(0), K(1.0, morph=1, tilt=.6, color=(255, 120, 120), mouth='grit', shake=8, bga=.4, **RB), K(1.3, morph=1, tilt=.6, color=(255, 120, 120), mouth='grit', bga=.4, **RB),
          K(4.2, morph=1, tilt=.8, color=(255, 100, 100), mouth='teeth', mscale=.7, scale=1.2, bga=.7, **RB),
          K(5.0, morph=1, tilt=1, color=(255, 90, 90), mouth='teeth', mscale=1.2, scale=1.3, shake=12, bga=1, **RB),
          K(6.4, morph=1, tilt=1, color=(255, 90, 90), mouth='teeth', mscale=1.2, scale=1.3, shake=6, bga=1, **RB), K(7.0)],
  [(1.0, 1.3, X.flash, dict(col=(120, 0, 0))), (1.6, 1.8, X.flash, dict(col=(120, 0, 0))), (2.6, 2.8, X.flash, dict(col=(120, 0, 0))),
   (3.2, 3.4, X.flash, dict(col=(120, 0, 0))), (4.2, 4.4, X.flash, dict(col=(150, 0, 0)))], 'Quái vật khổng lồ gầm (thiết kế riêng)')
G('chem_kiem', [K(0), K(.5, tilt=-.4, mouth='none'), K(1.1, tilt=-.4, mouth='none', shake=6), K(1.6, tilt=-.4, mouth='none'), K(1.9, scale=1.1, mouth='none'),
                   K(2.85, scale=1.1, mouth='none'), K(2.9, mouth='o'), K(3.35, eyes='arc', mouth='open'), K(3.8, eyes='arc', mouth='open'), K(4.0)],
  [(.45, 3.4, X.tape, dict(fly_at=.8))], 'Bị dán miệng ưm ưm → bung ra (thiết kế riêng)')
G('yakura', [K(0), K(.45, tilt=.7, mouth='flat'), K(1.6, tilt=.8, mouth='grit', rot=-8), K(2.6, tilt=.8, mouth='grit', rot=-8), K(3.2, mouth='o'), K(3.5)],
  [(.4, 3.3, X.glasses, dict(drop_at=.82))], 'Đại ca kính đen')
G('samurai', [K(0), K(.45, morph=.6, tilt=.6, mouth='flat'), K(2.7, morph=.6, tilt=.6, mouth='flat'), K(2.9, morph=.6, tilt=.6, mouth='flat', dx=-20), K(3.35)],
  [(.45, .75, X.sparkles, dict(n=2, area=(300, 120, 340, 160), size=40)), (1.0, 2.65, X.katana, {}), (2.75, 3.0, X.slash, {}), (2.9, 3.25, X.flash, {})], 'Samurai rút kiếm chém')

# =============================== HIEU UNG / DO VAT ===============================
G('xi_khoi', [K(0), K(.2, tilt=.6, open=.6, mouth='flat'), K(1.3, tilt=.6, open=.6, mouth='flat'), K(1.9)], [(.3, 1.6, X.nose_jets, {})], 'Phì khói mũi')
G('xi_lua', [K(0), K(.15, tilt=.7, open=.6, mouth='flat'), K(1.4, tilt=.7, open=.6, mouth='flat', bga=.4, bgc=(140, 60, 0)), K(1.85)],
  [(.4, 1.5, X.nose_jets, dict(fire=True))], 'Phì lửa mũi')
G('sung_nuoc', [K(0), K(.4, dx=20, open=.9), K(1.0, L='line', R='round', dx=20, mouth='smirk'), K(2.2, L='line', R='round', dx=20, mouth='smirk'),
                K(2.3, eyes='arc', mouth='open'), K(2.8, eyes='arc', mouth='open'), K(3.0)],
  [(1.2, 2.25, X.water_stream, dict(x0=530, y0=255, x1=130, y1=150))], 'Bắn súng nước')
G('sung_nuoc_2', [K(0), K(1.3, scale=1.1, mouth='small_o'), K(1.55, eyes='chev', mouth='o', shake=6), K(2.4, eyes='chev', mouth='o'), K(2.7)],
  [(1.25, 1.6, X.water_stream, dict(x0=-60, y0=200, x1=300, y1=150, gun=False)), (1.55, 2.3, X.droplets, dict(n=18, origin=(320, 150)))], 'Bị bắn nước')
G('sakura', [K(0), K(.6, dx=-30, dy=-10), K(1.4, dx=30, dy=0), K(2.2, dx=-20, dy=10), K(2.9, scale=1.15, mouth='open'), K(3.5, scale=1.15, mouth='open'),
             K(3.6, eyes='arc', mouth='open'), K(4.0, eyes='arc', mouth='open'), K(4.2)],
  [(.5, 4.0, X.petals, {})], 'Hoa anh đào rơi')
G('star', [K(0), K(1.5, dy=-20, open=.9), K(2.95, eyes='star', mouth='small_o', dy=-10), K(4.5, eyes='star', mouth='small_o', dy=-10), K(4.9)],
  [(2.0, 4.7, X.starfield, {}), (2.1, 4.5, X.shooting_stars, {}), (3.0, 4.5, X.sparkles, dict(n=5))], 'Sao băng → mắt lấp lánh')
G('rainbow', [K(0), K(.8, glow=1.3), K(2.7, eyes='star', mouth='open', glow=1.8), K(5.2, eyes='star', mouth='open', glow=1.8), K(5.6)],
  [(.8, 5.4, X.rainbow, {}), (3.2, 5.2, X.sparkles, dict(n=8))], 'Cầu vồng, mắt phát sáng')
G('neon', [K(0, face=0), K(.55, face=0), K(.6, eyes='ring', mouth='smile', color=(70, 220, 255), mcolor=(70, 220, 255), face=1),
           K(.7, eyes='ring', face=.1, color=(70, 220, 255), mcolor=(70, 220, 255)), K(.8, eyes='ring', face=1, color=(70, 220, 255), mcolor=(70, 220, 255)),
           K(1.0, eyes='ring', face=.2, color=(70, 220, 255), mcolor=(70, 220, 255)), K(1.3, eyes='ring', face=1, color=(70, 220, 255), mcolor=(70, 220, 255), glow=1.6),
           K(1.9, eyes='ring', mouth='o', color=(70, 220, 255), mcolor=(70, 220, 255), glow=1.6), K(3.7, eyes='ring', mouth='o', color=(70, 220, 255), mcolor=(70, 220, 255), glow=1.6),
           K(3.75, eyes='ring', mouth='o', face=.2, color=(70, 220, 255), mcolor=(70, 220, 255)), K(3.9), K(4.5)], [], 'Mắt neon chập chờn')
G('police', [K(0), K(.5, eyes='line', mouth='small_o'), K(1.05, eyes='beacon', mouth='small_o', color=(255, 60, 60)),
             K(3.55, eyes='beacon', mouth='small_o', color=(255, 60, 60)), K(3.9)],
  [(1.05, 3.55, X.police_rays, {})], 'Còi cảnh sát')
G('den_giao_thong', [K(0), K(.6, eyes='light', color=(255, 50, 50), mouth='none'), K(1.4, eyes='light', color=(255, 50, 50), mouth='none'),
                     K(1.45, eyes='light', color=(60, 40, 40), mouth='none'), K(1.85, eyes='light', color=(255, 190, 40), mouth='none'),
                     K(2.6, eyes='light', color=(255, 190, 40), mouth='none'), K(2.65, eyes='light', color=(40, 50, 40), mouth='none'),
                     K(3.05, eyes='light', color=(60, 230, 120), mouth='none'), K(4.0, eyes='light', color=(60, 230, 120), mouth='none'), K(4.25)],
  [(3.1, 4.0, X.flames, dict(col1=(40, 200, 90), col2=(160, 255, 160), h=90))], 'Đèn giao thông đỏ → vàng → xanh')
def _headlight_keys(times, squint, alt=False):
    ks = [K(0)]
    for i, t in enumerate(times):
        ks += [K(t - .05), K(t, color=(240, 245, 255), glow=2.2, scale=1.08), K(t + .8, color=(240, 245, 255), glow=2.0, scale=1.05), K(t + 1.0)]
    ks += [K(squint - .1), K(squint, eyes='line', mouth='w'), K(squint + .9, eyes='line', mouth='w'), K(squint + 1.1)]
    return ks
HL = (1.8, 2.9, 5.8, 9.7, 11.7)
G('den_pha', _headlight_keys(HL, 7.8), [(t, t + 1.0, X.beams, {}) for t in HL], 'Nháy đèn pha')
G('den_pha_ex', _headlight_keys(HL, 7.8), [(t, t + 1.0, X.beams, dict(side=(-1 if i % 2 else 1))) for i, t in enumerate(HL)] +
  [(3.0, 3.8, X.text_small, dict(s='PASSING!', xy=(320, 290), col=(255, 230, 120)))], 'Nháy đèn pha xen kẽ')

def _gauge_keys(t_in, t_out, happy_at=None, dur=None):
    ks = [K(0), K(t_in - .4, open=.6), K(t_in, face=0, scale=.6), K(t_out, face=0, scale=.6), K(t_out + .4)]
    if happy_at: ks += [K(happy_at, eyes='arc', mouth='open'), K(happy_at + .7, eyes='arc', mouth='open'), K(happy_at + 1.0)]
    return ks
G('speed', _gauge_keys(1.4, 7.6) + [K(10.5), K(10.6, open=.1), K(10.75)],
  [(1.4, 7.6, X.gauge, dict(rpm=[(0, 900), (.016, 900), (.16, 1200), (.53, 7200), (.6, 4500), (.73, 7000), (.97, 1500), (1, 900)])),
   (5.1, 6.0, X.text_small, dict(s='YAHOO!', xy=(115, 44), col=(255, 220, 90)))], 'Đồng hồ tốc độ rú ga')
G('speed_ex', _gauge_keys(1.4, 7.8) + [K(10.5), K(10.6, open=.1), K(10.75)],
  [(1.4, 7.8, X.gauge, dict(rpm=[(0, 900), (.016, 900), (.14, 1300), (.45, 7500), (.5, 4800), (.69, 7800), (.98, 1400), (1, 900)])),
   (4.3, 5.0, X.text_small, dict(s='SHIFT UP!', xy=(125, 44), col=(255, 120, 90))), (4.6, 6.4, X.flames, dict(h=70, alpha=.6))], 'Đồng hồ tốc độ (bản mạnh)')
G('toc_do', _gauge_keys(1.1, 6.8, happy_at=7.5),
  [(1.1, 6.8, X.gauge, dict(rpm=[(0, 900), (.02, 900), (.2, 2000), (.45, 7000), (.6, 7600), (.85, 2500), (1, 1000)]))], 'Tăng tốc → vui')
G('turbo', [K(0), K(1.6, eyes='line', mouth='flat'), K(2.2, eyes='turbo', mouth='flat', spin=0), K(4.2, eyes='turbo', mouth='flat', spin=60),
            K(4.8, eyes='turbo', mouth='o', spin=75), K(5.3, eyes='turbo', mouth='o', spin=78), K(5.6)],
  [(4.2, 5.2, X.puffs, dict(origin=(560, 70))), (4.2, 5.2, X.puffs, dict(origin=(80, 70)))], 'Mắt turbo quay + xả hơi')
G('wheels', [K(0), K(.4, face=0, scale=.6), K(3.9, face=0, scale=.6), K(4.2)], [(.45, 3.95, X.wheel, {})], 'Bánh xe lăn qua')
G('thong_long', [K(0), K(.5, dx=0), K(1.0, dx=40), K(1.6, dx=-40), K(2.0, eyes='arc', mouth='w'), K(2.6, eyes='arc', mouth='w'), K(3.1, dx=30), K(3.8, dx=-20), K(4.2)],
  [(.5, 3.95, X.ring_swing, {})], 'Vòng treo đung đưa')
G('bee', [K(0), K(1.1, scale=1.15, mouth='small_o'), K(2.0, dx=40, dy=-10), K(3.0, dx=-40, dy=10), K(4.0, dx=30),
          K(4.4, eyes='chev', mouth='wave', shake=5), K(5.0, eyes='chev', mouth='wave', shake=5), K(5.3, dx=-20), K(6.5, dx=20),
          K(6.8, eyes='arcd', mouth='flat'), K(7.4, eyes='arcd', mouth='flat'), K(7.7)],
  [(1.0, 4.3, X.bee, {}), (4.3, 5.0, X.bee, dict(path='near')), (5.0, 6.6, X.bee, {})], 'Ong bay quanh')
G('bong_ban', [K(0), K(1.5, dy=20, open=.7), K(2.9, scale=1.1, mouth='o'), K(3.6, scale=1.1, mouth='o'), K(4.0, face=0, scale=.5), K(9.35, face=0, scale=.5),
           K(9.6, eyes='arc', mouth='open'), K(10.2, eyes='arc', mouth='open'), K(10.5)],
  [(4.1, 9.4, X.pong, dict(hits=[4.6, 5.35, 6.1, 6.85, 7.6, 8.35, 9.1]))], 'Chơi game bóng bàn')
G('egg', [K(0), K(.9, eyes='arc', mouth='open', mscale=1.2), K(1.6, eyes='arc', mouth='open', mscale=1.2), K(1.7, eyes='arcd', mouth='flat', blush=.6),
          K(2.0, eyes='arcd', mouth='w', blush=.6, dy=-5), K(2.25, eyes='arcd', mouth='flat', blush=.6), K(2.5, eyes='arcd', mouth='w', blush=.6, dy=-5),
          K(2.75, eyes='arcd', mouth='flat', blush=.6), K(3.0, eyes='arcd', mouth='w', blush=.6), K(4.9, eyes='chev', mouth='open', blush=1), K(6.0, eyes='chev', mouth='open', blush=1), K(6.4)],
  [(.3, 1.7, X.food, dict(kind='egg', path=((720, 245), (520, 245), (500, 245), (320, 245)), times=(0, .3, .7, 1.0))), (5.0, 6.0, X.sparkles, dict(n=6))], 'Ăn trứng: a~n → nhai → ngon')
G('sushi', [K(0), K(.6, eyes='star', mouth='small_o'), K(2.6, eyes='star', mouth='small_o'), K(2.9, eyes='arc', mouth='open', mscale=1.2),
            K(3.35, eyes='arc', mouth='open', mscale=1.2), K(3.45, eyes='arcd', mouth='flat', blush=.6), K(3.7, eyes='arcd', mouth='w', blush=.6, dy=-5),
            K(3.95, eyes='arcd', mouth='flat', blush=.6), K(4.2, eyes='arcd', mouth='w', blush=.6, dy=-5), K(4.5, eyes='arc', mouth='open', blush=1),
            K(5.1, eyes='arc', mouth='open', blush=1), K(5.4)],
  [(.5, 3.45, X.food, dict(kind='sushi', path=((320, -80), (320, 120), (320, 120), (320, 235)), times=(0, .2, .78, 1.0), chop=True)),
   (4.5, 5.2, X.sparkles, dict(n=6))], 'Ăn sushi')
G('viet_chu', [K(0), K(.5, face=0), K(4.6, face=0), K(5.0)],
  [(.7, 4.0, X.brush_text, dict(s='もち!')), (4.05, 4.6, X.flash, dict(col=(220, 30, 40)))], 'Viết chữ もち! bằng cọ (thay logo)')
G('yatta', [K(0), K(.5, open=.4, dy=8), K(1.0, face=0), K(3.4, face=0), K(3.7)],
  [(1.05, 3.45, X.text_pop, dict(s='YATTA!', size=150))], 'Chữ YATTA! bật lên (thay logo)')
G('mochi', [K(0), K(.85, face=0), K(6.7, face=0), K(7.0)],
  [(.9, 6.75, X.neon_sign, dict(flick=[(.9, 1.0), (1.1, 1.3), (1.7, 1.8), (4.4, 4.55)]))], 'Biển neon MOCHI (thiết kế riêng)')
G('mochidoo', [K(0), K(.65, L='round', R='arc'), K(1.0), K(1.2, face=0), K(3.5, face=0), K(3.7, eyes='arc', mouth='w', blush=1), K(4.6, eyes='arc', mouth='w', blush=1), K(4.9)],
  [(1.25, 3.55, X.banner, dict(line1='♪ HAPPY ♪', line2='', col=(235, 50, 70), tcol=(255, 255, 255), font1='latin', s1=96))], 'Nháy mắt → băng rôn HAPPY (thay logo)')
G('noname', [K(0), K(.5, face=0), K(3.9, face=0), K(4.1)], [(.55, 3.85, X.gift, {})], 'Hộp quà bật ra TA-DA!')
import fx_zero as Z
PIL_ = dict(scale=.62, dy=10)   # mat Mochi trong mu phi cong
G('robot_zero', [K(0), K(.3, face=0), K(2.2, face=0),
             K(2.21, **PIL_, tilt=.5, mouth='flat'), K(2.3, **PIL_, tilt=.6, mouth='open', mscale=.8, shake=3), K(2.75, **PIL_, tilt=.6, mouth='open', mscale=.8, shake=3),
             K(2.9, **PIL_, tilt=.6, mouth='grit', shake=2), K(3.55, **PIL_, tilt=.6, mouth='grit', shake=2), K(3.6, face=0), K(6.4, face=0),
             K(6.41, **PIL_, mouth='smile'), K(7.9, **PIL_, mouth='smile'), K(8.0, **PIL_, mouth='smile', open=.1), K(8.15, **PIL_, mouth='smile'),
             K(9.2, **PIL_, eyes='arc', mouth='open', mscale=.9), K(10.0, **PIL_, eyes='arc', mouth='open', mscale=.9), K(10.55, **PIL_, eyes='arc', mouth='smile'),
             K(10.6, face=0), K(14.2, face=0), K(14.5), K(15.4), K(15.5, open=.1), K(15.65)],
  [(.3, 2.2, Z.z_hangar, {}), (2.2, 3.6, Z.z_cockpit, dict(hud='COMBAT READY', hud_at=2.25, alert=True)),
   (3.6, 4.5, Z.z_launch, {}), (4.1, 4.3, Z.shake, dict(amt=8)), (4.5, 6.4, Z.z_battle, {}), (4.5, 4.58, X.flash, {}),
   (5.0, 5.06, Z.impact_frame, {}), (5.25, 5.31, Z.impact_frame, {}), (5.0, 5.2, Z.shake, {}), (5.25, 5.45, Z.shake, {}), (5.4, 5.9, Z.shake, dict(amt=14)),
   (6.4, 10.6, Z.z_cockpit, dict(hud='TARGET DESTROYED', hud_at=7.0, stamp_at=9.2)), (9.2, 10.4, X.sparkles, dict(n=6, area=(100, 40, 540, 200))),
   (10.6, 13.6, Z.z_hero, {}), (13.6, 14.2, X.tint, dict(col=(0, 0, 0), amount=.9))],
  'Robot MOCHI ZERO (tự thiết kế): xưởng tối, mắt xanh lóe sáng, mào kiếm dựng → Mochi lái "ikuzo!" → cất cánh khỏi cát-a-pun → lao tới để lại bóng mờ, 2 nhát kiếm năng lượng (khung hình đảo màu) → nổ + sóng xung kích → MISSION COMPLETE → đứng ngược sáng hoàng hôn')

# =============================== TRANG THAI PET (STT 84-95, thu muc trang_thai_12) ===============================
DUR.update({'vuot_ve': 3.0, 'giat_minh': 1.8, 'giu_lau': 3.0, 'cam_sac': 3.6, 'sac_day': 3.0, 'pin_yeu': 3.6,
            'ket_noi': 3.0, 'mat_ket_noi': 3.3, 'buon_chan': 5.4, 'buoi_sang': 4.5, 'buoi_toi': 4.8, 'tat_may': 3.0})
STATES = []
def GS(name, keys, fx=(), desc='', when=''):
    G(name, keys, fx, desc); SPEC[name]['folder'] = 'trang_thai_12'; SPEC[name]['when'] = when; STATES.append(name)

_wig = [K(.5 + i * .25, eyes='arc', mouth='w', blush=1, rot=(7 if i % 2 else -7)) for i in range(8)]
GS('vuot_ve', [K(0), K(.25, eyes='arcd', blush=.6), K(.45, eyes='arc', mouth='w', blush=1)] + _wig + [K(2.6, eyes='arc', mouth='w', blush=1), K(2.85)],
   [(.4, 2.7, X.hearts_float, dict(n=4)), (.5, 2.5, X.sparkles, dict(n=3, area=(520, 20, 610, 90)))],
   'Được vuốt đầu: híp mắt, má hồng, lắc lư, tim bay', 'Chạm 1 lần vào cảm biến TTP223')
GS('giat_minh', [K(0), K(.1, scale=1.3, open=1.1, mouth='small_o', shake=9, dy=-20), K(.5, scale=1.2, mouth='small_o', shake=3, dy=-10), K(1.2, mouth='o'), K(1.55)],
   [(.1, .2, X.flash, {}), (.3, 1.3, X.sweat, {})], 'Giật mình: mắt to, rung, toát mồ hôi', 'Chạm 2 lần nhanh')
GS('giu_lau', [K(0), K(.2, eyes='chev', mouth='wave'), K(2.2, eyes='chev', mouth='wave'), K(2.3, scale=1.2, mouth='open'), K(2.6, scale=1.0, mouth='open'), K(2.85)],
   [(.2, 2.3, X.squish, {}), (2.3, 2.8, X.sparkles, dict(n=4))], 'Bị bóp mặt: bẹp dí rồi bật ra "pwa!"', 'Giữ cảm biến chạm > 1,5 giây')
LOW = dict(scale=.7, dy=-58)
GS('cam_sac', [K(0), K(.3, dy=20, open=.6), K(.9, dy=20, open=.6), K(1.0, eyes='star', mouth='open', **LOW), K(1.6, eyes='arcd', mouth='w', blush=.7, **LOW),
               K(3.1, eyes='arcd', mouth='w', blush=.7, **LOW), K(3.4)],
   [(.2, 1.3, X.plug, {}), (1.0, 3.2, X.battery, dict(fill_from=.2, fill_to=.6, bolt=True, y=245, size=.8))], 'Cắm sạc: nhìn dây sạc, mắt sao, "ăn" năng lượng', 'Phát hiện bắt đầu sạc (chân CHRG của TP4056)')
GS('sac_day', [K(0, **LOW), K(.5, eyes='chev', mouth='open', **LOW)] + bounce_keys(.5, 2.2, St(eyes='chev', mouth='open', **LOW), 10, .3) + [K(2.6)],
   [(0, 2.5, X.battery, dict(level=1.0, y=245, size=.8)), (.5, 2.4, X.sparkles, dict(n=7))], 'Sạc đầy: pin 100% xanh, nhảy mừng', 'Sạc đầy (chân STDBY của TP4056)')
GS('pin_yeu', [K(0, **LOW), K(.4, open=.5, tilt=-.4, mouth='frown', **LOW), K(2.0, open=.3, tilt=-.5, mouth='wave', scale=.7, dy=-48), K(3.1, open=.3, tilt=-.5, mouth='wave', scale=.7, dy=-48), K(3.4)],
   [(0, 3.2, X.battery, dict(level=.1, blink=True, y=245, size=.8)), (.6, 3.0, X.sweat, {})], 'Pin yếu: pin đỏ nhấp nháy, mệt lả', 'Pin < 15% (đọc ADC cầu chia áp)')
GS('ket_noi', [K(0), K(.2, dx=-40), K(.7, dx=40), K(1.2, eyes='star', mouth='open', scale=1.1), K(2.0, eyes='arc', mouth='w', blush=1), K(2.5, eyes='arc', mouth='w', blush=1), K(2.8)],
   [(0, 2.6, X.signal_waves, {}), (1.3, 2.7, X.hearts_float, dict(n=3))], 'Kết nối BLE: sóng tín hiệu, "tìm thấy rồi!"', 'Điện thoại kết nối BLE')
GS('mat_ket_noi', [K(0), K(.4, dx=-45, mouth='small_o'), K(1.0, dx=45, mouth='small_o'), K(1.6, open=.75, tilt=-.5, mouth='frown'), K(2.8, open=.75, tilt=-.5, mouth='frown'), K(3.1)],
   [(0, 2.8, X.signal_waves, dict(broken=True)), (1.4, 2.8, X.qmark, {})], 'Mất kết nối: sóng đứt, dáo dác tìm, dấu ?', 'Điện thoại ngắt BLE')
GS('buon_chan', [K(0), K(.5, open=.45, mouth='flat'), K(1.5, dx=-30, open=.45, mouth='flat'), K(2.3, dx=30, open=.45, mouth='flat'), K(3.0, open=.45, mouth='flat'),
                 K(3.3, eyes='line', mouth='o'), K(3.8, open=.45, mouth='flat'), K(4.6, open=.45, mouth='flat'), K(4.7, open=.1), K(4.85, open=.45), K(5.2)],
   [(.6, 3.2, X.dots, {})], 'Buồn chán: mắt lờ đờ, liếc quanh, thở dài', 'Không ai chạm/kết nối > 5 phút')
GS('buoi_sang', [K(0, eyes='line', mouth='small_o'), K(.9, eyes='line', mouth='small_o'), K(1.1, open=.3), K(1.4, scale=1.12), K(2.0, scale=1.0),
                 K(2.2, eyes='line', mouth='open', mscale=1.3), K(2.8, eyes='line', mouth='open', mscale=1.1), K(2.9, eyes='arc', mouth='open'), K(3.6, eyes='arc', mouth='open'), K(4.1)],
   [(0, 4.4, X.sky_morning, {}), (1.2, 2.0, X.squish, dict(sy=1.18, sx=.88)), (2.9, 3.7, X.sparkles, dict(n=4))], 'Buổi sáng: mặt trời lên, vươn vai, ngáp, "ohayo!"', 'Lần đầu bật/chạm trong ngày, 6–10 giờ sáng')
GS('buoi_toi', [K(0), K(.6, open=.7), K(1.4, open=.4, dy=10), K(2.0, open=.15, dy=22), K(2.3, open=.65, dy=0), K(2.9, open=.2, dy=16),
                K(3.4, eyes='arcd', mouth='small_o', dy=16), K(4.8, eyes='arcd', mouth='small_o', dy=16)],
   [(0, 4.8, X.sky_night, {}), (3.4, 4.8, X.zzz, {})], 'Buổi tối: trăng sao, gật gù, "oyasumi" rồi ngủ', 'Sau 22 giờ (chuyển sang chế độ ngủ)')
GS('tat_may', [K(0), K(.2, eyes='arc', mouth='open'), K(1.4, eyes='arc', mouth='smile'), K(1.6, eyes='arcd', mouth='smile'), K(3.0, eyes='arcd', mouth='smile')],
   [(.2, 1.5, X.wave_hand, {}), (1.9, 3.0, X.crt_off, {})], 'Tắt máy: vẫy tay "bai bai", màn hình tắt kiểu TV cũ', 'Trước khi vào deep sleep / tắt công tắc')

# =============================== CHE DO ZERO (STT 75-83, thu muc zero_9) ===============================
DUR.update({'gd_khoi_dong': 3.06, 'gd_khoa_muc_tieu': 3.06, 'gd_noi_gian': 2.88, 'gd_vui': 2.52, 'gd_qua_nhiet': 2.76,
            'gd_het_nang_luong': 3.48, 'gd_quet_radar': 4.08, 'gd_trung_dan': 2.58, 'gd_san_sang': 2.64})
ZERO = []
def GZ(name, keys, fx=(), desc=''):
    G(name, keys, fx, desc); SPEC[name]['folder'] = 'zero_9'; ZERO.append(name)
ZE = dict(morph=1.0, color=X.ZG, open=.85)
GZ('gd_khoi_dong', [K(0, face=0), K(1.84, face=0), K(1.86, **ZE, face=.8), K(1.92, **ZE, face=.05), K(1.98, **ZE, face=.9), K(2.04, **ZE, face=.1),
                    K(2.1, **ZE, mouth='flat', glow=1.6), K(2.35, **ZE, mouth='grit', glow=1.6), K(2.75, **ZE, mouth='grit'), K(3.0)],
   [(0, .85, X.flash, dict(col=(0, 0, 0))), (.1, 2.2, X.hud, dict(text='ZERO SYSTEM BOOT')), (2.1, 2.95, X.zero_crest, dict(flash_at=2.22))],
   'ZERO khởi động: màn HUD, chữ ZERO SYSTEM, mắt xanh chập chờn rồi bật, mào kiếm dựng lóe sáng')
GZ('gd_khoa_muc_tieu', [K(0), K(.24, **ZE, mouth='flat'), K(2.05, **ZE, mouth='flat'), K(2.5), K(3.06)],
   [(.24, 2.1, X.zero_crest, dict(rise=True)), (.84, 2.05, X.lock_reticle, dict(lock_at=.64))],
   'ZERO khóa mục tiêu: mắt xanh góc cạnh, khung ngắm thu nhỏ, LOCK ON đỏ')
RZ = dict(ZE, color=(255, 90, 80), tilt=.6)
GZ('gd_noi_gian', [K(0), K(.18, **RZ, mouth='flat', bga=.5, bgc=(150, 0, 0)), K(.66, **RZ, mouth='grit', bga=.9, bgc=(150, 0, 0), shake=6),
                   K(1.95, **RZ, mouth='grit', bga=.9, bgc=(150, 0, 0), shake=6), K(2.4, bga=0, bgc=(150, 0, 0)), K(2.88)],
   [(.18, 2.0, X.zero_crest, dict(rise=True)), (.4, 2.0, X.aura, dict(col=(255, 80, 60))), (.66, 1.98, X.blink_text, dict(s='WARNING'))],
   'ZERO nổi giận: mắt đỏ, hào quang lửa đỏ, nền đỏ, WARNING nhấp nháy')
GZ('gd_vui', [K(0), K(.24, eyes='arc', mouth='open', color=X.ZG)] + bounce_keys(.25, 2.0, St(eyes='arc', mouth='open', color=X.ZG), 12, .3) + [K(2.3)],
   [(.24, 2.1, X.zero_crest, dict(flash_at=.55)), (.8, 2.0, X.sparkles, dict(n=7))], 'ZERO vui: mắt ^^ xanh, nảy, mào kiếm lóe, lấp lánh')
GZ('gd_qua_nhiet', [K(0), K(.4, eyes='chev', color=(255, 150, 90), mouth='wave'), K(2.1, eyes='chev', color=(255, 150, 90), mouth='wave'), K(2.5)],
   [(.4, 2.2, X.zero_crest, dict(rise=False)), (.5, 2.1, X.hazard_bars, {}), (.6, 1.4, X.puffs, dict(origin=(80, 80))), (.96, 1.8, X.puffs, dict(origin=(560, 80))),
    (1.32, 2.1, X.puffs, dict(origin=(90, 90))), (1.0, 1.9, X.blink_text, dict(s='OVERHEAT', xy=(320, 292), col=(255, 140, 80)))],
   'ZERO quá nhiệt: mắt ><, khói xả hai bên, vạch cảnh báo, OVERHEAT')
DZ = dict(ZE, color=(60, 110, 80))
GZ('gd_het_nang_luong', [K(0), K(.3, **ZE), K(1.0, **dict(ZE, open=.45, color=(80, 160, 110)), dy=12), K(1.5, eyes='line', morph=1.0, color=(60, 110, 80), dy=24, mouth='flat'), K(1.97, eyes='line', morph=1.0, color=(60, 110, 80), dy=24, mouth='flat'),
                          K(2.0, **ZE, glow=2, shake=6), K(2.2, **dict(ZE, open=.4), dy=10), K(2.9, **ZE, mouth='open', glow=1.6), K(3.2, **ZE, mouth='open'), K(3.48)],
   [(1.55, 1.98, X.battery, dict(level=.08, blink=True, y=262, size=.7)), (2.2, 2.9, X.battery, dict(fill_from=.08, fill_to=1, bolt=True, y=262, size=.7)),
    (1.98, 2.06, X.flash, dict(col=(255, 240, 170))), (2.9, 3.45, X.zero_crest, dict(flash_at=2.95))],
   'ZERO hết năng lượng: mắt tắt dần, pin đỏ, tia sét sạc lại, bật dậy')
GZ('gd_quet_radar', [K(0), K(.18, eyes='none', mouth='flat'), K(3.2, eyes='none', mouth='flat'), K(3.3, mouth='o'), K(3.8)],
   [(.18, 3.25, X.radar_visor, {}), (.18, 3.25, X.zero_crest, dict(rise=False))], 'ZERO quét radar: mắt gộp thành visor, chấm xanh quét trái-phải')
GZ('gd_trung_dan', [K(0), K(.24, eyes='x', color=(255, 120, 120), mouth='wave', shake=10), K(1.3, eyes='x', color=(255, 120, 120), mouth='wave', shake=4),
                    K(1.44, **ZE, face=.2), K(1.52, **ZE, face=1), K(1.6, **ZE, face=.2), K(1.75, **ZE, mouth='smile'), K(2.3)],
   [(.24, .34, X.flash, {}), (.3, 1.3, X.glitch, dict(amt=4)), (1.75, 2.4, X.text_small, dict(s='SYSTEM OK', xy=(320, 292), col=(120, 255, 170)))],
   'ZERO trúng đòn: lóe sáng, mắt X, nhiễu, khởi động lại SYSTEM OK')
GZ('gd_san_sang', [K(0), K(.18, **ZE), K(.54, L='round', R='arc', morph=1.0, color=X.ZG, open=.85, mouth='smirk'), K(.9, **ZE, mouth='open'), K(1.8, **ZE, mouth='open'), K(2.3)],
   [(.15, 2.0, X.zero_crest, dict(flash_at=.2)), (.7, 1.4, X.sparkles, dict(n=4)), (.9, 2.0, X.text_small, dict(s='READY!', xy=(320, 292), col=(255, 220, 110)))],
   'ZERO sẵn sàng: mào kiếm lóe, nháy mắt, READY!')
