"""Cong thuc am thanh cho tung GIF. Thoi diem (giay) canh theo noi dung GIF da phan tich.
Moi ham nhan Track tr va them cac lop am thanh.
P = cao do giong goc cua pet (Hz).
"""
from petsynth import *

P = 560
def V(text, at_pitch=1.0, **kw):
    kw.setdefault('pitch', P * at_pitch)
    return speak(text, **kw)

R = {}
DESC = {}
def rec(name, desc):
    def deco(fn):
        R[name] = fn; DESC[name] = desc; return fn
    return deco

# ---------------------------- MAT TRUNG TINH / NHIN ----------------------------
@rec('0', 'Mặt sáng chờ: tiếng "nn~♪" nhẹ + chuông nhỏ')
def _(tr):
    tr.add(V('n~', 0.95, breath=.15), 0.8, .6).add(chime(1568, 1.0, .5, .5), 1.4, .25)

@rec('nhin_ben_phai', 'Liếc phải: vút nhẹ + "n?"')
def _(tr):
    tr.add(swish(.18, True, .5), 0.45, .5).add(V('n?', 1.0, tempo=1.3), 0.6, .7)

@rec('nhin_ben_trai', 'Liếc trái: vút nhẹ + "n?"')
def _(tr):
    tr.add(swish(.18, False, .5), 0.45, .5).add(V('n?', 1.05, tempo=1.3), 0.6, .7)

@rec('nhin_xuong', 'Nhìn xuống: "nn..." trầm nhẹ')
def _(tr):
    tr.add(swish(.2, False, .4), 0.2, .4).add(V('n~', 0.85, breath=.2), 0.4, .6)

@rec('squint', 'Nheo mắt nghi ngờ: "hmm~..."')
def _(tr):
    tr.add(V('hn~', 0.8, breath=.2, vib=.04), 0.95, .8)

@rec('nheo_mat', 'Nghi ngờ rồi liếc: "hmm…" → "n?" → "fufu"')
def _(tr):
    tr.add(V('hn~', 0.8, breath=.2), 0.9, .7).add(V('n?', 1.0), 3.6, .7).add(swish(.2, True, .4), 3.5, .4)
    tr.add(laugh(2, 620, 'fu', .13), 5.4, .7)

@rec('distracted', 'Lơ đãng nhìn quanh: ">_<" → "eh?" "n?" "a!"')
def _(tr):
    tr.add(V('mu.', 1.0, breath=.2), 1.0, .6)
    for t, w, k in ((3.1, 'e?', 1.0), (4.1, 'n?', 1.1), (5.1, 'a!', 1.15)):
        tr.add(swish(.15, t != 4.1, .35), t - .1, .4).add(V(w, k), t, .75)

@rec('up_size_down', 'Mắt lên xuống: boing + "ho! ha!"')
def _(tr):
    for t, k, w in ((0.45, 1.25, 'ho!'), (1.45, 0.9, 'ha.'), (2.45, 1.25, 'ho!')):
        tr.add(boing(380 * k, .4, .5), t, .6).add(V(w, k, tempo=1.3), t + .05, .6)

@rec('thu_nho', 'Thu nhỏ "pyuuu" rồi bật lại "pon!"')
def _(tr):
    tr.add(bloop(1200, 400, .6, .5), 0.65, .6).add(V('pyu~', 1.2), 0.65, .6)
    tr.add(pop(600, .7), 1.65, .8).add(V('pon!', 1.1), 1.7, .7)

# ---------------------------- VUI / CUOI ----------------------------
@rec('smile', 'Mỉm cười: "un!" + ting')
def _(tr):
    tr.add(V('un!', 1.1), 0.45, 1).add(chime(1760, .8, .5, .5), 0.55, .3)

@rec('happy_2', 'Vui sướng: "wai!" ngắn')
def _(tr):
    tr.add(V('wa-i!', 1.15, tempo=1.2), 0.35, 1).add(sparkles(.4, 4), 0.5, .5)

@rec('cuoi', 'Cười XD: "ahahaha!"')
def _(tr):
    tr.add(V('n.', 1.0), 0.65, .5).add(laugh(6, 720, 'ha', .1), 1.05, 1)

@rec('cuoi_khinh_bi', 'Cười chọc "puhuhu~"')
def _(tr):
    tr.add(V('pu.', 1.1), 0.3, .8).add(laugh(5, 640, 'hu', .12, desc=.03), 0.5, .9)

@rec('hehe', 'Ngại ngùng "ehehe~" rồi nháy mắt ♪')
def _(tr):
    tr.add(laugh(3, 600, 'he', .14, desc=.02), 2.0, .9).add(V('e~', 1.1), 2.45, .5)
    tr.add(chime(2093, .8, .5, .4), 4.0, .35).add(pop(900, .5), 3.95, .4)

@rec('UwU', 'UwU: "u-wu~" ngọt ngào + lấp lánh')
def _(tr):
    tr.add(V('n.', 1.0), 0.35, .5).add(V('u-wu~', 1.1, vib=.04), 0.75, 1).add(sparkles(.8, 5), 0.9, .4)

