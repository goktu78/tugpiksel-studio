"""Pratik Bilgi short-video engine (no credits). usage: python3 engine.py SPEC.json OUT.mp4"""
import sys, json, re, math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H, FPS = 1080, 1920, 30
ROOT = os.environ.get('STUDIO', os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FD = '/usr/share/fonts/opentype/inter/'
def F(name, s): return ImageFont.truetype(FD + name, s)
BLACK, HEAVY, BOLD, SEMI, MED = 'InterDisplay-Black.otf', 'InterDisplay-ExtraBold.otf', 'InterDisplay-Bold.otf', 'Inter-SemiBold.otf', 'Inter-Medium.otf'
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
INK, INK2 = (10, 11, 18), (22, 24, 36)
PAPER, YEL, RED, GRN, MUTE = (244, 241, 234), (255, 210, 63), (255, 77, 77), (61, 220, 151), (138, 142, 160)

def ease_out(u, p=3): u = min(max(u, 0), 1); return 1 - (1 - u) ** p
def back(u, s=1.7):
    u = min(max(u, 0), 1) - 1; return 1 + (s + 1) * u**3 + s * u**2
def clamp(u): return min(max(u, 0), 1)
def tr_upper(s): return s.replace('i', 'İ').replace('ı', 'I').upper()
def tr_lower(s): return s.replace('İ', 'i').replace('I', 'ı').lower()

# ======================= audio + word alignment =======================
def load_mono(path, sr=16000):
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.int16).astype(np.float32) / 32768

VOW = set('aeıioöuüAEIİOÖUÜ')
def syl(w):
    w2 = re.sub(r'[^\wçğışöüÇĞİŞÖÜ%]', '', w)
    n = sum(c in VOW for c in w2)
    if re.search(r'\d', w2): n = max(n, 2 * len(re.findall(r'\d+', w2)))
    return max(n, 1)

def align(text, x, sr=16000):
    """Segmental DP: phrases (split at punctuation) must sit on speech, gaps on silence."""
    hop = sr // 100
    e = np.array([np.sqrt(np.mean(x[i:i+hop]**2) + 1e-12) for i in range(0, len(x) - hop, hop)])
    thr = max(0.004, 0.07 * np.percentile(e, 95))
    sil = (e <= thr).astype(np.float32); T = len(sil)
    cs = np.concatenate([[0], np.cumsum(sil)]); csp = np.concatenate([[0], np.cumsum(1 - sil)])
    words = [(m.group(), m.start()) for m in re.finditer(r'\S+', text)]
    sy = np.array([syl(w) for w, _ in words], float)
    phrases, cur = [], []
    for i, (w, _) in enumerate(words):
        cur.append(i)
        if re.search(r'[.,:;!?]$', w) or i == len(words) - 1:
            phrases.append((cur, 'strong' if re.search(r'[.:;!?]$', w) else 'weak')); cur = []
    rate = (1 - sil).sum() / sy.sum()          # speech frames per syllable
    toks = [('gap', 'lead')]
    for ws, kind in phrases: toks += [('ph', ws), ('gap', kind)]
    toks[-1] = ('gap', 'tail')
    INF = 1e12
    D = np.full((len(toks) + 1, T + 1), INF); D[0, 0] = 0
    arg = np.zeros((len(toks) + 1, T + 1), np.int32)
    for k, (typ, info) in enumerate(toks, 1):
        prev = D[k - 1]; best = np.full(T + 1, INF); bd = np.zeros(T + 1, np.int32)
        if typ == 'ph':
            n = sy[info].sum(); exp = n * rate
            drange = range(max(3, int(exp * 0.45)), int(exp * 2.2) + 2)
        else:
            drange = range(0, T + 1 if info in ('lead', 'tail') else 160)
        ends = np.arange(T + 1)
        for d in drange:
            if d > T: break
            st = ends[d:] - d
            if typ == 'ph':
                c = (cs[ends[d:]] - cs[st]) * 0.6 + 4.0 * abs(math.log(d / exp))
            else:
                c = (csp[ends[d:]] - csp[st]) * 1.0
                if info == 'strong' and d < 12: c = c + 3.0
                if info == 'weak' and d < 6: c = c + 0.4
            cand = prev[st] + c
            m = cand < best[d:]
            best[d:][m] = cand[m]; bd[d:][m] = d
        D[k] = best; arg[k] = bd
    # backtrack
    t = T; spans = []
    for k in range(len(toks), 0, -1):
        d = arg[k, t]; spans.append((toks[k - 1], t - d, t)); t -= d
    spans.reverse()
    res = [None] * len(words)
    for (typ, info), a_, b_ in spans:
        if typ != 'ph': continue
        tot = sy[info].sum(); tt = a_ / 100
        for i in info:
            dd = (b_ - a_) / 100 * sy[i] / tot
            res[i] = (words[i][0], tt, tt + dd, words[i][1]); tt += dd
    return res

# ======================= helpers =======================
def norm(w): return re.sub(r"[^\wçğışöü%']", '', tr_lower(w))
def find_word(words, phrase, start=0):
    ph = [norm(p) for p in phrase.split()]
    for i in range(start, len(words)):
        if all(i + k < len(words) and norm(words[i + k][0]).startswith(ph[k]) for k in range(len(ph))): return i
    raise ValueError(f'anchor not found: {phrase}')

def text_w(d, s, f): return d.textlength(s, font=f)
def draw_center(d, y, s, f, fill, **kw):
    d.text(((W - text_w(d, s, f)) / 2, y), s, font=f, fill=fill, **kw)

def rrect(d, box, r, **kw): d.rounded_rectangle(box, r, **kw)

def paste_scaled(base, layer, cx, cy, sc, alpha=1.0):
    if sc <= 0.01 or alpha <= 0.01: return
    w, h = layer.size; nw, nh = max(1, int(w * sc)), max(1, int(h * sc))
    l = layer.resize((nw, nh), Image.BICUBIC) if sc != 1 else layer
    if alpha < 1:
        a = l.getchannel('A').point(lambda v: int(v * alpha)); l = l.copy(); l.putalpha(a)
    base.paste(l, (int(cx - nw / 2), int(cy - nh / 2)), l)

def text_layer(lines, font, fill, pad=10, spacing=1.0, stroke=0, stroke_fill=None, align='center'):
    tmp = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    asc, desc = font.getmetrics(); lh = int((asc + desc) * spacing)
    w = int(max(tmp.textlength(t, font=font) for t, _ in lines)) + pad * 2
    L = Image.new('RGBA', (w, lh * len(lines) + pad * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for k, (t, col) in enumerate(lines):
        x = (w - tmp.textlength(t, font=font)) / 2 if align == 'center' else pad
        d.text((x, pad + k * lh), t, font=font, fill=col or fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return L

# brand background
def make_bg():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W * 0.5) / W) ** 2 + ((y - H * 0.38) / H) ** 2)
    g = np.clip(1 - r * 1.6, 0, 1) ** 2
    base = np.array(INK, np.float32)[None, None] + g[..., None] * np.array([20, 22, 40], np.float32)[None, None]
    im = Image.fromarray(base.clip(0, 255).astype('uint8'))
    d = ImageDraw.Draw(im)
    for yy in range(40, H, 48):
        for xx in range(36, W, 48): d.point((xx, yy), fill=(38, 41, 60))
    return im
BG = make_bg()

rng = np.random.default_rng(7)
GRAIN = [rng.normal(0, 7, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.38 * np.clip(np.sqrt(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H * .45) / (H * .7)) ** 2), 0, 1) ** 2.2)[..., None]

