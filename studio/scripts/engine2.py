"""tugpiksel v2 engine - royal blue, light, pixel motif. usage: python3 engine2.py SPEC.json OUT.mp4
Spec: audio, script, topic, tail, keywords[], beats[{at, type, pose, ...}]"""
import sys, os, json, re, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import align, load_mono, find_word, norm

W, H, FPS = 1080, 1920, 30
ROOT = os.environ.get('STUDIO', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FD = '/usr/share/fonts/opentype/inter/'
def F(n, s): return ImageFont.truetype(FD + n, s)
def M(s, w='Bold'): return ImageFont.truetype(f'{ROOT}/fonts/JetBrainsMono-{w}.ttf', s)
BLACK, HEAVY, BOLD, SEMI, MED, REG = 'InterDisplay-Black.otf', 'InterDisplay-ExtraBold.otf', 'InterDisplay-Bold.otf', 'Inter-SemiBold.otf', 'Inter-Medium.otf', 'Inter-Regular.otf'

RB, RB_D, RB_L, RB_XL = (35, 72, 230), (22, 44, 160), (214, 224, 255), (236, 241, 255)
BG, INK, INK2, GRAY, LINE = (245, 246, 250), (16, 19, 36), (26, 30, 52), (122, 128, 148), (226, 230, 240)
WHITE, GRN, RED, ORG = (255, 255, 255), (20, 170, 105), (230, 60, 60), (240, 140, 40)
STAGE_Y, STAGE_H = 400, 880

def clamp(u): return min(max(u, 0.0), 1.0)
def eo(u, p=3): return 1 - (1 - clamp(u)) ** p
def back(u, s=1.7): u = clamp(u) - 1; return 1 + (s + 1) * u ** 3 + s * u ** 2
_D = ImageDraw.Draw(Image.new('RGB', (1, 1)))
def tw(s, f): return _D.textlength(s, font=f)

def wrap(s, f, maxw):
    out, cur = [], ''
    for w in s.split():
        t = (cur + ' ' + w).strip()
        if tw(t, f) <= maxw or not cur: cur = t
        else: out.append(cur); cur = w
    if cur: out.append(cur)
    return out

def wrap_chars(s, f, maxw):
    out, cur = [], ''
    for ch in s:
        if tw(cur + ch, f) > maxw: out.append(cur); cur = ch
        else: cur += ch
    out.append(cur); return out

def blit(base, layer, x, y, alpha=1.0, scale=1.0, center=False):
    if alpha <= 0.01 or scale <= 0.01: return
    l = layer
    if abs(scale - 1) > 0.003:
        l = l.resize((max(1, int(l.size[0] * scale)), max(1, int(l.size[1] * scale))), Image.BICUBIC)
    if alpha < 0.999:
        a = np.asarray(l.getchannel('A')).astype(np.float32) * alpha
        l = l.copy(); l.putalpha(Image.fromarray(a.astype('uint8')))
    if center: x, y = x - l.size[0] / 2, y - l.size[1] / 2
    base.alpha_composite(l, (int(x), int(y))) if base.mode == 'RGBA' else base.paste(l, (int(x), int(y)), l)

def pxbox(d, box, fill=None, step=6, outline=None, width=0):
    """rectangle with 2-step pixel staircase corners"""
    x0, y0, x1, y1 = box; s = step
    pts = [(x0 + 2*s, y0), (x1 - 2*s, y0), (x1 - 2*s, y0 + s), (x1 - s, y0 + s), (x1 - s, y0 + 2*s), (x1, y0 + 2*s),
           (x1, y1 - 2*s), (x1 - s, y1 - 2*s), (x1 - s, y1 - s), (x1 - 2*s, y1 - s), (x1 - 2*s, y1),
           (x0 + 2*s, y1), (x0 + 2*s, y1 - s), (x0 + s, y1 - s), (x0 + s, y1 - 2*s), (x0, y1 - 2*s),
           (x0, y0 + 2*s), (x0 + s, y0 + 2*s), (x0 + s, y0 + s), (x0 + 2*s, y0 + s)]
    d.polygon(pts, fill=fill, outline=outline, width=width)

def pill(d, x, y, s, f, fill=RB, col=WHITE, padx=22, h=None, step=6):
    a, b = f.getmetrics(); hh = h or int((a + b) * 1.35); w = tw(s, f) + 2 * padx
    pxbox(d, (x, y, x + w, y + hh), fill=fill, step=step)
    d.text((x + padx, y + (hh - (a + b)) / 2 + 1), s, font=f, fill=col); return w, hh

_SH = {}
def shadow(w, h, r=30, a=46, blur=26):
    k = (w, h, r, a)
    if k not in _SH:
        im = Image.new('RGBA', (w + 4 * blur, h + 4 * blur), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle((2 * blur, 2 * blur, 2 * blur + w, 2 * blur + h), r, fill=(20, 30, 80, a))
        _SH[k] = (im.filter(ImageFilter.GaussianBlur(blur)), 2 * blur)
    return _SH[k]

def card(L, box, r=30, fill=WHITE, sh=True, outline=None):
    x0, y0, x1, y1 = [int(v) for v in box]
    if sh:
        s, o = shadow(x1 - x0, y1 - y0, r); L.alpha_composite(s, (x0 - o, y0 - o + 16))
    d = ImageDraw.Draw(L); d.rounded_rectangle((x0, y0, x1, y1), r, fill=fill, outline=outline, width=2 if outline else 0)
    return d

def pix_orn(d, x, y, col=RB, s=10):
    for dx, dy in ((0, 0), (s, 0), (0, s), (2 * s, 0), (0, 2 * s)): d.rectangle((x + dx, y + dy, x + dx + s - 2, y + dy + s - 2), fill=col)

def icon_check(d, cx, cy, r, col, w=10, p=1.0):
    a = (cx - r * .55, cy + r * .02); b = (cx - r * .15, cy + r * .42); c = (cx + r * .6, cy - r * .42)
    if p <= 0: return
    if p < .4:
        q = p / .4; d.line([a, (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)], fill=col, width=w)
    else:
        q = (p - .4) / .6; d.line([a, b, (b[0] + (c[0] - b[0]) * q, b[1] + (c[1] - b[1]) * q)], fill=col, width=w, joint='curve')

def icon_x(d, cx, cy, r, col, w=10):
    d.line((cx - r, cy - r, cx + r, cy + r), fill=col, width=w); d.line((cx - r, cy + r, cx + r, cy - r), fill=col, width=w)

def wave_icon(d, x, y, s, col):
    hs = [.35, .7, 1, .55, .85, .4]; bw = s / 11
    for i, h in enumerate(hs):
        cx = x + bw * (1 + 1.8 * i); hh = s * h * .8
        d.rounded_rectangle((cx, y + (s - hh) / 2, cx + bw, y + (s + hh) / 2), int(bw / 2), fill=col)

# ======================= beats =======================
class Beat:
    captions = True
    def __init__(s, b, words, t0, t1, idx):
        s.b, s.words, s.t0, s.t1, s.idx = b, words, t0, t1, idx; s.sfx = []
        s.pose = b.get('pose')
    def at(s, phrase, default=None):
        if phrase is None: return default if default is not None else s.t0
        if isinstance(phrase, (int, float)): return s.t0 + phrase
        try: return s.words[find_word(s.words, phrase, s.idx)][1]
        except ValueError:
            if default is not None: return default
            raise
    def fx(s, t, name, db=-6): s.sfx.append((t, name, db))
    def layer(s): return Image.new('RGBA', (W, STAGE_H), (0, 0, 0, 0))

class Big(Beat):
    """lines: [[text, null|'hl'|'mono']], sub: optional mono chip, hl_at"""
    def __init__(s, *a):
        super().__init__(*a); b = s.b
        s.hl_at = s.at(b.get('hl_at'), s.t0 + .25)
        s.fx(s.t0, b.get('sfx', 'impact'), -5); s.fx(s.hl_at - .05, 'whoosh_2', -12)
        s.size = b.get('size', 124)
    def render(s, t):
        L = s.layer(); d = ImageDraw.Draw(L); f = F(BLACK, s.size)
        lines = s.b['lines']; lh = int(s.size * 1.18)
        for _ in range(4):
            if max(tw(x[0], f) + (60 if x[1] else 0) for x in lines) <= 960: break
            s.size = int(s.size * .9); f = F(BLACK, s.size); lh = int(s.size * 1.18)
        tot = lh * len(lines) + (110 if s.b.get('sub') else 0); y = (STAGE_H - tot) / 2 - 20
        for k, (txt, kind) in enumerate(lines):
            u = eo((t - s.t0 - k * .08) / .3); w = tw(txt, f); x = (W - w) / 2
            yy = y + k * lh + (1 - u) * 50
            if kind == 'hl':
                p = eo((t - s.hl_at) / .28)
                if p > 0:
                    pxbox(d, (x - 30, yy + 6, x - 30 + (w + 60) * p, yy + lh - 4), fill=RB, step=10)
                col = WHITE if p > .5 else INK
                if u > 0: d.text((x, yy + (lh - s.size * 1.2) / 2 + 4), txt, font=f, fill=col + (int(255 * u),))
                if p >= 1:  # pixel burst
                    q = clamp((t - s.hl_at - .28) / .5)
                    for i, (dx, dy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1), (0, -1.3), (1.3, 0))):
                        r = 30 + 90 * eo(q); sz = 14 * (1 - q)
                        if sz > 1:
                            cx = W / 2 + dx * (w / 2 + r * .6); cy = yy + lh / 2 + dy * (lh / 2 + r * .4)
                            d.rectangle((cx - sz, cy - sz, cx + sz, cy + sz), fill=RB)
            else:
                if u > 0: d.text((x, yy + (lh - s.size * 1.2) / 2 + 4), txt, font=f, fill=INK + (int(255 * u),))
        if s.b.get('sub'):
            u = eo((t - s.t0 - .35) / .3); fm = M(40); w = tw(s.b['sub'], fm) + 44
            if u > 0:
                yy = y + lh * len(lines) + 30 + (1 - u) * 30
                pxbox(d, ((W - w) / 2, yy, (W + w) / 2, yy + 70), fill=WHITE, outline=RB, width=3, step=6)
                d.text(((W - w) / 2 + 22, yy + 12), s.b['sub'], font=fm, fill=RB)
        return L

