"""tugpiksel story frames (1080x1920). usage: python3 stories.py SPEC.json OUTDIR"""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('STUDIO', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import engine as E
from PIL import Image, ImageDraw, ImageFilter
spec = json.load(open(sys.argv[1], encoding='utf-8')); od = sys.argv[2]; os.makedirs(od, exist_ok=True)
W, H = 1080, 1920
def fit_lines(d, text, font, maxw): return E.wrap_lines(d, text, font, maxw)
def head(im, text, y, size=96, col=E.PAPER, hl=None):
    d = ImageDraw.Draw(im); f = E.F(E.BLACK, size)
    for ln in fit_lines(d, text, f, W - 160):
        tw = d.textlength(ln, font=f)
        if hl and hl in ln:
            d.rounded_rectangle(((W - tw) / 2 - 24, y - 6, (W + tw) / 2 + 24, y + size * 1.12), 22, fill=E.YEL)
            d.text(((W - tw) / 2, y), ln, font=f, fill=E.INK)
        else:
            d.text(((W - tw) / 2, y), ln, font=f, fill=col, stroke_width=0)
        y += int(size * 1.2)
    return y
def tag(im, text, y=250):
    d = ImageDraw.Draw(im); f = E.F(E.HEAVY, 40); tw = d.textlength(text, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 30, y, (W + tw) / 2 + 30, y + 74), 37, fill=E.YEL); d.text(((W - tw) / 2, y + 12), text, font=f, fill=E.INK)
av = Image.open(os.environ['STUDIO'] + '/avatar/cut_mouth_closed.png').crop((0, 110, 941, 1330))
for k, fr in enumerate(spec['frames']):
    if fr['type'] == 'cover':
        im = E.cover(E.grade_photo(Image.open(fr['image']).convert('RGB')), 1.05, fr.get('px', .5), fr.get('py', .5))
        im = Image.blend(im, Image.new('RGB', (W, H), E.INK), 0.45)
        tag(im, fr.get('tag', 'YENİ VİDEO'))
        head(im, fr['text'], fr.get('y', 360), fr.get('size', 80), hl=fr.get('hl'))
    elif fr['type'] == 'question':
        im = E.BG.copy(); tag(im, fr.get('tag', 'SORU'))
        y = head(im, fr['text'], 420, 96, hl=fr.get('hl'))
        d = ImageDraw.Draw(im); f = E.F(E.MED, 44)
        for ln in fit_lines(d, fr.get('sub', ''), f, W - 200):
            d.text(((W - d.textlength(ln, font=f)) / 2, y + 40), ln, font=f, fill=E.MUTE); y += 60
        a = av.resize((int(941 * .62), int(1220 * .62)), Image.NEAREST); im.paste(a, ((W - a.size[0]) // 2, H - a.size[1] - 40), a)
    elif fr['type'] == 'link':
        im = E.BG.copy(); tag(im, fr.get('tag', 'LİNK'))
        y = head(im, fr['text'], 430, 100, hl=fr.get('hl'))
        d = ImageDraw.Draw(im); f = E.F(E.MED, 46)
        for ln in fit_lines(d, fr.get('sub', ''), f, W - 200):
            d.text(((W - d.textlength(ln, font=f)) / 2, y + 30), ln, font=f, fill=E.MUTE); y += 62
        # arrow to sticker area
        cy = 1380; d.line((W / 2, cy - 160, W / 2, cy - 30), fill=E.YEL, width=12)
        d.polygon([(W / 2 - 40, cy - 60), (W / 2 + 40, cy - 60), (W / 2, cy)], fill=E.YEL)
        d.rounded_rectangle((W / 2 - 230, cy + 20, W / 2 + 230, cy + 120), 50, outline=(90, 94, 120), width=4)
        f2 = E.F(E.SEMI, 36); s = 'linke dokun'; d.text(((W - d.textlength(s, font=f2)) / 2, cy + 46), s, font=f2, fill=E.MUTE)
    a = im.copy()
    g = (E.GRAIN[k][::1, ::1]); 
    import numpy as np
    arr = np.asarray(a).astype('float32') + np.repeat(np.repeat(E.GRAIN[k], 2, 0), 2, 1)[..., None] * 0.6
    Image.fromarray(arr.clip(0, 255).astype('uint8')).save(f'{od}/s{k+1}.jpg', quality=92)
print('ok')
