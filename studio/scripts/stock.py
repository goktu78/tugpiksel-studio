"""Free-licence stock search on Wikimedia Commons (no API key).
usage: python3 stock.py "query" OUTDIR [n=8]
Writes candidates as OUTDIR/<k>.jpg + OUTDIR/credits.json, and a contact sheet OUTDIR/sheet.jpg.
Only CC0 / Public domain / CC BY / CC BY-SA files, min 1200px on the long side.
"""
import sys, json, os, re, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageFont
UA = {'User-Agent': 'Mozilla/5.0 TugPikselVideoBot/1.0 (https://github.com/goktu78)'}
OK = re.compile(r'^(cc0|public domain|pd|cc by(-sa)? ?[1-4]\.0|cc by(-sa)?)', re.I)

import subprocess, time
def get(url):
    for k in range(3):
        r = subprocess.run(['curl', '-s', '-f', '-m', '60', '-A', UA['User-Agent'], url], capture_output=True)
        if r.returncode == 0: time.sleep(2); return r.stdout
        time.sleep(10 + 10 * k)
    raise RuntimeError('fetch failed ' + url[:90])

def search(q, n=8):
    p = {'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': f'{q} filetype:bitmap',
         'gsrnamespace': 6, 'gsrlimit': 40, 'prop': 'imageinfo', 'iiprop': 'url|size|extmetadata|mime',
         'iiurlwidth': 1600}
    d = json.loads(get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(p)))
    pages = sorted(d.get('query', {}).get('pages', {}).values(), key=lambda x: x.get('index', 0))
    out = []
    for pg in pages:
        ii = pg['imageinfo'][0]; md = ii.get('extmetadata', {})
        lic = md.get('LicenseShortName', {}).get('value', '')
        if not OK.match(lic.strip()) or ii.get('mime') not in ('image/jpeg', 'image/png'): continue
        if max(ii['width'], ii['height']) < 1200: continue
        artist = re.sub('<[^>]+>', '', md.get('Artist', {}).get('value', '')).strip()
        out.append({'title': pg['title'], 'url': re.sub(r'/(\d+)px-', '/1280px-', ii['thumburl'].split('?')[0].replace('://thumb.wikimedia.org/', '://upload.wikimedia.org/')), 'page': ii['descriptionurl'],
                    'license': lic, 'artist': artist[:80], 'w': ii['width'], 'h': ii['height']})
        if len(out) >= n: break
    return out

if __name__ == '__main__':
    q, od = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    os.makedirs(od, exist_ok=True)
    res = search(q, n); thumbs = []
    for k, r in enumerate(res):
        p = f'{od}/{k}.jpg'
        try:
            data = get(r['url'])
        except Exception as ex:
            print('skip', r['title'][:50]); r['file'] = None; thumbs.append(Image.new('RGB', (10, 10))); continue
        with open(p, 'wb') as f: f.write(data)
        r['file'] = p; thumbs.append(Image.open(p).convert('RGB')); time.sleep(3)
    json.dump(res, open(f'{od}/credits.json', 'w'), ensure_ascii=False, indent=1)
    if thumbs:
        S = 300; sheet = Image.new('RGB', (S * 4, S * ((len(thumbs) + 3) // 4)), (30, 30, 30)); d = ImageDraw.Draw(sheet)
        for k, im in enumerate(thumbs):
            im.thumbnail((S - 6, S - 30)); x, y = (k % 4) * S, (k // 4) * S
            sheet.paste(im, (x + 3, y + 3)); d.text((x + 6, y + S - 24), f'{k} {res[k]["license"][:18]}', fill=(255, 255, 0))
        sheet.save(f'{od}/sheet.jpg')
    print(len(res), 'results'); [print(k, r['license'], r['title'][:70]) for k, r in enumerate(res)]
