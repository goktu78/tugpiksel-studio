"""tugpiksel v4 engine — CLEAN layout (Göktuğ 8 Aralık: "kalabalık, altyazı okunmuyor, avatar yok"):
  [ one big visual card 130..1050 ]  REAL screenshots only, Ken Burns, cursor/tap, before/after wipe
  [ caption band 1070..1280 ]        2-3 words, very big & dark, current word in a royal-blue pixel box
  [ avatar, always visible ]         pose per beat, talks with the voice
No topic pill, no progress squares, no badges; one small label chip per scene.
Sound: sfx/pro set + ducked lo-fi bed + loudness -14 LUFS (from engine3).
usage: python3 engine4.py SPEC.json OUT.mp4   (PREVIEW=1.0,4.2 for stills)
beats: hook {items:[paths]} | compare {before, after, wipe_at, labels, label} | broll {shots:[...], label} | end {items, lines, hl_at} | sonra {category} (19:00 kapanışı: logo + Sonra'ya Kaydet + mağaza rozetleri)
"""
import sys, os, json, re, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine2 import (W, H, FPS, ROOT, F, M, BLACK, HEAVY, BOLD, SEMI, MED, RB, RB_D, RB_L, BG, INK, INK2, GRAY, LINE, WHITE,
                     clamp, eo, back, tw, blit, pxbox, load_poses, align, load_mono, find_word, norm)
from engine3 import eio, cover, load_img, round_mask, soft_shadow, draw_cursor, keycap, sfx, music_bed, rd, SR

CX, CY, CW, CH = 40, 130, 1000, 920          # visual card
CAP_Y = 1072                                  # caption band top
AV_SCALE = 0.5
RAD = 46

