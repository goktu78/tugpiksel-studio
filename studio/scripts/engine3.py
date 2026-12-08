"""tugpiksel v3 engine = v2 identity (royal blue, light bg, top captions, pixel avatar) + "editor" layer:
- full-screen B-roll of REAL screenshots (blurred fill + framed image, Ken Burns, cursor + click ripple, key presses)
- before/after wipe (compare), fast real-shot montage for the hook, collage end card
- push transitions with motion blur, avatar slides away during B-roll
- pro sound: recorded/designed SFX (sfx/pro), lo-fi music bed with voice ducking, loudness -14 LUFS
usage: python3 engine3.py SPEC.json OUT.mp4   (PREVIEW=1.0,4.2 for stills)
Spec = engine2 spec + beat types: montage, broll, compare, collage (+ every engine2 type). See example_spec_v3.json."""
import sys, os, json, re, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine2 as E
from engine2 import (W, H, FPS, ROOT, F, M, BLACK, HEAVY, BOLD, SEMI, MED, REG, RB, RB_D, RB_L, BG, INK, INK2, GRAY, LINE, WHITE,
                     STAGE_Y, STAGE_H, clamp, eo, back, tw, wrap, blit, pxbox, pill, shadow, card, pix_orn, Beat, TYPES,
                     make_bg, SQ, load_poses, align, load_mono, find_word, norm)

TOP = 392                     # B-roll area starts below the caption zone
BH = H - TOP
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eio(u): u = clamp(u); return 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2

def rp_img(p):
    for c in (p, os.path.join(ROOT, p), os.path.join(os.getcwd(), p)):
        if os.path.exists(c): return c
    raise FileNotFoundError(p)

_IMC = {}
def load_img(p):
    if p not in _IMC: _IMC[p] = Image.open(rp_img(p)).convert('RGB')
    return _IMC[p]

def cover(im, w, h, fx=.5, fy=.5):
    r = max(w / im.size[0], h / im.size[1]); vw, vh = w / r, h / r
    cx = min(max(fx * im.size[0], vw / 2), im.size[0] - vw / 2); cy = min(max(fy * im.size[1], vh / 2), im.size[1] - vh / 2)
    bx = (max(0.0, cx - vw / 2), max(0.0, cy - vh / 2), min(im.size[0], cx + vw / 2), min(im.size[1], cy + vh / 2))
    return im.resize((int(w), int(h)), Image.LANCZOS, box=bx)

