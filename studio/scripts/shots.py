"""Real screenshots of a tool from its official GitHub repo (README / docs images).
usage:
  python3 shots.py owner/repo OUTDIR [n=8]          # images referenced in the repo README
  python3 shots.py owner/repo OUTDIR n path/in/repo  # images in a folder of the repo (e.g. docs/images)
  python3 shots.py URL OUTDIR                       # one image from raw.githubusercontent.com
Writes OUTDIR/<k>.png + OUTDIR/credits.json (+ OUTDIR/sheet.jpg contact sheet).
Only raw.githubusercontent.com is reachable from the cloud; badges/SVG/tiny images are skipped.
If the README has fewer than 2 reachable images, image files of the repo are listed with a blobless clone.
ALWAYS look at sheet.jpg and pick only real product UI (no third-party characters, memes, people, other brands' logos).
Use these in the `shot` beat; put the credit ("Görsel: <owner>/<repo> (GitHub, <license>)") in the caption.
"""
import sys, os, re, json, subprocess, time, io, urllib.parse
from PIL import Image, ImageDraw

RAW = 'https://raw.githubusercontent.com'
UA = 'Mozilla/5.0 TugPikselVideoBot/1.0 (https://github.com/goktu78)'

def get(url, tries=2):
    for k in range(tries):
        r = subprocess.run(['curl', '-s', '-f', '-L', '-m', '60', '-A', UA, url], capture_output=True)
        if r.returncode == 0: return r.stdout
        time.sleep(3)
    return None

def find_branch(repo):
    for br in ('main', 'master', 'dev', 'develop', 'trunk'):
        for name in ('README.md', 'readme.md', 'README.MD', 'Readme.md', 'README'):
            b = get(f'{RAW}/{repo}/{br}/{name}', 1)
            if b: return br, name, b.decode('utf-8', 'ignore')
    return None, None, ''

def license_of(repo, br):
    for name in ('LICENSE', 'LICENSE.md', 'LICENSE.txt', 'COPYING', 'license'):
        b = get(f'{RAW}/{repo}/{br}/{name}', 1)
        if b:
            t = b.decode('utf-8', 'ignore')[:600].upper()
            for key, lab in (('MIT LICENSE', 'MIT'), ('APACHE LICENSE', 'Apache-2.0'), ('GNU AFFERO', 'AGPL'), ('GNU LESSER', 'LGPL'),
                             ('GNU GENERAL PUBLIC', 'GPL'), ('BSD', 'BSD'), ('MOZILLA PUBLIC', 'MPL-2.0'), ('UNLICENSE', 'Unlicense')):
                if key in t: return lab
            return 'lisans: repo LICENSE'
    return 'lisans belirtilmemiş'

BAD = re.compile(r'(shields\.io|badge|badgen|travis|circleci|codecov|\.svg(\?|$)|logo|icon|avatar|sponsor|star-history|contrib)', re.I)

def readme_imgs(md):
    out = re.findall(r'!\[[^\]]*\]\(\s*<?([^)\s>]+)', md) + re.findall(r'<img[^>]+src=["\']([^"\']+)', md, re.I)
    out += re.findall(r'^\[[^\]]+\]:\s*(\S+\.(?:png|jpe?g|gif|webp))', md, re.I | re.M)
    seen, res = set(), []
    for u in out:
        if u in seen or BAD.search(u): continue
        seen.add(u); res.append(u)
    return res

def resolve(u, repo, br, base_dir=''):
    if u.startswith('//'): u = 'https:' + u
    if u.startswith('http'):
        m = re.match(r'https://github\.com/([^/]+/[^/]+)/(?:blob|raw)/([^/]+)/(.+?)(\?.*)?$', u)
        if m: return f'{RAW}/{m.group(1)}/{m.group(2)}/{m.group(3)}'
        return u if u.startswith(RAW) else None   # other hosts are not reachable
    u = u.split('#')[0].split('?')[0].lstrip('./')
    if u.startswith('/'): u = u[1:]
    elif base_dir: u = base_dir.rstrip('/') + '/' + u
    return f'{RAW}/{repo}/{br}/{urllib.parse.quote(u)}'

