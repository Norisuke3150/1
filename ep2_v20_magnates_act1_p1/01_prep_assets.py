"""01_prep_assets.py  素材の取得 → ライセンス照合 → 縮小 → 深度マップ → credits.json
使い方: python 01_prep_assets.py [photos|videos|pdfs|depth|credits ...] (省略時は全部)
        --depth-model depth_anything_v2_vits_int8.onnx
Wikimediaの 429 は Retry-After を守って待つ。CC BY-SA だけの写真は取得時に止める。"""
import argparse, hashlib, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
from PIL import Image, ImageFilter, ImageOps
Image.MAX_IMAGE_PIXELS = None
D = Path(__file__).resolve().parent; A = D/'assets'; RAW = D/'work/raw'; RAW.mkdir(parents=True, exist_ok=True)
UA = 'kozo-asset-prep/1.0 (documentary asset script)'
CONTACT = os.environ.get('KOZO_UA_CONTACT', '')  # 任意。利用者本人が設定した場合だけ、画像サーバーへの識別名に付ける
def ua(url): return UA.replace(')', f'; {CONTACT})') if CONTACT and url.startswith('https://upload.wikimedia.org/') else UA
MAN = json.loads((D/'assets_manifest.json').read_text('utf8'))
ap = argparse.ArgumentParser(); ap.add_argument('steps', nargs='*'); ap.add_argument('--depth-model', default='work/depth_anything_v2_vits_int8.onnx'); ap.add_argument('--max-wait', type=int, default=700); ap.add_argument('--tries', type=int, default=8)
a = ap.parse_args(); STEPS = a.steps or ['photos', 'videos', 'pdfs', 'depth', 'credits']

def get(url):
    tries = a.tries
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': ua(url)}), timeout=90) as r: return r.read()
        except urllib.error.HTTPError as e:
            w = int(e.headers.get('Retry-After') or 5)
            if e.code != 429 or i == tries-1 or w > a.max_wait: raise SystemExit(f'取得失敗 {e.code} (Retry-After {w}s) {url}\n{e.read()[:300]}')
            print(f'429: {w}s 待機', flush=True); time.sleep(w+2+8*i)