@rec('love', 'Yêu: "kyaa~" → tim đập + "doki" → hôn "chu~"')
def _(tr):
    tr.add(V('kya~', 1.25), 0.5, .9).add(heartbeat(2, .45), 2.15, .6).add(chime(1318, 1, .5), 2.2, .3)
    tr.add(V('chu~', 1.2, breath=.2), 3.35, .9).add(pop(1100, .5), 3.4, .4)

@rec('love2', 'Tim bay: tim đập + "fuwa~" + lấp lánh')
def _(tr):
    tr.add(heartbeat(3, .5), 0.75, .6).add(V('fu-wa~', 1.15, breath=.2), 0.9, .85).add(sparkles(1.6, 8), 1.0, .4)

@rec('hand_some', 'Vuốt tóc ngầu: "fu~" + "kira-n☆"')
def _(tr):
    tr.add(swish(.3, True, .5), 0.4, .6).add(V('fu~', 0.8, breath=.35), 0.55, .7)
    tr.add(shing(.4, .8), 1.25, .45).add(V('ki-ra-n!', 1.2), 1.35, .8).add(sparkles(1.2, 6), 1.4, .4)

@rec('smirk', 'Tự đắc "fufu~n" rồi nháy mắt')
def _(tr):
    tr.add(laugh(2, 560, 'fu', .14), 2.2, .8).add(V('n~', 0.95), 2.55, .6)
    tr.add(pop(1000, .5), 4.3, .5).add(chime(2349, .7, .5, .3), 4.35, .3)

@rec('leu_leu', 'Lè lưỡi "bee~!" rồi khúc khích')
def _(tr):
    tr.add(V('be~!', 1.1, rough=.25, breath=.25), 1.15, 1).add(laugh(3, 700, 'hi', .11), 2.35, .7)

@rec('egg', 'Há miệng "a~n" → nhai "mg mg" → "oi-shi~!"')
def _(tr):
    tr.add(V('a~n', 1.05), 0.9, .8)
    for t in (2.0, 2.25, 2.5, 2.75): tr.add(V('mu.', 0.9, tempo=1.5), t, .5)
    tr.add(V('o-i-shi~!', 1.2), 4.9, 1).add(sparkles(.8, 5), 5.2, .35)

@rec('sushi', 'Sushi: "i-ta-da-ki-ma-su!" → "a~n" → nhai → "oi-shi!"')
def _(tr):
    tr.add(V('i-ta-da-ki-ma-su!', 1.1, tempo=1.3), 0.6, .9).add(V('a~n', 1.05), 2.9, .8)
    for t in (3.7, 3.95, 4.2): tr.add(V('mu.', .9, tempo=1.5), t, .5)
    tr.add(V('o-i-shi!', 1.2), 4.5, 1)

@rec('sakura', 'Hoa anh đào rơi: chuông gió → "wa~!" → khúc khích')
def _(tr):
    tr.add(melody([84, 88, 91, 96, 91, 88], .3, 'chime', .4), 0.5, .5)
    tr.add(V('wa~!', 1.2), 2.9, 1).add(laugh(3, 720, 'hi', .11), 3.6, .7)

@rec('star', 'Sao băng: tiếng lấp lánh + "wa~" trầm trồ')
def _(tr):
    tr.add(sweep_noise(1.0, 2000, 8000, .3, .35, 'bell'), 2.1, .5).add(sparkles(2.3, 14, 3000, 7000), 2.2, .5)
    tr.add(V('wa~', 1.15, vib=.04), 2.95, .9).add(chime(1760, 1.2, .5), 3.0, .3)

@rec('rainbow', 'Mắt phát sáng cầu vồng: hợp âm lên dần + "wa~!"')
def _(tr):
    tr.add(melody([72, 76, 79, 84, 88, 91, 96], .25, 'chime', .5), 0.8, .5)
    tr.add(V('wa~!', 1.15, vib=.04), 2.7, .9).add(sparkles(2.0, 12), 3.2, .5)

@rec('music', 'Nhạc: giai điệu kalimba + "la-la~"')
def _(tr):
    tr.add(melody([72, 76, 79, 76, 74, 77, 81, 77, 72, 76, 79, 84, None, 84], .28, 'pluck', .55), 0.7, .55)
    for t in (0.7, 1.82, 2.94, 4.06): tr.add(thump(200, .5, .15), t, .35)
    tr.add(V('ra-ra-ra~', 1.1, pitch_list=[P * 1.1, P * 1.25, P * 1.4]), 1.5, .55)
    tr.add(V('ra-ra~', 1.1, pitch_list=[P * 1.4, P * 1.25]), 3.2, .55)

@rec('keep_it_up', 'Cổ vũ: bùa may mắn ting → "gan-ba-re!" + fanfare')
def _(tr):
    tr.add(chime(1318, 1.0, .6), 1.1, .45).add(chime(1760, 1.0, .5), 1.25, .35)
    tr.add(swish(.25, True, .5), 2.75, .5)
    tr.add(V('gan-ba-re!', 1.2, tempo=1.1), 2.9, 1).add(synth_pad_chord([60, 64, 67, 72], 1.0), 3.0, .45)

