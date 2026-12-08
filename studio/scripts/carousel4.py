"""tugpiksel carousel v4 — "GitHub repo list" style (Göktuğ 8 Aralık: argunbadur gönderisi gibi, bizim şablonumuzla).
Dark navy + royal-blue glow, Anton headlines, REAL screenshots in a README-style frame, avatar on cover/end, page pill.
usage: STUDIO=$PWD python3 scripts/carousel4.py SPEC.json OUTDIR      -> OUTDIR/01.jpg ...
spec: {cover:{lines:[[text, hl?]], shots:[paths], kicker}, items:[{name, alt, meta, desc, repo, image, focus?}],
       end:{question, keyword, after, summary:[[text, hl?]], shots:[paths]}}
"""
import sys, os, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine2 import F, M, BLACK, HEAVY, BOLD, SEMI, MED, REG, tw, pxbox, ROOT

W, H = 1080, 1350
NAVY, NAVY2 = (9, 12, 28), (16, 22, 52)
RB, RBB, WHITE = (35, 72, 230), (104, 146, 255), (255, 255, 255)
SOFT = (196, 204, 230)
def A(s): return ImageFont.truetype(f'{ROOT}/fonts/Anton-Regular.ttf', s)

def rp(p, base):
    for c in (p, os.path.join(base, p), os.path.join(ROOT, p)):
        if os.path.exists(c): return c
    raise FileNotFoundError(p)

def bg():
    im = Image.new('RGB', (W, H), NAVY); g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g)
    d.ellipse((-300, -380, W + 300, 620), fill=150); g = g.filter(ImageFilter.GaussianBlur(160))
    im.paste(Image.new('RGB', (W, H), (28, 52, 170)), (0, 0), g)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 54): d.line((x, 0, x, H), fill=(18, 24, 52), width=1)
    for y in range(0, H, 54): d.line((0, y, W, y), fill=(18, 24, 52), width=1)
    return im.convert('RGBA')