class Chat(Beat):
    """title, msgs: [{from: me|ai, text?, file?, at, bad?}]"""
    def __init__(s, *a):
        super().__init__(*a)
        s.msgs = []
        for m in s.b['msgs']:
            ta = s.at(m.get('at'), s.t0 + .2); s.msgs.append((m, ta))
            s.fx(ta, 'pop', -7)
            if m.get('bad'): s.fx(ta + .35, 'error', -9)
    def bubble(s, m, maxw=620):
        me = m['from'] == 'me'; f = F(MED, 38)
        if m.get('file'):
            fm = M(32); w = 140 + tw(m['file'], fm); B = Image.new('RGBA', (int(w), 110), (0, 0, 0, 0)); d = ImageDraw.Draw(B)
            d.rounded_rectangle((0, 0, w - 1, 109), 26, fill=RB if me else (238, 240, 246))
            d.rounded_rectangle((18, 18, 92, 92), 16, fill=WHITE if me else RB_L); wave_icon(d, 22, 26, 66, RB)
            d.text((112, 20), m['file'], font=fm, fill=WHITE if me else INK)
            d.text((112, 62), m.get('meta', '12:48 · 18 MB'), font=F(MED, 24), fill=(200, 210, 255) if me else GRAY)
            return B
        lines = wrap(m['text'], f, maxw - 60); a, b = f.getmetrics(); lh = a + b + 6
        w = max(tw(x, f) for x in lines) + 60; h = lh * len(lines) + 40
        B = Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0)); d = ImageDraw.Draw(B)
        d.rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=RB if me else (238, 240, 246))
        for i, x in enumerate(lines): d.text((30, 20 + i * lh), x, font=f, fill=WHITE if me else INK)
        return B
    def render(s, t):
        L = s.layer(); box = (70, 30, 1010, 720); d = card(L, box, 34)
        d.rounded_rectangle((70, 30, 1010, 140), 34, fill=WHITE); d.line((70, 140, 1010, 140), fill=LINE, width=2)
        d.ellipse((104, 55, 164, 115), fill=RB); pix_orn(d, 120, 72, WHITE, 9)
        d.text((184, 54), s.b.get('title', 'Asistan'), font=F(BOLD, 38), fill=INK)
        d.text((184, 98), 'çevrimiçi', font=F(MED, 24), fill=GRN)
        y = 175
        for m, ta in s.msgs:
            me = m['from'] == 'me'
            if m['from'] == 'ai' and ta - .55 < t < ta:  # typing dots
                d.rounded_rectangle((110, y, 250, y + 80), 26, fill=(238, 240, 246))
                for i in range(3):
                    ph = (t * 3 + i * .3) % 1; dy = -6 * math.sin(ph * math.pi)
                    d.ellipse((140 + i * 32, y + 32 + dy, 158 + i * 32, y + 50 + dy), fill=GRAY)
            if t < ta: continue
            B = s.bubble(m); u = back((t - ta) / .3, 2.2)
            x = 1010 - 40 - B.size[0] if me else 110
            blit(L, B, x + B.size[0] / 2, y + B.size[1] / 2, alpha=clamp((t - ta) / .12), scale=.7 + .3 * u, center=True)
            if m.get('bad') and t > ta + .35:
                q = back((t - ta - .35) / .25, 2.5); cx, cy = x + B.size[0] + 10, y + 10
                r = 30 * q; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED); icon_x(d, cx, cy, 11 * q, WHITE, 6)
            y += B.size[1] + 26
        return L

