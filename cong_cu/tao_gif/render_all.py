"""Tao lai GIF kieu moi.
  python render_all.py            -> tao ca 74 GIF (moi_74) + 12 GIF trang thai (trang_thai_12)
  python render_all.py smile cuoi -> chi tao vai GIF
Sua noi dung trong specs.py (kich ban), fxlib.py (hieu ung), facekit.py (mat/mieng)."""
import sys, os, time
from multiprocessing import Pool
import specs
from facekit import render_gif
OUT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1] in specs.SPEC else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "moi_74")
os.makedirs(OUT, exist_ok=True)
def job(name):
    t = time.time()
    o = os.path.join(os.path.dirname(os.path.abspath(OUT)), specs.SPEC[name]['folder']) if specs.SPEC[name].get('folder') else OUT
    os.makedirs(o, exist_ok=True)
    render_gif(specs.SPEC[name], os.path.join(o, name + '.gif'), seed=hash(name) % 1000)
    return name, round(time.time() - t, 1), os.path.getsize(os.path.join(o, name + '.gif')) // 1024
if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a in specs.SPEC] or list(specs.SPEC)
    with Pool(min(8, os.cpu_count())) as p:
        for r in p.imap_unordered(job, names): print(*r, flush=True)