@rec('intro', 'Khởi động: "mo-chi!" → "kon-ni-chi-wa!" → chuông bật')
def _(tr):
    tr.add(pop(700, .5), 0.55, .5).add(V('mo-chi!', 1.15), 0.6, 1)
    tr.add(V('kon-ni-chi-wa!', 1.1), 1.7, 1).add(power_up(.5, .4), 2.5, .4)
    tr.add(chime(1568, 1, .6), 2.9, .45).add(chime(2093, 1, .5), 3.0, .35)

# ---------------------------- BUON / SO ----------------------------
@rec('cry', 'Khóc: "u-wa-a~n" nức nở')
def _(tr):
    tr.add(V('u-wa~-a~n', 0.95, vib=.07, breath=.2), 0.15, 1)

@rec('cry2', 'Rưng rức: "u~ u~" rồi sụt sịt')
def _(tr):
    tr.add(V('u~', 0.9, vib=.08, breath=.25), 0.45, .8).add(V('u~', 0.85, vib=.08, breath=.25), 1.7, .8)
    tr.add(sweep_noise(.25, 1500, 4000, .6, .5, 'in'), 2.9, .4).add(sweep_noise(.2, 1500, 4000, .6, .5, 'in'), 3.2, .35)

@rec('khoc', 'Khóc to: "u-wa~a~n" dài + nấc')
def _(tr):
    tr.add(V('u-wa~-a~n', 0.95, vib=.08, breath=.25), 1.25, 1)
    for t in (2.8, 3.05): tr.add(V('hi.', 1.05, breath=.4), t, .5)
    tr.add(V('u~', 0.85, vib=.1), 3.3, .7)

@rec('scared', 'Sợ run: "hi-i~!" rung')
def _(tr):
    tr.add(V('hi-i~!', 1.3, vib=.1, breath=.3), 0.2, .9)

@rec('rain', 'Mưa: tiếng mưa + thở dài "ha~…"')
def _(tr):
    tr.add(rain(2.6, .35), 1.0, .5).add(V('ha~', 0.8, breath=.4), 2.0, .7)

@rec('ngap', 'Ngáp: "fu-a-a~" dài → "mnya"')
def _(tr):
    tr.add(V('fu-a~-a~', 0.95, breath=.35, tempo=.8), 2.55, .9).add(V('mnya.', 0.85), 4.2, .6)

@rec('sleepy', 'Ngủ: ngáy đều + bong bóng vỡ "pop!" → "ha!"')
def _(tr):
    tr.add(V('n~', 0.8, breath=.3), 0.9, .5)
    for t in (1.9, 3.4): tr.add(snore(.6), t, .7)
    tr.add(pop(700, .9), 5.7, .9).add(V('ha!', 1.2), 5.85, .9)

@rec('chong_mat', 'Chóng mặt: vút vút → "u-wa-wa-wa~" + chim kêu')
def _(tr):
    for t in (0.8, 1.3, 1.8): tr.add(swish(.3, t != 1.3, .5), t, .5)
    tr.add(V('u-wa-wa-wa~', 1.0, vib=.12), 3.0, .9).add(tweets(5), 3.2, .4).add(tweets(4), 4.2, .35)

@rec('ngac_nhien', 'Ngạc nhiên: "e?!" → "e~?" → nhiễu nhẹ')
def _(tr):
    tr.add(pop(800, .5), 0.75, .5).add(V('e?', 1.15), 0.8, 1)
    tr.add(V('e~?', 1.0), 4.2, .8).add(glitch(.3, .3), 5.0, .35)

@rec('hat_xi', 'Hắt xì: "a… a…" → "chu!" → sụt sịt')
def _(tr):
    tr.add(V('ha.', 1.1, breath=.4), 0.6, .6).add(V('ha~', 1.2, breath=.4), 0.95, .7)
    tr.add(V('chu!', 1.3, breath=.3), 1.4, 1).add(spray(.4, .5), 1.45, .4)
    tr.add(sweep_noise(.2, 1500, 4000, .6, .5, 'in'), 1.9, .35)

@rec('hat_xi_2', 'Hắt xì to: "ha… ha…" → "ha-ku-shon!" → sụt sịt')
def _(tr):
    tr.add(V('ha.', 1.0, breath=.4), 0.6, .6).add(V('ha~', 1.15, breath=.4), 1.0, .7)
    tr.add(V('ha-ku-shon!', 1.25), 1.75, 1).add(spray(.6, .6), 1.95, .45)
    tr.add(sweep_noise(.3, 1500, 4000, .6, .5, 'in'), 3.0, .4).add(V('mu~', .85), 3.4, .5)

@rec('xi_khoi', 'Phì khói từ mũi: "fun!" + xì hơi mạnh')
def _(tr):
    tr.add(V('fun!', 0.85, rough=.3), 0.2, .8).add(sweep_noise(1.0, 3500, 900, .9, .7, 'hit'), 0.3, .7)

@rec('xi_lua', 'Phì nước mũi: "hmph!" + phụt')
def _(tr):
    tr.add(V('fun!', 0.9, rough=.25), 0.15, .8).add(spray(.9, .7), 0.45, .6).add(sweep_noise(.5, 4000, 1500, .6, .5, 'hit'), 1.35, .4)

