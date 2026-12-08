"""Faithful re-creations of real screens, shot with headless Chromium (Göktuğ 8 Aralık: "benzerlerini çekebiliriz").
Use when the real screenshot can't be downloaded (phone settings, OS menus, websites). Menu names/paths MUST come from the
official help page / real UI; never invent features. Output is a PNG usable in engine4 (broll/hook) and carousel4.
usage:
  python3 mock.py page.html out.png [--w 1179 --h 2556]                  # any hand-written HTML
  python3 mock.py spec.json out.png                                       # template: ios | android | windows (see below)
spec: {"template":"ios","title":"Gizlilik ve Güvenlik","back":"Ayarlar","sections":[{"header":"...","rows":[
        {"label":"Konum Servisleri","value":"Açık","icon":"#1A82FB","chev":true,"toggle":null,"hl":true}]}],"footer":"..."}
       template android: same keys (Material style); windows: {"title","nav":[...],"rows":[{"label","sub","toggle"}]}
"hl": true draws nothing special in the PNG (engine4 frames it); keep the screen clean like the real thing.
"""
import sys, json, html, os
from playwright.sync_api import sync_playwright

CSS_IOS = """
*{box-sizing:border-box;margin:0;padding:0} body{background:#F2F2F7;font-family:-apple-system,'SF Pro Text','Inter',sans-serif;width:%(w)dpx;height:%(h)dpx;overflow:hidden;color:#000}
.sb{height:162px;display:flex;justify-content:space-between;align-items:flex-end;padding:0 96px 26px;font-weight:600;font-size:51px}
.nav{padding:10px 48px 0;color:#007AFF;font-size:51px;height:120px;display:flex;align-items:center}
h1{font-size:102px;font-weight:700;padding:6px 48px 40px;letter-spacing:-1px}
.hdr{font-size:39px;color:#6D6D72;text-transform:uppercase;padding:34px 96px 18px}
.grp{background:#fff;margin:0 48px;border-radius:30px;overflow:hidden}
.row{display:flex;align-items:center;min-height:132px;padding:0 42px 0 48px;position:relative;font-size:51px}
.row+.row:after{content:'';position:absolute;top:0;left:%(sep)dpx;right:0;height:2px;background:#E2E2E7}
.ic{width:87px;height:87px;border-radius:20px;margin-right:42px;flex:none}
.lb{flex:1}.vl{color:#8A8A8E;margin-right:24px}.ch{color:#C4C4C7;font-size:56px;font-weight:600}
.tg{width:153px;height:93px;border-radius:47px;background:#E9E9EA;position:relative}.tg.on{background:#34C759}
.tg:after{content:'';position:absolute;top:6px;left:6px;width:81px;height:81px;border-radius:50%%;background:#fff;box-shadow:0 3px 8px rgba(0,0,0,.18)}
.tg.on:after{left:66px}.ft{font-size:39px;color:#6D6D72;padding:18px 96px 0;line-height:1.35}
"""
CSS_AND = """
*{box-sizing:border-box;margin:0;padding:0} body{background:#F7F9FC;font-family:'Roboto','Inter',sans-serif;width:%(w)dpx;height:%(h)dpx;overflow:hidden;color:#1B1B1F}
.sb{height:120px;display:flex;justify-content:space-between;align-items:center;padding:0 60px;font-size:42px;font-weight:500}
.nav{height:150px;display:flex;align-items:center;padding:0 50px;font-size:60px}.nav b{font-weight:400;margin-left:40px}
h1{font-size:96px;font-weight:400;padding:40px 60px 50px}
.hdr{font-size:40px;color:#3F5F90;font-weight:500;padding:40px 60px 16px}
.grp{margin:0 36px}.row{display:flex;align-items:center;min-height:170px;padding:0 30px;font-size:52px}
.ic{width:72px;height:72px;border-radius:50%%;margin-right:48px;flex:none}.lb{flex:1}.lb small{display:block;color:#5E6068;font-size:40px;margin-top:6px}
.vl{color:#5E6068;margin-right:20px}.ch{display:none}
.tg{width:156px;height:96px;border-radius:48px;background:#E1E2EC;border:5px solid #757780;position:relative}.tg.on{background:#3F5F90;border-color:#3F5F90}
.tg:after{content:'';position:absolute;top:18px;left:18px;width:50px;height:50px;border-radius:50%%;background:#757780}.tg.on:after{left:76px;top:9px;width:68px;height:68px;background:#fff}
.ft{font-size:40px;color:#5E6068;padding:20px 66px;line-height:1.4}
"""
def ios_like(spec, w, h, css):
    out = ['<div class="sb"><span>%s</span><span>●●● 100%%</span></div>' % spec.get('time', '9:41')]
    if spec.get('back'): out.append('<div class="nav">‹ %s</div>' % html.escape(spec['back']))
    out.append('<h1>%s</h1>' % html.escape(spec.get('title', '')))
    for sec in spec.get('sections', []):
        if sec.get('header'): out.append('<div class="hdr">%s</div>' % html.escape(sec['header']))
        out.append('<div class="grp">')
        for r in sec['rows']:
            ic = '<div class="ic" style="background:%s"></div>' % r['icon'] if r.get('icon') else ''
            sub = '<small>%s</small>' % html.escape(r['sub']) if r.get('sub') else ''
            right = ''
            if r.get('value'): right += '<span class="vl">%s</span>' % html.escape(r['value'])
            if r.get('toggle') is not None: right += '<div class="tg%s"></div>' % (' on' if r['toggle'] else '')
            elif r.get('chev', True): right += '<span class="ch">›</span>'
            out.append('<div class="row">%s<div class="lb">%s%s</div>%s</div>' % (ic, html.escape(r['label']), sub, right))
        out.append('</div>')
        if sec.get('footer'): out.append('<div class="ft">%s</div>' % html.escape(sec['footer']))
    sep = 177 if any(r.get('icon') for s in spec.get('sections', []) for r in s['rows']) else 48
    return '<html><head><meta charset="utf-8"><style>%s</style></head><body>%s</body></html>' % (css % dict(w=w, h=h, sep=sep), ''.join(out))

def main():
    src, out = sys.argv[1], sys.argv[2]; a = sys.argv[3:]
    w = int(a[a.index('--w') + 1]) if '--w' in a else 1179; h = int(a[a.index('--h') + 1]) if '--h' in a else 2556
    if src.endswith('.json'):
        spec = json.load(open(src, encoding='utf-8')); t = spec.get('template', 'ios')
        w, h = spec.get('w', w if t != 'windows' else 1920), spec.get('h', h if t != 'windows' else 1200)
        page = ios_like(spec, w, h, CSS_IOS if t == 'ios' else CSS_AND)
        tmp = out + '.html'; open(tmp, 'w', encoding='utf-8').write(page); src = tmp
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=1)
        pg.goto('file://' + os.path.abspath(src)); pg.wait_for_timeout(200); pg.screenshot(path=out); b.close()
    if src.endswith('.json.html') or src == out + '.html': os.remove(out + '.html')
    print('ok', out, w, h)

if __name__ == '__main__':
    main()
