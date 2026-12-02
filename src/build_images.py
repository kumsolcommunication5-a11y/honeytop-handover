"""업체 하나의 이미지를 새로 넣거나 바꾼다.
사용법 (저장소 맨 위 폴더에서):
    python src/build_images.py 4 "D:/사랑인한의원 이미지"      (폴더)
    python src/build_images.py 4 "D:/사랑인한의원.zip"          (zip)
  - 4 = 업체 번호 (src/clinics.js 의 f 값 앞 숫자, NAS 폴더 번호와 같음)
  - 폴더 구조가 그대로 사이트의 묶음 이름이 된다 (예: 교통사고/분할이미지 → '교통사고 › 분할이미지')
  - 맨 위에 둔 파일은 이름에 '썸네일'이 있으면 썸네일, '긴이미지'가 있으면 긴이미지로 묶인다
결과: dl/NN-001.bin … (업체 원본 zip 을 3.5MB 조각으로 나눈 것) 와 data/img-N.js 가 바뀐다.
'전체 받기'를 누르면 사이트가 조각을 이어 붙여 zip 하나로 내려준다.
다음에 python src/build_site.py 로 index.html 을 다시 만들고, 바뀐 파일을 깃허브에 올린다.
필요: pip install pillow
"""
import sys, os, re, io, json, glob, struct, base64, zipfile
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
S = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(S); DL = os.path.join(ROOT, 'dl')
PIECE = 3_500_000   # 조각 크기 (사이트 app.js 의 PIECE 와 같아야 함)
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
    prefix = f'{k:02d}.{nm}'
    # 1) 업체 이미지 전체를 압축 없는 zip 하나로 (메모리에서)
    buf = io.BytesIO(); zf = zipfile.ZipFile(buf, 'w', zipfile.ZIP_STORED); gout = []
    for g in order:
        items = []
        for rel, raw in sorted(groups[g], key=lambda x: numkey(x[0])):
            arc = f'{prefix}/{rel}'
            zf.writestr(zipfile.ZipInfo(arc, date_time=(2026, 1, 1, 0, 0, 0)), raw)
            im = Image.open(io.BytesIO(raw)); w, h = im.size; im = im.convert('RGB'); lng = h > w * 2.2
            if lng: im = im.crop((0, 0, w, int(w * 1.6)))
            im.thumbnail((240, 384)); bio = io.BytesIO(); im.save(bio, 'JPEG', quality=62)
            b = os.path.basename(rel)
            items.append({'p': 'data:image/jpeg;base64,' + base64.b64encode(bio.getvalue()).decode(),
                          'arc': arc, 'n': len(raw), 'd': f'{nm}_{b}', 't': os.path.splitext(b)[0], 's': f'{w}×{h}', 'long': lng})
        gout.append([g, items])
    zf.close(); blob = buf.getvalue()
    # 2) 사진마다 zip 안에서의 위치(o) 기록 → 사이트가 그 부분만 꺼내 받음
    zr = zipfile.ZipFile(io.BytesIO(blob)); off = {}
    for inf in zr.infolist():
        nl, el = struct.unpack('<HH', blob[inf.header_offset + 26:inf.header_offset + 30])
        off[inf.filename] = inf.header_offset + 30 + nl + el
    for g in gout:
        for x in g[1]: x['o'] = off[x['arc']]; del x['arc']
    # 3) 3.5MB 조각으로 나눠 저장: dl/NN-001.bin, NN-002.bin …
    os.makedirs(DL, exist_ok=True)
    for old in glob.glob(os.path.join(DL, f'{k:02d}-*')): os.remove(old)
    np_ = (len(blob) + PIECE - 1) // PIECE
    for i in range(np_):
        open(os.path.join(DL, f'{k:02d}-{i+1:03d}.bin'), 'wb').write(blob[i * PIECE:(i + 1) * PIECE])
    data = load_data()
    data[nm] = {'k': k, 'zn': prefix, 'size': len(blob), 'np': np_, 'g': gout, 'cnt': sum(len(g[1]) for g in gout)}
    save_data(data)
    print(f'{nm}: {data[nm]["cnt"]}장, {round(len(blob)/1048576)}MB → 조각 {np_}개 (dl/{k:02d}-001.bin ~ {k:02d}-{np_:03d}.bin)')
    print('다음: python src/build_site.py')

main()