_BL = {}
def blur_bg(p, w=CW, h=CH, dark=.30):
    k = (p, w, h, dark)
    if k not in _BL:
        im = cover(load_img(p), w // 5, h // 5).filter(ImageFilter.GaussianBlur(10)).resize((w, h), Image.BICUBIC)
        _BL[k] = Image.blend(im, Image.new('RGB', (w, h), (14, 18, 40)), dark).convert('RGBA')
    return _BL[k]

def framed(p, maxw, maxh, rr=26):
    im = load_img(p); r = min(maxw / im.size[0], maxh / im.size[1]); iw, ih = int(im.size[0] * r), int(im.size[1] * r)
    f = im.resize((iw, ih), Image.LANCZOS).convert('RGBA'); f.putalpha(round_mask(iw, ih, rr)); return f

def label_chip(A, text, q, x=34, y=34):
    if q <= 0 or not text: return
    f = F(HEAVY, 40); w = tw(text, f) + 52
    B = Image.new('RGBA', (int(w) + 20, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(B)
    pxbox(d, (10, 10, w + 10, 86), fill=WHITE, step=8); d.text((36, 22), text, font=f, fill=INK)
    u = back(q, 2); blit(A, B, x - 10, y - 10 + (1 - u) * -24, alpha=clamp(q * 2))

def credit(A, text):
    if not text: return
    f = F(MED, 20); d = ImageDraw.Draw(A); w = tw(text, f)
    d.rounded_rectangle((CW - 28 - w - 16, CH - 52, CW - 28, CH - 20), 10, fill=(0, 0, 0, 90)); d.text((CW - 36 - w, CH - 48), text, font=f, fill=(255, 255, 255, 220))

class Beat:
    def __init__(s, b, words, t0, t1, idx):
        s.b, s.words, s.t0, s.t1, s.idx = b, words, t0, t1, idx; s.sfx = []; s.pose = b.get('pose')
        s.lq = s.at(b.get('label_at'), t0 + .25)
    def at(s, phrase, default=None):
        if phrase is None: return default if default is not None else s.t0
        if isinstance(phrase, (int, float)): return s.t0 + phrase
        try: return s.words[find_word(s.words, phrase, s.idx)][1]
        except ValueError:
            if default is not None: return default
            raise
    def fx(s, t, n, db=-6): s.sfx.append((t, n, db))
    def card(s): return Image.new('RGBA', (CW, CH), (0, 0, 0, 0))

class Hook(Beat):
    """real screenshots fan in over a vivid blurred photo"""
    def __init__(s, *a):
        super().__init__(*a)
        s.items = s.b['items']; s.bgp = s.b.get('bg', s.items[0])
        s.ins = [s.t0 + .12 + .32 * i for i in range(len(s.items))]
        for ti in s.ins: s.fx(ti - .05, 'whoosh_soft', -9)
        s.fx(s.ins[-1] + .35, 'boom', -14)
        s.cards = []
        for p in s.items:
            f = framed(p, 560, 520, 22); c = Image.new('RGBA', (f.size[0] + 16, f.size[1] + 16), (0, 0, 0, 0))
            ImageDraw.Draw(c).rounded_rectangle((0, 0, c.size[0] - 1, c.size[1] - 1), 28, fill=WHITE); c.alpha_composite(f, (8, 8)); s.cards.append(c)
    def render(s, t):
        A = s.card(); z = 1.15 - .1 * eo((t - s.t0) / 4)
        bg = blur_bg(s.bgp, int(CW * z), int(CH * z), .22); A.alpha_composite(bg, ((CW - bg.size[0]) // 2, (CH - bg.size[1]) // 2))
        n = len(s.cards); layout = s.b.get('layout') or [(-250, 40, -9), (250, 60, 8), (0, -10, 0)][:n]
        for i in sorted(range(n), key=lambda j: j == n - 1):            # last card on top
            ti = s.ins[i]
            if t < ti: continue
            q = back((t - ti) / .5, 1.5); dx, dy, ang = layout[i]
            fl = 6 * math.sin((t - ti) * 1.6 + i)                        # gentle float
            c = s.cards[i].rotate(-ang * q, Image.BICUBIC, expand=True)
            x = CW / 2 + dx * q - c.size[0] / 2; y = CH / 2 + dy + (1 - q) * 420 + fl - c.size[1] / 2
            sh, o = soft_shadow(c.size[0], c.size[1], 28, 120, 30)
            blit(A, sh, x - o, y - o, alpha=clamp(q * 2)); blit(A, c, x, y, alpha=clamp(q * 2.5))
        return A

class Compare(Beat):
    def __init__(s, *a):
        super().__init__(*a)
        s.wa = s.at(s.b.get('wipe_at'), s.t0 + .6); s.wd = float(s.b.get('wipe_dur', 1.8))
        s.fx(s.wa - .08, 'whoosh_soft', -10); s.fx(s.wa + s.wd - .05, 'chime', -15)
        S = int(s.b.get('size', 740)); s.S = S
        s.A = cover(load_img(s.b['after']), S, S).convert('RGBA'); s.B = load_img(s.b['before']).resize((S, S), Image.BICUBIC).convert('RGBA')
    def render(s, t):
        A = s.card(); A.alpha_composite(blur_bg(s.b['after']))
        S = s.S; z = 1 + .05 * eio((t - s.t0) / max(s.t1 - s.t0, 1)); Sz = int(S * z); x0 = (CW - Sz) // 2; y0 = (CH - Sz) // 2 - 6
        p = .04 + .92 * eio((t - s.wa) / s.wd) if t >= s.wa else .04
        img = s.B.copy(); cut = int(S * p); img.paste(s.A.crop((0, 0, cut, S)), (0, 0))
        if Sz != S: img = img.resize((Sz, Sz), Image.BICUBIC)
        img.putalpha(round_mask(Sz, Sz, 30)); sh, o = soft_shadow(Sz, Sz, 30, 130, 34)
        A.alpha_composite(sh, (x0 - o, y0 - o)); A.alpha_composite(img, (x0, y0))
        d = ImageDraw.Draw(A); lx = x0 + Sz * p; cy = y0 + Sz / 2
        d.rectangle((lx - 3, y0, lx + 3, y0 + Sz), fill=WHITE); d.ellipse((lx - 32, cy - 32, lx + 32, cy + 32), fill=WHITE)
        d.polygon([(lx - 7, cy - 12), (lx - 20, cy), (lx - 7, cy + 12)], fill=RB); d.polygon([(lx + 7, cy - 12), (lx + 20, cy), (lx + 7, cy + 12)], fill=RB)
        fl = F(HEAVY, 30); l, r = s.b.get('labels', ['ÖNCESİ', 'SONRASI'])
        for txt, x, right in ((r, x0 + 20, False), (l, x0 + Sz - 20, True)):
            w = tw(txt, fl) + 32; xx = x - w if right else x; yb = y0 + Sz - 72
            d.rounded_rectangle((xx, yb, xx + w, yb + 52), 12, fill=(10, 12, 24, 180)); d.text((xx + 16, yb + 7), txt, font=fl, fill=WHITE)
        label_chip(A, s.b.get('label'), (t - s.lq) / .35); credit(A, s.b.get('credit'))
        return A

class BRoll(Beat):
    """shots: [{path, at, fit: window|cover, focus, zoom:[z0,z1], cursor:[[fx,fy,at,click]], touch, keys:[[label,at]]}]"""
    def __init__(s, *a):
        super().__init__(*a)
        s.shots = []
        for i, sh in enumerate(s.b['shots']):
            ta = s.t0 if i == 0 else s.at(sh.get('at'), s.t0 + i); s.shots.append(dict(sh, ta=ta))
            if i: s.fx(ta - .05, 'swish', -15)
        for i, sh in enumerate(s.shots):
            sh['te'] = s.shots[i + 1]['ta'] if i + 1 < len(s.shots) else s.t1 + .4
            sh['cur'] = [(c[0], c[1], s.at(c[2], sh['ta'] + .5), c[3] if len(c) > 3 else True) for c in sh.get('cursor', [])]
            for c in sh['cur']:
                if c[3]: s.fx(c[2], 'mouse_click', -4)
            sh['keys'] = [(k[0], s.at(k[1], sh['ta'] + .4)) for k in sh.get('keys', [])]
            for _, tk in sh['keys']: s.fx(tk, 'mouse_click', -2)
            sh['_f'] = None
    def geom(s, sh, t):
        im = load_img(sh['path']); u = eio((t - sh['ta']) / max(sh['te'] - sh['ta'], .5))
        z0, z1 = sh.get('zoom', [1.0, 1.08]); z = z0 + (z1 - z0) * u; fx, fy = sh.get('focus', [.5, .5])
        if sh.get('fit', 'window') == 'cover':
            r = max(CW / im.size[0], CH / im.size[1]) * z; vw, vh = CW / r, CH / r
            cx = min(max(fx * im.size[0], vw / 2), im.size[0] - vw / 2); cy = min(max(fy * im.size[1], vh / 2), im.size[1] - vh / 2)
            bx, by = cx - vw / 2, cy - vh / 2
            return dict(kind='cover', r=r, bx=max(0, bx), by=max(0, by), map=lambda X, Y: ((X * im.size[0] - bx) * r, (Y * im.size[1] - by) * r))
        if sh['_f'] is None: sh['_f'] = framed(sh['path'], CW - 80, CH - 120, 22)
        f = sh['_f']; fw, fh = f.size[0] * z, f.size[1] * z
        px, py = fx * fw, fy * fh; k = min((z - 1) / max(z1 - 1, 1e-3), 1) if z1 > 1 else 0
        ox = (CW - fw) / 2 + (CW / 2 - ((CW - fw) / 2 + px)) * k * .85; oy = (CH - fh) / 2 + 20 + (CH / 2 - ((CH - fh) / 2 + py)) * k * .85
        return dict(kind='fg', z=z, ox=ox, oy=oy, map=lambda X, Y: (ox + X * fw, oy + Y * fh))
    def draw(s, A, sh, t, alpha=1.0, dx=0):
        G = s.geom(sh, t)
        if G['kind'] == 'cover':
            im = load_img(sh['path']); r = G['r']
            c = im.resize((CW, CH), Image.BICUBIC, box=(G['bx'], G['by'], min(im.size[0], G['bx'] + CW / r), min(im.size[1], G['by'] + CH / r))).convert('RGBA')
            blit(A, c, dx, 0, alpha=alpha)
        else:
            blit(A, blur_bg(sh['path']), dx, 0, alpha=alpha)
            f = sh['_f']; z = G['z']; fz = f.resize((int(f.size[0] * z), int(f.size[1] * z)), Image.BICUBIC) if abs(z - 1) > .002 else f
            shd, o = soft_shadow(fz.size[0], fz.size[1], 26, 130, 32); blit(A, shd, G['ox'] - o + dx, G['oy'] - o, alpha=alpha); blit(A, fz, G['ox'] + dx, G['oy'], alpha=alpha)
        return G
    def overlays(s, A, sh, G, t):
        d = ImageDraw.Draw(A); mp = G['map']; cur = sh['cur']
        if cur and not sh.get('touch') and t >= sh['ta'] + .1:
            prev = (CW * .8, CH * .95); pos = prev; sc = 1.0
            for (cx, cy, tc, click) in cur:
                tgt = mp(cx, cy)
                if t < tc:
                    st = max(sh['ta'] + .15, tc - .8); u = eio((t - st) / max(tc - st, .1))
                    pos = (prev[0] + (tgt[0] - prev[0]) * u, prev[1] + (tgt[1] - prev[1]) * u - math.sin(u * math.pi) * 40); break
                pos = tgt; prev = tgt
                if click and t - tc < .55:
                    q = (t - tc) / .55; rr = 18 + 70 * eo(q); d.ellipse((pos[0] - rr, pos[1] - rr, pos[0] + rr, pos[1] + rr), outline=(255, 255, 255, int(230 * (1 - q))), width=6)
                    if t - tc < .12: sc = .82
            draw_cursor(A, pos[0], pos[1], sc)
        if cur and sh.get('touch'):
            for (cx, cy, tc, click) in cur:
                if abs(t - tc) > .45: continue
                tp = mp(cx, cy); a = clamp(1 - abs(t - tc) / .45); r0 = 36 if t < tc else 36 + 40 * eo((t - tc) / .45)
                T = Image.new('RGBA', A.size, (0, 0, 0, 0)); td = ImageDraw.Draw(T)
                td.ellipse((tp[0] - 30, tp[1] - 30, tp[0] + 30, tp[1] + 30), fill=(255, 255, 255, int(150 * a)))
                td.ellipse((tp[0] - r0, tp[1] - r0, tp[0] + r0, tp[1] + r0), outline=(255, 255, 255, int(230 * a)), width=5); A.alpha_composite(T)
        for lab, tk in sh['keys']:
            if t < tk - .5: continue
            q = back((t - tk + .5) / .35, 2); B = Image.new('RGBA', (CW, 220), (0, 0, 0, 0)); keycap(B, CW / 2, 100, lab, tk <= t < tk + .22, 1.2)
            blit(A, B, 0, CH - 250 + (1 - q) * 50, alpha=clamp(q))
    def render(s, t):
        A = s.card(); i = max(j for j, sh in enumerate(s.shots) if sh['ta'] <= t) if t >= s.shots[0]['ta'] else 0
        sh = s.shots[i]
        if i and t - sh['ta'] < .3:
            v = eio((t - sh['ta']) / .3); s.draw(A, s.shots[i - 1], t, 1, -v * 220); G = s.draw(A, sh, t, v, (1 - v) * 220)
        else: G = s.draw(A, sh, t)
        s.overlays(A, sh, G, t); label_chip(A, s.b.get('label'), (t - s.lq) / .35); credit(A, s.b.get('credit'))
        return A

class End(Beat):
    """the real shots side by side + one big word"""
    def __init__(s, *a):
        super().__init__(*a)
        s.ins = [s.t0 + .1 + .15 * i for i in range(len(s.b['items']))]
        for ti in s.ins: s.fx(ti, 'pop_soft', -6)
        s.ha = s.at(s.b.get('hl_at'), s.t0 + .8); s.fx(s.ha, 'boom', -13)
        s.cards = []
        for p in s.b['items']:
            f = framed(p, 300, 400, 16); c = Image.new('RGBA', (f.size[0] + 12, f.size[1] + 12), (0, 0, 0, 0))
            ImageDraw.Draw(c).rounded_rectangle((0, 0, c.size[0] - 1, c.size[1] - 1), 20, fill=WHITE); c.alpha_composite(f, (6, 6)); s.cards.append(c)
    def render(s, t):
        A = s.card(); A.alpha_composite(blur_bg(s.b.get('bg', s.b['items'][0]), dark=.15))
        n = len(s.cards)
        for i, (c, ti) in enumerate(zip(s.cards, s.ins)):
            if t < ti: continue
            q = back((t - ti) / .45, 1.6); x = CW / 2 + (i - (n - 1) / 2) * 315 - c.size[0] / 2; y = 330 - c.size[1] / 2 + (1 - q) * 160
            sh, o = soft_shadow(c.size[0], c.size[1], 20, 110, 24); blit(A, sh, x - o, y - o, alpha=clamp(q * 2)); blit(A, c, x, y, alpha=clamp(q * 2))
        u = eo((t - s.ha) / .3)
        if u > 0:
            txt = s.b.get('word', 'ÜCRETSİZ'); fs_ = 120
            while tw(txt, F(BLACK, fs_)) > CW - 200 and fs_ > 50: fs_ -= 4
            f = F(BLACK, fs_); w = tw(txt, f)
            hh = int(fs_ * 1.5); B = Image.new('RGBA', (int(w) + 120, hh + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(B)
            pxbox(d, (20, 20, w + 100, hh + 20), fill=RB, step=12); d.text((60, 20 + (hh - fs_ * 1.2) / 2), txt, font=f, fill=WHITE)
            if s.b.get('sub'):
                fsub = F(BOLD, 40); sb = s.b['sub']; dd = ImageDraw.Draw(A)
                dd.text(((CW - tw(sb, fsub)) / 2, 790), sb, font=fsub, fill=WHITE)
            blit(A, B, CW / 2, 690, scale=.7 + .3 * back(clamp((t - s.ha) / .35), 2), alpha=u, center=True)
        return A

SONRA_CATS = ('İzle', 'Git', 'Oku', 'Satın Al', 'Dinle', 'Yap')   # the ONLY categories in the sonra. app

class Sonra(Beat):
    """Sonra'yı tanıtan kapanış (Göktuğ 9 Aralık: eski videolardaki gibi logo + uygulama içi kaydetme + App Store / Google Play).
    Uygulamanın GERÇEK akışı: Paylaş → ••• (Diğer) → Sonra'ya Kaydet → kategori bildirimi → logo + sonra. + mağaza rozetleri.
    keys: more_at, save_at, cat_at, final_at (ifade ya da beat başına göre saniye), category (SONRA_CATS), bg (opsiyonel görsel)"""
    def __init__(s, *a):
        super().__init__(*a); b = s.b
        if b.get('category', 'İzle') not in SONRA_CATS:
            raise ValueError(f"sonra category {b.get('category')!r} uygulamada yok; yalnız {', '.join(SONRA_CATS)}")
        s.cat = b.get('category', 'İzle')
        s.m = s.at(b.get('more_at'), s.t0 + .45); s.sw = s.m + .35
        s.sv = max(s.at(b.get('save_at'), s.sw + .45), s.sw + .4); s.tt = s.sv + .25
        s.ct = max(s.at(b.get('cat_at'), s.tt + .5), s.tt + .45)
        s.fn = max(s.at(b.get('final_at'), s.ct + .55), s.ct + .45)
        s.fx(s.t0 + .05, 'pop_soft', -8); s.fx(s.m, 'mouse_click', -6); s.fx(s.sv, 'mouse_click', -6)
        s.fx(s.tt, 'chime', -10); s.fx(s.ct, 'pop_soft', -6); s.fx(s.fn, 'riser', -16); s.fx(s.fn + .3, 'boom', -14)
        lg = Image.open(f'{ROOT}/assets/logo-transparent.png').convert('RGBA')
        s.logo_s = lg.resize((84, 84), Image.LANCZOS); s.logo_l = lg.resize((320, 320), Image.LANCZOS)
        s.badges = [Image.open(f'{ROOT}/assets/badge-{k}.png').convert('RGBA').resize((380, 116), Image.LANCZOS) for k in ('appstore', 'googleplay')]
        g = Image.new('RGBA', (CW, CH)); gd = ImageDraw.Draw(g)
        for y in range(CH):
            u = y / CH; gd.line((0, y, CW, y), fill=(int(232 - 30 * u), int(238 - 28 * u), 255, 255))
        s.grad = Image.alpha_composite(g, blur_bg(b['bg'], dark=.55).copy()) if b.get('bg') else g
    def ring(s, d, t, ta, cx, cy):
        q = clamp((t - ta + .2) / .45)
        if 0 < q < 1: r = 36 + 80 * q; d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=RB + (int(220 * (1 - q)),), width=6)
    def sheet(s, t):
        """iOS-like share sheet, 880x560"""
        S = Image.new('RGBA', (880, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
        d.rounded_rectangle((0, 0, 879, 559), 44, fill=WHITE); d.rounded_rectangle((380, 16, 500, 26), 5, fill=LINE)
        if t < s.sw:   # step 1: share row; sonra. sits under ••• (Diğer)
            d.text((48, 52), 'Paylaş', font=F(BOLD, 44), fill=INK)
            apps = [('Mesajlar', (52, 199, 89)), ('Mail', (10, 132, 255)), ('Notlar', (255, 204, 0)), ('Diğer', None)]
            for i, (nm, col) in enumerate(apps):
                cx = 130 + i * 207; cy = 250; hl = col is None and t >= s.m
                if col is None:
                    sc = 1 + (.1 * back((t - s.m) / .3) if hl else 0); r = 70 * sc
                    if hl: pxbox(d, (cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), outline=RB, width=5, step=8)
                    d.rounded_rectangle((cx - r, cy - r, cx + r, cy + r), int(30 * sc), fill=(232, 234, 240))
                    for k in (-1, 0, 1): d.ellipse((cx + k * 30 - 9, cy - 9, cx + k * 30 + 9, cy + 9), fill=INK)
                else:
                    d.rounded_rectangle((cx - 70, cy - 70, cx + 70, cy + 70), 30, fill=col)
                    d.rounded_rectangle((cx - 30, cy - 20, cx + 30, cy + 20), 8, fill=(255, 255, 255, 130))
                f = F(SEMI, 30); d.text((cx - tw(nm, f) / 2, cy + 92), nm, font=f, fill=RB if hl else INK)
            s.ring(d, t, s.m, 130 + 3 * 207, 250)
        else:          # step 2: the list that ••• opens, with "Sonra'ya Kaydet"
            u = eo((t - s.sw) / .25)
            d.text((48, 52), 'Diğer', font=F(BOLD, 44), fill=INK + (int(255 * u),))
            rows = [('Kopyala', None), ("Sonra'ya Kaydet", 'logo'), ('Yer İşaretlerine Ekle', None)]
            for i, (nm, kind) in enumerate(rows):
                y = 140 + i * 130 + (1 - u) * 30; hl = kind == 'logo' and t >= s.sv
                if hl: pxbox(d, (34, y - 8, 846, y + 112), fill=(228, 234, 255), outline=RB, width=4, step=8)
                if kind == 'logo':
                    d.rounded_rectangle((60, y + 8, 148, y + 96), 22, fill=WHITE, outline=LINE, width=2); S.alpha_composite(s.logo_s, (62, int(y) + 10))
                else:
                    d.rounded_rectangle((60, y + 8, 148, y + 96), 22, fill=(232, 234, 240))
                d.text((180, y + 30), nm, font=F(SEMI if kind else MED, 42), fill=RB if hl else INK)
                if i < len(rows) - 1 and not hl: d.line((180, y + 120, 830, y + 120), fill=LINE, width=2)
            s.ring(d, t, s.sv, 104, 140 + 130 + 52)
        return S
    def toast(s, t):
        B = Image.new('RGBA', (880, 150), (0, 0, 0, 0)); bd = ImageDraw.Draw(B)
        bd.rounded_rectangle((0, 0, 879, 149), 34, fill=INK2)
        bd.ellipse((30, 35, 110, 115), fill=(52, 199, 89))
        q = clamp((t - s.tt) / .3); bd.line([(50, 76), (50 + 16 * min(1, q * 2), 76 + 16 * min(1, q * 2))], fill=WHITE, width=9)
        if q > .5: bd.line([(66, 92), (66 + 26 * (q - .5) * 2, 92 - 32 * (q - .5) * 2)], fill=WHITE, width=9)
        bd.text((136, 26), "Sonra'ya kaydedildi", font=F(BOLD, 40), fill=WHITE)
        fm = M(30)
        if t >= s.ct:
            u = back((t - s.ct) / .3, 2); bd.text((136, 86), 'kategori:', font=fm, fill=(160, 168, 200))
            w = tw(s.cat, fm) + 30; pxbox(bd, (300, 82, 300 + w * u, 126), fill=RB, step=4)
            if u > .6: bd.text((315, 86), s.cat, font=fm, fill=WHITE)
        else:
            bd.text((136, 86), 'kategorileniyor...', font=fm, fill=(160, 168, 200))
        return B
    def render(s, t):
        A = s.card(); A.alpha_composite(s.grad)
        out = eio(clamp((t - s.fn) / .3))                       # sheet + toast leave upwards
        if out < 1:
            qi = back(clamp((t - s.t0) / .4), 1.4)
            S = s.sheet(t); sh, o = soft_shadow(880, 560, 44, 90, 26)
            y = 120 + (1 - qi) * 300 - out * 1000
            blit(A, sh, 60 - o, y - o, alpha=clamp(qi * 2) * (1 - out)); blit(A, S, 60, y, alpha=clamp(qi * 2) * (1 - out))
            if t >= s.tt:
                u = back((t - s.tt) / .35, 1.8); T = s.toast(t)
                blit(A, T, 60, 710 + (1 - u) * 120 - out * 1000, alpha=clamp((t - s.tt) / .15) * (1 - out))
        if t >= s.fn + .25:                                     # logo + sonra. + store badges (after the sheet has left)
            u = back(clamp((t - s.fn - .25) / .45), 1.8); a = clamp((t - s.fn - .25) / .25)
            blit(A, s.logo_l, CW / 2, 250, scale=.6 + .4 * u, alpha=a, center=True)
            d = ImageDraw.Draw(A); f = F(BLACK, 96); w = tw('sonra.', f)
            d.text(((CW - w) / 2, 430 + (1 - u) * 30), 'sonra.', font=f, fill=INK + (int(255 * a),))
            u2 = eo(clamp((t - s.fn - .45) / .35)); f2 = F(BOLD, 40); tx = "Paylaş › ••• › Sonra'ya Kaydet"
            d.text(((CW - tw(tx, f2)) / 2, 580 + (1 - u2) * 20), tx, font=f2, fill=(70, 76, 100, int(255 * u2)))
            for k, bdg in enumerate(s.badges):
                u3 = back(clamp((t - s.fn - .6 - .12 * k) / .4), 1.8)
                blit(A, bdg, CW / 2 + (k - .5) * 420, 770 + (1 - u3) * 60, alpha=clamp(u3 * 2), center=True)
        return A

TYPES = {'hook': Hook, 'compare': Compare, 'broll': BRoll, 'end': End, 'sonra': Sonra}

def make_bg():
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    for x in range(0, W, 60): d.line((x, 0, x, H), fill=(238, 240, 246), width=2)
    for y in range(0, H, 60): d.line((0, y, W, y), fill=(238, 240, 246), width=2)
    return im.convert('RGBA')

def main():
    spec = json.load(open(sys.argv[1], encoding='utf-8')); out = os.path.abspath(sys.argv[2])
    base = os.path.dirname(os.path.abspath(sys.argv[1])); os.chdir(base)
    def rp(p): return p if os.path.isabs(p) else (os.path.join(base, p) if os.path.exists(os.path.join(base, p)) else os.path.join(ROOT, p))
    text = open(rp(spec['script']), encoding='utf-8').read().strip()
    x16 = load_mono(rp(spec['audio'])); words = align(text, x16)
    dur = len(x16) / 16000 + spec.get('tail', 1.8); N = int(dur * FPS)
    starts, pos = [], 0
    for b in spec['beats']:
        i = 0 if b['at'] == '^' else find_word(words, b['at'], pos); pos = i; starts.append((max(0, words[i][1] - .1) if i else 0, i))
    beats = []
    for k, b in enumerate(spec['beats']):
        t0, i = starts[k]; t1 = starts[k + 1][0] if k + 1 < len(starts) else dur
        bt = TYPES[b['type']](b, words, t0, t1, i); beats.append(bt)
        if k: bt.sfx.append((t0 - .06, 'whoosh_soft', -12))
    P = load_poses(spec.get('avatar_scale', AV_SCALE)); poses, last = [], 'point'
    for b in beats: last = b.pose or last; poses.append(last)
    spf = 16000 // FPS
    rms = np.array([np.sqrt(np.mean(x16[i*spf:(i+1)*spf] ** 2) + 1e-9) if i * spf < len(x16) else 0 for i in range(N)])
    lv = rms / np.percentile(rms[rms > .005], 85); state = np.where(lv > .75, 2, np.where(lv > .3, 1, 0))
    for i in range(1, N - 1):
        if state[i - 1] == state[i + 1] != state[i]: state[i] = state[i - 1]
    # caption pages: 1-3 words, max ~16 chars
    kws = set(norm(k) for k in spec.get('keywords', []))
    pages, cur = [], []
    for wi, w in enumerate(words):
        cur.append(wi); txt = ' '.join(words[j][0] for j in cur)
        if len(cur) >= 3 or len(txt) > 15 or re.search(r'[.,:;!?]$', w[0]): pages.append(cur); cur = []
    if cur: pages.append(cur)
    fcap = F(BLACK, 92)
    BGI = make_bg(); bstart = [b.t0 for b in beats]; shadows = {}
    cmask = round_mask(CW, CH, RAD); csh, co = soft_shadow(CW, CH, RAD, 70, 30)
    tmp = out + '.video.mp4'; PV = os.environ.get('PREVIEW')
    frames = [int(float(x) * FPS) for x in PV.split(',')] if PV else range(N)
    if not PV: pr = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-maxrate', '8M', '-bufsize', '16M', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    def hblur(L, amt):
        if amt < 2: return L
        w = max(8, int(L.size[0] / amt)); return L.resize((w, L.size[1]), Image.BILINEAR).resize(L.size, Image.BILINEAR)
    for fi in frames:
        t = fi / FPS; k = max(j for j, s0 in enumerate(bstart) if s0 <= t) if t >= bstart[0] else 0
        im = BGI.copy(); b = beats[k]
        # visual card (content pushes sideways with motion blur between scenes)
        C = b.render(t)
        if k and t - b.t0 < .32:
            v = eio((t - b.t0) / .32); spd = math.sin(v * math.pi); Cp = beats[k - 1].render(t)
            M_ = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
            blit(M_, hblur(Cp, 1 + 18 * spd), -v * CW, 0); blit(M_, hblur(C, 1 + 18 * spd), (1 - v) * CW, 0); C = M_
        C = C.copy(); C.putalpha(Image.fromarray(np.minimum(np.asarray(C.getchannel('A')), np.asarray(cmask))))
        im.alpha_composite(csh, (CX - co, CY - co)); im.alpha_composite(C, (CX, CY))
        d = ImageDraw.Draw(im)
        # thin progress line under the card (only chrome left)
        d.rounded_rectangle((CX + 60, CY + CH + 14, CX + CW - 60, CY + CH + 20), 3, fill=LINE)
        d.rounded_rectangle((CX + 60, CY + CH + 14, CX + 60 + (CW - 120) * t / dur, CY + CH + 20), 3, fill=RB)
        # captions
        pg = None
        for pi_, pgw in enumerate(pages):
            s0 = words[pgw[0]][1]; e0 = words[pgw[-1]][2]; nxt = words[pages[pi_ + 1][0]][1] if pi_ + 1 < len(pages) else e0 + .6
            if s0 - .05 <= t < min(nxt, e0 + .7): pg = pgw; break
        if pg:
            toks = [(j, words[j][0]) for j in pg]; ws = [tw(x, fcap) for _, x in toks]; gap = 26
            lines, cl, cw = [], [], 0
            for (j, x), w in zip(toks, ws):
                if cl and cw + gap + w > 980: lines.append(cl); cl, cw = [], 0
                cl.append((j, x, w)); cw += w + (gap if len(cl) > 1 else 0)
            lines.append(cl)
            y = CAP_Y + (52 if len(lines) == 1 else 0)
            for ln in lines:
                lw = sum(w for *_, w in ln) + gap * (len(ln) - 1); x = (W - lw) / 2
                for j, txt, w in ln:
                    ws_ = words[j][1]; p0 = words[pg[0]][1]
                    q = back((t - p0 + .05) / .18, 2.2); yy = y + (1 - q) * 22          # whole page pops in once
                    now = ws_ <= t + .02 and (j == pg[-1] or words[j + 1][1] > t + .02)
                    if now:
                        u = back((t - ws_ + .02) / .12, 2.5)
                        pxbox(d, (x - 16, yy + 4 + (1 - u) * 10, x + w + 16, yy + 112), fill=RB, step=8); d.text((x, yy + 6), txt, font=fcap, fill=WHITE)
                    else:
                        d.text((x, yy + 6), txt, font=fcap, fill=INK if ws_ <= t + .02 else (70, 76, 100))
                    x += w + gap
                y += 112
        # avatar, always on
        pose = poses[k]; A = P[pose][state[min(fi, N - 1)]]
        pop = .94 + .06 * back((t - b.t0) / .25, 2.5) if k and poses[k] != poses[k - 1] else 1.0
        sc = pop * (1 + .006 * math.sin(t * 2 * math.pi / 3.4))
        if abs(sc - 1) > .002: A = A.resize((int(A.size[0] * sc), int(A.size[1] * sc)), Image.BILINEAR)
        ax, ay = (W - A.size[0]) // 2, H - A.size[1] + 4
        if pose not in shadows:
            a0 = P[pose][0]; shd = Image.new('RGBA', a0.size, (0, 0, 0, 0)); shd.paste((20, 30, 90, 60), (0, 0), a0); shadows[pose] = shd.filter(ImageFilter.GaussianBlur(20))
        im.alpha_composite(shadows[pose], (ax + 14, min(ay + 12, H - 1))); im.alpha_composite(A, (ax, ay))
        if PV: im.convert('RGB').save(f'{out}_{t:05.2f}.png'); continue
        pr.stdin.write(im.convert('RGB').tobytes())
    if PV: return
    pr.stdin.close(); pr.wait()
    voice = rd(rp(spec['audio'])); n = int(dur * SR) + SR; mix = np.zeros((n, 2), np.float32); mix[:len(voice)] += voice
    events = sorted(e for b in beats for e in b.sfx)
    for tt, name, db in events:
        x = sfx(name)
        if x is None: continue
        s_ = x * (10 ** ((db + spec.get('sfx_db', 0)) / 20)); i0 = int(max(tt, 0) * SR); nn = min(len(s_), n - i0)
        if nn > 0: mix[i0:i0 + nn] += s_[:nn]
    mb = music_bed(dur, voice, spec)
    if mb is not None: mix[:len(mb)] += mb[:n]
    mix = mix[:int(dur * SR)]; pk = np.abs(mix).max(); mix = mix / pk * .9 if pk > .9 else mix
    wp = out + '.mix.wav'; wv = wave.open(wp, 'wb'); wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix * 32767).astype('<i2').tobytes()); wv.close()
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-i', wp, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
                    '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out], check=True)
    os.remove(tmp); os.remove(wp)
    json.dump({'beats': [(type(b).__name__, b.t0, b.t1) for b in beats], 'sfx': events}, open(out + '.json', 'w'), ensure_ascii=False, indent=1)
    print('done', out, f'{dur:.1f}s', len(events), 'sfx')

if __name__ == '__main__':
    main()