class Flow(Beat):
    """inputs: [[filename, at]], tool, go_at"""
    def __init__(s, *a):
        super().__init__(*a)
        s.ins = [(n, s.at(a_, s.t0 + .2 + .25 * i)) for i, (n, a_) in enumerate(s.b['inputs'])]
        for _, ta in s.ins: s.fx(ta, 'pop', -8)
        s.go = s.at(s.b.get('go_at'), s.ins[-1][1] + .5); s.fx(s.go, 'confirm', -7)
    def render(s, t):
        L = s.layer(); d = ImageDraw.Draw(L); fm = M(32)
        go = eo((t - s.go) / .45)
        for i, (n, ta) in enumerate(s.ins):
            if t < ta: continue
            cx = 290 + (i % 2) * 500; cy = 110 + (i // 2) * 170
            tx, ty = W / 2, 650; cx = cx + (tx - cx) * go; cy = cy + (ty - cy) * go
            B = Image.new('RGBA', (460, 130), (0, 0, 0, 0)); card(B, (20, 10, 440, 112), 24, sh=False, outline=LINE)
            bd = ImageDraw.Draw(B); bd.rounded_rectangle((40, 26, 110, 96), 16, fill=RB_L); wave_icon(bd, 44, 33, 62, RB)
            bd.text((130, 42), n, font=fm, fill=INK)
            sh, o = shadow(420, 102, 24, 40, 18)
            u = back((t - ta) / .3, 2)
            sc = (.6 + .4 * u) * (1 - .7 * go); al = 1 - go * .9
            blit(L, sh, cx, cy + 14, alpha=al, scale=sc, center=True); blit(L, B, cx, cy, alpha=al, scale=sc, center=True)
        # arrow
        for k in range(4):
            yy = 410 + k * 34; on = ((t * 4 - k) % 4) < 1 and t > s.ins[-1][1]
            d.rectangle((W / 2 - 9, yy, W / 2 + 9, yy + 18), fill=RB if on else RB_L)
        # tool box
        pulse = 1 + .05 * math.sin(clamp((t - s.go) / .5) * math.pi) if t > s.go else 1
        bw, bh = 700 * pulse, 190 * pulse; x0, y0 = (W - bw) / 2, 650 - bh / 2
        sh, o = shadow(int(bw), int(bh), 30, 70, 28); L.alpha_composite(sh, (int(x0 - o), int(y0 - o + 18)))
        pxbox(d, (x0, y0, x0 + bw, y0 + bh), fill=RB if go > .2 else RB_D, step=12)
        pix_orn(d, x0 + 34, y0 + 34, WHITE, 11)
        f = M(52, 'ExtraBold'); name = s.b['tool']; d.text(((W - tw(name, f)) / 2, y0 + bh / 2 - 36), name, font=f, fill=WHITE)
        if go > 0:
            q = clamp((t - s.go - .3) / .4)
            fl = M(30); lab = s.b.get('tool_sub', 'çalışıyor...') if q < 1 else s.b.get('done', 'hazır ✓')
            d.text(((W - tw(lab, fl)) / 2, y0 + bh + 26), lab, font=fl, fill=RB)
        return L

class Transcript(Beat):
    """title, lines: [[time, speaker, text, at]]"""
    def __init__(s, *a):
        super().__init__(*a)
        s.ls = [(ln, s.at(ln[3] if len(ln) > 3 else None, s.t0 + .25 + .6 * i)) for i, ln in enumerate(s.b['lines'])]
        for ln, ta in s.ls:
            for k in range(0, 5): s.fx(ta + k * .1, 'tick', -16)
    def render(s, t):
        L = s.layer(); d = card(L, (70, 40, 1010, 840), 34)
        d.text((112, 78), s.b.get('title', 'transkript'), font=M(32), fill=GRAY)
        pill(d, 820, 70, 'REC', M(26), fill=RED if int(t * 2) % 2 else (240, 120, 120), padx=16)
        d.line((112, 140, 968, 140), fill=LINE, width=2)
        cols = {}; pal = [RB, ORG, GRN]
        y = 175; f = F(MED, 36); fm = M(28)
        for ln, ta in s.ls:
            tm, spk, txt = ln[0], ln[1], ln[2]
            if spk not in cols: cols[spk] = pal[len(cols) % 3]
            if t < ta: break
            u = eo((t - ta) / .25)
            d.text((112, y + 6), tm, font=fm, fill=GRAY + (int(255 * u),))
            w, h = pill(d, 230, y, spk, F(BOLD, 30), fill=cols[spk], padx=16, h=52)
            n = int(len(txt) * clamp((t - ta - .1) / .6))
            lines = wrap(txt[:n], f, 940 - 260 - 40)
            for i, x in enumerate(lines): d.text((230, y + 66 + i * 48), x, font=f, fill=INK)
            y += 66 + max(1, len(wrap(txt, f, 640))) * 48 + 30
        return L

class Checklist(Beat):
    """title, items: [[text, at, tag?]]"""
    def __init__(s, *a):
        super().__init__(*a)
        s.its = [(it, s.at(it[1] if len(it) > 1 else None, s.t0 + .3 + .5 * i)) for i, it in enumerate(s.b['items'])]
        for _, ta in s.its: s.fx(ta, 'pop', -6); s.fx(ta + .15, 'tick', -12)
    def render(s, t):
        n = len(s.its); rowh = min(150, 640 // n); top = 40; hgt = 150 + rowh * n
        top = (STAGE_H - hgt) / 2
        L = s.layer(); d = card(L, (70, top, 1010, top + hgt), 34)
        d.text((112, top + 44), s.b.get('title', 'Neler yapıyor?'), font=F(BOLD, 44), fill=INK)
        done = sum(1 for _, ta in s.its if t >= ta)
        pill(d, 860, top + 40, f'{done}/{n}', M(32), fill=RB if done == n else RB_L, col=WHITE if done == n else RB, padx=18)
        for i, (it, ta) in enumerate(s.its):
            y = top + 140 + i * rowh; on = t >= ta; u = eo((t - ta) / .3)
            d.line((112, y, 968, y), fill=LINE, width=2)
            cy = y + rowh / 2; bx = 112
            pxbox(d, (bx, cy - 32, bx + 64, cy + 32), fill=RB if on else WHITE, outline=None if on else LINE, width=3, step=5)
            if on: icon_check(d, bx + 32, cy, 26, WHITE, 8, clamp((t - ta) / .25))
            f = F(BOLD if on else MED, 44); col = INK if on else (175, 180, 196)
            d.text((bx + 96 + (1 - u) * 20 * on, cy - 30), it[0], font=f, fill=col)
            if len(it) > 2 and it[2] and on:
                fm = M(28); w = tw(it[2], fm) + 32
                pxbox(d, (968 - w, cy - 26, 968, cy + 26), fill=RB_XL, step=5); d.text((968 - w + 16, cy - 19), it[2], font=fm, fill=RB)
        return L

class Terminal(Beat):
    """cmd, type_at, out: [[text, at]], badge"""
    def __init__(s, *a):
        super().__init__(*a)
        s.ta = s.at(s.b.get('type_at'), s.t0 + .2); s.cps = s.b.get('cps', 34)
        s.tend = s.ta + len(s.b['cmd']) / s.cps
        tt = s.ta
        while tt < s.tend: s.fx(tt, 'tick', -15); tt += .09
        s.fx(s.tend + .05, 'click', -8)
        s.outs = [(o[0], max(s.at(o[1] if len(o) > 1 else None, s.tend + .35), s.tend + .2)) for o in s.b.get('out', [])]
        for _, ta in s.outs: s.fx(ta, 'confirm', -8)
    def render(s, t):
        L = s.layer(); top, bot = 120, 760
        d = card(L, (70, top, 1010, bot), 30, fill=INK2)
        d.rounded_rectangle((70, top, 1010, top + 76), 30, fill=(38, 43, 70)); d.rectangle((70, top + 46, 1010, top + 76), fill=(38, 43, 70))
        for i, c in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))): d.ellipse((104 + i * 40, top + 26, 128 + i * 40, top + 50), fill=c)
        fm = M(26, 'Medium'); d.text(((W - tw('terminal', fm)) / 2, top + 22), 'terminal', font=fm, fill=(150, 158, 190))
        f = M(36); n = int(len(s.b['cmd']) * clamp((t - s.ta) / (s.tend - s.ta)))
        lines = wrap_chars('$ ' + s.b['cmd'][:n], f, 840)
        y = top + 116
        for i, x in enumerate(lines):
            if i == 0: d.text((112, y), '$', font=f, fill=(130, 160, 255)); d.text((112 + tw('$ ', f), y), x[2:], font=f, fill=WHITE)
            else: d.text((112, y), x, font=f, fill=WHITE)
            y += 52
        if t < s.tend + .2 and int(t * 2.5) % 2 == 0:
            cx = 112 + tw(lines[-1], f); d.rectangle((cx + 4, y - 50, cx + 24, y - 8), fill=(130, 160, 255))
        y += 24
        for txt, ta in s.outs:
            if t < ta: continue
            u = eo((t - ta) / .2)
            d.text((112, y), '✓', font=f, fill=(80, 220, 140)); d.text((160, y), txt, font=f, fill=(80, 220, 140) + (int(255 * u),)); y += 56
        if s.b.get('badge') and s.outs and t > s.outs[-1][1] + .1:
            q = back((t - s.outs[-1][1] - .1) / .3, 2.5); B = Image.new('RGBA', (420, 120), (0, 0, 0, 0)); bd = ImageDraw.Draw(B)
            pxbox(bd, (10, 10, 410, 110), fill=RB, step=10); fb = F(BLACK, 54)
            bd.text(((420 - tw(s.b['badge'], fb)) / 2, 26), s.b['badge'], font=fb, fill=WHITE)
            blit(L, B, 800, bot + 10, scale=q, center=True)
        return L

