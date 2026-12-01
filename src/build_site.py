"""src 폴더의 원본으로 사이트 파일을 다시 만든다.
사용법 (저장소 맨 위 폴더에서):  python src/build_site.py

만들어지는 것 (모두 3.5MB 이하라 깃허브 웹 업로드로도 올라감):
  index.html        ← 화면·동작·업체 정보
  img/*.png         ← '일하는 방법' 캡처 (src/images 복사본)
  (data/img-N.js 는 build_images.py 가 만든다 — 업체별 이미지 목록과 미리보기)
"""
import os, re, json, shutil, glob
S = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(S)
rd = lambda f: open(os.path.join(S, f), encoding='utf-8').read()

# 1) 업체 이미지 데이터 파일 (build_images.py 가 만들어 둔 data/img-N.js)
chunks = sorted(glob.glob(os.path.join(ROOT, 'data', 'img-*.js')), key=lambda p: int(re.search(r'img-(\d+)', p).group(1)))

# 2) 캡처 이미지 복사
os.makedirs(os.path.join(ROOT, 'img'), exist_ok=True)
for p in glob.glob(os.path.join(S, 'images', '*.png')):
    shutil.copy(p, os.path.join(ROOT, 'img', os.path.basename(p)))

# 3) index.html
tags = ''.join(f'<script src="data/{os.path.basename(p)}"></script>\n' for p in chunks)
html = (rd('head.html') + '\n' + rd('body.html') + '\n' + tags + '<script>\n{\nconst IMG=window.IMG||{};\n'
        + rd('clinics.js') + '\n' + rd('app.js') + '\n}\n</script>\n</body>\n</html>\n')
html = re.sub(r'((?:src|href)=")([\w\-]+\.png)(")', r'\1img/\2\3', html)
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(html)
print('index.html', round(len(html.encode()) / 1e6, 2), 'MB · data', len(chunks), '개 · img', len(glob.glob(os.path.join(S, 'images', '*.png'))), '개')