def grade_photo(im):
    im = ImageEnhance.Color(im).enhance(0.86)
    a = np.asarray(im).astype(np.float32) / 255
    a = a * 0.94 + 0.03                        # lift blacks
    a = np.clip((a - 0.5) * 1.08 + 0.5, 0, 1)  # contrast
    lum = a.mean(2, keepdims=True)
    a += (1 - lum) * np.array([-0.012, 0.0, 0.03]) + lum * np.array([0.03, 0.012, -0.02])  # cool shadows warm highs
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8'))

def cover(img, z, px, py):
    iw, ih = img.size; s = max(W / iw, H / ih) * z
    cw, ch = W / s, H / s; cx = (iw - cw) * px; cy = (ih - ch) * py
    return img.resize((W, H), Image.BICUBIC, box=(cx, cy, cx + cw, cy + ch))

def wrap_lines(d, s, font, maxw):
    lines, cur = [], ''
    for w in s.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur); return lines

# ======================= icons =======================
def icon_x(d, cx, cy, r, col, w=18):
    d.line((cx - r, cy - r, cx + r, cy + r), fill=col, width=w); d.line((cx - r, cy + r, cx + r, cy - r), fill=col, width=w)
def icon_check(d, cx, cy, r, col, w=18, p=1.0):
    pts = [(cx - r, cy), (cx - r * .3, cy + r * .7), (cx + r, cy - r * .7)]
    if p < .5:
        q = p / .5; d.line((pts[0], (pts[0][0] + (pts[1][0] - pts[0][0]) * q, pts[0][1] + (pts[1][1] - pts[0][1]) * q)), fill=col, width=w)
    else:
        q = (p - .5) / .5; d.line((pts[0], pts[1]), fill=col, width=w)
        d.line((pts[1], (pts[1][0] + (pts[2][0] - pts[1][0]) * q, pts[1][1] + (pts[2][1] - pts[1][1]) * q)), fill=col, width=w)
def icon_bookmark(d, cx, cy, s, col):
    d.polygon([(cx - s * .55, cy - s), (cx + s * .55, cy - s), (cx + s * .55, cy + s), (cx, cy + s * .55), (cx - s * .55, cy + s)], fill=col)
def icon_warn(d, cx, cy, s, col, ink):
    d.polygon([(cx, cy - s), (cx + s * 1.1, cy + s * .85), (cx - s * 1.1, cy + s * .85)], fill=col)
    d.rounded_rectangle((cx - s * .1, cy - s * .45, cx + s * .1, cy + s * .3), 6, fill=ink)
    d.ellipse((cx - s * .12, cy + s * .45, cx + s * .12, cy + s * .69), fill=ink)

# ======================= beats =======================
class Beat:
    captions = True
    photo = False
    def __init__(self, spec, words, t0, t1, ctx):
        self.s, self.words, self.t0, self.t1, self.ctx = spec, words, t0, t1, ctx
        self.sfx = []  # (abs_time, name, gain_db)
        self.setup()
    def setup(self): pass
    def sub_t(self, key, default_frac):
        if key in self.s:
            i = find_word(self.words, self.s[key], self.ctx['anchor_idx']); return self.words[i][1]
        return self.t0 + (self.t1 - self.t0) * default_frac
    def chip(self, d, text, y=300, col=YEL, u=1.0):
        f = F(HEAVY, 46); tw = text_w(d, text, f); e = ease_out(u * 3)
        x = 70 - (1 - e) * 60
        rrect(d, (x, y, x + tw + 56, y + 84), 16, fill=col)
        d.text((x + 28, y + 12), text, font=f, fill=INK)

class Photo(Beat):
    photo = True
    def setup(self):
        self.img = grade_photo(Image.open(self.s['path']).convert('RGB'))
        self.sfx.append((self.t0, 'whoosh_2', -10))
        if self.s.get('chip'): self.sfx.append((self.t0 + .35, 'pop', -12))
    def render(self, t):
        u = (t - self.t0) / max(self.t1 - self.t0, .1)
        a, b = self.s.get('pan', [0.4, 0.6]); z0, z1 = self.s.get('zoom', [1.04, 1.16])
        im = cover(self.img, z0 + (z1 - z0) * ease_out(u, 2), a + (b - a) * u, self.s.get('py', 0.5))
        if self.s.get('chip') and t > self.t0 + .3:
            self.chip(ImageDraw.Draw(im), self.s['chip'], 300, YEL, (t - self.t0 - .3))
        return im

class Slam(Beat):
    captions = False
    def setup(self):
        self.lines = self.s['lines']  # [[text, color?], ...]
        self.sfx += [(self.t0, self.s.get('sfx', 'impact'), -6)]
        self.f = F(BLACK, self.s.get('size', 132))
        n = len(self.lines); self.step = min(0.22, (self.t1 - self.t0) * 0.5 / max(n, 1))
        for k in range(1, n): self.sfx.append((self.t0 + k * self.step, 'hit', -10))
        self.layers = [text_layer([(tr_upper(t), tuple(c) if c else PAPER)], self.f, PAPER) for t, c in self.lines]
    def render(self, t):
        im = BG.copy(); d = ImageDraw.Draw(im)
        if self.s.get('icon') == 'warn':
            u = clamp((t - self.t0) / .25); icon_warn(d, W / 2, 470 - (1 - ease_out(u)) * 40, 110 * back(u), YEL, INK)
        lh = self.layers[0].size[1] * 0.86
        y0 = self.s.get('y', 760) - lh * len(self.layers) / 2 + lh / 2
        for k, L in enumerate(self.layers):
            fit = min(1.0, (W - 110) / L.size[0])
            u = (t - self.t0 - k * self.step) / 0.28
            if u <= 0: continue
            sc = 1.0 + 0.6 * (1 - back(u, 2.2)) if u < 1 else 1.0
            paste_scaled(im, L, W / 2, y0 + k * lh, sc * fit, clamp(u * 3))
        # camera shake on impact
        u = t - self.t0
        if u < .25:
            a = (1 - u / .25) * 14; dx, dy = a * math.sin(u * 90), a * math.cos(u * 70)
            im = im.transform((W, H), Image.AFFINE, (1, 0, dx, 0, 1, dy), Image.BILINEAR)
        return im