# ---------------------------- GIAN / AC ----------------------------
@rec('angry', 'Giận bốc lửa: "mu…" → lửa phụt → "fun!"')
def _(tr):
    tr.add(V('mu~', 0.85, rough=.3), 0.35, .8).add(sweep_noise(1.2, 400, 2500, .9, .7, 'in'), 0.65, .55)
    tr.add(impact(.6), 0.7, .45).add(V('mo-u!', 0.95, rough=.35), 1.1, 1).add(V('fun!', 0.8, rough=.4), 1.9, .8)

@rec('angry2', 'Bực mình: "e?" → "mu-u…" → gân nổi "MO-U!"')
def _(tr):
    tr.add(sweep_noise(.4, 1000, 3000, .8, .4), 0.3, .4).add(V('e?', 1.0), 0.45, .6)
    tr.add(V('mu~', 0.85, rough=.3), 0.8, .7).add(pop(400, .8), 1.85, .7).add(V('mo-u!', 1.0, rough=.4), 1.9, 1)

@rec('angry3', 'Hào quang lửa xanh: lửa cuộn + gầm "gu-ru-ru"')
def _(tr):
    tr.add(sweep_noise(2.6, 300, 1500, 1.0, .6, 'bell'), 0.45, .6)
    tr.add(V('gu-ru-ru~', 0.4, rough=.8, breath=.2), 0.9, .8).add(impact(.5), 0.45, .4)

@rec('gian_du', 'Giận dữ: "mu…" → "MU-U!" (to hơn)')
def _(tr):
    tr.add(V('mu~', 0.85, rough=.3), 0.25, .7).add(impact(.7), 1.15, .5).add(V('mu-u!', 1.0, rough=.45), 1.2, 1)

@rec('devil', 'Ác quỷ lửa xanh: lửa + cười "fu-fu-fu" trầm')
def _(tr):
    tr.add(sweep_noise(.8, 300, 1500, 1, .5), 0.15, .5).add(laugh(3, 330, 'fu', .16, desc=.0), 0.3, .8)
    tr.add(laugh(4, 300, 'ha', .13), 1.1, .9).add(sweep_noise(.5, 3000, 500, .8, .5), 1.85, .5)

@rec('devil_2', 'Cười gian đỏ: "ku-ku-ku" trầm + rền')
def _(tr):
    tr.add(impact(.6), 0.45, .5).add(sweep_noise(2.0, 200, 600, 1.0, .5, 'bell'), 0.5, .45)
    tr.add(laugh(5, 280, 'ku', .15, desc=.0), 0.8, .9).add(laugh(3, 300, 'ha', .14), 1.9, .8)

@rec('devil_eyes', 'Mắt đỏ trong bóng tối: ù rền dâng + "fu-fu…"')
def _(tr):
    tr.add(power_up(.6, .35), 0.4, .5).add(sweep_noise(3.0, 150, 500, 1.0, .5, 'bell'), 0.5, .5)
    tr.add(laugh(3, 250, 'fu', .18, desc=0), 1.6, .8)

@rec('glitch', 'Lỗi hệ thống: nhiễu số + "he-he-he" méo')
def _(tr):
    tr.add(glitch(.4, .5), 0.55, .5).add(laugh(4, 380, 'he', .14, desc=0), 0.9, .8).add(glitch(.6, .4), 1.6, .4)
    tr.add(glitch(.3, .5), 2.7, .45)

@rec('gam_khong_lo', 'Quái vật khổng lồ: trống "dun-dun" → gầm lớn')
def _(tr):
    for t in (1.0, 1.6, 2.6, 3.2, 4.2): tr.add(thump(120, 1, .5), t, .8)
    tr.add(sweep_noise(1.0, 200, 1200, .8, .5, 'in'), 4.2, .5)
    tr.add(V('o~-a~', 0.2, rough=.9, breath=.4, tempo=.7), 5.0, 1)

@rec('chem_kiem', 'Bị dán miệng: "mm! mmm!" → băng bung "pop" → "a~"')
def _(tr):
    tr.add(V('m.', 1.1), 0.6, .7).add(V('m-m!', 1.2), 1.1, .8).add(V('m~?', 1.05), 1.9, .7)
    tr.add(pop(500, .7), 2.85, .7).add(sweep_noise(.4, 2000, 500, .6, .5), 2.9, .4).add(V('a~!', 1.15), 3.35, .9)

@rec('yakura', 'Đại ca kính đen: "fu…" → "o-i!" trầm → kính rơi')
def _(tr):
    tr.add(swish(.25, True, .5), 0.45, .5).add(V('fu~', 0.65, breath=.4), 0.9, .7)
    tr.add(V('o-i!', 0.6, rough=.3), 1.6, 1).add(swish(.3, False, .5), 2.8, .5).add(click(.7, 3000), 3.15, .7).add(click(.5, 2500), 3.25, .5)

@rec('samurai', 'Samurai: rút kiếm "shing" → "ha!" → chém vụt + loé')
def _(tr):
    tr.add(shing(.6, 1.0), 0.45, .6).add(V('ha!', 0.95, rough=.2), 1.0, 1)
    tr.add(swish(.2, True, .8), 2.75, .8).add(impact(.7), 2.9, .6).add(shing(.4, .6), 2.95, .4)

