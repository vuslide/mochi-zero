"""Xuat bo GIF don sac 128x64 (OLED SSD1306) tu cung kich ban specs.py.
  python render_mono.py                -> ca 95 GIF vao 02_GIF/don_sac_128x64
  python render_mono.py <thu_muc> [ten...]"""
import sys, os, random
from multiprocessing import Pool
import facekit
facekit.MONO = True
import specs
from facekit import render_frame, FRAME_MS
OUT = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] not in specs.SPEC else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'don_sac_128x64')
os.makedirs(OUT, exist_ok=True)
def job(name):
    sp = specs.SPEC[name]; rnd = random.Random(hash(name) % 1000)
    n = int(round(sp['dur'] * 1000 / FRAME_MS))
    fr = [render_frame(sp, i * FRAME_MS / 1000, rnd) for i in range(n)]
    f2, d2 = [fr[0]], [FRAME_MS]
    for f in fr[1:]:
        if f.tobytes() == f2[-1].tobytes(): d2[-1] += FRAME_MS
        else: f2.append(f); d2.append(FRAME_MS)
    p = os.path.join(OUT, name + '.gif')
    f2[0].save(p, save_all=True, append_images=f2[1:], duration=d2, loop=0, optimize=True)
    return name, len(f2), os.path.getsize(p) // 1024
if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a in specs.SPEC] or list(specs.SPEC)
    with Pool(min(8, os.cpu_count())) as p:
        for r in p.imap_unordered(job, names): print(*r, flush=True)
