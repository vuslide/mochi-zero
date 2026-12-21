# -*- coding: utf-8 -*-
"""
TỐI ƯU 11 tiếng Gemini (giọng Leda) trước khi ghép vào bộ 102 file.

Bản A (gốc đã chỉnh gọn):
  - Rút khoảng lặng BÊN TRONG tiếng (không tăng tốc giọng): khe > 80 ms co lại còn ~80 ms + 25% phần dư (tối đa 0,2 s).
  - Cân âm sắc cho loa 8Ω nhỏ: cắt trầm < 200 Hz, dịu âm "s/ch" trên 6 kHz, nâng nhẹ dải 2,5 kHz.
  - 4 biến thể nhỏ (bản 1 = gốc; 2: +0,5 cung, nhanh 3%; 3: -0,5 cung, chậm 2%; 4: +0,3 cung) — giữ âm sắc.
Bản B (gốc + chất Mochi nhẹ): như A, thêm cao 1,5 cung (giữ âm sắc gốc) + chút "máy" nhẹ (điều chế vòng 10%).

Đầu vào : giong_gemini/nguon/g_t_<câu>.wav (5 câu tiếng Nhật, tách từ Google AI Studio, giọng Leda)
Đầu ra  : giong_gemini/t_<câu> (1..4).mp3   (v_<tên> (1..4).mp3, t_<câu> (1..4).mp3)
Chạy    : python toi_uu_gemini.py   (chỉ cần khi muốn làm lại giọng Gemini; build.py tự dùng thư mục giong_gemini/)
Cần: numpy, scipy, ffmpeg (có rubberband). Mã: MIT.
"""
import os, glob, subprocess, tempfile
import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'giong_gemini', 'nguon')
DST = HERE
SR = 16000
BIEN_THE = {1: (0.0, 1.00), 2: (0.5, 1.03), 3: (-0.5, 0.98), 4: (0.3, 1.00)}   # (bán cung, tốc độ)


def rut_khe(x, sr=SR, nguong_db=-35, giu=0.08, ti_le=0.25, toi_da=0.2):
    """Co các khoảng lặng bên trong tiếng, nối mượt (crossfade 10 ms)."""
    w = int(0.01 * sr); e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same')) + 1e-12
    lang = 20 * np.log10(e / e.max()) < nguong_db
    on = np.where(~lang)[0]
    if not len(on): return x
    a0, a1 = on[0], on[-1]
    out = [x[:a0]]; i = a0; seg_start = a0
    while i < a1:
        if lang[i]:
            j = i
            while j < a1 and lang[j]: j += 1
            dai = (j - i) / sr
            if dai > giu:
                moi = min(toi_da, giu + ti_le * (dai - giu))
                out.append(x[seg_start:i]); keep = int(moi * sr)
                gap = x[i:i + keep].copy(); out.append(gap); seg_start = j
            i = j
        else:
            i += 1
    out.append(x[seg_start:])
    y = out[0]
    cf = int(0.01 * sr)
    for p in out[1:]:
        if len(y) > cf and len(p) > cf:
            r = np.linspace(0, 1, cf); y = np.concatenate([y[:-cf], y[-cf:] * (1 - r) + p[:cf] * r, p[cf:]])
        else:
            y = np.concatenate([y, p])
    return y


def ff(inp, out, af):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', inp, '-af', af, out], check=True)


def main():
    tmp = tempfile.mkdtemp()
    for ban in 'B':
        os.makedirs(os.path.join(DST, 'giong_gemini'), exist_ok=True)
    for w in sorted(glob.glob(os.path.join(SRC, 'g_*.wav'))):
        ten = os.path.basename(w)[2:-4]; key = ten if ten.startswith('t_') else 'v_' + ten
        sr, x = wavfile.read(w); x = x.astype(np.float64) / 32768
        y = rut_khe(x)
        y = np.concatenate([np.zeros(800), y[np.argmax(np.abs(y) > 1e-4):len(y) - np.argmax(np.abs(y[::-1]) > 1e-4)], np.zeros(800)])
        g = os.path.join(tmp, 'gon.wav'); wavfile.write(g, SR, (np.clip(y, -1, 1) * 32767).astype(np.int16))
        eq = 'highpass=f=200:poles=2,equalizer=f=7500:t=o:w=1.5:g=-3,equalizer=f=2500:t=o:w=1.2:g=2'
        for ban in 'B':                    # bản A (không chất Mochi) đã thử và không chọn
            for k, (cung, toc) in BIEN_THE.items():
                c = cung + (1.5 if ban == 'B' else 0)
                af = f'aresample=44100,rubberband=pitch={2 ** (c / 12):.5f}:tempo={toc}:formant=preserved,{eq}'
                if ban == 'B':
                    af += ",aeval='val(0)*(0.9+0.1*sin(2*PI*60*t))':c=same"
                af += ',alimiter=limit=0.9:level=false'
                ff(g, os.path.join(DST, 'giong_gemini', f'{key} ({k}).mp3'), af)
        print(f'{key:20s} {len(x) / SR:.2f}s -> {len(y) / SR:.2f}s (rút khe)')


if __name__ == '__main__':
    main()
