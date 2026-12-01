"""src 폴더의 원본으로 저장소 맨 위 index.html을 다시 만든다.
사용법 (저장소 맨 위 폴더에서):  python src/build_site.py
"""
import os, re, base64
S = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(S)
rd = lambda f: open(os.path.join(S, f), encoding='utf-8').read()
html = (rd('head.html') + '\n' + rd('body.html') + '\n<script>\n{\n'
        + rd('imgdata.js') + rd('clinics.js') + '\n' + rd('app.js')
        + '\n}\n</script>\n</body>\n</html>\n')
def inline(m):
    p = os.path.join(S, 'images', m.group(2))
    if not os.path.exists(p):
        return m.group(0)
    return m.group(1) + 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode() + m.group(3)
html = re.sub(r'((?:src|href)=")([\w\-]+\.png)(")', inline, html)
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(html)
print('index.html 생성 완료:', round(len(html) / 1048576, 1), 'MB')
