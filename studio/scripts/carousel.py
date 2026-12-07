"""tugpiksel carousel slides, v2 style, 1080x1350. usage: python3 carousel.py SPEC.json OUTDIR
slides:
  cover  {kicker, title, hl, sub, count}               ilk slayt: iddialı vaat, kaydırma sebebi
  item   {n, name, what, steps:[..], cmd, tag, url}     bir araç/özellik: ne işe yarar + nasıl kullanılır (somut adım/komut)
  tip    {title, body, items:[..]}                      dikkat/ipucu/karşılaştırma
  end    {title, sub}                                   kaydet + takip et + LİSTE / sonra.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine2 as V
from PIL import Image, ImageDraw
W, H = 1080, 1350
spec = json.load(open(sys.argv[1], encoding='utf-8')); od = sys.argv[2]; os.makedirs(od, exist_ok=True)
N = len(spec['slides'])

def bg():
    im = Image.new('RGB', (W, H), V.BG); d = ImageDraw.Draw(im)
    for x in range(0, W, 54): d.line((x, 0, x, H), fill=(236, 238, 245), width=2)
    for y in range(0, H, 54): d.line((0, y, W, y), fill=(236, 238, 245), width=2)
    for (sx, sy, sz, ph, kind) in V.SQ[:10]:
        d.rectangle((sx, sy % H, sx + sz, sy % H + sz), fill=V.RB_L if kind else (226, 232, 252))
    return im.convert('RGBA')

def chrome(im, k):
    d = ImageDraw.Draw(im); fh = V.M(26, 'Medium')
    d.text((70, 60), '@tugpiksel', font=fh, fill=V.GRAY)
    s = f'{k + 1}/{N}'; d.text((W - 70 - V.tw(s, fh), 60), s, font=fh, fill=V.GRAY)
    x0 = (W - (N * 22 - 8)) / 2
    for j in range(N): d.rectangle((x0 + j * 22, H - 70, x0 + j * 22 + 14, H - 56), fill=V.RB if j <= k else V.LINE)
    if k < N - 1:
        fa = V.M(26, 'Bold'); s = 'kaydır →'; d.text((W - 70 - V.tw(s, fa), H - 80), s, font=fa, fill=V.RB)

def head(d, text, y, size, hl=None, maxw=940, x=None, col=V.INK):
    f = V.F(V.BLACK, size); lh = int(size * 1.2)
    for ln in V.wrap(text, f, maxw):
        w = V.tw(ln, f); xx = x if x is not None else (W - w) / 2
        if hl and hl in ln:
            pre = ln[:ln.index(hl)]; hx = xx + V.tw(pre, f); hw = V.tw(hl, f)
            V.pxbox(d, (hx - 10, y + 4, hx + hw + 10, y + lh - 2), fill=V.RB, step=8)
            d.text((xx, y + 6), pre, font=f, fill=col); d.text((hx, y + 6), hl, font=f, fill=V.WHITE)
            d.text((hx + hw, y + 6), ln[ln.index(hl) + len(hl):], font=f, fill=col)
        else: d.text((xx, y + 6), ln, font=f, fill=col)
        y += lh
    return y

def para(d, text, x, y, size=38, col=V.INK, maxw=860, font=V.MED, lh=1.38):
    f = V.F(font, size)
    for ln in V.wrap(text, f, maxw): d.text((x, y), ln, font=f, fill=col); y += int(size * lh)
    return y

def fit(text, fn, size, maxw, minsize=26):
    while size > minsize and V.tw(text, fn(size)) > maxw: size -= 2
    return fn(size)

for k, s in enumerate(spec['slides']):
    im = bg(); d = ImageDraw.Draw(im); t = s['type']
    if t == 'cover':
        if s.get('kicker'):
            f = V.F(V.HEAVY, 36); w = V.tw(s['kicker'], f) + 52
            V.pxbox(d, ((W - w) / 2, 200, (W + w) / 2, 270), fill=V.RB, step=8); d.text(((W - w) / 2 + 26, 212), s['kicker'], font=f, fill=V.WHITE)
        y = head(d, s['title'], 330, s.get('size', 96), s.get('hl'))
        if s.get('sub'):
            f = V.F(V.MED, 40)
            for ln in V.wrap(s['sub'], f, 860): d.text(((W - V.tw(ln, f)) / 2, y + 24), ln, font=f, fill=V.GRAY); y += 54
        a = Image.open(f"{V.ROOT}/poses/{s.get('pose', 'point')}_0.png").convert('RGBA'); a = a.resize((500, 500), Image.LANCZOS)
        im.alpha_composite(a, ((W - 500) // 2, H - 500 + 4)); d = ImageDraw.Draw(im)
    elif t == 'item':
        top = 140
        V.pxbox(d, (70, top, 190, top + 120), fill=V.RB, step=10)
        fn = V.F(V.BLACK, 72); n = str(s['n']); d.text((130 - V.tw(n, fn) / 2, top + 14), n, font=fn, fill=V.WHITE)
        d.text((220, top + 4), s['name'], font=fit(s['name'], lambda z: V.F(V.BLACK, z), 64, 780), fill=V.INK)
        if s.get('tag'):
            ft = V.M(28); w = V.tw(s['tag'], ft) + 30
            V.pxbox(d, (222, top + 86, 222 + w, top + 128), fill=V.RB_XL, step=4); d.text((237, top + 90), s['tag'], font=ft, fill=V.RB)
        y = top + 170
        y = para(d, s['what'], 70, y, 46, V.INK, 940, V.SEMI) + 30
        steps = s.get('steps', [])
        if steps:
            fs = V.F(V.MED, 42); hh = 80 + sum(len(V.wrap(x, fs, 760)) * 56 + 26 for x in steps)
            V.card(im, (70, y, 1010, y + hh), 30); d = ImageDraw.Draw(im)
            d.text((110, y + 26), 'NASIL?', font=V.M(26, 'ExtraBold'), fill=V.RB)
            yy = y + 72
            for i, st in enumerate(steps):
                V.pxbox(d, (110, yy + 4, 150, yy + 44), fill=V.RB_L, step=4); fi = V.M(26, 'ExtraBold'); d.text((130 - V.tw(str(i + 1), fi) / 2, yy + 8), str(i + 1), font=fi, fill=V.RB)
                for ln in V.wrap(st, fs, 760): d.text((176, yy - 2), ln, font=fs, fill=V.INK); yy += 56
                yy += 26
            y += hh + 30
        if s.get('cmd'):
            fm = V.M(30); lines = V.wrap_chars(s['cmd'], fm, 820); hh = 50 + len(lines) * 44
            V.card(im, (70, y, 1010, y + hh), 24, fill=V.INK2); d = ImageDraw.Draw(im)
            for i, ln in enumerate(lines): d.text((110, y + 25 + i * 44), ('$ ' if i == 0 else '  ') + ln, font=fm, fill=(130, 160, 255) if i == 0 and False else V.WHITE)
            y += hh + 24
        free = H - 130 - y
        if s.get('tag') and '+' in s['tag'] and free > 220:  # big keycaps
            keys = [x.strip() for x in s['tag'].split('+')]; fk = V.F(V.BOLD, 54)
            ws = [max(150, V.tw(x, fk) + 70) for x in keys]; gap = 70; tot = sum(ws) + gap * (len(ws) - 1)
            x = (W - tot) / 2; ky = y + (free - 150) / 2
            for i, (kk, w) in enumerate(zip(keys, ws)):
                d.rounded_rectangle((x, ky + 16, x + w, ky + 146), 24, fill=V.RB_D); d.rounded_rectangle((x, ky, x + w, ky + 130), 24, fill=V.RB)
                d.text((x + (w - V.tw(kk, fk)) / 2, ky + 30), kk, font=fk, fill=V.WHITE); x += w
                if i < len(keys) - 1: fp = V.F(V.BLACK, 60); d.text((x + (gap - V.tw('+', fp)) / 2, ky + 30), '+', font=fp, fill=V.GRAY); x += gap
            y = ky + 170
        elif s.get('pro') and free >= 90 + len(V.wrap(s['pro'], V.F(V.MED, 38), 800)) * 52:
            fp = V.F(V.MED, 38); ls = V.wrap(s['pro'], fp, 800); hh = 90 + len(ls) * 52; py = y + max(0, (free - hh) / 2)
            V.card(im, (70, py, 1010, py + hh), 30, fill=V.RB_XL, sh=False); d = ImageDraw.Draw(im)
            d.text((110, py + 24), 'İPUCU', font=V.M(26, 'ExtraBold'), fill=V.RB)
            for i, ln in enumerate(ls): d.text((110, py + 66 + i * 52), ln, font=fp, fill=V.INK)
            y = py + hh + 20
        if s.get('url') and y <= H - 140:
            fu = V.M(28, 'Medium'); d.text((70, y), '↗ ' + s['url'], font=fu, fill=V.GRAY)
    elif t == 'tip':
        f = V.F(V.HEAVY, 34); w = V.tw(s.get('kicker', 'DİKKAT'), f) + 48
        V.pxbox(d, (70, 150, 70 + w, 214), fill=V.INK2, step=8); d.text((94, 160), s.get('kicker', 'DİKKAT'), font=f, fill=V.WHITE)
        y = head(d, s['title'], 250, 72, s.get('hl'), 940, x=70)
        y = para(d, s.get('body', ''), 70, y + 20, 44, V.INK, 940) + 30
        if s.get('cmd'):
            fm = V.M(32); lines = V.wrap_chars(s['cmd'], fm, 840); hh = 56 + len(lines) * 46
            V.card(im, (70, y, 1010, y + hh), 24, fill=V.INK2); d = ImageDraw.Draw(im)
            for i, ln in enumerate(lines): d.text((106, y + 28 + i * 46), ('$ ' if i == 0 else '  ') + ln, font=fm, fill=V.WHITE)
            y += hh + 36
        for it in s.get('items', []):
            V.pxbox(d, (70, y + 12, 98, y + 40), fill=V.RB, step=4)
            y = para(d, it, 124, y, 42, V.INK, 880, V.SEMI) + 20
    elif t == 'end':
        y = head(d, s.get('title', 'Kaydet, lazım olacak'), 230, 92, s.get('hl', 'Kaydet'))
        rows = s.get('rows', [['Kaydet', 'Lazım olunca kaybolmasın'], ['Takip et', 'Her gün yeni bir araç'], ['LİSTE yaz', "Tüm kurulumlar DM'den gelsin"]])
        y += 40
        for a_, b_ in rows:
            V.card(im, (120, y, 960, y + 120), 30); d = ImageDraw.Draw(im)
            V.pill(d, 160, y + 30, a_, V.F(V.HEAVY, 34), fill=V.RB, padx=20, h=60)
            d.text((440, y + 38), b_, font=fit(b_, lambda z: V.F(V.MED, z), 34, 490), fill=V.INK); y += 150
        a = Image.open(f"{V.ROOT}/poses/{s.get('pose', 'wave')}_0.png").convert('RGBA'); a = a.resize((440, 440), Image.LANCZOS)
        im.alpha_composite(a, ((W - 440) // 2, H - 440 + 4)); d = ImageDraw.Draw(im)
    chrome(im, k)
    im.convert('RGB').save(f'{od}/{k + 1:02d}.jpg', quality=93)
print('ok', N)