_BLUR = {}
def blurred_fill(p, w=W, h=BH):
    k = (p, w, h)
    if k not in _BLUR:
        im = cover(load_img(p), w // 4, h // 4).filter(ImageFilter.GaussianBlur(14)).resize((w, h), Image.BICUBIC)
        dark = Image.new('RGB', (w, h), (12, 16, 40)); _BLUR[k] = Image.blend(im, dark, .38).convert('RGBA')
    return _BLUR[k]

def round_mask(w, h, r):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m

def soft_shadow(w, h, r=28, a=110, blur=34):
    im = Image.new('RGBA', (w + 4 * blur, h + 4 * blur), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((2 * blur, 2 * blur + 18, 2 * blur + w, 2 * blur + h + 18), r, fill=(0, 0, 10, a))
    return im.filter(ImageFilter.GaussianBlur(blur)), 2 * blur

def draw_cursor(L, x, y, s=1.0):
    """macOS-like arrow cursor, tip at (x, y)"""
    pts = [(0, 0), (0, 34), (8, 26), (14, 40), (20, 37), (14, 24), (25, 24)]
    sc = 1.55 * s
    P = [(x + px * sc, y + py * sc) for px, py in pts]
    sh = Image.new('RGBA', L.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(a + 3, b + 5) for a, b in P], fill=(0, 0, 0, 90))
    L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    d = ImageDraw.Draw(L); d.polygon(P, fill=(255, 255, 255)); d.line(P + [P[0]], fill=(10, 10, 14), width=3, joint='curve')
    d.polygon([(x + 3 * sc, y + 7 * sc), (x + 3 * sc, y + 27 * sc), (x + 8 * sc, y + 22 * sc), (x + 13 * sc, y + 33 * sc), (x + 16 * sc, y + 32 * sc),
               (x + 11 * sc, y + 21 * sc), (x + 19 * sc, y + 21 * sc)], fill=(10, 10, 14))

def keycap(L, cx, cy, label, pressed, s=1.0):
    f = F(BOLD, int(46 * s)); w = max(150 * s, tw(label, f) + 80 * s); h = 120 * s; p = 10 * s if pressed else 0
    d = ImageDraw.Draw(L)
    sh, o = soft_shadow(int(w), int(h), int(24 * s), 90, 20); L.alpha_composite(sh, (int(cx - w / 2 - o), int(cy - h / 2 - o)))
    d.rounded_rectangle((cx - w / 2, cy - h / 2 + 14 * s, cx + w / 2, cy + h / 2 + 14 * s), int(24 * s), fill=(170, 176, 196))
    d.rounded_rectangle((cx - w / 2, cy - h / 2 + p, cx + w / 2, cy + h / 2 + p), int(24 * s), fill=RB if pressed else WHITE, outline=None if pressed else (210, 214, 228), width=3)
    d.text((cx - tw(label, f) / 2, cy - 30 * s + p), label, font=f, fill=WHITE if pressed else INK)

def chip(L, x, y, title, sub=None, q=1.0):
    if q <= 0: return
    ft = F(HEAVY, 46); fs = F(SEMI, 30)
    w = max(tw(title, ft), tw(sub, fs) if sub else 0) + 64; h = 128 if sub else 92
    B = Image.new('RGBA', (int(w) + 24, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(B)
    pxbox(d, (12, 12, w + 12, h + 12), fill=RB, step=10); d.text((44, 26), title, font=ft, fill=WHITE)
    if sub: d.text((44, 84), sub, font=fs, fill=(214, 224, 255))
    u = back(q, 2); blit(L, B, x, y + (1 - u) * 40, alpha=clamp(q * 2), scale=.9 + .1 * u)

# ======================= full-screen beats =======================
class Full(Beat):
    full = True; avatar = False
    def area(s): return Image.new('RGBA', (W, BH), (0, 0, 0, 0))
    def frame(s, A):
        """A (W x BH) -> W x H layer with rounded top corners"""
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); m = Image.new('L', (W, BH), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, W - 1, BH + 80), 54, fill=255)
        A = A.copy(); A.putalpha(Image.fromarray(np.minimum(np.asarray(A.getchannel('A')), np.asarray(m))))
        L.alpha_composite(A, (0, TOP)); return L

class BRoll(Full):
    """shots: [{path, at, fit: window|cover|phone, focus:[fx,fy], zoom:[z0,z1], cursor:[[fx,fy,at,click?]], hl:[[x,y,w,h,at]],
               keys:[[label, at]]}], chip, sub, credit"""
    def __init__(s, *a):
        super().__init__(*a)
        s.shots = []
        for i, sh in enumerate(s.b['shots']):
            ta = s.t0 if i == 0 else s.at(sh.get('at'), s.t0 + i)
            s.shots.append(dict(sh, ta=ta))
            if i: s.fx(ta - .05, 'swish', -15)
        for i, sh in enumerate(s.shots):
            sh['te'] = s.shots[i + 1]['ta'] if i + 1 < len(s.shots) else s.t1 + .4
            sh['cur'] = [(c[0], c[1], s.at(c[2], sh['ta'] + .5), bool(c[3]) if len(c) > 3 else True) for c in sh.get('cursor', [])]
            for (_, _, tc, click) in sh['cur']:
                if click: s.fx(tc, 'mouse_click', -4)
            sh['keys'] = [(k[0], s.at(k[1], sh['ta'] + .4)) for k in sh.get('keys', [])]
            for _, tk in sh['keys']: s.fx(tk, 'mouse_click', -2)
            sh['hl'] = [(h[:4], s.at(h[4], sh['ta'] + .6)) for h in sh.get('hl', [])]
            for _, th in sh['hl']: s.fx(th, 'pop_soft', -6)
            sh['_fg'] = None
        s.cs = s.at(s.b.get('chip_at'), s.t0 + .35)
    def fg(s, sh):
        """framed foreground image (RGBA) + its image rect inside it"""
        if sh['_fg'] is None:
            im = load_img(sh['path']); fit = sh.get('fit', 'window')
            if fit == 'cover':
                sh['_fg'] = (None, None)
            else:
                maxw, maxh = (980, 1180) if fit == 'window' else (720, 1290)
                r = min(maxw / im.size[0], maxh / im.size[1]); iw, ih = int(im.size[0] * r), int(im.size[1] * r)
                bar = 56 if fit == 'window' and sh.get('chrome', True) else 0
                Fg = Image.new('RGBA', (iw, ih + bar), (0, 0, 0, 0)); d = ImageDraw.Draw(Fg)
                rr = 26 if fit == 'window' else 46
                d.rounded_rectangle((0, 0, iw - 1, ih + bar - 1), rr, fill=(236, 238, 244) if bar else INK2)
                if bar:
                    for i, c in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))): d.ellipse((24 + i * 30, 20, 40 + i * 30, 36), fill=c)
                    if sh.get('url'):
                        fu = M(22, 'Medium'); d.rounded_rectangle((130, 12, iw - 24, 44), 16, fill=WHITE); d.text((150, 15), sh['url'], font=fu, fill=GRAY)
                body = im.resize((iw, ih), Image.LANCZOS).convert('RGBA')
                m = Image.new('L', (iw, ih), 0); ImageDraw.Draw(m).rounded_rectangle((0, -rr if bar else 0, iw - 1, ih - 1), rr, fill=255)
                body.putalpha(m); Fg.alpha_composite(body, (0, bar))
                sh['_fg'] = (Fg, (0, bar, iw, ih))
        return sh['_fg']
    def place(s, sh, t):
        """returns transform: scale z and top-left (ox, oy) of the foreground, image->screen mapper"""
        u = eio((t - sh['ta']) / max(sh['te'] - sh['ta'], .5))
        z0, z1 = sh.get('zoom', [1.0, 1.08]); z = z0 + (z1 - z0) * u
        fx, fy = sh.get('focus', [.5, .5])
        im = load_img(sh['path'])
        if sh.get('fit') == 'cover':
            r = max(W / im.size[0], BH / im.size[1]) * z; vw, vh = W / r, BH / r
            cx = min(max(fx * im.size[0], vw / 2), im.size[0] - vw / 2); cy = min(max(fy * im.size[1], vh / 2), im.size[1] - vh / 2)
            box = (cx - vw / 2, cy - vh / 2)
            return dict(kind='cover', r=r, box=box, map=lambda X, Y: ((X * im.size[0] - box[0]) * r, (Y * im.size[1] - box[1]) * r))
        Fg, (ix, iy, iw, ih) = s.fg(sh)
        fw, fh = Fg.size[0] * z, Fg.size[1] * z
        # pull the focus point toward the centre as we zoom
        px, py = (ix + fx * iw) * z, (iy + fy * ih) * z
        k = (z - 1) / max(z1 - 1, 1e-3) if z1 > 1 else 0
        ox = (W - fw) / 2 + ((W / 2) - ((W - fw) / 2 + px)) * min(k, 1) * .8
        oy = (BH - fh) / 2 - 30 + ((BH / 2 - 30) - ((BH - fh) / 2 - 30 + py)) * min(k, 1) * .8
        return dict(kind='fg', z=z, ox=ox, oy=oy, map=lambda X, Y: (ox + (ix + X * iw) * z, oy + (iy + Y * ih) * z))
    def draw_shot(s, A, sh, t, alpha=1.0, dx=0.0):
        P = s.place(sh, t)
        if P['kind'] == 'cover':
            im = load_img(sh['path']); r = P['r']; bx, by = P['box']
            crop = im.resize((W, BH), Image.BICUBIC, box=(bx, by, bx + W / r, by + BH / r)).convert('RGBA')
            blit(A, crop, dx, 0, alpha=alpha)
        else:
            bg = blurred_fill(sh['path']); blit(A, bg, dx, 0, alpha=alpha)
            Fg, _ = s.fg(sh); z = P['z']
            Fz = Fg.resize((int(Fg.size[0] * z), int(Fg.size[1] * z)), Image.BICUBIC) if abs(z - 1) > .002 else Fg
            shd, o = soft_shadow(Fz.size[0], Fz.size[1], 28, 120, 36)
            blit(A, shd, P['ox'] - o + dx, P['oy'] - o, alpha=alpha); blit(A, Fz, P['ox'] + dx, P['oy'], alpha=alpha)
        return P
    def overlays(s, A, sh, P, t):
        d = ImageDraw.Draw(A); mp = P['map']
        for (hx, hy, hw, hh), th in sh['hl']:
            if t < th: continue
            q = back((t - th) / .35, 2); X0, Y0 = mp(hx, hy); X1, Y1 = mp(hx + hw, hy + hh)
            cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2; X0, X1 = cx + (X0 - cx) * q, cx + (X1 - cx) * q; Y0, Y1 = cy + (Y0 - cy) * q, cy + (Y1 - cy) * q
            d.rounded_rectangle((X0 - 12, Y0 - 12, X1 + 12, Y1 + 12), 18, outline=(255, 214, 10), width=7)
        cur = sh['cur']
        if cur and t >= sh['ta'] + .1:
            prev = (W * .78, BH * .92); pos = prev; sc = 1.0
            for (cx, cy, tc, click) in cur:
                tgt = mp(cx, cy)
                if t < tc:
                    st = max(sh['ta'] + .15, tc - .75); u = eio((t - st) / max(tc - st, .1))
                    pos = (prev[0] + (tgt[0] - prev[0]) * u, prev[1] + (tgt[1] - prev[1]) * u - math.sin(u * math.pi) * 40); break
                pos = tgt; prev = tgt
                if click and t - tc < .55:
                    q = (t - tc) / .55; rr = 18 + 70 * eo(q)
                    d.ellipse((pos[0] - rr, pos[1] - rr, pos[0] + rr, pos[1] + rr), outline=(255, 255, 255, int(230 * (1 - q))), width=6)
                    if t - tc < .12: sc = .82
            if sh.get('touch'):      # phone: finger tap dot, only around the tap itself
                nxt = [c for c in cur if c[2] >= t - .45]
                if nxt and nxt[0][2] - t <= .3:
                    tp = mp(nxt[0][0], nxt[0][1]); a = clamp(1 - abs(t - nxt[0][2]) / .45)
                    r0 = 34 * (sc if t >= nxt[0][2] else 1.15); T = Image.new('RGBA', A.size, (0, 0, 0, 0)); td = ImageDraw.Draw(T)
                    td.ellipse((tp[0] - r0, tp[1] - r0, tp[0] + r0, tp[1] + r0), fill=(255, 255, 255, int(160 * a)), outline=(255, 255, 255, int(240 * a)), width=4)
                    A.alpha_composite(T)
            else:
                draw_cursor(A, pos[0], pos[1], sc)
        for j, (lab, tk) in enumerate(sh['keys']):
            if t < tk - .5: continue
            q = back((t - tk + .5) / .35, 2); pressed = tk <= t < tk + .22
            B = Image.new('RGBA', (W, 220), (0, 0, 0, 0)); keycap(B, W / 2, 100, lab, pressed, 1.25)
            blit(A, B, 0, BH - 470 + (1 - q) * 60, alpha=clamp(q))
    def render(s, t):
        A = s.area()
        i = max(j for j, sh in enumerate(s.shots) if sh['ta'] <= t) if t >= s.shots[0]['ta'] else 0
        sh = s.shots[i]; TRS = .28
        if i > 0 and t - sh['ta'] < TRS:
            v = eio((t - sh['ta']) / TRS); pv = s.shots[i - 1]
            P0 = s.draw_shot(A, pv, t, 1.0, -v * 260)
            P = s.draw_shot(A, sh, t, v, (1 - v) * 260)
        else:
            P = s.draw_shot(A, sh, t)
        s.overlays(A, sh, P, t)
        if s.b.get('chip'):
            chip(A, 44, BH - 250, s.b['chip'], s.b.get('sub'), (t - s.cs) / .4)
        if s.b.get('credit'):
            fc = F(MED, 22); d = ImageDraw.Draw(A); c = s.b['credit']
            d.text((W - 44 - tw(c, fc), BH - 66), c, font=fc, fill=(235, 238, 248, 200))
        return s.frame(A)