class CommentCTA(Beat):
    """keyword, type_at, dm_at, dm_text, link"""
    def __init__(s, *a):
        super().__init__(*a); b = s.b
        s.ta = s.at(b.get('type_at'), s.t0 + .3); s.post = s.ta + .2 + .09 * len(b['keyword']) + .25
        for i in range(len(b['keyword'])): s.fx(s.ta + .2 + .09 * i, 'click', -12)
        s.fx(s.post, 'pop', -6)
        s.dm = max(s.at(b.get('dm_at'), s.post + .6), s.post + .3); s.fx(s.dm, 'ding', -5)
    def render(s, t):
        L = s.layer(); kw = s.b['keyword']; top, bot = 260, 840
        d = card(L, (70, top, 1010, bot), 34)
        d.text((112, top + 36), 'Yorumlar', font=F(BOLD, 40), fill=INK); d.line((70, top + 104, 1010, top + 104), fill=LINE, width=2)
        y = top + 136
        for i in range(2):
            d.ellipse((112, y, 172, y + 60), fill=(222, 226, 238))
            d.rounded_rectangle((192, y + 6, 192 + 200 - i * 40, y + 24), 9, fill=(214, 218, 230))
            d.rounded_rectangle((192, y + 36, 192 + 480 - i * 120, y + 54), 9, fill=(232, 235, 243)); y += 96
        posted = t >= s.post
        if posted:
            u = back((t - s.post) / .3, 2); yy = y + (1 - u) * 40
            d.ellipse((112, yy, 172, yy + 60), fill=RB); pix_orn(d, 127, yy + 15, WHITE, 8)
            d.text((192, yy), 'sen', font=F(BOLD, 30), fill=INK)
            pill(d, 192, yy + 40, kw, M(36, 'ExtraBold'), fill=RB, padx=18)
        # input row
        iy = bot - 120; d.rounded_rectangle((112, iy, 860, iy + 84), 42, fill=(242, 244, 249))
        n = 0 if posted else int(clamp((t - s.ta - .2) / (.09 * len(kw))) * len(kw) + .001)
        typed = kw[:n]; fi = F(SEMI, 40)
        if typed: d.text((146, iy + 18), typed, font=fi, fill=INK)
        else: d.text((146, iy + 18), 'Yorum ekle...', font=fi, fill=(170, 175, 190))
        if not posted and t > s.ta and int(t * 2.5) % 2 == 0:
            cx = 146 + tw(typed, fi) + 4; d.rectangle((cx, iy + 18, cx + 4, iy + 66), fill=RB)
        d.ellipse((884, iy, 968, iy + 84), fill=RB if n == len(kw) or posted else RB_L)
        d.polygon([(908, iy + 24), (950, iy + 42), (908, iy + 60), (916, iy + 42)], fill=WHITE)
        # DM notification
        if t >= s.dm:
            u = back((t - s.dm) / .35, 1.6); yy = 20 - (1 - u) * 200
            B = Image.new('RGBA', (W, 220), (0, 0, 0, 0)); card(B, (90, 20, 990, 200), 30)
            bd = ImageDraw.Draw(B); bd.ellipse((122, 56, 222, 156), fill=RB); pix_orn(bd, 147, 81, WHITE, 12)
            bd.text((246, 52), 'tugpiksel', font=F(BOLD, 34), fill=INK); bd.text((420, 58), '· şimdi', font=F(MED, 28), fill=GRAY)
            bd.text((246, 100), s.b.get('dm_text', 'Liste burada'), font=F(MED, 34), fill=INK)
            lk = s.b.get('link', 'LISTE.md'); fm = M(26); w = tw(lk, fm) + 28
            pxbox(bd, (246, 148, 246 + w, 184), fill=RB_XL, step=4); bd.text((260, 150), lk, font=fm, fill=RB)
            L.alpha_composite(B, (0, int(yy)))
        return L

SONRA_CATS = ('İzle', 'Git', 'Oku', 'Satın Al', 'Dinle', 'Yap')   # the ONLY categories in the sonra. app