class Range(Beat):
    """battery bar. mode=ends (red extremes) | ideal (green 20-80)"""
    def setup(self):
        self.sfx.append((self.t0, 'whoosh_1', -10))
        self.mode = self.s.get('mode', 'ideal')
        if self.mode == 'ends':
            self.sfx += [(self.t0 + .45, 'error', -9), (self.t0 + .9, 'error', -9)]
        else:
            self.sfx += [(self.t0 + .25 + k * .07, 'tick', -16) for k in range(10)] + [(self.t0 + 1.05, 'ding', -12)]
    def render(self, t):
        im = BG.copy(); d = ImageDraw.Draw(im); u = t - self.t0
        e = ease_out(u / .4)
        x0, x1, y0, y1 = 110, 930, 520 + (1 - e) * 60, 760 + (1 - e) * 60
        cap = self.s.get('title', 'Pil seviyesi')
        d.text((x0, y0 - 150), tr_upper(cap), font=F(SEMI, 34), fill=MUTE)
        d.text((x0, y0 - 105), self.s.get('head', ''), font=F(BLACK, 76), fill=PAPER)
        rrect(d, (x0, y0, x1, y1), 44, outline=PAPER, width=10)
        rrect(d, (x1 + 12, (y0 + y1) / 2 - 55, x1 + 44, (y0 + y1) / 2 + 55), 12, fill=PAPER)
        n = 10; iw = (x1 - x0 - 44) / n
        for k in range(n):
            lo = k * 10; mid = lo + 5
            if self.mode == 'ends':
                bad = (k == 0 and u > .45) or (k == n - 1 and u > .9)
                col = RED if bad else (70, 74, 96)
                if bad and int(u * 8) % 2 == 0 and u < 1.6: col = (255, 120, 120)
            else:
                lit = u > .25 + k * .07
                col = (GRN if 20 <= mid <= 80 else (70, 74, 96)) if lit else (40, 43, 60)
            sx = x0 + 22 + k * iw
            rrect(d, (sx + 5, y0 + 24, sx + iw - 5, y1 - 24), 10, fill=col)
        fm = F(BLACK, 58); fl = F(HEAVY, 34)
        if self.mode == 'ends':
            for k, (lab, tt) in enumerate([('%0', .45), ('%100', .9)]):
                if u > tt:
                    px = x0 + 22 + (0.5 if k == 0 else 9.5) * iw
                    a = ease_out((u - tt) / .3)
                    d.text((px - text_w(d, lab, fm) / 2, y1 + 40 + (1 - a) * 20), lab, font=fm, fill=RED)
                    s = 'YIPRANIR'; d.text((px - text_w(d, s, fl) / 2, y1 + 110), s, font=fl, fill=PAPER)
        else:
            if u > 1.0:
                a = ease_out((u - 1.0) / .35)
                for p in (20, 80):
                    px = x0 + 22 + p / 10 * iw
                    d.line((px, y0 - 20, px, y1 + 30), fill=YEL, width=6)
                    s = f'%{p}'; d.text((px - text_w(d, s, fm) / 2, y1 + 40 + (1 - a) * 20), s, font=fm, fill=YEL)
                s = 'İDEAL ARALIK'; fw = F(BLACK, 44); tw = text_w(d, s, fw)
                cx = x0 + 22 + 5 * iw
                rrect(d, (cx - tw / 2 - 26, y1 + 140, cx + tw / 2 + 26, y1 + 214), 37, fill=GRN)
                d.text((cx - tw / 2, y1 + 150), s, font=fw, fill=INK)
        return im