GOOD = re.compile(r'(screenshot|screen|editor|demo|preview|banner|hero|overview|ui|app|example-output|showcase|og-image)', re.I)
SKIP = re.compile(r'(icon|logo|favicon|badge|apple-touch|sprite|test|fixture|__|node_modules|examples?/|emoji|avatar|sponsor|doremon|pika|meme)', re.I)

def tree_imgs(repo, n):
    """list image files of the repo with a blobless shallow clone (api.github.com is not reachable)"""
    tmp = f'/tmp/shots_tree_{repo.replace("/", "_")}'
    subprocess.run(['rm', '-rf', tmp])
    r = subprocess.run(['timeout', '150', 'git', 'clone', '-q', '--depth', '1', '--filter=blob:none', '--no-checkout',
                        f'https://github.com/{repo}', tmp], capture_output=True)
    if r.returncode: return None, []
    br = subprocess.run(['git', '-C', tmp, 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True, text=True).stdout.strip() or 'main'
    files = subprocess.run(['git', '-C', tmp, 'ls-tree', '-r', '--name-only', 'HEAD'], capture_output=True, text=True).stdout.split('\n')
    files = [f for f in files if re.search(r'\.(png|jpe?g|webp|gif)$', f, re.I) and not SKIP.search(f)]
    files.sort(key=lambda f: (0 if GOOD.search(f) else 1, 0 if re.search(r'(\.github|docs?|assets|images|screenshots|media)/', f, re.I) else 1, len(f)))
    return br, [f'{RAW}/{repo}/{br}/{urllib.parse.quote(f)}' for f in files[:n * 4]]

def load_img(b):
    try:
        im = Image.open(io.BytesIO(b)); im.seek(0); im = im.convert('RGB'); return im
    except Exception: return None

def main():
    src, od = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    folder = sys.argv[4] if len(sys.argv) > 4 else None
    os.makedirs(od, exist_ok=True); credits = []
    if src.startswith('http'):
        m = re.match(rf'{RAW}/([^/]+/[^/]+)/([^/]+)/', src); repo, br = (m.group(1), m.group(2)) if m else ('?', 'main')
        cands = [src]
    else:
        repo = src.strip('/'); br, name, md = find_branch(repo)
        if not br: print('README bulunamadı:', repo); sys.exit(1)
        if folder:
            # list a folder via the GitHub tree is not reachable (api.github.com 403); fall back to README links inside that folder
            cands = [resolve(u, repo, br) for u in readme_imgs(md)]
            cands = [c for c in cands if c and f'/{folder.strip("/")}/' in c]
        else:
            cands = [resolve(u, repo, br) for u in readme_imgs(md)]
        if len([c for c in cands if c]) < 2:   # README has few reachable images -> look in the repo files
            tb, more = tree_imgs(repo, n)
            if tb: cands = [c for c in cands if c] + more
    lic = license_of(repo, br) if repo != '?' else '?'
    k = 0
    for c in [c for c in cands if c]:
        b = get(c)
        if not b: continue
        im = load_img(b)
        if im is None or im.size[0] < 600 or im.size[1] < 300: continue
        k += 1; p = os.path.join(od, f'{k}.png'); im.save(p)
        credits.append({'file': p, 'url': c, 'repo': repo, 'license': lic, 'w': im.size[0], 'h': im.size[1],
                        'credit': f'Görsel: {repo} (GitHub, {lic})'})
        print(k, im.size, c)
        if k >= n: break
    json.dump(credits, open(os.path.join(od, 'credits.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if credits:
        th = []
        for cr in credits:
            im = Image.open(cr['file']); im.thumbnail((480, 320)); th.append(im)
        sheet = Image.new('RGB', (500 * min(3, len(th)), 360 * ((len(th) + 2) // 3)), (245, 246, 250)); d = ImageDraw.Draw(sheet)
        for i, im in enumerate(th):
            x, y = 500 * (i % 3) + 10, 360 * (i // 3) + 10; sheet.paste(im, (x, y)); d.text((x, y + 325), str(i + 1), fill=(0, 0, 0))
        sheet.save(os.path.join(od, 'sheet.jpg'))
    else:
        print('Kullanılabilir gerçek görsel bulunamadı -> temsili grafik (kodla çizilen kart) kullan.')

if __name__ == '__main__':
    main()
