"""업체 하나의 이미지를 새로 넣거나 바꾼다.
사용법 (저장소 맨 위 폴더에서):
    python src/build_images.py 4 "D:/사랑인한의원 이미지"      (폴더)
    python src/build_images.py 4 "D:/사랑인한의원.zip"          (zip)
  - 4 = 업체 번호 (src/clinics.js 의 f 값 앞 숫자, NAS 폴더 번호와 같음)
  - 폴더 구조가 그대로 사이트의 묶음 이름이 된다 (예: 교통사고/분할이미지 → '교통사고 › 분할이미지')
  - 맨 위에 둔 파일은 이름에 '썸네일'이 있으면 썸네일, '긴이미지'가 있으면 긴이미지로 묶인다
결과: dl/NN-k.zip (9MB 이하로 나눈 원본 묶음) 와 data/img-N.js 가 바뀐다.
다음에 python src/build_site.py 로 index.html 을 다시 만들고, 바뀐 파일을 깃허브에 올린다.
필요: pip install pillow
"""
import sys, os, re, io, json, glob, struct, base64, zipfile
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
S = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(S); DL = os.path.join(ROOT, 'dl')
LIM = 9 * 1024 * 1024
EXT = ('.png', '.jpg', '.jpeg', '.webp', '.gif')

DATA = os.path.join(ROOT, 'data')
def load_data():
    data = {}
    for p in sorted(glob.glob(os.path.join(DATA, 'img-*.js')), key=lambda p: int(re.search(r'img-(\d+)', p).group(1))):
        t = open(p, encoding='utf-8').read(); data.update(json.loads(t[t.index('||{},') + 5:t.rindex(')')]))
    return data

def save_data(data, lim=3_400_000):
    """업체 이미지 데이터를 3.4MB 이하 파일 여러 개(data/img-N.js)로 나눠 저장 (웹 업로드 제한 대비)"""
    os.makedirs(DATA, exist_ok=True)
    for old in glob.glob(os.path.join(DATA, 'img-*.js')): os.remove(old)
    order = sorted(data, key=lambda n: data[n]['k'])
    chunks, cur, size = [], {}, 0
    for n in order:
        b = len(json.dumps(data[n], ensure_ascii=False).encode())
        if cur and size + b > lim: chunks.append(cur); cur, size = {}, 0
        cur[n] = data[n]; size += b
    if cur: chunks.append(cur)
    for i, c in enumerate(chunks, 1):
        open(os.path.join(DATA, f'img-{i}.js'), 'w', encoding='utf-8').write(
            'window.IMG=Object.assign(window.IMG||{},' + json.dumps(c, ensure_ascii=False, separators=(',', ':')) + ');\n')

def clinic_name(k):
    for l in open(os.path.join(S, 'clinics.js'), encoding='utf-8'):
        m = re.search(r'n:"([^"]+)".*?f:"(\d+)', l)
        if m and int(m.group(2)) == k:
            return m.group(1)
    sys.exit(f'{k}번 업체를 src/clinics.js 에서 찾지 못했습니다')

def read_source(src):
    out = []
    if os.path.isdir(src):
        for p in glob.glob(os.path.join(src, '**', '*'), recursive=True):
            if p.lower().endswith(EXT):
                out.append((os.path.relpath(p, src).replace('\\', '/'), open(p, 'rb').read()))
    else:
        zf = zipfile.ZipFile(src)
        for i in zf.infolist():
            n = i.filename
            if not (i.flag_bits & 0x800):
                try: n = n.encode('cp437').decode('cp949')
                except Exception: pass
            if n.lower().endswith(EXT):
                out.append((n, zf.read(i)))
    # 맨 위 공통 폴더 하나는 벗겨낸다 (zip 안에 업체명 폴더가 한 겹 더 있는 경우)
    tops = {r.split('/')[0] for r, _ in out}
    if len(tops) == 1 and all('/' in r for r, _ in out):
        out = [(r.split('/', 1)[1], b) for r, b in out]
    return out

def label(rel):
    d, b = os.path.dirname(rel), os.path.basename(rel)
    if d: return d.replace('/', ' › ')
    if '썸네일' in b: return '썸네일'
    if '긴이미지' in b: return '긴이미지'
    return '기본 이미지'

def numkey(r):
    b = os.path.basename(r); m = re.search(r'\d+', b)
    return (int(m.group()) if m else 10**6, b)

def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    k = int(sys.argv[1]); nm = clinic_name(k); files = read_source(sys.argv[2])
    if not files: sys.exit('이미지 파일이 없습니다')
    groups = {}
    for rel, raw in files: groups.setdefault(label(rel), []).append((rel, raw))
    order = sorted(groups, key=lambda g: (0 if g.startswith('썸네일') else 1 if '썸네일' in g else 2, g))
    os.makedirs(DL, exist_ok=True)
    for old in glob.glob(os.path.join(DL, f'{k:02d}-*.zip')): os.remove(old)
    prefix = f'{k:02d}.{nm}'; parts = []; cur = None; size = 0; gout = []
    for g in order:
        items = []
        for rel, raw in sorted(groups[g], key=lambda x: numkey(x[0])):
            if cur is None or size + len(raw) > LIM:
                if cur: cur.close()
                parts.append(os.path.join(DL, f'{k:02d}-{len(parts)+1}.zip'))
                cur = zipfile.ZipFile(parts[-1], 'w', zipfile.ZIP_STORED); size = 0
            arc = f'{prefix}/{rel}'
            cur.writestr(zipfile.ZipInfo(arc, date_time=(2026, 1, 1, 0, 0, 0)), raw); size += len(raw)
            im = Image.open(io.BytesIO(raw)); w, h = im.size; im = im.convert('RGB'); lng = h > w * 2.2
            if lng: im = im.crop((0, 0, w, int(w * 1.6)))
            im.thumbnail((240, 384)); bio = io.BytesIO(); im.save(bio, 'JPEG', quality=62)
            b = os.path.basename(rel)
            items.append({'p': 'data:image/jpeg;base64,' + base64.b64encode(bio.getvalue()).decode(), 'z': len(parts),
                          'arc': arc, 'n': len(raw), 'd': f'{nm}_{b}', 't': os.path.splitext(b)[0], 's': f'{w}×{h}', 'long': lng})
        gout.append([g, items])
    cur.close()
    for pi, pp in enumerate(parts, 1):
        zr = zipfile.ZipFile(pp); f = open(pp, 'rb'); off = {}
        for inf in zr.infolist():
            f.seek(inf.header_offset); hd = f.read(30); nl, el = struct.unpack('<HH', hd[26:30])
            off[inf.filename] = inf.header_offset + 30 + nl + el
        for g in gout:
            for x in g[1]:
                if x['z'] == pi: x['o'] = off[x['arc']]
    for g in gout:
        for x in g[1]: del x['arc']
    data = load_data()
    data[nm] = {'k': k, 'parts': [{'u': 'dl/' + os.path.basename(x), 'mb': round(os.path.getsize(x) / 1048576)} for x in parts],
                'zn': prefix, 'g': gout, 'cnt': sum(len(g[1]) for g in gout)}
    save_data(data)
    print(f'{nm}: {data[nm]["cnt"]}장, 묶음 {len(parts)}개 →', ', '.join(os.path.basename(x) for x in parts))
    print('다음: python src/build_site.py')

main()