# ---------------------------- CHU / LOGO ----------------------------
@rec('viet_chu', 'Viết chữ もち! bằng cọ: nét cọ vụt vụt → "mo-chi!" + dập')
def _(tr):
    for t in (0.7, 1.1, 1.5, 1.9, 2.4, 2.8): tr.add(sweep_noise(.25, 600, 2200, .8, .45), t, .5)
    tr.add(V('mo-chi!', 1.15), 3.3, 1).add(impact(.7), 4.05, .6)

@rec('yatta', 'Chữ YATTA! bật lên: dập + "ya-tta!"')
def _(tr):
    tr.add(swish(.25, True, .5), 0.5, .5).add(impact(.8), 1.05, .6).add(V('ya-tta!', 1.2), 1.1, 1)
    tr.add(chime(1568, 1, .5), 1.7, .3)

@rec('mochi', 'Biển neon MOCHI: rè neon + chập chờn + "mo-chi~♪"')
def _(tr):
    for t in (0.9, 1.1, 1.7): tr.add(zap(.08, .4), t, .5)
    tr.add(neon_hum(4.8, .3), 1.8, .4).add(V('mo-chi~', 1.15), 2.0, .9).add(zap(.06, .3), 4.4, .4)

@rec('mochidoo', 'Nháy mắt → băng rôn HAPPY trượt vào + dập → "ha-ppi~!" → "e-he-he"')
def _(tr):
    tr.add(pop(1000, .5), 0.65, .5).add(swish(.35, True, .6), 1.25, .6).add(impact(.7), 1.6, .55)
    tr.add(V('ha-ppi~!', 1.15), 1.8, .9).add(laugh(3, 640, 'he', .13, desc=.02), 3.7, .8)

@rec('noname', 'Hộp quà bật mở: "ja-n!" + hợp âm → vụt đi')
def _(tr):
    tr.add(bloop(300, 900, .2, .5), 0.55, .6).add(synth_pad_chord([67, 71, 74, 79], .9), 0.7, .5)
    tr.add(V('ja-n!', 1.2), 0.8, .8).add(sweep_noise(.5, 800, 5000, .8, .6), 3.5, .6)

# ---------------------------- XE / JDM ----------------------------
@rec('speed', 'Đồng hồ tốc độ: máy nổ rú ga → "ya-hoo!" → hạ ga')
def _(tr):
    tr.add(engine(6.0, [(0, 900), (.15, 1200), (.55, 7200), (.62, 4500), (.75, 7000), (1, 1500)], .7), 1.5, .7)
    tr.add(V('ya-hu~!', 1.2), 5.2, .9)

@rec('speed_ex', 'Đồng hồ tốc độ (bản mạnh): rú ga 2 lần + vào số + "i-ku-zo!"')
def _(tr):
    tr.add(engine(6.2, [(0, 900), (.12, 1300), (.45, 7500), (.5, 4800), (.7, 7800), (1, 1400)], .75), 1.5, .75)
    tr.add(click(.6, 1500), 4.3, .5).add(V('i-ku-zo!', 1.1), 4.4, .9).add(blowoff(.5), 6.3, .4)

@rec('toc_do', 'Tốc độ: rú ga → đỉnh → hạ → "ye~i!"')
def _(tr):
    tr.add(engine(5.5, [(0, 900), (.2, 2000), (.45, 7000), (.6, 7600), (.85, 2500), (1, 1000)], .7), 1.2, .7)
    tr.add(V('ye-i!', 1.2), 7.5, .9)

@rec('turbo', 'Turbo: nheo mắt → tuabin rít lên → xả "pshh-tu-tu" → "o~!"')
def _(tr):
    tr.add(V('n~', 0.85), 1.6, .5).add(engine(2.2, [(0, 1500), (1, 6000)], .45), 2.2, .5)
    tr.add(turbo_spool(1.9, .45), 2.3, .6).add(blowoff(.8), 4.2, .8).add(V('o~!', 1.15), 4.8, .8)

@rec('wheels', 'Bánh xe quay: vút quay + rít lốp nhẹ + "bu-n!"')
def _(tr):
    tr.add(sweep_noise(3.2, 300, 1800, .5, .5, 'bell'), 0.5, .5)
    tr.add(engine(2.5, [(0, 1200), (.5, 5000), (1, 2500)], .4), 0.8, .4)
    tr.add(V('bu-n!', 1.0), 1.0, .7).add(sweep_noise(.6, 2500, 3500, .2, .4, 'out'), 3.6, .35)

@rec('den_pha', 'Đèn pha nháy: "tách" + luồng sáng "fuon" (×4) + "n~" khi nheo')
def _(tr):
    for t in (1.8, 2.9, 5.8, 9.7, 11.7):
        tr.add(click(.7, 1800), t, .6).add(sweep_noise(.5, 600, 3000, .6, .4, 'hit'), t + .02, .45)
    tr.add(V('n~', 0.9), 7.8, .6).add(V('pa-pa!', 1.15), 3.0, .7)