class Question(Beat):
    def setup(self):
        self.ans = self.sub_t('answer_at', .65)
        self.atext = self.s.get('answer', 'HAYIR'); self.acol = tuple(self.s.get('answer_color', RED))
        self.sfx += [(self.t0, 'whoosh_3', -10), (self.t0 + .1, 'question', -10), (self.ans, self.s.get('answer_sfx', 'wrong'), -9)]
    def render(self, t):
        im = BG.copy(); d = ImageDraw.Draw(im); u = t - self.t0
        f = F(BLACK, 104)
        lines = self.s['lines']; y = 380
        for k, l in enumerate(lines):
            a = ease_out((u - k * .12) / .35)
            L = text_layer([(tr_upper(l), None)], f, PAPER)
            paste_scaled(im, L, W / 2, y + k * 118 + (1 - a) * 40, 1, a)
        if t >= self.ans:
            v = (t - self.ans) / .22
            fs = F(BLACK, 130); tw = int(ImageDraw.Draw(Image.new('RGB', (1, 1))).textlength(self.atext, font=fs))
            sw = max(560, tw + 90)
            st = Image.new('RGBA', (sw, 220), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            rrect(sd, (10, 10, sw - 10, 210), 30, outline=self.acol, width=14)
            sd.text(((sw - tw) / 2, 18), self.atext, font=fs, fill=self.acol)
            if sw > W - 80: st = st.resize((W - 80, int(220 * (W - 80) / sw)), Image.BICUBIC)
            st = st.rotate(-8, Image.BICUBIC, expand=True)
            paste_scaled(im, st, W / 2, 850, 1 + 0.8 * (1 - ease_out(v)), clamp(v * 2))
        return im

class Phone(Beat):
    """steps: [{"title":"Ayarlar","rows":[...],"tap":"Pil","tap_at":"Pil'e"}, {"title":"Pil","rows":[[label,"toggle"],[label,"›"]],"toggle":label,"toggle_at":"aç"}]"""
    def setup(self):
        self.sfx.append((self.t0, 'whoosh_1', -10))
        self.steps = self.s['steps']; self.times = []
        for k, st in enumerate(self.steps):
            if 'tap' in st:
                tt = self.sub_t_key(st, 'tap_at', .2 + .35 * k); st['_tap'] = tt
                self.sfx.append((tt, 'click', -6))
            if 'toggle' in st:
                tt = self.sub_t_key(st, 'toggle_at', .7); st['_tog'] = tt
                self.sfx += [(tt, 'click2', -8), (tt + .05, 'toggle', -6), (tt + .35, 'confirm', -12)]
        # screen switch right after each tap
        self.switch = [st['_tap'] + .25 for st in self.steps if '_tap' in st]
        for s in self.switch: self.sfx.append((s, 'whoosh_3', -16))
    def sub_t_key(self, st, key, frac):
        if key in st:
            i = find_word(self.words, st[key], self.ctx['anchor_idx']); return self.words[i][1] + 0.05
        return self.t0 + (self.t1 - self.t0) * frac
    def screen(self, st, t, tog_u):
        S = Image.new('RGB', (560, 1080), (0, 0, 0)); d = ImageDraw.Draw(S)
        d.text((40, 70), '9:41', font=F(SEMI, 26), fill=PAPER)
        d.text((40, 150), st['title'], font=F(BLACK, 62), fill=PAPER)
        y = 270
        for row in st['rows']:
            label, kind = (row, '›') if isinstance(row, str) else row
            hl = st.get('tap') == label and '_tap' in st and 0 <= t - st['_tap'] < .5
            rrect(d, (24, y, 536, y + 104), 22, fill=(58, 58, 66) if hl else (28, 28, 32))
            d.text((50, y + 28), label, font=F(SEMI, 40), fill=PAPER)
            if kind == 'toggle':
                on = tog_u if st.get('toggle') == label else 0
                col = tuple(int(a + (b - a) * on) for a, b in zip((72, 72, 80), GRN))
                rrect(d, (420, y + 28, 510, y + 76), 24, fill=col)
                kx = 424 + on * 42; d.ellipse((kx, y + 32, kx + 40, y + 72), fill=PAPER)
            else:
                d.text((500, y + 26), '›', font=F(SEMI, 44), fill=MUTE)
            st.setdefault('_rows', {})[label] = y
            y += 124
        return S
    def render(self, t):
        u = t - self.t0; e = ease_out(u / .45)
        full = self.render_full(t, e)
        im = BG.copy(); sc = 0.70
        lay = full.resize((int(W * sc), int(H * sc)), Image.BICUBIC)
        m = Image.new('L', lay.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, lay.size[0], lay.size[1]), 1, fill=255)
        im.paste(lay, ((W - lay.size[0]) // 2, 110), self._mask(lay.size))
        lbl = self.s.get('label')
        if lbl:
            d = ImageDraw.Draw(im); f = F(HEAVY, 40); tw = text_w(d, lbl, f)
            rrect(d, ((W - tw) / 2 - 28, 190, (W + tw) / 2 + 28, 260), 35, fill=YEL)
            d.text(((W - tw) / 2, 198), lbl, font=f, fill=INK)
        return im
    def _mask(self, size):
        if getattr(self, '_m', None) is None or self._m.size != size:
            # keep only the phone + its shadow: full-frame BG is same as ours, so plain paste is fine
            self._m = Image.new('L', size, 255)
        return self._m
    def render_full(self, t, e):
        im = BG.copy(); d = ImageDraw.Draw(im); u = t - self.t0
        k = sum(t >= s for s in self.switch); k = min(k, len(self.steps) - 1)
        st = self.steps[k]
        tog = ease_out((t - st['_tog']) / .25) if '_tog' in st else 0
        S = self.screen(st, t, tog)
        if k > 0 and t - self.switch[k - 1] < .3:  # slide transition
            v = ease_out((t - self.switch[k - 1]) / .3)
            P = self.screen(self.steps[k - 1], t, 0); C = Image.new('RGB', S.size)
            C.paste(P, (int(-v * 560), 0)); C.paste(S, (int((1 - v) * 560), 0)); S = C
        # phone body
        px, py = (W - 600) / 2, 330 + (1 - e) * 120
        sh = Image.new('RGBA', (760, 1300), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((80, 100, 680, 1220), 90, fill=(0, 0, 0, 170))
        sh = sh.filter(ImageFilter.GaussianBlur(40)); im.paste(sh, (int(px - 80), int(py - 60)), sh)
        rrect(d, (px, py, px + 600, py + 1120), 84, fill=(46, 48, 58))
        rrect(d, (px + 6, py + 6, px + 594, py + 1114), 80, fill=(8, 8, 10))
        m = Image.new('L', S.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 559, 1079), 64, fill=255)
        im.paste(S, (int(px + 20), int(py + 20)), m)
        rrect(d, (W / 2 - 80, py + 40, W / 2 + 80, py + 84), 22, fill=(0, 0, 0))
        # tap ripple
        if '_tap' in st or (k > 0 and False): pass
        for j, s2 in enumerate(self.steps):
            if '_tap' in s2 and j == k and 0 <= t - s2['_tap'] < .5:
                ry = s2['_rows'][s2['tap']] + 52 + py + 20; rx = px + 20 + 430
                v = (t - s2['_tap']) / .5
                r = 30 + 60 * ease_out(v)
                d.ellipse((rx - r, ry - r, rx + r, ry + r), outline=YEL, width=int(8 * (1 - v)) + 1)
                d.ellipse((rx - 26, ry - 26, rx + 26, ry + 26), fill=(255, 255, 255, 200))
        return im

class Chart(Beat):
    """charge curve over the night: rises to 80, holds, tops to 100 before alarm"""
    def setup(self):
        self.sfx += [(self.t0, 'whoosh_2', -10), (self.t0 + .6, 'scroll', -14)]
        self.hold = self.sub_t('hold_at', .3); self.top = self.sub_t('top_at', .7)
        self.sfx += [(self.hold, 'pop', -10), (self.top, 'ding', -10)]
    def render(self, t):
        im = BG.copy(); d = ImageDraw.Draw(im); u = t - self.t0
        x0, x1, y0, y1 = 150, 960, 500, 990
        e = ease_out(u / .4)
        d.text((x0 - 60, 190 + (1 - e) * 30), 'ŞARJ OPTİMİZASYONU', font=F(SEMI, 34), fill=MUTE)
        d.text((x0 - 60, 235 + (1 - e) * 30), 'Gece böyle şarj olur', font=F(BLACK, 66), fill=PAPER)
        for p in (0, 20, 40, 60, 80, 100):
            y = y1 - (y1 - y0) * p / 100
            d.line((x0, y, x1, y), fill=(44, 47, 66) if p != 80 else (90, 80, 30), width=2 if p != 80 else 4)
            d.text((x0 - 90, y - 18), f'%{p}', font=F(MED, 28), fill=MUTE if p != 80 else YEL)
        for lab, fx in (('23:00', 0), ('03:00', .5), ('07:00', 1)):
            x = x0 + (x1 - x0) * fx; d.text((x - text_w(d, lab, F(MED, 28)) / 2, y1 + 20), lab, font=F(MED, 28), fill=MUTE)
        def curve(s):  # s 0..1 -> pct
            if s < .25: return 30 + 50 * ease_out(s / .25, 2)
            if s < .82: return 80
            return 80 + 20 * ease_out((s - .82) / .14, 2) if s < .96 else 100
        # draw progress: up to hold quickly, flat until top time, then top
        if t < self.hold: prog = .25 * clamp((t - self.t0 - .3) / max(self.hold - self.t0 - .3, .2))
        elif t < self.top: prog = .25 + .57 * clamp((t - self.hold) / max(self.top - self.hold, .2))
        else: prog = .82 + .18 * clamp((t - self.top) / .6)
        pts = [(x0 + (x1 - x0) * s, y1 - (y1 - y0) * curve(s) / 100) for s in np.linspace(0, prog, max(2, int(prog * 120)))]
        if len(pts) > 1:
            poly = pts + [(pts[-1][0], y1), (pts[0][0], y1)]
            ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).polygon(poly, fill=(61, 220, 151, 45))
            im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im)
            d.line(pts, fill=GRN, width=10, joint='curve')
            hx, hy = pts[-1]; d.ellipse((hx - 16, hy - 16, hx + 16, hy + 16), fill=PAPER)
        if t > self.hold:
            a = ease_out((t - self.hold) / .3); s = '%80\'de bekler'
            f = F(HEAVY, 40); x = x0 + (x1 - x0) * .38; y = y0 + (y1 - y0) * .2 + 20 + (1 - a) * 20
            rrect(d, (x - 20, y, x + text_w(d, s, f) + 20, y + 64), 14, fill=YEL); d.text((x, y + 6), s, font=f, fill=INK)
        if t > self.top:
            a = ease_out((t - self.top) / .3); s = 'Uyanmadan %100'
            f = F(HEAVY, 40); x = x1 - text_w(d, s, f) - 10; y = y0 - 95 + (1 - a) * 20
            rrect(d, (x - 20, y, x + text_w(d, s, f) + 20, y + 64), 14, fill=GRN); d.text((x, y + 6), s, font=f, fill=INK)
        return im

class CTA(Beat):
    captions = True
    def setup(self):
        self.save_t = self.sub_t('save_at', .5)
        self.sfx += [(self.t0, 'whoosh_1', -10), (self.save_t, 'pop', -6), (self.save_t + .12, 'confirm', -10)]
    def render(self, t):
        im = BG.copy(); d = ImageDraw.Draw(im); u = t - self.t0
        a = ease_out(u / .35)
        for k, (s, col) in enumerate(self.s['lines']):
            f = F(BLACK, 96); L = text_layer([(tr_upper(s), tuple(col) if col else PAPER)], f, PAPER)
            paste_scaled(im, L, W / 2, 470 + k * 110 + (1 - ease_out((u - k * .1) / .35)) * 40, 1, clamp((u - k * .1) * 3))
        v = (t - self.save_t)
        cx, cy = W / 2, 860
        on = v > 0
        sc = back(clamp(v / .3), 2.5) if on else 1
        r = 105 * (sc if on else 1)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=YEL if on else INK2, outline=None if on else (70, 74, 96), width=6)
        icon_bookmark(d, cx, cy, 52 * (sc if on else 1), INK if on else PAPER)
        if on and v < .6:
            for k in range(8):
                ang = k * math.pi / 4; rr = 130 + 120 * ease_out(v / .6)
                px, py = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr
                s = 10 * (1 - v / .6); d.ellipse((px - s, py - s, px + s, py + s), fill=YEL)
        return im


