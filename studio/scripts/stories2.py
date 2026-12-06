"""tugpiksel story frames, v2 style (royal blue, light, pixel). usage: python3 stories2.py SPEC.json OUTDIR
frames: cover {video|image, t, tag, text, hl} | question {tag, text, hl, sub, pose} | link {tag, text, hl, sub, kind: liste|sonra, items[]}"""
import sys, os, json, subprocess, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine2 as V
from PIL import Image, ImageDraw
W, H = 1080, 1920
spec = json.load(open(sys.argv[1], encoding='utf-8')); od = sys.argv[2]; os.makedirs(od, exist_ok=True)
base = os.path.dirname(os.path.abspath(sys.argv[1]))
def rp(p):
    for c in (p, os.path.join(base, p), os.path.join(V.ROOT, p), os.path.join(os.path.dirname(V.ROOT), p)):
        if os.path.exists(c): return c
    raise FileNotFoundError(p)

def bg():
    im = V.make_bg().convert('RGBA'); d = ImageDraw.Draw(im)
    for (sx, sy, sz, ph, kind) in V.SQ: d.rectangle((sx, sy, sx + sz, sy + sz), fill=V.RB_L if kind else (226, 232, 252))
    return im

def tag(im, text, y=250):
    d = ImageDraw.Draw(im); f = V.F(V.HEAVY, 40); w = V.tw(text, f) + 56
    V.pxbox(d, ((W - w) / 2, y, (W + w) / 2, y + 76), fill=V.RB, step=8); d.text(((W - w) / 2 + 28, y + 14), text, font=f, fill=V.WHITE)
    V.pix_orn(d, (W + w) / 2 + 16, y + 4, V.RB, 9)
    fh = V.M(26, 'Medium'); d.text(((W - V.tw('@tugpiksel', fh)) / 2, y - 60), '@tugpiksel', font=fh, fill=V.GRAY)

def head(im, text, y, size=92, hl=None, maxw=920):
    d = ImageDraw.Draw(im); f = V.F(V.BLACK, size); lh = int(size * 1.22)
    for ln in V.wrap(text, f, maxw):
        w = V.tw(ln, f); x = (W - w) / 2
        if hl and hl in ln:
            pre = ln[:ln.index(hl)]; hx = x + V.tw(pre, f); hw = V.tw(hl, f)
            V.pxbox(d, (hx - 10, y + 4, hx + hw + 10, y + lh - 2), fill=V.RB, step=8)
            d.text((x, y + 6), pre, font=f, fill=V.INK); d.text((hx, y + 6), hl, font=f, fill=V.WHITE)
            d.text((hx + hw, y + 6), ln[ln.index(hl) + len(hl):], font=f, fill=V.INK)
        else: d.text((x, y + 6), ln, font=f, fill=V.INK)
        y += lh
    return y

def sub(im, text, y, size=44):
    d = ImageDraw.Draw(im); f = V.F(V.MED, size)
    for ln in V.wrap(text, f, 880): d.text(((W - V.tw(ln, f)) / 2, y), ln, font=f, fill=V.GRAY); y += int(size * 1.35)
    return y

def still(fr):
    if fr.get('video'):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(fr.get('t', 2.0)), '-i', rp(fr['video']), '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                             capture_output=True, check=True).stdout
        return Image.open(io.BytesIO(raw)).convert('RGB')
    return Image.open(rp(fr['image'])).convert('RGB')