@rec('den_pha_ex', 'Đèn pha nháy (bản 2): "tách" + luồng sáng + "pa-ka-pa-ka!"')
def _(tr):
    for t in (1.8, 2.9, 5.8, 9.7, 11.7):
        tr.add(click(.7, 2000), t, .6).add(sweep_noise(.5, 600, 3500, .6, .45, 'hit'), t + .02, .45)
    tr.add(V('pa-ka-pa-ka!', 1.15, tempo=1.3), 3.0, .7).add(V('n~', 0.9), 7.8, .6)

@rec('den_giao_thong', 'Đèn giao thông: bíp đỏ → vàng → xanh + "i-ku-zo!"')
def _(tr):
    tr.add(chime(660, .6, .5, .3), 0.6, .5).add(chime(880, .6, .5, .3), 1.85, .5)
    tr.add(chime(1320, .9, .6, .5), 3.05, .6).add(V('i-ku-zo!', 1.15), 3.2, .9)
    tr.add(sweep_noise(.8, 500, 2500, .8, .5, 'in'), 3.3, .5)

@rec('police', 'Cảnh sát: "a!" → còi hú hiện đại')
def _(tr):
    tr.add(V('a!', 1.2), 0.5, .9).add(siren(2.5, .5), 1.05, .55)

@rec('thong_long', 'Vòng treo (tsurikawa) đung đưa: kẽo kẹt + "e-he"')
def _(tr):
    for t in (0.6, 1.8, 2.9): tr.add(creak(.45, 900, .5), t, .5)
    tr.add(swish(.3, True, .35), 1.2, .35).add(laugh(2, 640, 'he', .13), 2.0, .7)

@rec('bee', 'Ong bay quanh: vo ve + "a?" → "kya!" → "fu~" thở phào')
def _(tr):
    tr.add(buzz(5.6, 215, .45), 1.0, .45).add(V('a?', 1.1), 1.1, .8)
    tr.add(V('kya!', 1.35), 4.4, .9).add(V('fu~', 0.85, breath=.4), 6.8, .7)

@rec('bong_ban', 'Chơi Pong: "o?" → tiếng bóng nảy đều → "ya-tta!"')
def _(tr):
    tr.add(V('o?', 1.1), 2.9, .8)
    for i, t in enumerate([4.6, 5.35, 6.1, 6.85, 7.6, 8.35, 9.1]):
        tr.add(pluck(880 if i % 2 == 0 else 660, .25, .6), t, .55)
    tr.add(V('ya-tta!', 1.2), 9.6, .9)

@rec('sung_nuoc', 'Súng nước: "e-i!" → phụt nước → khúc khích')
def _(tr):
    tr.add(V('e-i!', 1.15), 1.0, .8).add(spray(.9, .7), 1.25, .55).add(laugh(3, 700, 'hi', .11), 2.3, .7)

@rec('sung_nuoc_2', 'Bị bắn nước: phụt → "kya!" → nước bắn')
def _(tr):
    tr.add(spray(.5, .7), 1.3, .5).add(V('kya!', 1.3), 1.55, 1).add(sweep_noise(.4, 3000, 1000, .7, .4), 2.0, .4)

@rec('neon', 'Mắt neon: chập chờn bật sáng + rè + "o~"')
def _(tr):
    for t in (0.6, 0.8, 1.1, 1.3): tr.add(zap(.07, .4), t, .5)
    tr.add(neon_hum(2.6, .3), 1.4, .4).add(V('o~', 1.05), 1.9, .7).add(zap(.07, .35), 3.7, .4)

@rec('robot_zero', 'Robot MOCHI ZERO: mở mắt "tách" + khởi động → mắt lóe "keng" → mào dựng (servo) → "i-ku-zo!" + động cơ phản lực → bíp đèn cát-a-pun → cất cánh gầm → lao vút → 2 nhát kiếm "shing" → nổ → bíp hoàn thành → "ya-tta!" → gió hoàng hôn')
def _(tr):
    tr.add(click(.6, 1800), 0.45, .5).add(click(.6, 1500), 0.55, .45).add(power_up(.6, .4), 0.45, .45)
    tr.add(shing(.5, .9), 0.92, .45).add(servo(.45, True, .45), 1.6, .5)
    tr.add(sweep_noise(1.3, 300, 900, .8, .35, 'bell'), 2.2, .35).add(V('i-ku-zo!', 1.05), 2.3, 1)
    tr.add(pluck(660, .3, .6), 3.6, .55).add(pluck(660, .3, .6), 3.85, .55).add(pluck(1320, .6, .6), 4.1, .6)
    tr.add(sweep_noise(.9, 300, 2500, 1.0, .7, 'hit'), 4.1, .6).add(thump(120, .9, .4), 4.1, .6)
    tr.add(sweep_noise(.5, 800, 4000, .8, .6, 'bell'), 4.5, .55).add(sweep_noise(.4, 2600, 3300, .2, .4, 'bell'), 4.6, .3)
    for t in (5.0, 5.25): tr.add(swish(.16, True, .7), t - .05, .6).add(shing(.45, .5), t, .45).add(thump(160, .6, .2), t, .4)
    tr.add(explosion(.75), 5.4, .6).add(pluck(1760, .25, .5), 7.0, .45).add(pluck(2093, .3, .5), 7.12, .45)
    tr.add(V('ya-tta!', 1.2), 9.2, .9).add(chime(1568, 1, .5), 9.6, .3).add(sweep_noise(2.6, 400, 1200, .8, .3, 'bell'), 10.7, .35).add(shing(.3, .7), 11.15, .3)

