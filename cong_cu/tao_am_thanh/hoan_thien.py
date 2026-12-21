# -*- coding: utf-8 -*-
"""
HOÀN THIỆN ÂM LƯỢNG trước khi xuất mp3 (dùng chung cho build.py và tao_tieng_phu.py).

Loa 8Ω nhỏ + DFPlayer: tiếng ngắn, thưa thì nghe "nhỏ" dù đỉnh đã gần tối đa. Bước này:
  1. nén nhẹ (đưa phần nhỏ lên gần phần to),
  2. đẩy độ to cảm nhận về mục tiêu (mặc định -11.5 LUFS, to hơn bộ cũ ~4 dB),
     giữ lại 40% chênh lệch tự nhiên giữa các GIF (GIF ngủ vẫn nhẹ hơn GIF giận),
  3. giới hạn đỉnh để không vỡ tiếng.
Đổi mục tiêu: biến môi trường MOCHI_LUFS (vd -10 = to hơn nữa, -14 = nhỏ hơn). MOCHI_LUFS=0 -> tắt bước này.
"""
import os, subprocess

MUC = float(os.environ.get('MOCHI_LUFS', '-11.5'))
GOC = -16.0      # độ to trung bình của bản ghép trước bước này
GIU = 0.4        # giữ 40% chênh lệch giữa các GIF


def _lufs(path, af=''):
    o = subprocess.run(['ffmpeg', '-i', path, '-af', (af + ',' if af else '') + 'apad=pad_dur=1,ebur128', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    v = [l for l in o.splitlines() if '    I:' in l]
    return float(v[-1].split()[1]) if v else GOC


NEN = 'acompressor=threshold=-26dB:ratio=3.2:attack=4:release=90:knee=6'


def xuat(wav, dsts, bitrate='128k'):
    """wav -> các file mp3 trong dsts (đã hoàn thiện âm lượng)."""
    if MUC == 0:
        af = 'anull'
    else:
        goc = _lufs(wav)
        sau_nen = _lufs(wav, NEN)
        muc = MUC + GIU * (goc - GOC)
        g = max(-6.0, min(18.0, muc - sau_nen))
        af = f'{NEN},volume={g:.2f}dB,alimiter=limit=0.79:attack=2:release=40:level=false'
    for dst in dsts:
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', wav, '-af', af, '-ac', '1', '-ar', '44100',
                        '-b:a', bitrate, dst], check=True)