class SonraCTA(Beat):
    """REAL save flow of the app: Paylaş → ••• (Diğer) → Sonra'ya Kaydet → toast with the real category.
    more_at (tap •••), save_at (tap Sonra'ya Kaydet), cat_at, category (one of SONRA_CATS: İzle | Git | Oku | Satın Al | Dinle | Yap)"""
    def __init__(s, *a):
        super().__init__(*a); b = s.b
        if b.get('category') not in SONRA_CATS:
            raise ValueError(f"sonra_cta category {b.get('category')!r} uygulamada yok; yalnız {', '.join(SONRA_CATS)}")
        s.m = s.at(b.get('more_at'), s.t0 + .5); s.sw = s.m + .4
        s.sv = max(s.at(b.get('save_at'), s.sw + .5), s.sw + .45); s.tt = s.sv + .3
        s.ct = max(s.at(b.get('cat_at'), s.tt + .6), s.tt + .5)
        s.fx(s.t0, 'whoosh_1', -12); s.fx(s.m, 'click', -6); s.fx(s.sv, 'click', -6); s.fx(s.tt, 'confirm', -6); s.fx(s.ct, 'ding', -6)
        logo = Image.open(f'{ROOT}/assets/logo-transparent.png').convert('RGBA'); s.logo = logo.resize((150, 150), Image.LANCZOS)
        s.badges = [Image.open(f'{ROOT}/assets/badge-{k}.png').convert('RGBA').resize((300, 91), Image.LANCZOS) for k in ('appstore', 'googleplay')]
    def ring(s, d, t, ta, cx, cy):
        q = clamp((t - ta + .25) / .4)
        if 0 < q < 1: r = 40 + 80 * q; d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=RB + (int(200 * (1 - q)),), width=6)
    def render(s, t):
        L = s.layer(); top, bot = 60, 600
        d = card(L, (70, top, 1010, bot), 34)
        d.rounded_rectangle((480, top + 18, 600, top + 28), 5, fill=LINE)
        if t < s.sw:   # step 1: share sheet row, sonra. is under ••• (Diğer)
            d.text((112, top + 56), 'Paylaş', font=F(BOLD, 42), fill=INK)
            apps = [('Mesajlar', (52, 199, 89)), ('Mail', (10, 132, 255)), ('Notlar', (255, 204, 0)), ('Diğer', None)]
            for i, (nm, col) in enumerate(apps):
                cx = 190 + i * 235; cy = top + 240; hl = col is None and t >= s.m
                if col is None:
                    sc = 1 + (.1 * back((t - s.m) / .3) if hl else 0); r = 72 * sc
                    if hl: pxbox(d, (cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), outline=RB, width=5, step=8)
                    d.rounded_rectangle((cx - r, cy - r, cx + r, cy + r), int(30 * sc), fill=(232, 234, 240))
                    for k in (-1, 0, 1): d.ellipse((cx + k * 30 - 9, cy - 9, cx + k * 30 + 9, cy + 9), fill=INK)
                else:
                    d.rounded_rectangle((cx - 72, cy - 72, cx + 72, cy + 72), 30, fill=col)
                    d.rounded_rectangle((cx - 30, cy - 20, cx + 30, cy + 20), 8, fill=(255, 255, 255, 120))
                f = F(SEMI, 30); d.text((cx - tw(nm, f) / 2, cy + 92), nm, font=f, fill=RB if hl else INK)
            s.ring(d, t, s.m, 190 + 3 * 235, top + 240)
        else:          # step 2: the action list that ••• opens, with "Sonra'ya Kaydet"
            u = eo((t - s.sw) / .25)
            d.text((112, top + 56), 'Diğer', font=F(BOLD, 42), fill=INK + (int(255 * u),))
            rows = [('Kopyala', None), ("Sonra'ya Kaydet", 'logo'), ('Yer İşaretlerine Ekle', None)]
            for i, (nm, kind) in enumerate(rows):
                y = top + 140 + i * 128 + (1 - u) * 30; hl = kind == 'logo' and t >= s.sv
                if hl: pxbox(d, (100, y - 8, 980, y + 112), fill=RB_XL, outline=RB, width=4, step=8)
                if kind == 'logo':
                    d.rounded_rectangle((126, y + 8, 214, y + 96), 22, fill=WHITE, outline=LINE, width=2)
                    lg = s.logo.resize((80, 80), Image.LANCZOS); L.alpha_composite(lg, (130, int(y) + 12))
                else:
                    d.rounded_rectangle((126, y + 8, 214, y + 96), 22, fill=(232, 234, 240))
                d.text((244, y + 30), nm, font=F(SEMI if kind else MED, 40), fill=RB if hl else INK)
                if i < len(rows) - 1 and not hl: d.line((244, y + 118, 960, y + 118), fill=LINE, width=2)
            s.ring(d, t, s.sv, 170, top + 140 + 128 + 52)
        if t >= s.tt:  # toast with the real category
            u = back((t - s.tt) / .35, 1.8); B = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); card(B, (110, 20, 970, 170), 30, fill=INK2)
            bd = ImageDraw.Draw(B); bd.ellipse((142, 55, 222, 135), fill=GRN); icon_check(bd, 182, 95, 28, WHITE, 8, clamp((t - s.tt) / .3))
            bd.text((246, 50), "Sonra'ya kaydedildi", font=F(BOLD, 38), fill=WHITE)
            if t >= s.ct:
                q = back((t - s.ct) / .3, 2); fm = M(28)
                bd.text((246, 104), 'kategori:', font=fm, fill=(160, 168, 200))
                cat = s.b['category']; w = tw(cat, fm) + 28
                pxbox(bd, (400, 100, 400 + w * q, 140), fill=RB, step=4)
                if q > .6: bd.text((414, 104), cat, font=fm, fill=WHITE)
            else:
                bd.text((246, 104), 'kategorileniyor...', font=M(28), fill=(160, 168, 200))
            blit(L, B, 0, 610 + (1 - u) * 120, alpha=clamp((t - s.tt) / .15))
        if t >= s.ct + .4:  # logo + badges
            u = eo((t - s.ct - .4) / .4)
            blit(L, s.badges[0], 230, 840 + (1 - u) * 40, alpha=u, center=True)
            blit(L, s.badges[1], 850, 840 + (1 - u) * 40, alpha=u, center=True)
            d.text(((W - tw('sonra.', F(BLACK, 64))) / 2, 800 + (1 - u) * 40), 'sonra.', font=F(BLACK, 64), fill=INK + (int(255 * u),))
        return L

class Photo(Beat):
    """path, chip, zoom"""
    def __init__(s, *a):
        super().__init__(*a)
        im = Image.open(os.path.join(ROOT, s.b['path']) if not os.path.isabs(s.b['path']) else s.b['path']).convert('RGB')
        s.im = im; s.fx(s.t0, 'whoosh_3', -12)
    def render(s, t):
        L = s.layer(); bw, bh = 900, 700; x0, y0 = (W - bw) / 2, 60
        u = (t - s.t0) / max(s.t1 - s.t0, .1); z = 1.06 + .08 * u
        im = s.im; r = max(bw / im.size[0], bh / im.size[1]) * z
        im2 = im.resize((int(im.size[0] * r), int(im.size[1] * r)), Image.BICUBIC)
        px, py = s.b.get('pan', [.5, .5]); cx = (im2.size[0] - bw) * px; cy = (im2.size[1] - bh) * py
        crop = im2.crop((int(cx), int(cy), int(cx) + bw, int(cy) + bh)).convert('RGBA')
        m = Image.new('L', (bw, bh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, bw - 1, bh - 1), 30, fill=255); crop.putalpha(m)
        card(L, (x0 - 14, y0 - 14, x0 + bw + 14, y0 + bh + 14), 40)
        L.alpha_composite(crop, (int(x0), int(y0)))
        d = ImageDraw.Draw(L)
        if s.b.get('chip'):
            q = back((t - s.t0 - .2) / .3, 2); f = F(HEAVY, 46); w = tw(s.b['chip'], f) + 56
            B = Image.new('RGBA', (int(w) + 20, 110), (0, 0, 0, 0)); pxbox(ImageDraw.Draw(B), (10, 10, w + 10, 100), fill=RB, step=10)
            ImageDraw.Draw(B).text((38, 24), s.b['chip'], font=f, fill=WHITE)
            blit(L, B, W / 2, y0 + bh + 10, scale=q, center=True)
        pix_orn(d, x0 + bw - 70, y0 + 30, WHITE, 12)
        return L

class Browser(Beat):
    """url, type_at, title, lines: [[text, at]]"""
    def __init__(s, *a):
        super().__init__(*a)
        s.ta = s.at(s.b.get('type_at'), s.t0 + .2); s.tend = s.ta + len(s.b['url']) / 30
        tt = s.ta
        while tt < s.tend: s.fx(tt, 'tick', -16); tt += .1
        s.fx(s.tend, 'click', -8)
        s.ls = [(ln[0], s.at(ln[1] if len(ln) > 1 else None, s.tend + .4 + .5 * i)) for i, ln in enumerate(s.b.get('lines', []))]
        for _, ta in s.ls: s.fx(ta, 'pop', -9)
    def render(s, t):
        L = s.layer(); top, bot = 40, 840; d = card(L, (70, top, 1010, bot), 30)
        d.rounded_rectangle((70, top, 1010, top + 110), 30, fill=(240, 242, 248)); d.rectangle((70, top + 80, 1010, top + 110), fill=(240, 242, 248))
        for i, c in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))): d.ellipse((104 + i * 36, top + 44, 124 + i * 36, top + 64), fill=c)
        d.rounded_rectangle((230, top + 26, 980, top + 84), 29, fill=WHITE)
        f = M(30, 'Medium'); n = int(len(s.b['url']) * clamp((t - s.ta) / (s.tend - s.ta)))
        d.text((262, top + 38), s.b['url'][:n], font=f, fill=INK)
        if t < s.tend and int(t * 2.5) % 2 == 0: cx = 262 + tw(s.b['url'][:n], f); d.rectangle((cx + 2, top + 38, cx + 5, top + 74), fill=RB)
        if t >= s.tend + .15:
            u = eo((t - s.tend - .15) / .35)
            ft = F(BLACK, 62); y = top + 160 + (1 - u) * 20
            for ln in wrap(s.b.get('title', ''), ft, 820): d.text((112, y), ln, font=ft, fill=INK + (int(255 * u),)); y += 76
            d.rectangle((112, y + 10, 112 + 140 * u, y + 22), fill=RB); y += 60
            fl = F(MED, 38)
            for txt, ta in s.ls:
                if t < ta: break
                q = eo((t - ta) / .25); d.rectangle((112, y + 16, 128, y + 32), fill=RB)
                for ln in wrap(txt, fl, 780): d.text((152 + (1 - q) * 20, y), ln, font=fl, fill=INK + (int(255 * q),)); y += 52
                y += 18
        return L