# ---------------------------- BO GUNDAM MOI ----------------------------
@rec('gd_khoi_dong', 'ZERO khởi động: quét → gõ HUD → mắt bật → "ki-do!"')
def _(tr):
    tr.add(power_up(.8, .5), 0.0, .5)
    for k in range(11): tr.add(click(.35, 2600), 0.96 + k * .06, .45)
    tr.add(sweep_noise(.4, 800, 3000, .5, .4, 'in'), 1.5, .35)
    for t in (1.86, 1.98, 2.1): tr.add(zap(.05, .35), t, .4)
    tr.add(chime(1568, 1, .6), 2.22, .45).add(V('ki-do!', 1.1), 2.35, .9)

@rec('gd_khoa_muc_tieu', 'Khoá mục tiêu: servo → bíp dò nhanh dần → "lo-kku!"')
def _(tr):
    tr.add(servo(.55, True, .5), 0.24, .5)
    for t in (0.84, 1.08, 1.28, 1.42, 1.52, 1.58): tr.add(pluck(1760, .12, .5), t, .45)
    tr.add(chime(2093, .6, .6, .6), 1.62, .5).add(V('ro-kku!', 1.0), 1.7, .9).add(servo(.5, False, .4), 2.1, .4)

@rec('gd_noi_gian', 'ZERO nổi giận: gầm tăng lực → còi cảnh báo → "gu-ru-ru"')
def _(tr):
    tr.add(power_up(.5, .5), 0.18, .5).add(V('gu-ru-ru~', 0.5, rough=.8), 0.7, .85)
    tr.add(sweep_noise(1.3, 200, 600, 1.0, .5, 'bell'), 0.66, .5)
    for t in (0.66, 1.02, 1.38, 1.74): tr.add(chime(1046, .3, .5, .2), t, .3)
    tr.add(power_down(.6, .4), 1.98, .4)

@rec('gd_vui', 'ZERO vui: "ya-tta!" + mào kiếm "shing" + lấp lánh')
def _(tr):
    tr.add(V('ya-tta!', 1.2), 0.24, 1).add(shing(.45, .8), 0.55, .45).add(sparkles(1.3, 8), 0.8, .45)
    tr.add(laugh(3, 720, 'ha', .1), 1.2, .6)

@rec('gd_qua_nhiet', 'Quá nhiệt: "a-tsu-i~!" + xì hơi từng đợt + báo động')
def _(tr):
    tr.add(siren(1.4, .3, 900, 1100, 3), 0.4, .3).add(V('a-tsu-i~!', 1.1, vib=.06), 0.5, .9)
    for t in (0.6, 0.96, 1.32, 1.68): tr.add(sweep_noise(.35, 5000, 2000, .8, .55, 'hit'), t, .5)
    tr.add(V('fu~', 0.9, breath=.5), 2.0, .6)

@rec('gd_het_nang_luong', 'Hết năng lượng: "fu-ni-ya~" tắt dần → sét → sạc → "fu-kka-tsu!"')
def _(tr):
    tr.add(V('fu-ni-ya~', 0.85, tempo=.8, vib=.05), 0.3, .8).add(power_down(1.5, .4), 0.5, .45)
    for t in (1.62, 1.74, 1.86): tr.add(pluck(660, .1, .4), t, .4)
    tr.add(zap(.2, .5), 1.98, .55).add(power_up(.9, .45), 2.2, .5).add(V('fu-kka-tsu!', 1.15), 2.9, .9)

@rec('gd_quet_radar', 'Quét radar: visor mở → sonar "ping" mỗi lượt → "n?"')
def _(tr):
    tr.add(servo(.3, True, .35), 0.18, .4)
    for t in (0.54, 1.2, 1.86, 2.52): tr.add(chime(1480, 1.0, .5, .25), t, .45)
    tr.add(V('n?', 1.0), 3.2, .7).add(servo(.3, False, .35), 3.2, .35)

@rec('gd_trung_dan', 'Trúng đòn: nổ + "gya!" → nhiễu → "da-i-jo-bu!"')
def _(tr):
    tr.add(explosion(.8, .8), 0.24, .7).add(V('gya!', 1.3, rough=.3), 0.3, 1)
    tr.add(glitch(.8, .4), 0.45, .4).add(power_up(.3, .3), 1.44, .35).add(V('da-i-jo-bu!', 1.1), 1.75, .85)

@rec('gd_san_sang', 'ZERO sẵn sàng: mào kiếm "shing" → nháy mắt → "o-ke~!" + hợp âm')
def _(tr):
    tr.add(shing(.5, 1.0), 0.18, .5).add(pop(1000, .5), 0.54, .45).add(sparkles(.6, 4), 0.7, .4)
    tr.add(V('o-ke~!', 1.2), 0.9, 1).add(synth_pad_chord([67, 71, 74, 79], .9), 1.05, .4)