class Compare(Full):
    """before/after wipe. before, after (paths), wipe_at, labels [l, r], chip, sub, credit"""
    def __init__(s, *a):
        super().__init__(*a)
        s.wa = s.at(s.b.get('wipe_at'), s.t0 + .5); s.wd = float(s.b.get('wipe_dur', 1.6))
        s.fx(s.wa - .1, 'whoosh_soft', -10); s.fx(s.wa + s.wd - .1, 'chime', -14)
        S = int(s.b.get('size', 900))
        a_ = load_img(s.b['after']); b_ = load_img(s.b['before'])
        s.A = cover(a_, S, S).convert('RGBA')
        s.B = b_.resize((S, S), Image.BICUBIC).convert('RGBA')      # honest: low-res source shown at the same size
        s.S = S; s.cs = s.at(s.b.get('chip_at'), s.t0 + .4)
    def render(s, t):
        A = s.area(); A.alpha_composite(blurred_fill(s.b['after']))
        S = s.S; u = eio((t - s.t0) / max(s.t1 - s.t0, 1)); z = 1 + .05 * u
        Sz = int(S * z); x0 = (W - Sz) // 2; y0 = (BH - Sz) // 2 - 70
        p = .06 + .88 * eio((t - s.wa) / s.wd) if t >= s.wa else .06
        img = s.B.copy(); cut = int(S * p)
        img.paste(s.A.crop((0, 0, cut, S)), (0, 0))
        img = img.resize((Sz, Sz), Image.BICUBIC) if Sz != S else img
        img.putalpha(round_mask(Sz, Sz, 34))
        sh, o = soft_shadow(Sz, Sz, 34, 130, 40); A.alpha_composite(sh, (x0 - o, y0 - o)); A.alpha_composite(img, (x0, y0))
        d = ImageDraw.Draw(A); lx = x0 + Sz * p
        d.rectangle((lx - 3, y0, lx + 3, y0 + Sz), fill=WHITE)
        d.ellipse((lx - 34, y0 + Sz / 2 - 34, lx + 34, y0 + Sz / 2 + 34), fill=WHITE)
        d.polygon([(lx - 8, y0 + Sz / 2 - 13), (lx - 22, y0 + Sz / 2), (lx - 8, y0 + Sz / 2 + 13)], fill=RB)
        d.polygon([(lx + 8, y0 + Sz / 2 - 13), (lx + 22, y0 + Sz / 2), (lx + 8, y0 + Sz / 2 + 13)], fill=RB)
        fl = F(HEAVY, 34); l, r = s.b.get('labels', ['ÖNCESİ', 'SONRASI'])
        for txt, x, right in ((r, x0 + 24, False), (l, x0 + Sz - 24, True)):
            w = tw(txt, fl) + 36; xx = x - w if right else x
            d.rounded_rectangle((xx, y0 + 24, xx + w, y0 + 82), 14, fill=(10, 12, 24, 190)); d.text((xx + 18, y0 + 32), txt, font=fl, fill=WHITE)
        if s.b.get('chip'): chip(A, 44, BH - 250, s.b['chip'], s.b.get('sub'), (t - s.cs) / .4)
        if s.b.get('credit'):
            fc = F(MED, 22); c = s.b['credit']; d.text((W - 44 - tw(c, fc), BH - 66), c, font=fc, fill=(235, 238, 248, 200))
        return s.frame(A)