class Keys(Beat):
    """keys: [[label, at]], result"""
    def __init__(s, *a):
        super().__init__(*a)
        s.ks = [(k, s.at(a_ if a_ else None, s.t0 + .3 + .35 * i)) for i, (k, a_) in enumerate(s.b['keys'])]
        for _, ta in s.ks: s.fx(ta, 'click2', -5)
        s.res = s.ks[-1][1] + .4;
        if s.b.get('result'): s.fx(s.res, 'confirm', -8)
    def render(s, t):
        L = s.layer(); d = ImageDraw.Draw(L); f = F(BOLD, 56)
        ws = [max(170, tw(k, f) + 90) for k, _ in s.ks]; gap = 40; tot = sum(ws) + gap * (len(ws) - 1) + 60 * (len(ws) - 1)
        sc = min(1, 960 / tot); x = (W - tot * sc) / 2; y = 300
        for i, ((k, ta), w) in enumerate(zip(s.ks, ws)):
            w *= sc; h = 170 * sc; on = t >= ta; press = 10 * sc if ta <= t < ta + .15 else 0
            u = back((t - s.t0 - i * .06) / .3, 2)
            yy = y + (1 - u) * 60
            d.rounded_rectangle((x, yy + 18 * sc, x + w, yy + h + 18 * sc), int(26 * sc), fill=RB_D if on else (196, 202, 218))
            d.rounded_rectangle((x, yy + press, x + w, yy + h + press), int(26 * sc), fill=RB if on else WHITE, outline=None if on else LINE, width=3)
            fk = F(BOLD, int(56 * sc)); d.text((x + (w - tw(k, fk)) / 2, yy + press + h / 2 - 36 * sc), k, font=fk, fill=WHITE if on else INK)
            x += w
            if i < len(ws) - 1:
                fp = F(BLACK, int(60 * sc)); d.text((x + (gap + 60 * sc - tw('+', fp)) / 2, yy + h / 2 - 40 * sc), '+', font=fp, fill=GRAY); x += gap + 60 * sc
        if s.b.get('result') and t >= s.res:
            q = back((t - s.res) / .3, 2); fr = F(HEAVY, 48); w = tw(s.b['result'], fr) + 60
            B = Image.new('RGBA', (int(w) + 20, 120), (0, 0, 0, 0)); bd = ImageDraw.Draw(B); pxbox(bd, (10, 10, w + 10, 110), fill=INK2, step=10)
            bd.text((40, 30), s.b['result'], font=fr, fill=WHITE); blit(L, B, W / 2, 620, scale=q, center=True)
        return L

class Repo(Beat):
    """owner, name, desc, stars, lang, star_at"""
    def __init__(s, *a):
        super().__init__(*a); s.sa = s.at(s.b.get('star_at'), s.t0 + .4); s.fx(s.t0, 'whoosh_3', -12)
        for k in range(8): s.fx(s.sa + k * .07, 'tick', -14)
        s.fx(s.sa + .6, 'coin', -10)
    def render(s, t):
        L = s.layer(); top, bot = 140, 720; d = card(L, (70, top, 1010, bot), 34)
        d.rounded_rectangle((112, top + 50, 176, top + 114), 14, fill=INK2); pix_orn(d, 126, top + 64, WHITE, 11)
        f1 = M(36); d.text((200, top + 62), s.b['owner'] + ' /', font=f1, fill=GRAY)
        d.text((200, top + 112), s.b['name'], font=M(48, 'ExtraBold'), fill=RB)
        fd = F(MED, 38); y = top + 200
        for ln in wrap(s.b.get('desc', ''), fd, 840)[:3]: d.text((112, y), ln, font=fd, fill=INK); y += 52
        y = bot - 120; d.line((112, y - 30, 968, y - 30), fill=LINE, width=2)
        st = int(s.b.get('stars', 0) * eo((t - s.sa) / .7)); txt = f'{st:,}'.replace(',', '.')
        d.text((112, y), '★', font=F(BOLD, 44), fill=(240, 180, 20)); d.text((162, y + 2), txt, font=M(40), fill=INK)
        if s.b.get('lang'): d.ellipse((440, y + 14, 466, y + 40), fill=ORG); d.text((480, y + 4), s.b['lang'], font=F(SEMI, 36), fill=INK)
        bw = 200; d.rounded_rectangle((968 - bw, y - 6, 968, y + 58), 14, fill=RB); fb = F(BOLD, 32)
        d.text((968 - bw + (bw - tw('Ücretsiz', fb)) / 2, y + 6), 'Ücretsiz', font=fb, fill=WHITE)
        return L