# ---------------------------- TRANG THAI PET (STT 84-95) ----------------------------
@rec('vuot_ve', 'Được vuốt: tiếng gừ gừ "nn~" + "e-he~" + chuông nhỏ')
def _(tr):
    tr.add(V('n~', 0.5, rough=.6, breath=.3, tempo=.7), 0.3, .6).add(V('n~', 0.55, rough=.6, breath=.3, tempo=.7), 1.3, .55)
    tr.add(V('e-he~', 1.1), 2.0, .8).add(chime(1760, .8, .5, .4), 0.5, .3)

@rec('giat_minh', 'Giật mình: "pop" + "hya!" + boing')
def _(tr):
    tr.add(pop(700, .7), 0.08, .6).add(V('hya!', 1.35), 0.12, 1).add(boing(500, .45, .5), 0.5, .4)

@rec('giu_lau', 'Bị bóp mặt: "mu-gyu~" kéo dài → bật ra "pwa!" + boing')
def _(tr):
    tr.add(V('mu-gyu~', 1.0, tempo=.6, vib=.06), 0.25, .9).add(pop(500, .7), 2.28, .6).add(V('pwa!', 1.2), 2.3, 1).add(boing(420, .5, .5), 2.35, .45)

@rec('cam_sac', 'Cắm sạc: "tách" cắm dây → tia điện → "wa-a~!" → âm năng lượng dâng lên')
def _(tr):
    tr.add(click(.7, 1500), 0.85, .6).add(zap(.15, .5), 0.95, .5).add(V('wa-a~!', 1.15), 1.0, .9)
    tr.add(melody([72, 76, 79, 84], .22, 'chime', .5), 1.7, .4).add(power_up(1.2, .3), 1.6, .3)

@rec('sac_day', 'Sạc đầy: fanfare ngắn + "ma-n-ta-n!" + lấp lánh')
def _(tr):
    tr.add(melody([72, 76, 79, 84], .1, 'pluck', .6), 0.1, .55).add(synth_pad_chord([60, 64, 67, 72], 1.0), 0.45, .4)
    tr.add(V('ma-n-ta-n!', 1.2), 0.55, 1).add(sparkles(1.4, 8), 0.9, .45)

@rec('pin_yeu', 'Pin yếu: bíp cảnh báo trầm + tắt dần + "o-na-ka su-i-ta~" mệt mỏi')
def _(tr):
    for t in (0.2, 0.5, 0.8): tr.add(pluck(440, .2, .5), t, .45)
    tr.add(power_down(1.4, .35), 0.9, .35).add(V('o-na-ka su-i-ta~', 0.85, vib=.06, tempo=.8), 1.5, .85)

@rec('ket_noi', 'Kết nối: 3 tiếng "ping" đi lên → "mi-tsu-ke-ta!" + chuông')
def _(tr):
    for i, t in enumerate((0.1, 0.35, 0.6)): tr.add(pluck(880 * (1.26 ** i), .3, .55), t, .5)
    tr.add(V('mi-tsu-ke-ta!', 1.15), 1.2, 1).add(chime(1568, 1, .5), 1.35, .35)

@rec('mat_ket_noi', 'Mất kết nối: 3 tiếng bíp đi xuống → "a-re?" → "do-ko~?"')
def _(tr):
    for i, t in enumerate((0.1, 0.35, 0.6)): tr.add(pluck(880 / (1.26 ** i), .3, .55), t, .5)
    tr.add(V('a-re?', 1.0), 1.4, .9).add(V('do-ko~?', 0.95), 2.1, .85)

@rec('buon_chan', 'Buồn chán: "n~…" → ngân nga nhỏ → thở dài "ha~"')
def _(tr):
    tr.add(V('n~', 0.85, breath=.2), 0.6, .6).add(V('n-n-n~', 0.9, pitch_list=[P * .9, P, P * .85], breath=.2), 1.6, .45)
    tr.add(V('ha~', 0.8, breath=.5), 3.3, .75)

@rec('buoi_sang', 'Buổi sáng: chim hót → ngáp "fu-a~" → "o-ha-yo~!" + chuông')
def _(tr):
    tr.add(tweets(4), 0.3, .4).add(tweets(3), 1.0, .35).add(V('fu-a~', 0.95, breath=.35), 2.2, .8)
    tr.add(V('o-ha-yo~!', 1.2), 2.9, 1).add(chime(1568, 1, .5), 3.0, .35)

@rec('buoi_toi', 'Buổi tối: ru ngủ nhẹ → ngáp → "o-ya-su-mi~"')
def _(tr):
    tr.add(melody([79, 76, 72, 76, 79, 84, 79], .45, 'chime', .4), 0.2, .35).add(V('fu-a~', 0.9, breath=.4), 1.4, .6)
    tr.add(V('o-ya-su-mi~', 0.95, tempo=.8), 3.4, .85)

@rec('tat_may', 'Tắt máy: "ba-i ba-i~!" → tắt màn hình kiểu TV cũ')
def _(tr):
    tr.add(V('ba-i ba-i~!', 1.15), 0.2, 1).add(zap(.1, .4), 1.9, .45).add(power_down(.9, .45), 1.95, .5)