class Bars(Beat):
    """comparison bars. items: [[label, sublabel, value0..1, "bad"|"good"|null, at_word|null]]"""
    def setup(self):
        self.sfx.append((self.t0, 'whoosh_1', -10))
        self.items = self.s['items']; self.ts = []
        for k, it in enumerate(self.items):
            at = it[4] if len(it) > 4 else None
            if at:
                i = find_word(self.words, at, self.ctx['anchor_idx']); tt = self.words[i][1]
            else:
                tt = self.t0 + .35 + k * .35
            self.ts.append(tt)
            self.sfx.append((tt, 'error' if it[3] == 'bad' else ('confirm' if it[3] == 'good' else 'pop'), -9 if it[3] else -12))
    def render(self, t):
        im = BG.copy(); d = ImageDraw.Draw(im); u = t - self.t0; e = ease_out(u / .4)
        x0, x1 = 110, 970
        d.text((x0, 220 + (1 - e) * 30), tr_upper(self.s.get('title', '')), font=F(SEMI, 34), fill=MUTE)
        d.text((x0, 265 + (1 - e) * 30), self.s.get('head', ''), font=F(BLACK, 70), fill=PAPER)
        y = 420
        for k, (lab, sub, val, kind, *_) in enumerate(self.items):
            a = ease_out((t - self.ts[k]) / .45)
            col = RED if kind == 'bad' else (GRN if kind == 'good' else (120, 126, 150))
            d.text((x0, y), lab, font=F(BLACK, 50), fill=PAPER if a > 0 else (70, 74, 96))
            d.text((x0, y + 62), sub, font=F(MED, 32), fill=MUTE)
            by = y + 112
            rrect(d, (x0, by, x1, by + 64), 32, fill=(30, 33, 48))
            if a > 0:
                w = max(64, (x1 - x0) * val * a)
                rrect(d, (x0, by, x0 + w, by + 64), 32, fill=col)
                if kind and a > .9:
                    tag = self.s.get('tags', {}).get(kind, 'EN HIZLI' if kind == 'bad' else 'EN İYİ')
                    f = F(HEAVY, 32); tw = text_w(d, tag, f)
                    if tw + 48 < w: d.text((x0 + w - tw - 24, by + 12), tag, font=f, fill=INK)
                    else: d.text((x0 + w + 20, by + 12), tag, font=f, fill=col)
            y += 205
        return im

class Steps(Beat):
    """numbered steps. items: [[text, at_word]]"""
    def setup(self):
        self.sfx.append((self.t0, 'whoosh_2', -10))
        self.ts = []
        for k, (txt, at) in enumerate(self.s['items']):
            i = find_word(self.words, at, self.ctx['anchor_idx']); tt = self.words[i][1]
            self.ts.append(tt); self.sfx += [(tt, 'pop', -9), (tt + .25, 'tick', -14)]
    def render(self, t):
        im = BG.copy(); d = ImageDraw.Draw(im); u = t - self.t0; e = ease_out(u / .4)
        x0 = 110
        d.text((x0, 220 + (1 - e) * 30), tr_upper(self.s.get('title', '')), font=F(SEMI, 34), fill=MUTE)
        d.text((x0, 265 + (1 - e) * 30), self.s.get('head', ''), font=F(BLACK, 70), fill=PAPER)
        n = len(self.s['items']); rh = 128 if n <= 4 else 100; gap = rh + (22 if n <= 4 else 16); fs_ = 50 if n <= 4 else 44
        y = 420
        cur = max([k for k in range(n) if t >= self.ts[k]] or [-1])
        for k, (txt, _) in enumerate(self.s['items']):
            a = ease_out((t - self.ts[k]) / .35); on = a > 0
            done = k < cur
            rrect(d, (x0 - (1 - a) * 30 if on else x0, y, 970, y + rh), 30,
                  fill=(36, 40, 58) if on else (22, 24, 36), outline=YEL if k == cur else None, width=4)
            cx, cy = x0 + 70, y + rh // 2
            d.ellipse((cx - 36, cy - 36, cx + 36, cy + 36), fill=(GRN if done else YEL) if on else (44, 47, 66))
            if done: icon_check(d, cx, cy, 20, INK, 9)
            else:
                f = F(BLACK, 46); s = str(k + 1); d.text((cx - text_w(d, s, f) / 2, cy - 30), s, font=f, fill=INK if on else MUTE)
            d.text((x0 + 140, cy - fs_ * 0.62), txt, font=F(BLACK, fs_), fill=PAPER if on else (70, 74, 96))
            y += gap
        return im

class CommentCTA(Beat):
    """'Yoruma KELİME yaz' : comment box types the keyword, sends, DM notification arrives"""
    def setup(self):
        self.kw = self.s.get('keyword', 'LİSTE')
        self.type_t = self.sub_t('type_at', .35); self.dm_t = self.sub_t('dm_at', .75)
        self.send_t = self.type_t + 0.12 * len(self.kw) + .25
        self.sfx += [(self.t0, 'whoosh_1', -10), (self.t0 + .15, 'open', -12)]
        self.sfx += [(self.type_t + k * .12, 'click2', -12) for k in range(len(self.kw))]
        self.sfx += [(self.send_t, 'pop', -6), (self.dm_t, 'ding', -8), (self.dm_t + .08, 'confirm', -12)]
    def render(self, t):
        im = BG.copy(); d = ImageDraw.Draw(im); u = t - self.t0; e = ease_out(u / .4)
        f1 = F(BLACK, 92)
        L = text_layer([('YORUMA', None)], f1, PAPER); paste_scaled(im, L, W / 2, 330 + (1 - e) * 30, 1, e)
        # keyword pill
        a = back(clamp((u - .15) / .35), 2)
        fk = F(BLACK, 120); kw = tr_upper(self.kw)
        P = Image.new('RGBA', (int(text_w(d, kw, fk)) + 100, 170), (0, 0, 0, 0)); pd = ImageDraw.Draw(P)
        pd.rounded_rectangle((0, 0, P.size[0] - 1, 169), 36, fill=YEL); pd.text((50, 16), kw, font=fk, fill=INK)
        P = P.rotate(-3, Image.BICUBIC, expand=True)
        paste_scaled(im, P, W / 2, 480, a)
        L2 = text_layer([('YAZ', None)], f1, PAPER); paste_scaled(im, L2, W / 2, 630, 1, clamp((u - .3) * 3))
        # comment input bar
        y = 760; x0, x1 = 90, 990
        rrect(d, (x0, y, x1, y + 120), 60, fill=(30, 33, 48), outline=(70, 74, 96), width=3)
        d.ellipse((x0 + 22, y + 22, x0 + 98, y + 98), fill=(70, 74, 96))
        d.text((x0 + 44, y + 30), 'S', font=F(BLACK, 46), fill=PAPER)
        n = int(clamp((t - self.type_t) / (0.12 * len(self.kw))) * len(self.kw)) if t >= self.type_t else 0
        typed = kw[:n]
        if t < self.send_t + .1:
            txt = typed if typed else 'Yorum ekle…'
            d.text((x0 + 130, y + 32), txt, font=F(BLACK if typed else MED, 48), fill=PAPER if typed else MUTE)
            if typed and int(t * 3) % 2 == 0 and t < self.send_t:
                cx = x0 + 136 + text_w(d, typed, F(BLACK, 48)); d.rectangle((cx, y + 34, cx + 5, y + 90), fill=YEL)
            col = YEL if n == len(self.kw) else (70, 74, 96)
            d.text((x1 - 130, y + 36), 'Paylaş', font=F(HEAVY, 40), fill=col)
        else:
            d.text((x0 + 130, y + 32), 'Yorum gönderildi', font=F(MED, 44), fill=MUTE)
            icon_check(d, x1 - 70, y + 60, 22, GRN, 9, clamp((t - self.send_t) / .3))
        # DM notification banner
        if t >= self.dm_t:
            v = ease_out((t - self.dm_t) / .35)
            by = 900 + (1 - v) * 60
            rrect(d, (x0, by, x1, by + 150), 34, fill=PAPER)
            d.ellipse((x0 + 26, by + 30, x0 + 116, by + 120), fill=INK)
            d.text((x0 + 48, by + 46), 'tp', font=F(BLACK, 42), fill=YEL)
            d.text((x0 + 140, by + 26), 'tugpiksel', font=F(BLACK, 40), fill=INK)
            d.text((x0 + 140, by + 80), self.s.get('dm_text', 'İşte liste, hepsi burada →'), font=F(MED, 36), fill=(60, 60, 70))
            d.text((x1 - 110, by + 30), 'şimdi', font=F(MED, 28), fill=(120, 120, 130))
        return im