class Shot(Beat):
    """REAL screenshot of the tool in a device frame (from scripts/shots.py or Wikimedia).
    path, frame: browser|phone|plain, url (browser bar), focus [fx, fy] (0-1, zoom target), zoom (end zoom, 1.0-1.7),
    hl: [[x, y, w, h, at]] highlight boxes in image fractions, chip (blue label under), credit (small grey line)"""
    def __init__(s, *a):
        super().__init__(*a)
        p = s.b['path']; p = p if os.path.isabs(p) else os.path.join(ROOT, p)
        if not os.path.exists(p): p = os.path.join(os.getcwd(), s.b['path'])
        s.im = Image.open(p).convert('RGB'); s.fx(s.t0, 'whoosh_3', -12)
        s.frame = s.b.get('frame', 'browser')
        if s.frame == 'phone' and s.im.size[0] > s.im.size[1] * .8: s.frame = 'browser'   # landscape shots never in a phone
        s.z1 = float(s.b.get('zoom', 1.12)); s.focus = s.b.get('focus', [.5, .5])
        s.hls = [(h[:4], s.at(h[4] if len(h) > 4 else None, s.t0 + .6 + .5 * i)) for i, h in enumerate(s.b.get('hl', []))]
        for _, ta in s.hls: s.fx(ta, 'pop', -9)
        s._cache = {}
    def view(s, bw, bh, t):
        """crop of the image filling bw x bh, zooming towards focus over the beat"""
        u = eo((t - s.t0) / max(s.t1 - s.t0, .1), 2); z = 1 + (s.z1 - 1) * u
        im = s.im; r = max(bw / im.size[0], bh / im.size[1])
        vw, vh = bw / (r * z), bh / (r * z)                      # visible window in image px
        fx, fy = s.focus; cx = min(max(fx * im.size[0], vw / 2), im.size[0] - vw / 2); cy = min(max(fy * im.size[1], vh / 2), im.size[1] - vh / 2)
        box = (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2)
        key = (bw, bh, round(z, 3))
        if key not in s._cache:
            s._cache = {key: im.resize((int(bw), int(bh)), Image.BICUBIC, box=box).convert('RGBA')}
        return s._cache[key], box
    def render(s, t):
        L = s.layer(); d = ImageDraw.Draw(L); ia = s.im.size[1] / s.im.size[0]
        if s.frame == 'phone':
            bw, bh = 470, 800; x0, y0 = (W - bw) / 2, 20
            card(L, (x0 - 22, y0 - 22, x0 + bw + 22, y0 + bh + 22), 70, fill=INK2)
            d = ImageDraw.Draw(L); d.rounded_rectangle((W / 2 - 70, y0 + 6, W / 2 + 70, y0 + 34), 14, fill=INK2)
        elif s.frame == 'plain':
            bw = 920; bh = int(min(760, max(420, bw * ia))); x0, y0 = (W - bw) / 2, 40
            card(L, (x0 - 14, y0 - 14, x0 + bw + 14, y0 + bh + 14), 36)
        else:
            bw = 920; bh = int(min(680, max(400, bw * ia))); x0, y0 = (W - bw) / 2, 120
            d = card(L, (x0, y0 - 84, x0 + bw, y0 + bh), 28)
            d.rounded_rectangle((x0, y0 - 84, x0 + bw, y0), 28, fill=(240, 242, 248)); d.rectangle((x0, y0 - 30, x0 + bw, y0), fill=(240, 242, 248))
            for i, c in enumerate(((255, 95, 87), (254, 188, 46), (40, 200, 64))): d.ellipse((x0 + 30 + i * 34, y0 - 52, x0 + 48 + i * 34, y0 - 34), fill=c)
            d.rounded_rectangle((x0 + 150, y0 - 66, x0 + bw - 30, y0 - 20), 23, fill=WHITE)
            if s.b.get('url'): d.text((x0 + 176, y0 - 60), s.b['url'], font=M(28, 'Medium'), fill=INK)
        crop, box = s.view(bw, bh, t)
        rr = 52 if s.frame == 'phone' else (28 if s.frame == 'plain' else 0)
        m = Image.new('L', (int(bw), int(bh)), 0); md = ImageDraw.Draw(m)
        if s.frame == 'browser': md.rounded_rectangle((0, -40, bw - 1, bh - 1), 28, fill=255)
        else: md.rounded_rectangle((0, 0, bw - 1, bh - 1), rr, fill=255)
        crop = crop.copy(); crop.putalpha(m); L.alpha_composite(crop, (int(x0), int(y0)))
        d = ImageDraw.Draw(L)
        sx = bw / (box[2] - box[0]); sy = bh / (box[3] - box[1]); IW, IH = s.im.size
        for (hx, hy, hw, hh), ta in s.hls:
            if t < ta: continue
            q = back((t - ta) / .3, 2)
            X0 = x0 + (hx * IW - box[0]) * sx; Y0 = y0 + (hy * IH - box[1]) * sy; X1 = X0 + hw * IW * sx; Y1 = Y0 + hh * IH * sy
            cxm, cym = (X0 + X1) / 2, (Y0 + Y1) / 2; X0, X1 = cxm + (X0 - cxm) * q, cxm + (X1 - cxm) * q; Y0, Y1 = cym + (Y0 - cym) * q, cym + (Y1 - cym) * q
            for k in range(3): pxbox(d, (X0 - 6 - k, Y0 - 6 - k, X1 + 6 + k, Y1 + 6 + k), outline=RB, width=1, step=6)
        yb = y0 + bh + (34 if s.frame == 'phone' else 20)
        if s.b.get('chip'):
            q = back((t - s.t0 - .25) / .3, 2); f = F(HEAVY, 44); w = tw(s.b['chip'], f) + 56
            B = Image.new('RGBA', (int(w) + 20, 106), (0, 0, 0, 0)); pxbox(ImageDraw.Draw(B), (10, 10, w + 10, 96), fill=RB, step=10)
            ImageDraw.Draw(B).text((38, 24), s.b['chip'], font=f, fill=WHITE)
            blit(L, B, W / 2, yb + 40, scale=q, center=True); yb += 96
        if s.b.get('credit') and yb + 40 < STAGE_H:
            fc = F(MED, 24); c = s.b['credit']; d.text(((W - tw(c, fc)) / 2, yb + 4), c, font=fc, fill=GRAY)
        return L

TYPES = {'big': Big, 'chat': Chat, 'flow': Flow, 'transcript': Transcript, 'checklist': Checklist, 'terminal': Terminal,
         'comment_cta': CommentCTA, 'sonra_cta': SonraCTA, 'photo': Photo, 'browser': Browser, 'keys': Keys, 'repo': Repo, 'shot': Shot}

# ======================= frame chrome =======================
def make_bg():
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    for x in range(0, W, 54): d.line((x, 0, x, H), fill=(236, 238, 245), width=2)
    for y in range(0, H, 54): d.line((0, y, W, y), fill=(236, 238, 245), width=2)
    return im
rng = np.random.default_rng(3)
SQ = [(rng.uniform(0, W), rng.uniform(0, H), rng.choice([12, 18, 24]), rng.uniform(0, 6.28), rng.choice([0, 1, 1])) for _ in range(16)]

def load_poses(scale):
    P = {}
    for n in ('point', 'thumbs', 'shrug', 'wave', 'fists'):
        fr = []
        for k in range(3):
            im = Image.open(f'{ROOT}/poses/{n}_{k}.png').convert('RGBA')
            fr.append(im.resize((int(im.size[0] * scale), int(im.size[1] * scale)), Image.LANCZOS))
        P[n] = fr
    return P