class Montage(Full):
    """hook: fast cuts between real shots. items: [{path, fit, focus}], every (s), badge, title"""
    def __init__(s, *a):
        super().__init__(*a)
        s.items = s.b['items']; s.ev = float(s.b.get('every', .7))
        n = len(s.items)
        for i in range(1, int((s.t1 - s.t0) / s.ev) + 1): s.fx(s.t0 + i * s.ev - .04, 'swish', -14)
        s.fx(s.t0, 'boom', -8)
    def render(s, t):
        A = s.area(); k = int(max(t - s.t0, 0) / s.ev); it = s.items[k % len(s.items)]
        lt = (t - s.t0) - k * s.ev; z = 1.12 - .08 * eo(lt / s.ev)
        im = load_img(it['path'])
        if it.get('fit', 'cover') == 'cover':
            c = cover(im, int(W * z), int(BH * z), *it.get('focus', [.5, .5])).convert('RGBA')
            A.alpha_composite(c, (int((W - c.size[0]) / 2), int((BH - c.size[1]) / 2)))
        else:
            A.alpha_composite(blurred_fill(it['path']))
            r = min(960 / im.size[0], 1050 / im.size[1]) * z; iw, ih = int(im.size[0] * r), int(im.size[1] * r)
            f = im.resize((iw, ih), Image.LANCZOS).convert('RGBA'); f.putalpha(round_mask(iw, ih, 26))
            sh, o = soft_shadow(iw, ih); A.alpha_composite(sh, ((W - iw) // 2 - o, (BH - ih) // 2 - 40 - o)); A.alpha_composite(f, ((W - iw) // 2, (BH - ih) // 2 - 40))
        if lt < .08:   # flash frame on each cut
            A.alpha_composite(Image.new('RGBA', (W, BH), (255, 255, 255, int(120 * (1 - lt / .08)))))
        d = ImageDraw.Draw(A)
        if s.b.get('badge'):
            q = back((t - s.t0 - .1) / .35, 2); fb = F(BLACK, 190); txt = s.b['badge']; bw = tw(txt, fb) + 90
            B = Image.new('RGBA', (int(bw) + 30, 280), (0, 0, 0, 0)); bd = ImageDraw.Draw(B)
            pxbox(bd, (15, 15, bw + 15, 265), fill=RB, step=14); bd.text((60, 22), txt, font=fb, fill=WHITE)
            blit(A, B, W / 2, BH - 420, scale=.6 + .4 * q, alpha=clamp(q * 2), center=True)
        if s.b.get('title'):
            q = back((t - s.t0 - .25) / .35, 2); ft = F(HEAVY, 64); txt = s.b['title']; w = tw(txt, ft) + 70
            B = Image.new('RGBA', (int(w) + 20, 130), (0, 0, 0, 0)); bd = ImageDraw.Draw(B)
            pxbox(bd, (10, 10, w + 10, 120), fill=WHITE, step=10); bd.text((45, 26), txt, font=ft, fill=INK)
            blit(A, B, W / 2, BH - 230 + (1 - q) * 40, alpha=clamp(q * 2), center=True)
        return s.frame(A)

class Collage(Beat):
    """end card on the stage (avatar visible): real shots fanned as cards + big line. items: [paths], lines, hl_at, sub"""
    full = False; avatar = True
    def __init__(s, *a):
        super().__init__(*a)
        s.ins = [s.t0 + .1 + .14 * i for i in range(len(s.b['items']))]
        for ti in s.ins: s.fx(ti, 'whoosh_soft', -16)
        s.ha = s.at(s.b.get('hl_at'), s.t0 + .6); s.fx(s.ha, 'boom', -12)
        s.cards = []
        for p in s.b['items']:
            im = load_img(p); r = min(460 / im.size[0], 360 / im.size[1]); iw, ih = int(im.size[0] * r), int(im.size[1] * r)
            c = Image.new('RGBA', (iw + 20, ih + 20), (0, 0, 0, 0)); ImageDraw.Draw(c).rounded_rectangle((0, 0, iw + 19, ih + 19), 22, fill=WHITE)
            f = im.resize((iw, ih), Image.LANCZOS).convert('RGBA'); f.putalpha(round_mask(iw, ih, 14)); c.alpha_composite(f, (10, 10))
            s.cards.append(c)
    def render(s, t):
        L = s.layer(); n = len(s.cards)
        for i, (c, ti) in enumerate(zip(s.cards, s.ins)):
            if t < ti: continue
            q = back((t - ti) / .45, 1.6); ang = (i - (n - 1) / 2) * 9 * q; x = W / 2 + (i - (n - 1) / 2) * 310 * q; y = 220 + abs(i - (n - 1) / 2) * 26
            cr = c.rotate(-ang, Image.BICUBIC, expand=True)
            sh, o = soft_shadow(cr.size[0], cr.size[1], 24, 70, 22)
            blit(L, sh, x - cr.size[0] / 2 - o, y - cr.size[1] / 2 - o + (1 - q) * 120, alpha=clamp(q * 2))
            blit(L, cr, x - cr.size[0] / 2, y - cr.size[1] / 2 + (1 - q) * 120, alpha=clamp(q * 2))
        fb = F(BLACK, 104); y = 500
        for txt, kind in s.b.get('lines', []):
            w = tw(txt, fb); x = (W - w) / 2; d = ImageDraw.Draw(L)
            if kind == 'hl':
                u = eo((t - s.ha) / .3)
                if u > 0: pxbox(d, (x - 26, y - 4, x - 26 + (w + 52) * u, y + 122), fill=RB, step=10)
                d.text((x, y), txt, font=fb, fill=WHITE if u > .5 else INK)
            else: d.text((x, y), txt, font=fb, fill=INK)
            y += 128
        if s.b.get('sub'):
            fs = M(32, 'Bold'); sub = s.b['sub']; d = ImageDraw.Draw(L); w = tw(sub, fs) + 40
            d.rounded_rectangle(((W - w) / 2, y + 14, (W + w) / 2, y + 70), 12, outline=RB, width=3); d.text(((W - w) / 2 + 20, y + 22), sub, font=fs, fill=RB)
        return L

T3 = dict(TYPES); T3.update({'broll': BRoll, 'compare': Compare, 'montage': Montage, 'collage': Collage})

# ======================= sound =======================
PRO = {'impact': 'boom', 'whoosh_1': 'whoosh_soft', 'whoosh_2': 'swish', 'whoosh_3': 'whoosh_soft', 'pop': 'pop_soft', 'click': 'mouse_click',
       'click2': 'mouse_click', 'confirm': 'chime', 'ding': 'chime', 'tick': None, 'glitch': None, 'open': 'whoosh_soft', 'close': 'swish',
       'select': 'pop_soft', 'toggle': 'mouse_click', 'drop': 'pop_soft', 'riser': 'riser', 'shutter': 'mouse_click', 'coin': 'chime'}
SR = 44100
def rd(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32).reshape(-1, 2) / 32768
_SFX = {}
def sfx(name):
    n = PRO.get(name, name)
    if n is None: return None
    if n not in _SFX:
        p = f'{ROOT}/sfx/pro/{n}.wav'
        if not os.path.exists(p): p = f'{ROOT}/sfx/{n}.wav'
        x = rd(p); pk = np.abs(x).max() + 1e-9; _SFX[n] = x / pk * .7          # every sfx peak-normalised
    return _SFX[n]

def music_bed(dur, voice, spec):
    p = spec.get('music', f'{ROOT}/sfx/pro/music_lofi.wav')
    if not p or not os.path.exists(p if os.path.isabs(p) else os.path.join(ROOT, p)): return None
    m = rd(p if os.path.isabs(p) else os.path.join(ROOT, p)); n = int(dur * SR) + SR
    xf = int(.5 * SR); out = np.zeros((n, 2), np.float32); pos = 0
    while pos < n:                                     # loop with crossfades
        seg = m.copy(); L = min(len(seg), n - pos)
        if pos: seg[:xf] *= np.linspace(0, 1, xf)[:, None]; out[pos:pos + xf] *= np.linspace(1, 0, xf)[:, None][:min(xf, n - pos)]
        out[pos:pos + L] += seg[:L]; pos += len(seg) - xf
    # ducking from voice envelope
    win = int(.05 * SR); v = np.abs(voice).mean(1); k = len(v) // win
    env = np.zeros(n); e = np.sqrt(np.mean(v[:k * win].reshape(k, win) ** 2, 1)) if k else np.zeros(1)
    act = (e > np.percentile(e, 40) * 1.2).astype(float); sm = np.zeros_like(act); c = 0.0
    for i, a in enumerate(act): c = c + (a - c) * (.6 if a > c else .12); sm[i] = c
    env[:k * win] = np.repeat(sm, win); gain = (1 - .55 * env)[:, None]
    lv = 10 ** (spec.get('music_db', -21) / 20)
    out = out * gain * lv
    fi = int(.4 * SR); out[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo = int(1.4 * SR); end = int(dur * SR); out[end - fo:end] *= np.linspace(1, 0, fo)[:, None]; out[end:] = 0
    return out

# ======================= main =======================
def main():
    spec = json.load(open(sys.argv[1], encoding='utf-8')); out = os.path.abspath(sys.argv[2])
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    def rp(p): return p if os.path.isabs(p) else (os.path.join(base, p) if os.path.exists(os.path.join(base, p)) else os.path.join(ROOT, p))
    os.chdir(base)
    text = open(rp(spec['script']), encoding='utf-8').read().strip()
    x16 = load_mono(rp(spec['audio'])); words = align(text, x16)
    dur = len(x16) / 16000 + spec.get('tail', 1.0); N = int(dur * FPS)
    starts, pos = [], 0
    for b in spec['beats']:
        i = 0 if b['at'] == '^' else find_word(words, b['at'], pos); pos = i
        starts.append((max(0, words[i][1] - 0.12) if i else 0, i))
    beats = []
    for k, b in enumerate(spec['beats']):
        t0, i = starts[k]; t1 = starts[k + 1][0] if k + 1 < len(starts) else dur
        bt = T3[b['type']](b, words, t0, t1, i)
        bt.full = getattr(bt, 'full', False); bt.avatar = b.get('avatar', getattr(bt, 'avatar', True) if bt.full is False else False)
        if b['type'] in ('broll', 'compare', 'montage'): bt.avatar = b.get('avatar', False)
        beats.append(bt)
        if k: bt.sfx.append((t0 - .06, 'whoosh_soft', -13))
    AS = spec.get('avatar_scale', 0.54); P = load_poses(AS)
    poses, last = [], 'point'
    for b in beats: last = b.pose or last; poses.append(last)
    spf = 16000 // FPS
    rms = np.array([np.sqrt(np.mean(x16[i*spf:(i+1)*spf] ** 2) + 1e-9) if i * spf < len(x16) else 0 for i in range(N)])
    ref = np.percentile(rms[rms > .005], 85); lv = rms / ref
    state = np.where(lv > .75, 2, np.where(lv > .3, 1, 0))
    for i in range(1, N - 1):
        if state[i - 1] == state[i + 1] != state[i]: state[i] = state[i - 1]
    kws = set(norm(k) for k in spec.get('keywords', []))
    pages, cur = [], []
    for wi, w in enumerate(words):
        cur.append(wi); txt = ' '.join(words[j][0] for j in cur)
        if len(cur) >= 4 or len(txt) > 24 or re.search(r'[.,:;!?]$', w[0]): pages.append(cur); cur = []
    if cur: pages.append(cur)
    fcap = F(BOLD, 70); fkw = F(HEAVY, 66)
    BGI = make_bg(); topic = spec.get('topic', ''); ftop = F(HEAVY, 38); bstart = [b.t0 for b in beats]
    shadows = {}; tmp = out + '.video.mp4'
    PV = os.environ.get('PREVIEW')
    frames = [int(float(x) * FPS) for x in PV.split(',')] if PV else range(N)
    if not PV: pr = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-maxrate', '8M', '-bufsize', '16M', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    TR = .3
    def hide_at(t):
        """0 = avatar fully visible, 1 = hidden; eased around beat boundaries"""
        k = max(j for j, s0 in enumerate(bstart) if s0 <= t) if t >= bstart[0] else 0
        h = 0.0 if beats[k].avatar else 1.0
        if k > 0:
            hp = 0.0 if beats[k - 1].avatar else 1.0; u = eio((t - beats[k].t0) / .35); h = hp + (h - hp) * u
        return h
    def stage_frame(b, t):
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); blit(L, b.render(t), 0, STAGE_Y + 5 * math.sin(t * 1.4)); return L
    def hblur(L, amt):
        if amt < 2: return L
        k = max(1, int(amt)); w = max(8, W // k)
        return L.resize((w, H), Image.BILINEAR).resize((W, H), Image.BILINEAR)
    for fi in frames:
        t = fi / FPS
        k = max(j for j, s0 in enumerate(bstart) if s0 <= t) if t >= bstart[0] else 0
        im = BGI.copy().convert('RGBA'); d = ImageDraw.Draw(im)
        for (sx, sy, sz, ph, kind) in SQ:
            yy = (sy - t * 14 * (sz / 18)) % H; xx = sx + 10 * math.sin(t * .6 + ph)
            d.rectangle((xx, yy, xx + sz, yy + sz), fill=RB_L if kind else (226, 232, 252))
        b = beats[k]
        cur_L = b.render(t) if b.full else stage_frame(b, t)
        if k > 0 and t - b.t0 < TR:
            v = eio((t - b.t0) / TR); pb = beats[k - 1]
            prev_L = pb.render(t) if pb.full else stage_frame(pb, t)
            spd = math.sin(v * math.pi)                       # 0 -> 1 -> 0 : blur strongest mid-push
            blit(im, hblur(prev_L, 1 + 22 * spd), -v * W * .55, 0, alpha=1 - v * .7)
            blit(im, hblur(cur_L, 1 + 22 * spd), (1 - v) * W * .55, 0, alpha=min(1, v * 1.6))
        else:
            im.alpha_composite(cur_L)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, W, 8), fill=LINE); d.rectangle((0, 0, int(W * t / dur), 8), fill=RB)
        if topic:
            w, h = pill(d, 56, 60, topic, ftop, fill=RB, padx=24, step=7); pix_orn(d, 56 + w + 14, 64, RB, 9)
        n = len(beats); sq, gp = 16, 8; x0 = W - 56 - n * sq - (n - 1) * gp
        for j in range(n):
            s2 = sq + (4 * math.sin(t * 6) if j == k else 0); cx = x0 + j * (sq + gp) + sq / 2
            d.rectangle((cx - s2 / 2, 84 - s2 / 2, cx + s2 / 2, 84 + s2 / 2), fill=RB if j <= k else LINE)
        fh = M(24, 'Medium'); d.text((W - 56 - tw('@tugpiksel', fh), 104), '@tugpiksel', font=fh, fill=GRAY)
        # captions (word-by-word pop)
        pg = None
        for pi_, pgw in enumerate(pages):
            s0 = words[pgw[0]][1]; e0 = words[pgw[-1]][2]
            nxt = words[pages[pi_ + 1][0]][1] if pi_ + 1 < len(pages) else e0 + .5
            if s0 - .06 <= t < min(nxt, e0 + .6): pg = pgw; ps = s0; break
        if pg:
            toks = []
            for j in pg:
                wtxt = words[j][0]; iskw = norm(wtxt) in kws
                toks.append((j, wtxt, iskw, tw(wtxt, fkw if iskw else fcap) + (36 if iskw else 0)))
            lines, cl, cw = [], [], 0
            for tk in toks:
                if cl and cw + 20 + tk[3] > 960: lines.append(cl); cl, cw = [], 0
                cl.append(tk); cw += tk[3] + (20 if cl[:-1] else 0)
            lines.append(cl)
            y = 178 + (40 if len(lines) == 1 else 0)
            for ln in lines:
                lw = sum(tk[3] for tk in ln) + 20 * (len(ln) - 1); x = (W - lw) / 2
                for j, wtxt, iskw, ww in ln:
                    ws = words[j][1]; said = ws <= t + .03; cur_ = said and (j == pg[-1] or words[j + 1][1] > t)
                    q = back((t - ws + .03) / .14, 2.2) if said else 0; dy = (1 - q) * 14 if said else 0
                    if iskw and said:
                        pxbox(d, (x, y + 2 + dy, x + ww, y + 92 + dy), fill=RB, step=7); d.text((x + 18, y + 8 + dy), wtxt, font=fkw, fill=WHITE)
                    else:
                        col = (RB if cur_ else INK) if said else (190, 195, 210)
                        d.text((x, y + 6 + dy), wtxt, font=fkw if iskw else fcap, fill=col)
                    x += ww + 20
                y += 100
        # avatar (slides away during B-roll)
        hd = hide_at(t)
        if hd < .999:
            pose = poses[k] if beats[k].avatar or k == 0 else poses[k - 1]
            A = P[pose][state[min(fi, N - 1)]]; sc = 1 + .006 * math.sin(t * 2 * math.pi / 3.4)
            if abs(sc - 1) > .002: A = A.resize((int(A.size[0] * sc), int(A.size[1] * sc)), Image.BILINEAR)
            ax, ay = (W - A.size[0]) // 2, int(H - A.size[1] + 4 + hd * (A.size[1] + 40))
            if pose not in shadows:
                a0 = P[pose][0]; shd = Image.new('RGBA', a0.size, (0, 0, 0, 0)); shd.paste((20, 30, 90, 70), (0, 0), a0)
                shadows[pose] = shd.filter(ImageFilter.GaussianBlur(22))
            im.alpha_composite(shadows[pose], (ax + 18, min(ay + 14, H - 1)))
            im.alpha_composite(A, (ax, ay))
        if PV: im.convert('RGB').save(f'{out}_{t:05.2f}.png'); continue
        pr.stdin.write(im.convert('RGB').tobytes())
    if PV: return
    pr.stdin.close(); pr.wait()
    # ---- audio: voice + pro sfx + ducked music, then loudness -14 LUFS
    voice = rd(rp(spec['audio'])); n = int(dur * SR) + SR
    mix = np.zeros((n, 2), np.float32); mix[:len(voice)] += voice
    events = sorted(e for b in beats for e in b.sfx)
    for tt, name, db in events:
        x = sfx(name)
        if x is None: continue
        s_ = x * (10 ** ((db + spec.get('sfx_db', 0)) / 20)); i0 = int(max(tt, 0) * SR); nn = min(len(s_), n - i0)
        if nn > 0: mix[i0:i0 + nn] += s_[:nn]
    mb = music_bed(dur, voice, spec)
    if mb is not None: mix[:len(mb)] += mb[:n]
    mix = mix[:int(dur * SR)]; pk = np.abs(mix).max(); mix = mix / pk * .9 if pk > .9 else mix
    wp = out + '.mix.wav'; wv = wave.open(wp, 'wb'); wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR)
    wv.writeframes((mix * 32767).astype('<i2').tobytes()); wv.close()
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-i', wp, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out], check=True)
    os.remove(tmp); os.remove(wp)
    json.dump({'words': words, 'beats': [(type(b).__name__, b.t0, b.t1) for b in beats], 'sfx': events}, open(out + '.json', 'w'), ensure_ascii=False, indent=1)
    print('done', out, f'{dur:.1f}s', len(events), 'sfx')

if __name__ == '__main__':
    main()