def avatar(im, pose, scale=.5):
    a = Image.open(f'{V.ROOT}/poses/{pose}_0.png').convert('RGBA'); a = a.resize((int(a.size[0] * scale), int(a.size[1] * scale)), Image.LANCZOS)
    im.alpha_composite(a, ((W - a.size[0]) // 2, H - a.size[1] + 4))

for k, fr in enumerate(spec['frames']):
    im = bg(); d = ImageDraw.Draw(im); ty = fr['type']
    tag(im, fr.get('tag', {'cover': 'KAÇIRDIYSAN', 'question': 'SORU', 'link': 'LİNK'}[ty]))
    if ty == 'cover':
        y = head(im, fr['text'], 380, fr.get('size', 80), fr.get('hl'))
        st = still(fr); cw = 560; chh = int(cw * st.size[1] / st.size[0]); maxh = 1590 - (y + 40)
        if chh > maxh: chh = maxh; cw = int(chh * st.size[0] / st.size[1])
        x0, y0 = (W - cw) // 2, y + 40
        V.card(im, (x0 - 12, y0 - 12, x0 + cw + 12, y0 + chh + 12), 40)
        s = st.resize((cw, chh), Image.LANCZOS).convert('RGBA'); m = Image.new('L', (cw, chh), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, chh - 1), 30, fill=255); s.putalpha(m); im.alpha_composite(s, (x0, y0))
        d = ImageDraw.Draw(im); cx, cy = x0 + cw - 20, y0 + chh - 20
        d.ellipse((cx - 56, cy - 56, cx + 56, cy + 56), fill=V.RB, outline=V.WHITE, width=6); d.polygon([(cx - 16, cy - 28), (cx - 16, cy + 28), (cx + 32, cy)], fill=V.WHITE)
    elif ty == 'question':
        y = head(im, fr['text'], 420, fr.get('size', 92), fr.get('hl'))
        y = sub(im, fr.get('sub', ''), y + 30)
        iy = max(y + 60, 1000); d = ImageDraw.Draw(im)
        V.card(im, (130, iy, 950, iy + 120), 60); d = ImageDraw.Draw(im)
        d.text((190, iy + 32), fr.get('placeholder', 'Yanıtla...'), font=V.F(V.SEMI, 46), fill=(165, 170, 188))
        d.ellipse((840, iy + 18, 924, iy + 102), fill=V.RB); d.polygon([(864, iy + 42), (906, iy + 60), (864, iy + 78), (872, iy + 60)], fill=V.WHITE)
        avatar(im, fr.get('pose', 'shrug'), .42)
    elif ty == 'link':
        y = head(im, fr['text'], 400, fr.get('size', 88), fr.get('hl'))
        y = sub(im, fr.get('sub', ''), y + 20)
        cy0 = y + 40
        if fr.get('kind', 'liste') == 'sonra':
            V.card(im, (190, cy0, 890, cy0 + 360), 40); d = ImageDraw.Draw(im)
            lg = Image.open(f'{V.ROOT}/assets/logo-transparent.png').convert('RGBA').resize((170, 170), Image.LANCZOS); im.alpha_composite(lg, (230, cy0 + 40))
            d.text((430, cy0 + 74), "Sonra'ya kaydet", font=V.F(V.BLACK, 54), fill=V.INK); d.text((432, cy0 + 150), 'o senin yerine kategorilesin', font=V.F(V.MED, 32), fill=V.GRAY)
            for i, b in enumerate(('appstore', 'googleplay')):
                bd = Image.open(f'{V.ROOT}/assets/badge-{b}.png').convert('RGBA').resize((270, 82), Image.LANCZOS); im.alpha_composite(bd, (250 + i * 310, cy0 + 250))
            cy1 = cy0 + 360
        else:
            items = fr.get('items', [])[:5]; hh = 130 + 74 * len(items)
            V.card(im, (150, cy0, 930, cy0 + hh), 36); d = ImageDraw.Draw(im)
            d.text((196, cy0 + 40), 'LISTE.md', font=V.M(38, 'ExtraBold'), fill=V.RB)
            for i, it in enumerate(items):
                yy = cy0 + 116 + i * 74; V.pxbox(d, (196, yy + 6, 236, yy + 46), fill=V.RB, step=4)
                V.icon_check(d, 216, yy + 26, 16, V.WHITE, 5)
                d.text((262, yy), it, font=V.F(V.SEMI, 38), fill=V.INK)
            cy1 = cy0 + hh
        d = ImageDraw.Draw(im); ay = min(cy1 + 70, 1380)
        if fr.get('kind', 'liste') == 'sonra':  # no link: tell them where to find it
            f2 = V.F(V.BOLD, 40); s2 = fr.get('cta', "App Store / Google Play'de 'sonra.' ara")
            w2 = V.tw(s2, f2) + 60; V.pxbox(d, ((W - w2) / 2, ay, (W + w2) / 2, ay + 90), fill=V.RB, step=8)
            d.text(((W - w2) / 2 + 30, ay + 20), s2, font=f2, fill=V.WHITE)
        else:  # comment CTA: write LİSTE under any video
            V.card(im, (150, ay, 930, ay + 120), 60); d = ImageDraw.Draw(im)
            d.text((200, ay + 30), 'Videoya yaz:', font=V.F(V.SEMI, 42), fill=(150, 156, 175))
            V.pill(d, 470, ay + 24, 'LİSTE', V.M(44, 'ExtraBold'), fill=V.RB, padx=22, h=72)
            d.ellipse((826, ay + 18, 910, ay + 102), fill=V.RB); d.polygon([(850, ay + 42), (892, ay + 60), (850, ay + 78), (858, ay + 60)], fill=V.WHITE)
            f2 = V.M(30, 'Medium'); s2 = fr.get('cta', "DM'den otomatik gelir"); d.text(((W - V.tw(s2, f2)) / 2, ay + 150), s2, font=f2, fill=V.RB)
    im.convert('RGB').save(f'{od}/s{k+1}.jpg', quality=93)
print('ok')
