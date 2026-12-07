"""tugpiksel Instagram/TikTok COVER template (same look on every post -> tidy profile grid).
usage:
  python3 cover.py cover.json out.png            # make the cover image (1080x1920)
  python3 cover.py --embed in.mp4 cover.png out.mp4   # put the cover as the first 0.1 s of the video
Then in Buffer: video.metadata.thumbnailOffset = 33 (Instagram + TikTok pick that frame as the cover).

cover.json:
{
  "tag": "YAPAY ZEKÂ",                       # category chip (short, upper case): YAPAY ZEKÂ / WINDOWS / iPHONE / SİTE / GITHUB / ANDROID / LİSTE
  "lines": [["Program kurmana", null], ["gerek bırakmayan", null], ["5 site", "hl"]],   # 2-4 short lines, max 1-2 "hl"
  "number": "5",                             # optional big pixel badge for list videos
  "image": "work/shots/1.png",               # optional REAL screenshot of the tool (from shots.py); shown in a browser frame
  "url": "squoosh.app",                      # optional text in that browser bar
  "pose": "point",                           # avatar pose: point | thumbs | shrug | wave | fists
  "keys": ["Win", "V"],                      # optional keycaps (shortcut videos) when there is no screenshot
  "items": ["Konuşmacılara ayırır", "Toplantı notu", "SRT altyazı"],   # optional white list card (2-5 short items) when there is no screenshot
  "kind": "normal" | "liste"                 # liste = etkileşim videosu: adds "Yoruma LİSTE yaz" strip
}
Use ONE visual: image (preferred, real screenshot) > keys > items. With no visual the headline is set bigger.
Safe zone: everything important is inside the centre 1080x1350 (profile grid crops 3:4 / 4:5 from the middle).
"""
import sys, os, json, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.environ.get('STUDIO', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine2 import F, M, BLACK, HEAVY, BOLD, SEMI, MED, RB, RB_D, RB_L, INK, INK2, WHITE, BG, pxbox, tw, wrap, pix_orn

W, H = 1080, 1920
SAFE_T, SAFE_B = (H - 1350) // 2, (H + 1350) // 2   # 285 .. 1635

def rp(p, base):
    if os.path.isabs(p): return p
    for c in (os.path.join(base, p), os.path.join(ROOT, p), p):
        if os.path.exists(c): return c
    return p

def make(spec, out, base='.'):
    im = Image.new('RGB', (W, H), RB); d = ImageDraw.Draw(im)
    # background: royal blue + subtle pixel grid + big pixel squares
    for x in range(0, W, 54): d.line((x, 0, x, H), fill=(44, 82, 236), width=2)
    for y in range(0, H, 54): d.line((0, y, W, y), fill=(44, 82, 236), width=2)
    for (x, y, s) in ((60, 140, 28), (970, 210, 20), (90, 1720, 22), (940, 1790, 30), (1000, 980, 16), (40, 1000, 14)):
        d.rectangle((x, y, x + s, y + s), fill=(80, 112, 245))
    # top: brand + tag
    fb = F(HEAVY, 40); y0 = SAFE_T + 20
    pxbox(d, (70, y0, 70 + tw('@tugpiksel', fb) + 48, y0 + 70), fill=WHITE, step=7); d.text((94, y0 + 10), '@tugpiksel', font=fb, fill=RB)
    if spec.get('tag'):
        ft = M(34); t = spec['tag']; w = tw(t, ft) + 44
        pxbox(d, (W - 70 - w, y0 + 4, W - 70, y0 + 66), fill=INK2, step=7); d.text((W - 70 - w + 22, y0 + 14), t, font=ft, fill=WHITE)
    # headline
    lines = spec['lines']; has_num = bool(spec.get('number'))
    visual = spec.get('image') or spec.get('keys') or spec.get('items')
    size = 112 if visual else 140; maxw = 600 if has_num else 940
    f = F(BLACK, size)
    while max(tw(x[0], f) + (40 if x[1] else 0) for x in lines) > maxw and size > 60: size -= 4; f = F(BLACK, size)
    lh = int(size * 1.2); y = y0 + 150
    for txt, kind in lines:
        w = tw(txt, f); x = 70
        if kind == 'hl':
            pxbox(d, (x - 16, y + 4, x + w + 24, y + lh - 2), fill=WHITE, step=10)
            d.text((x + 4, y + (lh - size * 1.2) / 2 + 4), txt, font=f, fill=RB)
        else:
            d.text((x, y + (lh - size * 1.2) / 2 + 4), txt, font=f, fill=WHITE)
        y += lh
    # number badge (list videos)
    if has_num:
        n = str(spec['number']); fn = F(BLACK, 190); bw = max(230, tw(n, fn) + 80)
        bx, by = W - 70 - bw, y0 + 120
        pxbox(d, (bx + 12, by + 12, bx + bw + 12, by + 250), fill=RB_D, step=14)
        pxbox(d, (bx, by, bx + bw, by + 238), fill=WHITE, step=14)
        d.text((bx + (bw - tw(n, fn)) / 2, by - 4), n, font=fn, fill=RB)
    # visual: real screenshot in a browser frame (or a plain white card)
    vy = max(y + 40, y0 + 470); vh = min(470, SAFE_B - 150 - vy)
    if spec.get('image') and vh > 200:
        src = Image.open(rp(spec['image'], base)).convert('RGB')
        bw = 760; bx = 70
        sh = Image.new('RGBA', (bw + 120, vh + 200), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((60, 60, 60 + bw, 60 + vh + 70), 26, fill=(10, 20, 80, 110))
        im.paste(sh.filter(ImageFilter.GaussianBlur(24)), (bx - 60, vy - 44), sh.filter(ImageFilter.GaussianBlur(24)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((bx, vy, bx + bw, vy + vh + 70), 26, fill=(240, 242, 248))
        for i, c in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))): d.ellipse((bx + 26 + i * 30, vy + 26, bx + 42 + i * 30, vy + 42), fill=c)
        d.rounded_rectangle((bx + 130, vy + 14, bx + bw - 24, vy + 54), 20, fill=WHITE)
        if spec.get('url'): d.text((bx + 152, vy + 18), spec['url'], font=M(26, 'Medium'), fill=INK)
        r = max(bw / src.size[0], vh / src.size[1]); s2 = src.resize((int(src.size[0] * r) + 1, int(src.size[1] * r) + 1), Image.LANCZOS)
        cx = (s2.size[0] - bw) // 2; crop = s2.crop((cx, 0, cx + bw, vh))
        m = Image.new('L', (bw, vh), 0); ImageDraw.Draw(m).rounded_rectangle((0, -30, bw - 1, vh - 1), 26, fill=255)
        im.paste(crop, (bx, vy + 70), m); d = ImageDraw.Draw(im)
    elif spec.get('keys') and vh > 200:
        ks = spec['keys']; sc = 1.0
        for _ in range(12):   # keep the keys row inside 640 px (left of the avatar)
            fk = F(BOLD, int(74 * sc)); fp = F(BLACK, int(90 * sc))
            tot = sum(max(200 * sc, tw(k, fk) + 90 * sc) for k in ks) + (len(ks) - 1) * (44 * sc + tw('+', fp))
            if tot <= 640: break
            sc *= .92
        x = 70; ky = vy + 40; kh = 200 * sc
        for i, k in enumerate(ks):
            w = max(200 * sc, tw(k, fk) + 90 * sc)
            d.rounded_rectangle((x, ky + 22 * sc, x + w, ky + kh + 22 * sc), int(30 * sc), fill=RB_D)
            d.rounded_rectangle((x, ky, x + w, ky + kh), int(30 * sc), fill=WHITE)
            d.text((x + (w - tw(k, fk)) / 2, ky + 52 * sc), k, font=fk, fill=INK); x += w
            if i < len(ks) - 1:
                d.text((x + 22 * sc, ky + 40 * sc), '+', font=fp, fill=WHITE); x += 44 * sc + tw('+', fp)
    elif spec.get('items') and vh > 200:
        its = spec['items'][:5]; fi = F(SEMI, 44); cw = 640; ch = 60 + 82 * len(its)
        d.rounded_rectangle((70, vy, 70 + cw, vy + ch), 30, fill=WHITE)
        for i, it in enumerate(its):
            yy = vy + 40 + 82 * i
            pxbox(d, (110, yy + 6, 160, yy + 56), fill=RB, step=6); d.text((124, yy + 4), str(i + 1), font=F(HEAVY, 40), fill=WHITE)
            t = it
            while tw(t, fi) > cw - 150 and len(t) > 4: t = t[:-2]
            if t != it: t = t.rstrip() + '…'
            d.text((186, yy + 6), t, font=fi, fill=INK)
    # avatar (bottom right, overlapping the visual a bit)
    pose = spec.get('pose', 'point')
    try:
        av = Image.open(f'{ROOT}/poses/{pose}_0.png').convert('RGBA'); s = 560 / av.size[1]
        av = av.resize((int(av.size[0] * s), 560), Image.LANCZOS); im.paste(av, (W - av.size[0] + 60, SAFE_B - 560 + 40), av)
    except FileNotFoundError: pass
    d = ImageDraw.Draw(im)
    # bottom strip
    if spec.get('kind') == 'liste':
        fs = F(HEAVY, 48); t = 'Yoruma LİSTE yaz 👇'.replace(' 👇', ''); w = tw(t, fs) + 60
        pxbox(d, (70, SAFE_B - 110, 70 + w, SAFE_B - 20), fill=INK2, step=10); d.text((100, SAFE_B - 96), t, font=fs, fill=WHITE)
    pix_orn(d, 70, SAFE_B + 40, WHITE, 12)
    im.save(out, quality=95)
    return out

def embed(video, cover, out, dur=0.1):
    """cover as the first `dur` seconds (3 frames at 30 fps), audio shifted by the same amount"""
    fps = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', video],
                         capture_output=True, text=True).stdout.strip() or '30/1'
    ms = int(dur * 1000)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-t', str(dur), '-r', fps, '-i', cover, '-i', video, '-filter_complex',
           f'[0:v]scale=1080:1920,setsar=1,format=yuv420p[c];[1:v]setsar=1,format=yuv420p[m];[c][m]concat=n=2:v=1:a=0[v];'
           f'[1:a]adelay={ms}|{ms}[a]', '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
           '-maxrate', '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True); return out

if __name__ == '__main__':
    if sys.argv[1] == '--embed':
        embed(sys.argv[2], sys.argv[3], sys.argv[4]); print('ok', sys.argv[4])
    else:
        sp = json.load(open(sys.argv[1], encoding='utf-8')); make(sp, sys.argv[2], os.path.dirname(os.path.abspath(sys.argv[1]))); print('ok', sys.argv[2])