def round_img(im, w, h, r, fit='contain', focus=(.5, .5), fill=(14, 18, 36)):
    if fit == 'cover':
        s = max(w / im.size[0], h / im.size[1]); vw, vh = w / s, h / s
        cx = min(max(focus[0] * im.size[0], vw / 2), im.size[0] - vw / 2); cy = min(max(focus[1] * im.size[1], vh / 2), im.size[1] - vh / 2)
        out = im.resize((w, h), Image.LANCZOS, box=(max(0, cx - vw / 2), max(0, cy - vh / 2), min(im.size[0], cx + vw / 2), min(im.size[1], cy + vh / 2))).convert('RGBA')
    else:
        s = min(w / im.size[0], h / im.size[1]); iw, ih = int(im.size[0] * s), int(im.size[1] * s)
        out = Image.new('RGBA', (w, h), fill + (255,)); out.paste(im.resize((iw, ih), Image.LANCZOS).convert('RGBA'), ((w - iw) // 2, (h - ih) // 2))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); out.putalpha(m); return out

def shadow(L, box, r=30, a=150, blur=30):
    x0, y0, x1, y1 = box; s = Image.new('RGBA', L.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((x0, y0 + 16, x1, y1 + 16), r, fill=(0, 0, 0, a)); L.alpha_composite(s.filter(ImageFilter.GaussianBlur(blur)))

def page_pill(L, i, n):
    f = F(SEMI, 30); t = f'{i}/{n}'; w = tw(t, f) + 44
    O = Image.new('RGBA', L.size, (0, 0, 0, 0)); od = ImageDraw.Draw(O)
    od.rounded_rectangle((W - 48 - w, 44, W - 48, 100), 28, fill=(255, 255, 255, 46)); L.alpha_composite(O)
    ImageDraw.Draw(L).text((W - 48 - w + 22, 53), t, font=f, fill=WHITE)

def headline(L, lines, y, size=92, maxw=980, lh=1.08):
    d = ImageDraw.Draw(L)
    for txt, hl in lines:
        s = size
        while tw(txt, A(s)) > maxw and s > 40: s -= 2
        f = A(s); d.text(((W - tw(txt, f)) / 2, y), txt, font=f, fill=RBB if hl else WHITE); y += int(s * 1.0 * lh) + 6
    return y

def fan(L, paths, base, cy=380, scale=1.0, bgimg=None):
    if bgimg:
        b = Image.open(rp(bgimg, base)).convert('RGB'); s = max(W / b.size[0], 760 / b.size[1])
        b = b.resize((int(b.size[0] * s), int(b.size[1] * s))).crop((0, 0, W, 760)).filter(ImageFilter.GaussianBlur(26))
        b = Image.blend(b, Image.new('RGB', b.size, NAVY), .45).convert('RGBA')
        m = Image.new('L', (W, 760), 255); md = ImageDraw.Draw(m)
        for k in range(200): md.line((0, 760 - k, W, 760 - k), fill=int(255 * k / 200))
        b.putalpha(m); L.alpha_composite(b)
    n = len(paths); lay = {1: [(0, 0, 0)], 2: [(-200, 10, -7), (200, 10, 7)], 3: [(-270, 30, -9), (270, 30, 9), (0, -10, 0)]}[min(n, 3)]
    for i in sorted(range(min(n, 3)), key=lambda j: j == min(n, 3) - 1):
        im = Image.open(rp(paths[i], base)).convert('RGB'); s = min(520 * scale / im.size[0], 420 * scale / im.size[1])
        iw, ih = int(im.size[0] * s), int(im.size[1] * s)
        c = Image.new('RGBA', (iw + 16, ih + 16), (0, 0, 0, 0)); ImageDraw.Draw(c).rounded_rectangle((0, 0, iw + 15, ih + 15), 22, fill=WHITE)
        c.alpha_composite(round_img(im, iw, ih, 16), (8, 8)); dx, dy, ang = lay[i]; c = c.rotate(-ang, Image.BICUBIC, expand=True)
        x, y = W / 2 + dx * scale - c.size[0] / 2, cy + dy - c.size[1] / 2
        shadow(L, (int(x), int(y), int(x + c.size[0]), int(y + c.size[1])), 24, 170, 26); L.alpha_composite(c, (int(x), int(y)))

def avatar_badge(L, cy, pose='point', r=92):
    av = Image.open(f'{ROOT}/poses/{pose}_0.png').convert('RGBA'); bb = av.getbbox()
    head = av.crop((bb[0] + (bb[2] - bb[0]) * .28, bb[1], bb[0] + (bb[2] - bb[0]) * .72, bb[1] + (bb[2] - bb[0]) * .44)).resize((2 * r, 2 * r), Image.LANCZOS)
    circ = Image.new('RGBA', (2 * r, 2 * r), (0, 0, 0, 0)); ImageDraw.Draw(circ).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=(222, 230, 255, 255))
    circ.alpha_composite(head); m = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255); circ.putalpha(m)
    d = ImageDraw.Draw(L); d.line((70, cy, W / 2 - r - 24, cy), fill=WHITE, width=4); d.line((W / 2 + r + 24, cy, W - 70, cy), fill=WHITE, width=4)
    d.ellipse((W / 2 - r - 8, cy - r - 8, W / 2 + r + 8, cy + r + 8), fill=WHITE); L.alpha_composite(circ, (int(W / 2 - r), int(cy - r)))

def cover_slide(c, base, n):
    L = bg(); fan(L, c['shots'], base, 390, .9, c.get('bg', c['shots'][0])); avatar_badge(L, 740, c.get('pose', 'fists'), 80)
    y = headline(L, c['lines'], 852, c.get('size', 78))
    f = F(BLACK, 34); t = 'YANA KAYDIR  ›'; ImageDraw.Draw(L).text(((W - tw(t, f)) / 2, max(y + 18, H - 84)), t, font=f, fill=WHITE)
    page_pill(L, 1, n); return L

def item_slide(it, k, base, n, idx):
    L = bg(); d = ImageDraw.Draw(L)
    fb = A(104); num = f'{k}.'; bw = tw(num, fb) + 56
    pxbox(d, (60, 64, 60 + bw, 64 + 150), fill=RB, step=12); d.text((60 + 28, 64 + 4), num, font=fb, fill=WHITE)
    s = 120
    while tw(it['name'].upper(), A(s)) > W - 60 - bw - 60 - 40 and s > 60: s -= 4
    d.text((60 + bw + 30, 64 + (150 - s * 1.18) / 2 - 2), it['name'].upper(), font=A(s), fill=WHITE)
    fm = F(BOLD, 32); d.text((64, 240), it.get('meta', ''), font=fm, fill=RBB)
    fd = F(MED, 40); y = 300
    words, line = it['desc'].split(), ''
    for w_ in words:
        tt = (line + ' ' + w_).strip()
        if tw(tt, fd) > W - 128 and line: d.text((64, y), line, font=fd, fill=WHITE); y += 54; line = w_
        else: line = tt
    if line: d.text((64, y), line, font=fd, fill=WHITE); y += 54
    # README-style frame with the real screenshot
    top = max(y + 34, 470); x0, x1, y1 = 44, W - 44, H - 46
    shadow(L, (x0, top, x1, y1), 40, 160, 30); d = ImageDraw.Draw(L)
    d.rounded_rectangle((x0, top, x1, y1), 40, fill=(13, 17, 34), outline=WHITE, width=5)
    fh = F(SEMI, 28); tabs = ['README', it['repo'], it.get('license', '')]
    tx = x0 + 44
    for j, tb in enumerate([t for t in tabs if t]):
        ff = fh if j != 1 else M(26, 'Medium'); col = WHITE if j == 0 else SOFT; d.text((tx, top + 30), tb, font=ff, fill=col)
        if j == 0: d.rectangle((tx - 6, top + 78, tx + tw(tb, fh) + 6, top + 84), fill=RBB)
        tx += tw(tb, ff) + 50
    d.line((x0 + 30, top + 88, x1 - 30, top + 88), fill=(40, 48, 80), width=2)
    iw, ih = x1 - x0 - 60, y1 - top - 88 - 34
    im = Image.open(rp(it['image'], base)).convert('RGB')
    L.alpha_composite(round_img(im, int(iw), int(ih), 22, it.get('fit', 'contain'), it.get('focus', (.5, .5))), (int(x0 + 30), int(top + 104)))
    page_pill(L, idx, n); return L

def end_slide(e, base, n):
    L = bg(); fan(L, e['shots'], base, 300, .82, e.get('bg', e['shots'][0])); d = ImageDraw.Draw(L)
    y = headline(L, [[e.get('question', 'BU LİSTENİN TAMAMINI İSTER MİSİN?'), None]], 600, 84)
    t = f'YORUMA “{e.get("keyword", "LİSTE")}” YAZ'; f = A(84); w = tw(t, f) + 90
    pxbox(d, ((W - w) / 2, y + 14, (W + w) / 2, y + 150), fill=RB, step=14); d.text(((W - tw(t, f)) / 2, y + 26), t, font=f, fill=WHITE)
    y = headline(L, [[e.get('after', "LİNKLERİ DM'DEN GÖNDEREYİM."), None]], y + 180, 64)
    x0, x1 = 44, W - 44; top = y + 30; y1 = H - 50
    d.rounded_rectangle((x0, top, x1, y1), 36, fill=(13, 17, 34), outline=WHITE, width=5)
    d.text((x0 + 44, top + 24), 'README', font=F(SEMI, 28), fill=WHITE); d.rectangle((x0 + 38, top + 70, x0 + 50 + tw('README', F(SEMI, 28)), top + 76), fill=RBB)
    d.line((x0 + 30, top + 80, x1 - 30, top + 80), fill=(40, 48, 80), width=2)
    fs = F(MED, 40); yy = top + 104; x = x0 + 50
    for txt, hl in e.get('summary', []):
        for w_ in txt.split():
            ww = tw(w_ + ' ', fs if not hl else F(BOLD, 40))
            if x + ww > x1 - 50: x = x0 + 50; yy += 54
            d.text((x, yy), w_, font=F(BOLD, 40) if hl else fs, fill=RBB if hl else WHITE); x += ww
    page_pill(L, n, n); return L

def main():
    spec = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    base = os.path.dirname(os.path.abspath(sys.argv[1])); items = spec['items']; n = len(items) + 2
    slides = [cover_slide(spec['cover'], base, n)] + [item_slide(it, k + 1, base, n, k + 2) for k, it in enumerate(items)] + [end_slide(spec['end'], base, n)]
    for i, s in enumerate(slides): s.convert('RGB').save(f'{out}/{i + 1:02d}.jpg', quality=93)
    print('ok', len(slides), 'slides ->', out)

if __name__ == '__main__':
    main()