class Keys(Beat):
    """keycaps pressed in sync. keys: [[label, at_word], ...]"""
    def setup(self):
        self.sfx.append((self.t0, 'whoosh_1', -10))
        self.ts = []
        for lab, at in self.s['keys']:
            i = find_word(self.words, at, self.ctx['anchor_idx']); tt = self.words[i][1]
            self.ts.append(tt); self.sfx.append((tt, 'click', -4))
        self.sfx.append((self.ts[-1] + .25, 'confirm', -10))
    def render(self, t):
        im = BG.copy(); d = ImageDraw.Draw(im); u = t - self.t0; e = ease_out(u / .4)
        d.text((110, 260 + (1 - e) * 30), tr_upper(self.s.get('title', 'Kısayol')), font=F(SEMI, 34), fill=MUTE)
        d.text((110, 305 + (1 - e) * 30), self.s.get('head', ''), font=F(BLACK, 70), fill=PAPER)
        n = len(self.s['keys']); kw = [300 if len(l) > 3 else 220 for l, _ in self.s['keys']]
        gap = 70; total = sum(kw) + gap * (n - 1); x = (W - total) / 2; y = 560
        for k, (lab, _) in enumerate(self.s['keys']):
            on = t >= self.ts[k]; held = on and t < self.ts[-1] + .6
            dy = 14 if held else 0
            col = YEL if on else (52, 56, 78)
            rrect(d, (x, y + 24, x + kw[k], y + 244), 36, fill=(8, 9, 14))
            rrect(d, (x, y + dy, x + kw[k], y + 220 + dy), 36, fill=col)
            rrect(d, (x + 14, y + 12 + dy, x + kw[k] - 14, y + 190 + dy), 28, fill=tuple(min(255, c + 18) for c in col))
            f = F(BLACK, 76 if len(lab) > 1 else 110); tw = text_w(d, lab, f)
            d.text((x + (kw[k] - tw) / 2, y + 60 + dy - (8 if len(lab) == 1 else 0)), lab, font=f, fill=INK if on else MUTE)
            if k < n - 1:
                d.text((x + kw[k] + gap / 2 - 18, y + 70), '+', font=F(BLACK, 80), fill=MUTE)
            x += kw[k] + gap
        if t >= self.ts[-1] + .2:
            a = ease_out((t - self.ts[-1] - .2) / .3); s2 = self.s.get('result', 'Seçim modu açıldı')
            f = F(HEAVY, 44); tw = text_w(d, s2, f)
            rrect(d, ((W - tw) / 2 - 30, 880 + (1 - a) * 20, (W + tw) / 2 + 30, 952 + (1 - a) * 20), 36, fill=GRN)
            d.text(((W - tw) / 2, 890 + (1 - a) * 20), s2, font=f, fill=INK)
        return im

class Capture(Beat):
    """screen with uncopyable text; drag-select box draws, then 'copied' toast"""
    def setup(self):
        self.sel = self.sub_t('select_at', .1); self.cp = self.sub_t('copy_at', .55)
        self.sfx += [(self.t0, 'whoosh_2', -10), (self.sel, 'scroll', -12), (self.cp, 'shutter', -8), (self.cp + .1, 'ding', -12)]
        self.img = grade_photo(Image.open(self.s['path']).convert('RGB')) if self.s.get('path') else None
    def render(self, t):
        im = BG.copy(); d = ImageDraw.Draw(im); u = t - self.t0; e = ease_out(u / .4)
        x0, y0, x1, y1 = 90, 250 + (1 - e) * 60, 990, 980 + (1 - e) * 60
        rrect(d, (x0, y0, x1, y1), 30, fill=(236, 236, 240))
        rrect(d, (x0, y0, x1, y0 + 64), 30, fill=(210, 212, 220)); d.rectangle((x0, y0 + 34, x1, y0 + 64), fill=(210, 212, 220))
        for k, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            d.ellipse((x0 + 28 + k * 40, y0 + 20, x0 + 52 + k * 40, y0 + 44), fill=c)
        d.text((x0 + 170, y0 + 16), self.s.get('window', 'fatura_2026.pdf'), font=F(SEMI, 30), fill=(70, 70, 80))
        lines = self.s.get('lines', ['IBAN: TR12 0006 4000 0011 2345 6789 01', 'Alıcı: Örnek Ltd. Şti.', 'Tutar: 4.250,00 TL', 'Açıklama: Aralık faturası'])
        ty = y0 + 140
        for k, l in enumerate(lines):
            d.text((x0 + 60, ty + k * 92), l, font=F(SEMI, 44), fill=(30, 30, 40))
        # lock badge
        rrect(d, (x1 - 300, y1 - 90, x1 - 30, y1 - 30), 30, fill=(255, 77, 77))
        d.text((x1 - 276, y1 - 82), 'Kopyalanamaz', font=F(HEAVY, 32), fill=PAPER)
        if t >= self.sel:
            v = ease_out((t - self.sel) / max(self.cp - self.sel - .1, .3))
            sx0, sy0 = x0 + 40, ty - 24; sx1 = sx0 + (x1 - x0 - 80) * v; sy1 = sy0 + (len(lines) * 92 + 10) * v
            ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            od.rectangle((sx0, sy0, sx1, sy1), fill=(255, 210, 63, 60), outline=YEL, width=6)
            im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im)
            # cursor crosshair
            d.line((sx1 - 26, sy1, sx1 + 26, sy1), fill=INK, width=5); d.line((sx1, sy1 - 26, sx1, sy1 + 26), fill=INK, width=5)
        if t >= self.cp:
            if t - self.cp < .12:
                ov = Image.new('RGB', (W, H), (255, 255, 255)); im = Image.blend(im, ov, .5 * (1 - (t - self.cp) / .12)); d = ImageDraw.Draw(im)
            a = ease_out((t - self.cp) / .3); s2 = 'Panoya kopyalandı'
            f = F(HEAVY, 46); tw = text_w(d, s2, f); by = 1040 - (1 - a) * 30
            rrect(d, ((W - tw) / 2 - 90, by, (W + tw) / 2 + 40, by + 84), 42, fill=GRN)
            icon_check(d, (W - tw) / 2 - 46, by + 42, 18, INK, 8, clamp((t - self.cp) / .35))
            d.text(((W - tw) / 2, by + 14), s2, font=f, fill=INK)
        return im