def main():
    spec = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    def rp(p): return p if os.path.isabs(p) else (os.path.join(ROOT, p) if os.path.exists(os.path.join(ROOT, p)) else os.path.join(base, p))
    text = open(rp(spec['script']), encoding='utf-8').read().strip()
    x16 = load_mono(rp(spec['audio'])); words = align(text, x16)
    dur = len(x16) / 16000 + spec.get('tail', 1.0); N = int(dur * FPS)
    starts, pos = [], 0
    for b in spec['beats']:
        i = 0 if b['at'] == '^' else find_word(words, b['at'], pos); pos = i
        starts.append((max(0, words[i][1] - 0.15) if i else 0, i))
    beats = []
    for k, b in enumerate(spec['beats']):
        t0, i = starts[k]; t1 = starts[k + 1][0] if k + 1 < len(starts) else dur
        beats.append(TYPES[b['type']](b, words, t0, t1, i))
        if k: beats[-1].sfx.append((t0, 'whoosh_1', -16))
    # poses
    AS = spec.get('avatar_scale', 0.54); P = load_poses(AS)
    poses, last = [], 'point'
    for b in beats: last = b.pose or last; poses.append(last)
    spf = 16000 // FPS
    rms = np.array([np.sqrt(np.mean(x16[i*spf:(i+1)*spf] ** 2) + 1e-9) if i * spf < len(x16) else 0 for i in range(N)])
    ref = np.percentile(rms[rms > .005], 85); lv = rms / ref
    state = np.where(lv > .75, 2, np.where(lv > .3, 1, 0))
    for i in range(1, N - 1):
        if state[i - 1] == state[i + 1] != state[i]: state[i] = state[i - 1]
    # captions
    kws = set(norm(k) for k in spec.get('keywords', []))
    pages, cur = [], []
    for wi, w in enumerate(words):
        cur.append(wi); txt = ' '.join(words[j][0] for j in cur)
        if len(cur) >= 5 or len(txt) > 26 or re.search(r'[.,:;!?]$', w[0]): pages.append(cur); cur = []
    if cur: pages.append(cur)
    fcap = F(BOLD, 68); fkw = F(HEAVY, 64)
    BGI = make_bg(); topic = spec.get('topic', '')
    ftop = F(HEAVY, 38); bstart = [b.t0 for b in beats]
    shadows = {}
    tmp = out + '.video.mp4'
    PV = os.environ.get('PREVIEW')
    frames = [int(float(x) * FPS) for x in PV.split(',')] if PV else range(N)
    if not PV: pr = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-maxrate', '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    TR = 9 / FPS
    for fi in frames:
        t = fi / FPS
        k = max(j for j, s0 in enumerate(bstart) if s0 <= t) if t >= bstart[0] else 0
        im = BGI.copy().convert('RGBA'); d = ImageDraw.Draw(im)
        for (sx, sy, sz, ph, kind) in SQ:  # drifting pixel squares
            yy = (sy - t * 14 * (sz / 18)) % H; xx = sx + 10 * math.sin(t * .6 + ph)
            d.rectangle((xx, yy, xx + sz, yy + sz), fill=RB_L if kind else (226, 232, 252))
        # stage
        fl = 5 * math.sin(t * 1.4)
        b = beats[k]; Lc = b.render(t)
        if k > 0 and t - b.t0 < TR:
            v = eo((t - b.t0) / TR)
            Lp = beats[k - 1].render(t)
            blit(im, Lp, 0, STAGE_Y + fl - v * 110, alpha=1 - v)
            blit(im, Lc, 0, STAGE_Y + fl + (1 - v) * 140, alpha=v)
        else:
            blit(im, Lc, 0, STAGE_Y + fl)
        d = ImageDraw.Draw(im)
        # top chrome
        d.rectangle((0, 0, W, 8), fill=LINE); d.rectangle((0, 0, int(W * t / dur), 8), fill=RB)
        if topic:
            w, h = pill(d, 56, 60, topic, ftop, fill=RB, padx=24, step=7)
            pix_orn(d, 56 + w + 14, 64, RB, 9)
        n = len(beats); sq, gp = 16, 8; x0 = W - 56 - n * sq - (n - 1) * gp
        for j in range(n):
            col = RB if j < k else (RB if j == k else LINE)
            s2 = sq + (4 * math.sin(t * 6) if j == k else 0)
            cx = x0 + j * (sq + gp) + sq / 2
            d.rectangle((cx - s2 / 2, 84 - s2 / 2, cx + s2 / 2, 84 + s2 / 2), fill=col if j <= k else LINE)
        fh = M(24, 'Medium'); d.text((W - 56 - tw('@tugpiksel', fh), 104), '@tugpiksel', font=fh, fill=GRAY)
        # captions
        if b.captions:
            pg = None
            for pi_, pgw in enumerate(pages):
                s0 = words[pgw[0]][1]; e0 = words[pgw[-1]][2]
                nxt = words[pages[pi_ + 1][0]][1] if pi_ + 1 < len(pages) else e0 + .5
                if s0 - .08 <= t < min(nxt, e0 + .6): pg = pgw; ps = s0; break
            if pg:
                u = eo((t - ps + .08) / .16)
                toks = []
                for j in pg:
                    wtxt = words[j][0]; iskw = norm(wtxt) in kws
                    toks.append((j, wtxt, iskw, tw(wtxt, fkw if iskw else fcap) + (36 if iskw else 0)))
                lines, cl, cw = [], [], 0
                for tk in toks:
                    if cl and cw + 20 + tk[3] > 960: lines.append(cl); cl, cw = [], 0
                    cl.append(tk); cw += tk[3] + (20 if cl[:-1] else 0)
                lines.append(cl)
                y = 175 + (1 - u) * 18
                if len(lines) == 1: y += 40
                for ln in lines:
                    lw = sum(tk[3] for tk in ln) + 20 * (len(ln) - 1); x = (W - lw) / 2
                    for j, wtxt, iskw, ww in ln:
                        said = words[j][1] <= t; cur_ = said and (j == pg[-1] or words[j + 1][1] > t)
                        if iskw and said:
                            pxbox(d, (x, y + 2, x + ww, y + 92), fill=RB, step=7); d.text((x + 18, y + 8), wtxt, font=fkw, fill=WHITE)
                        else:
                            col = (RB if cur_ else INK) if said else (184, 189, 204)
                            d.text((x, y + 6), wtxt, font=fkw if iskw else fcap, fill=col + (int(255 * u),))
                        x += ww + 20
                    y += 100
        # avatar
        pose = poses[k]; A = P[pose][state[min(fi, N - 1)]]
        pop = 1.0
        if k > 0 and poses[k] != poses[k - 1]: pop = .93 + .07 * back((t - b.t0) / .25, 2.5)
        sc = pop * (1 + .006 * math.sin(t * 2 * math.pi / 3.4))
        if abs(sc - 1) > .002: A = A.resize((int(A.size[0] * sc), int(A.size[1] * sc)), Image.BILINEAR)
        ax, ay = (W - A.size[0]) // 2, H - A.size[1] + 4
        if pose not in shadows:
            a0 = P[pose][0]; sh = Image.new('RGBA', a0.size, (0, 0, 0, 0)); sh.paste((20, 30, 90, 70), (0, 0), a0)
            shadows[pose] = sh.filter(ImageFilter.GaussianBlur(22))
        im.alpha_composite(shadows[pose], (ax + 18, ay + 14)) if sc == 1 else None
        im.alpha_composite(A, (ax, ay))
        if PV: im.convert('RGB').save(f'{out}_{t:05.2f}.png'); continue
        pr.stdin.write(im.convert('RGB').tobytes())
    if PV: return
    pr.stdin.close(); pr.wait()
    # audio
    SR = 44100
    def rd(path):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.int16).astype(np.float32).reshape(-1, 2) / 32768
    voice = rd(rp(spec['audio'])); mix = np.zeros((int(dur * SR) + SR, 2), np.float32); mix[:len(voice)] += voice
    events = sorted(e for b in beats for e in b.sfx); cache = {}
    for tt, name, db in events:
        if name not in cache: cache[name] = rd(f'{ROOT}/sfx/{name}.wav')
        s_ = cache[name] * (10 ** (db / 20)); i0 = int(max(tt, 0) * SR); nn = min(len(s_), len(mix) - i0)
        if nn > 0: mix[i0:i0 + nn] += s_[:nn]
    peak = np.abs(mix).max(); mix = mix / peak * .95 if peak > .95 else mix
    mix = mix[:int(dur * SR)]; wp = out + '.mix.wav'
    wv = wave.open(wp, 'wb'); wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix * 32767).astype('<i2').tobytes()); wv.close()
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-i', wp, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', '-shortest', out], check=True)
    os.remove(tmp); os.remove(wp)
    json.dump({'words': words, 'beats': [(type(b).__name__, b.t0, b.t1) for b in beats], 'sfx': events}, open(out + '.json', 'w'), ensure_ascii=False, indent=1)
    print('done', out, f'{dur:.1f}s', len(events), 'sfx')

if __name__ == '__main__':
    main()
