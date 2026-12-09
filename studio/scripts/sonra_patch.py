"""Zaten render edilmiş bir engine4 videosunun kart alanına, verilen andan sonuna kadar Sonra kapanışını (engine4 'sonra' beat'i) bindirir.
Yeniden seslendirme gerekmez; ses aynen kalır. Kullanım:
  python3 sonra_patch.py IN.mp4 OUT.mp4 T_START [kategori] [PREVIEW=1,2,3 saniye listesi]
Normal üretimde bunu KULLANMA: spec'e doğrudan {"type":"sonra"} beat'i koy. Bu araç yalnız eski videoyu düzeltmek için."""
import sys, os, subprocess, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine4 import Sonra, CX, CY, CW, CH, RAD, W, H, round_mask, eio, clamp

inp, out, t0 = sys.argv[1], sys.argv[2], float(sys.argv[3]); cat = sys.argv[4] if len(sys.argv) > 4 else 'İzle'
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', inp], capture_output=True, text=True).stdout)
fps = 30
b = Sonra({'category': cat, 'more_at': .45, 'save_at': .95, 'cat_at': 1.6, 'final_at': 2.15}, [], t0, dur, 0)
mask = np.asarray(round_mask(CW, CH, RAD))
PV = os.environ.get('PREVIEW')
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', inp, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
if not PV:
    enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', inp,
                            '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'copy',
                            '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
pv = [float(x) for x in PV.split(',')] if PV else []
fi = 0
while True:
    raw = dec.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    t = fi / fps; fi += 1
    if t >= t0:
        im = Image.frombytes('RGB', (W, H), raw).convert('RGBA')
        C = b.render(t).copy(); a = eio(clamp((t - t0) / .25))
        C.putalpha(Image.fromarray((np.minimum(np.asarray(C.getchannel('A')), mask) * a).astype(np.uint8)))
        im.alpha_composite(C, (CX, CY)); raw = im.convert('RGB').tobytes()
    if PV:
        if any(abs(t - p) < .5 / fps for p in pv): Image.frombytes('RGB', (W, H), raw).save(f'{out}_{t:05.2f}.png')
        continue
    enc.stdin.write(raw)
dec.wait()
if not PV: enc.stdin.close(); enc.wait(); print('done', out)