class SonraCTA(Beat):
    """Share sheet -> ••• -> Sonra'ya Kaydet -> auto category toast -> logo + store badges"""
    def setup(self):
        self.more = self.sub_t('more_at', .15); self.save = self.sub_t('save_at', .4)
        self.cat = self.sub_t('cat_at', .65); self.end = self.cat + 1.1
        self.category = self.s.get('category', 'Yap')
        self.sfx += [(self.t0, 'whoosh_1', -10), (self.t0 + .1, 'open', -12),
                     (self.more, 'click', -6), (self.more + .2, 'whoosh_3', -16),
                     (self.save, 'click', -5), (self.save + .15, 'pop', -8),
                     (self.cat, 'confirm', -8), (self.cat + .1, 'ding', -14),
                     (self.end, 'whoosh_2', -10), (self.end + .35, 'hit', -12)]
        lg = Image.open(ROOT + '/assets/logo-transparent.png').convert('RGBA')
        self.logo_s = lg.resize((96, 96), Image.LANCZOS); self.logo_l = lg.resize((300, 300), Image.LANCZOS)
        self.badges = [Image.open(ROOT + f'/assets/badge-{b}.png').convert('RGBA') for b in ('appstore', 'googleplay')]
    def sheet(self, t):
        S = Image.new('RGB', (560, 1080), (16, 16, 18)); d = ImageDraw.Draw(S)
        # blurred video thumbnail behind
        rrect(d, (24, 60, 536, 360), 28, fill=(34, 36, 48))
        d.text((54, 90), 'tugpiksel', font=F(SEMI, 26), fill=MUTE)
        d.text((54, 130), 'Telefonunu böyle', font=F(BLACK, 40), fill=PAPER)
        d.text((54, 178), 'şarj etme', font=F(BLACK, 40), fill=YEL)
        # sheet panel
        rrect(d, (0, 420, 560, 1100), 36, fill=(30, 30, 34))
        rrect(d, (250, 436, 310, 444), 4, fill=(80, 80, 88))
        d.text((32, 466), 'Paylaş', font=F(BOLD, 36), fill=PAPER)
        if t < self.more + .25:
            icons = [('Mesajlar', (52, 199, 89)), ('WhatsApp', (37, 211, 102)), ('Kopyala', (90, 90, 100)), ('Diğer', (70, 70, 80))]
            for k, (nm, col) in enumerate(icons):
                cx = 70 + k * 140; cy = 600
                hl = nm == 'Diğer' and 0 <= t - self.more < .4
                d.ellipse((cx - 48, cy - 48, cx + 48, cy + 48), fill=(120, 120, 132) if hl else col)
                if nm == 'Diğer':
                    for j in (-22, 0, 22): d.ellipse((cx + j - 7, cy - 7, cx + j + 7, cy + 7), fill=PAPER)
                d.text((cx - text_w(d, nm, F(MED, 24)) / 2, cy + 60), nm, font=F(MED, 24), fill=PAPER)
            for k, nm in enumerate(['Bağlantıyı kopyala', 'Kaydet', 'Bildir']):
                y = 740 + k * 92; rrect(d, (24, y, 536, y + 78), 18, fill=(44, 44, 50)); d.text((50, y + 20), nm, font=F(SEMI, 32), fill=PAPER)
        else:
            rows = ['Kopyala', 'Notlara ekle', "Sonra'ya Kaydet", 'Hatırlatıcı']
            for k, nm in enumerate(rows):
                y = 540 + k * 108; son = nm.startswith('Sonra')
                hl = son and t >= self.save - .05
                rrect(d, (24, y, 536, y + 92), 20, fill=(66, 92, 70) if hl else ((40, 52, 44) if son else (44, 44, 50)))
                d.text((50, y + 26), nm, font=F(BOLD if son else SEMI, 34), fill=PAPER)
                if son: S.paste(self.logo_s.resize((64, 64), Image.LANCZOS), (450, y + 14), self.logo_s.resize((64, 64), Image.LANCZOS))
                if son: self._son_y = y
        # toast
        if t >= self.cat:
            v = ease_out((t - self.cat) / .3)
            y = 1080 - v * 300
            rrect(d, (24, y, 536, y + 250), 30, fill=(28, 52, 38))
            S.paste(self.logo_s, (50, int(y + 30)), self.logo_s)
            d.text((170, y + 40), 'Kaydedildi', font=F(BLACK, 40), fill=PAPER)
            d.text((170, y + 92), 'Otomatik kategori:', font=F(MED, 28), fill=(190, 220, 200))
            f = F(BLACK, 40); tw = text_w(d, self.category, f)
            rrect(d, (170, y + 140, 170 + tw + 44, y + 206), 33, fill=GRN)
            d.text((192, y + 148), self.category, font=f, fill=INK)
            icon_check(d, 470, y + 172, 26, GRN, 10, clamp((t - self.cat - .15) / .3))
        return S
    def render(self, t):
        im = BG.copy(); d = ImageDraw.Draw(im); u = t - self.t0
        if t < self.end:
            e = ease_out(u / .4)
            S = self.sheet(t)
            sc = 0.74; px, py = (W - 600 * sc) / 2, 150 + (1 - e) * 90
            lay = Image.new('RGBA', (600, 1120), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            ld.rounded_rectangle((0, 0, 599, 1119), 84, fill=(46, 48, 58)); ld.rounded_rectangle((6, 6, 593, 1113), 80, fill=(8, 8, 10))
            m = Image.new('L', S.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 559, 1079), 64, fill=255)
            lay.paste(S, (20, 20), m); ld.rounded_rectangle((220, 40, 380, 84), 22, fill=(0, 0, 0))
            # tap ripples
            for tt, pos in ((self.more, (20 + 70 + 3 * 140, 20 + 600)), (self.save, (20 + 470, 20 + 540 + 2 * 108 + 46))):
                if 0 <= t - tt < .45:
                    v = (t - tt) / .45; r = 26 + 50 * ease_out(v)
                    ld.ellipse((pos[0] - r, pos[1] - r, pos[0] + r, pos[1] + r), outline=YEL, width=max(1, int(8 * (1 - v))))
            lay = lay.resize((int(600 * sc), int(1120 * sc)), Image.BICUBIC)
            im.paste(lay, (int(px), int(py)), lay)
            f = F(HEAVY, 38); s = "Paylaş › ••• › Sonra'ya Kaydet"; tw = text_w(d, s, f)
            rrect(d, ((W - tw) / 2 - 26, 998, (W + tw) / 2 + 26, 1066), 34, fill=YEL); d.text(((W - tw) / 2, 1006), s, font=f, fill=INK)
        else:
            v = t - self.end
            a = back(clamp(v / .4), 1.8)
            paste_scaled(im, self.logo_l, W / 2, 470, a)
            f = F(BLACK, 64); s = 'Kaydet, unutma.'; a2 = ease_out((v - .25) / .35)
            d.text(((W - text_w(d, s, f)) / 2, 660 + (1 - a2) * 30), s, font=f, fill=PAPER if a2 > 0 else INK)
            a3 = ease_out((v - .4) / .35)
            if a3 > 0:
                bw = 300; gap = 30; x0 = (W - 2 * bw - gap) / 2
                for k, b in enumerate(self.badges):
                    bb = b.resize((bw, int(b.size[1] * bw / b.size[0])), Image.LANCZOS)
                    paste_scaled(im, bb, x0 + k * (bw + gap) + bw / 2, 820 + (1 - a3) * 30, 1, a3)
        return im

TYPES = {'keys': Keys, 'capture': Capture, 'comment_cta': CommentCTA, 'bars': Bars, 'steps': Steps, 'sonra_cta': SonraCTA, 'photo': Photo, 'slam': Slam, 'range': Range, 'question': Question, 'phone': Phone, 'chart': Chart, 'cta': CTA}