LIC = {'CC0 1.0': 'publicdomain/zero/1.0', 'CC BY 2.0': 'licenses/by/2.0', 'CC BY 2.5': 'licenses/by/2.5', 'CC BY 3.0': 'licenses/by/3.0', 'CC BY 4.0': 'licenses/by/4.0'}
def check_license(p):
    page = get('https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(p['file'].replace(' ', '_'))).decode('utf8', 'replace')
    body = page.split('mw-imagepage-content')[-1].split('id="filehistory"')[0]; L = p['license']
    ok = LIC[L] in body if L in LIC else ('ublic domain' in body if L == 'Public Domain' else 'Ministry of Land, Infrastr' in body)
    if not ok: raise SystemExit(f"ライセンス不一致: {p['file']} に {L} の表記がない")

if 'photos' in STEPS:
    (A/'photos').mkdir(parents=True, exist_ok=True)
    for p in MAN['photos']:
        out = A/'photos'/f"{p['id']}.jpg"
        if out.exists(): continue
        if not p.get('license_checked'): check_license(p)  # 照合済み(日付入り)なら省略
        n = p['file'].replace(' ', '_'); h = hashlib.md5(n.encode()).hexdigest()
        # Wikimediaの案内(https://w.wiki/GHai)に従い、原寸ではなく規定サイズ(3840 / 1920 / 1280)のサムネイルを使う
        raw = RAW/f"{p['id']}{Path(n).suffix.lower()}"; q = urllib.parse.quote(n)
        if not raw.exists(): raw.write_bytes(get(f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{p.get('px', 1920)}px-{q}"))
        im = ImageOps.exif_transpose(Image.open(raw)).convert('RGB'); size = im.size
        for box in p.get('blur', []):  # 車のナンバー・ポスター・電話番号を判読できないようにする(比率 x0,y0,x1,y1)
            bx = [round(v*size[i%2]) for i, v in enumerate(box)]; im.paste(im.crop(bx).filter(ImageFilter.GaussianBlur(size[0]/110)), bx[:2])
        im.thumbnail((5200, 5200) if p['id'].startswith('gsi') else (3200, 3200), Image.LANCZOS); im.save(out, quality=93)
        print(p['id'], size, '->', im.size, flush=True)
if 'videos' in STEPS:
    (A/'video').mkdir(parents=True, exist_ok=True)
    for v in MAN['videos']:
        out = A/'video'/f"px_{v['id']}.mp4"
        if not out.exists(): out.write_bytes(get(f"https://videos.pexels.com/video-files/{v['id']}/{v['id']}-hd_1920_1080_{v['fps']}fps.mp4"))
if 'pdfs' in STEPS:
    import pymupdf
    (A/'docs').mkdir(parents=True, exist_ok=True)
    for d in MAN['pdfs']:
        f = RAW/f"{d['id']}.pdf"
        if not f.exists(): f.write_bytes(get(d['url']))
        doc = pymupdf.open(f); text = [pg.get_text() for pg in doc]; full = re.sub(r'\s', '', ''.join(text))
        rep = {'pages': len(doc), 'chars': len(full), 'おやさとやかた': full.count('おやさとやかた'), '八町四方': full.count('八町四方'), '天理教': full.count('天理教')}
        print(d['id'], rep); (A/'docs'/f"{d['id']}_scan.json").write_text(json.dumps(rep, ensure_ascii=False), 'utf8')
        for n in d.get('pages', [1]):
            pg = doc[n-1]; pg.get_pixmap(dpi=300, alpha=False).save(A/'docs'/f"{d['id']}_p{n:03d}.png")
            words = [[round(c, 5) for c in (w[0]/pg.rect.width, w[1]/pg.rect.height, w[2]/pg.rect.width, w[3]/pg.rect.height)]+[w[4]] for w in pg.get_text('words')]
            (A/'docs'/f"{d['id']}_p{n:03d}.json").write_text(json.dumps(words, ensure_ascii=False), 'utf8')
if 'depth' in STEPS:
    import numpy as np, onnxruntime as ort, resource, cv2
    so = ort.SessionOptions(); so.intra_op_num_threads = 2; so.enable_cpu_mem_arena = False
    s = ort.InferenceSession(a.depth_model, so, providers=['CPUExecutionProvider']); inp = s.get_inputs()[0].name
    (A/'depth').mkdir(parents=True, exist_ok=True)
    for p in MAN['photos']:
        if not p.get('depth'): continue
        out = A/'depth'/f"{p['id']}.png"
        if out.exists(): continue
        if not (A/'photos'/f"{p['id']}.jpg").exists(): print('写真が未取得:', p['id']); continue
        im = Image.open(A/'photos'/f"{p['id']}.jpg"); t = time.time()
        x = (np.asarray(im.resize((518, 518), Image.BICUBIC), np.float32)/255-[0.485, 0.456, 0.406])/[0.229, 0.224, 0.225]
        d = np.squeeze(s.run(None, {inp: x.transpose(2, 0, 1)[None].astype(np.float32)})[0])
        lo, hi = np.percentile(d, [1, 99]); d = np.clip((d-lo)/(hi-lo), 0, 1).astype(np.float32)
        w = 1024; h = round(w*im.height/im.width); g = cv2.cvtColor(np.asarray(im.resize((w, h))), cv2.COLOR_RGB2GRAY)
        d = cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC); d = cv2.dilate(d, np.ones((5, 5))); d = cv2.GaussianBlur(d, (0, 0), 2.5)
        Image.fromarray((np.clip(d, 0, 1)*255).astype('uint8')).save(out); print('depth', p['id'], f'{time.time()-t:.1f}s', flush=True)
    print('depth peak RSS MB', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
if 'credits' in STEPS:
    c = []
    for p in MAN['photos']:
        L = p['license']; c.append({'id': p['id'], 'title': p['file'], 'author': p['author'], 'source': 'https://commons.wikimedia.org/wiki/File:'+urllib.parse.quote(p['file'].replace(' ', '_')), 'license': L,
          'license_url': 'https://creativecommons.org/'+LIC[L]+'/' if L in LIC else None, 'modified': 'トリミング・色調補正・ズーム/視差処理' + ('・一部ぼかし' if p.get('blur') else '')})
    for v in MAN['videos']: c.append({'id': 'px_'+v['id'], 'title': v['title'], 'author': 'Pexels', 'source': f"https://www.pexels.com/video/{v['id']}/", 'license': 'Pexels License', 'license_url': 'https://www.pexels.com/license/', 'modified': 'トリミング・色調補正（画面に「イメージ」表記）'})
    for d in MAN['pdfs']: c.append({'id': d['id'], 'title': d['title'], 'author': d['author'], 'source': d['url'], 'license': d['license'], 'license_url': None, 'modified': '無改変（ハイライトは別レイヤー）'})
    c.append({'id': 'map', 'title': 'OpenFreeMap / OpenMapTiles', 'author': '© OpenStreetMap contributors', 'source': 'https://openfreemap.org/', 'license': 'ODbL 1.0', 'license_url': 'https://www.openstreetmap.org/copyright', 'modified': '配色変更・ティルトシフト'})
    for n, t in (('03_tension_Beginning_of_Conflict', 'Beginning of Conflict'), ('04_mystery_Hidden_Truth', 'Hidden Truth')): c.append({'id': n, 'title': t, 'author': 'FreePD', 'source': 'https://archive.org/details/abook-music-freepd-cc0', 'license': 'CC0 1.0', 'license_url': 'https://creativecommons.org/publicdomain/zero/1.0/', 'modified': '音量調整・編集'})
    (D/'credits.json').write_text(json.dumps(c, ensure_ascii=False, indent=1), 'utf8'); print('credits', len(c))