# ======================= main =======================
def main():
    spec = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]
    text = open(spec['script'], encoding='utf-8').read().strip()
    x16 = load_mono(spec['audio'])
    words = align(text, x16)
    dur = len(x16) / 16000 + spec.get('tail', 0.6); N = int(dur * FPS)
    # beats
    beats, pos = [], 0
    starts = []
    for b in spec['beats']:
        i = 0 if b['at'] == '^' else find_word(words, b['at'], pos)
        pos = i; starts.append((max(0, words[i][1] - 0.12) if i else 0, i))
    for k, b in enumerate(spec['beats']):
        t0, i = starts[k]; t1 = starts[k + 1][0] if k + 1 < len(starts) else dur
        beats.append(TYPES[b['type']](b, words, t0, t1, {'anchor_idx': i}))
    # caption pages
    pages, cur = [], []
    for wi, w in enumerate(words):
        cur.append(wi)
        txt = ' '.join(words[j][0] for j in cur)
        if len(cur) >= 3 or len(txt) > 16 or re.search(r'[.,:!?]$', w[0]):
            pages.append(cur); cur = []
    if cur: pages.append(cur)
    fcap = F(BLACK, 84)
    # avatar
    AD = ROOT + '/avatar'
    av = [Image.open(f'{AD}/cut_{k}.png').crop((0, 110, 941, 1330)) for k in ('mouth_closed', 'mouth_half', 'mouth_open')]
    side = np.ones(941, np.float32); fw = 90
    side[:fw] = np.linspace(0, 1, fw) ** 1.5; side[-fw:] = np.linspace(1, 0, fw) ** 1.5
    AVS = 0.56
    avs = []
    for a in av:
        al = np.asarray(a.getchannel('A')).astype(np.float32) * side[None, :]
        a = a.copy(); a.putalpha(Image.fromarray(al.astype('uint8')))
        avs.append(a.resize((int(941 * AVS), int(1220 * AVS)), Image.NEAREST))
    avw, avh = avs[0].size
    shadow = Image.new('RGBA', (avw + 200, avh + 200), (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 160), (100, 100), avs[0]); shadow = shadow.filter(ImageFilter.GaussianBlur(30))
    # mouth states from voice
    spf = 16000 // FPS
    rms = np.array([np.sqrt(np.mean(x16[i*spf:(i+1)*spf]**2) + 1e-9) if i*spf < len(x16) else 0 for i in range(N)])
    ref = np.percentile(rms[rms > .005], 85); lv = rms / ref
    state = np.where(lv > .75, 2, np.where(lv > .3, 1, 0))
    for i in range(1, N - 1):
        if state[i-1] == state[i+1] != state[i]: state[i] = state[i-1]
    # bottom gradient for legibility
    gy = np.clip((np.arange(H) - 1000) / 920, 0, 1) ** 1.4 * 0.92
    gt = np.clip(1 - np.arange(H) / 360, 0, 1) ** 2 * 0.6
    GRAD = (1 - np.maximum(gy, gt))[:, None, None].astype(np.float32)
    beat_starts = [b.t0 for b in beats]
    tag_f = F(HEAVY, 36)
    _d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    topic_lines = wrap_lines(_d, tr_upper(spec.get('topic', 'Pratik bilgi')), tag_f, 600)[:2]

    tmp = out + '.video.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-maxrate', '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for fi in range(N):
        t = fi / FPS
        k = max(j for j, s in enumerate(beat_starts) if s <= t) if t >= beat_starts[0] else 0
        b = beats[k]; im = b.render(t)
        # transition: 7-frame push from previous beat
        if k > 0 and t - b.t0 < 7 / FPS:
            v = ease_out((t - b.t0) / (7 / FPS))
            prev = beats[k-1].render(t)
            c = Image.new('RGB', (W, H)); c.paste(prev, (0, int(-v * 180))); im = Image.blend(prev.transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, v * 180)), im, v)
        a = np.asarray(im).astype(np.float32)
        a *= VIG
        g = GRAIN[fi % len(GRAIN)]; a += np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None]
        a = a * GRAD
        im = Image.fromarray(a.clip(0, 255).astype('uint8'))
        d = ImageDraw.Draw(im)
        # top: progress + series tag
        d.rectangle((0, 0, W, 10), fill=(40, 42, 58)); d.rectangle((0, 0, int(W * t / dur), 10), fill=YEL)
        ty = 66
        for li, line in enumerate(topic_lines):
            tw = text_w(d, line, tag_f)
            rrect(d, (56, ty, 56 + tw + 40, ty + 62), 12, fill=YEL if li == 0 else INK)
            d.text((76, ty + 9), line, font=tag_f, fill=INK if li == 0 else PAPER); ty += 68
        # avatar (bottom center) with emphasis punch on beat change
        punch = 1 + 0.035 * max(0, 1 - (t - b.t0) / .25) if k > 0 else 1
        breathe = 1 + 0.006 * math.sin(t * 2 * math.pi / 3.2)
        sc = punch * breathe
        A = avs[state[min(fi, N - 1)]]
        if abs(sc - 1) > 0.002: A = A.resize((int(avw * sc), int(avh * sc)), Image.NEAREST)
        ax, ay = (W - A.size[0]) // 2, H - A.size[1] + 10
        im.paste(shadow, (ax - 100 + 10, ay - 100 + 20), shadow)
        im.paste(A, (ax, ay), A)
        # captions (word highlight)
        if b.captions:
            pg = None
            for pi_, pgw in enumerate(pages):
                s0 = words[pgw[0]][1]; e0 = words[pgw[-1]][2]
                nxt = words[pages[pi_ + 1][0]][1] if pi_ + 1 < len(pages) else e0 + .4
                if s0 - .05 <= t < min(nxt, e0 + .5): pg = pgw; ps = s0; break
            if pg:
                toks = [tr_upper(words[j][0]) for j in pg]
                act = max([j for j in pg if words[j][1] <= t] or [pg[0]])
                sp = 22; widths = [text_w(d, s, fcap) for s in toks]; total = sum(widths) + sp * (len(toks) - 1)
                pop = back(clamp((t - ps) / .18), 2)
                L = Image.new('RGBA', (int(total) + 60, 140), (0, 0, 0, 0)); ld = ImageDraw.Draw(L); x = 30
                for j, s, w_ in zip(pg, toks, widths):
                    if j == act:
                        rrect(ld, (x - 14, 14, x + w_ + 14, 122), 18, fill=YEL)
                        ld.text((x, 18), s, font=fcap, fill=INK)
                    else:
                        ld.text((x, 18), s, font=fcap, fill=PAPER, stroke_width=6, stroke_fill=(0, 0, 0))
                    x += w_ + sp
                maxw = W - 80
                sc2 = min(1, maxw / L.size[0]) * (0.85 + 0.15 * pop)
                paste_scaled(im, L, W / 2, 1150, sc2)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()

    # ---------- audio mix: voice + sfx
    SR = 44100
    def rd(path):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
        return np.frombuffer(raw, np.int16).astype(np.float32).reshape(-1, 2) / 32768
    voice = rd(spec['audio'])
    mix = np.zeros((int(dur * SR) + SR, 2), np.float32); mix[:len(voice)] += voice
    events = [e for b in beats for e in b.sfx]
    cache = {}
    for tt, name, db in events:
        if name not in cache: cache[name] = rd(f'{ROOT}/sfx/{name}.wav')
        s = cache[name] * (10 ** (db / 20)); i0 = int(max(tt, 0) * SR)
        n = min(len(s), len(mix) - i0); mix[i0:i0 + n] += s[:n]
    peak = np.abs(mix).max(); mix = mix / max(peak, 1.0) * 0.95 if peak > 0.95 else mix
    mix = mix[:int(dur * SR)]
    wpath = out + '.mix.wav'
    w = wave.open(wpath, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-i', wpath, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out], check=True)
    os.remove(tmp); os.remove(wpath)
    json.dump({'words': words, 'beats': [(type(b).__name__, b.t0, b.t1) for b in beats], 'sfx': events},
              open(out + '.json', 'w'), ensure_ascii=False, indent=1)
    print('done', out, f'{dur:.1f}s', len(events), 'sfx')

if __name__ == '__main__':
    main()
