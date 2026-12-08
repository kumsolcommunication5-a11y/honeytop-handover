"""src 데이터로 저장소 맨 위 인수인계서.md 를 다시 만든다.
사용법 (저장소 맨 위 폴더에서):  python src/build_md.py
업체 정보(clinics.js)나 이미지(data/img-N.js)가 바뀌면 이것도 다시 실행하세요.
"""
import os, re, json
S = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(S)
rd = lambda f: open(os.path.join(S, f), encoding='utf-8').read()

src = rd('clinics.js'); js = src[src.index('['):src.rindex(']') + 1]
js = re.sub(r'([{,]\s*)([a-zA-Z_]+):', r'\1"\2":', js)
js = re.sub(r',\s*\]\s*$', ']', js)
C = json.loads(js)
app = rd('app.js')
IMP = list(json.loads(re.search(r'const IMP=(\{.*?\})', app).group(1)))
ASK = re.findall(r"'([^']+)'", re.search(r'const ASK=\[(.*?)\]', app).group(1))
import glob
IMG = {}
for p in glob.glob(os.path.join(ROOT, 'data', 'img-*.js')):
    t = open(p, encoding='utf-8').read(); IMG.update(json.loads(t[t.index('||{},') + 5:t.rindex(')')]))

num = lambda c: int(re.match(r'\d+', c['f']).group())
C.sort(key=num)
won = lambda v: f"{v:,}원" if v else '시트 확인'

rows, det = [], []
for c in C:
    no = num(c)
    rows.append(f"| {no} | {c['n']} | {c['r']} | {c['s']} | {c['a']} ~ {c['e']} | {c['m']}개월 | {c['c']}건 | {won(c.get('mon'))} |")
    ks = c.get('k') or []
    if not ks and c.get('g'): ks = [w for _, grp in c['g'] for w in grp]
    if not ks and c.get('keywords'):
        kk = c['keywords']; ks = sum((g if isinstance(g, list) else g.get('k', []) for g in kk), []) if isinstance(kk, list) else []
    kw = ' · '.join(('★' + k if k in IMP else k) for k in ks)
    d = [f"### {no}. {c['n']}", "",
         f"- **지역·구분:** {c['r']} · {c['t']}  /  **영업자:** {c['s']}",
         f"- **계약:** {c['a']} ~ {c['e']} ({c['m']}개월, {c['c']}건)  /  **총광고비** {won(c.get('tot'))} · **월** {won(c.get('mon'))}",
         f"- **NAS 폴더:** `2. 하니탑 › {c.get('p') or c['f']}`  /  **드라이브 시트:** `하니탑 › {no}.{c['n']}`"]
    if c['n'] in ASK: d.append("- ⚠️ **키워드는 작업 전에 매번 직접 물어보기** (아래는 참고용)")
    if c.get('must'): d.append(f"- 🔴 **무조건 노출:** {c['must']}")
    for m in c.get('memo') or []: d.append(f"- 📌 **{m}**")
    if c.get('acct'): d.append(f"- **업체 계정:** 아이디 `{c['acct']['id']}` (비밀번호는 사이트 업체 화면 참고)")
    if c.get('g'):
        for gname, grp in c['g']: d.append(f"- **키워드 · {gname}:** " + ' · '.join(('★' + k if k in IMP else k) for k in grp))
    else:
        d.append(f"- **키워드:** {kw}")
    if c.get('guide'):
        h = c['guide']
        h = re.sub(r'<h4>(.*?)</h4>', r'\n**\1**\n', h)
        h = re.sub(r'<li>(.*?)</li>', r'  - \1\n', h)
        rows = re.findall(r'<tr>(.*?)</tr>', h)
        tbl = ''
        for ri, r in enumerate(rows):
            cells = re.findall(r'<t[hd]>(.*?)</t[hd]>', r)
            tbl += '| ' + ' | '.join(cells) + ' |\n'
            if ri == 0: tbl += '|' + '---|' * len(cells) + '\n'
        h = re.sub(r'<table.*?</table>', '\n' + tbl, h, flags=re.S)
        h = re.sub(r'<p[^>]*>(.*?)</p>', r'\n\1\n', h)
        h = re.sub(r'</?(b|i|ul)>', lambda m: '**' if m.group(1) == 'b' else ('*' if m.group(1) == 'i' else ''), h)
        d.append(h.strip())
    if False and c['n'] in IMG:
        g = IMG[c['n']]
        d.append(f"- **이미지 자료:** {g['cnt']}장 ({', '.join(x[0] for x in g['g'])}) → 사이트 업체 화면에서 받기 / 원본 조각 `dl/{no:02d}-*.bin`")
    det.append('\n'.join(d))

tot = sum(c.get('tot') or 0 for c in C); mon = sum(c.get('mon') or 0 for c in C)
tpl = rd('handover_template.md')
md = (tpl.replace('{{IMP}}', '\n'.join('- ' + k for k in IMP))
         .replace('{{ASK}}', ', '.join(ASK))
         .replace('{{TOT}}', won(tot)).replace('{{MON}}', won(mon))
         .replace('{{ROWS}}', '\n'.join(rows))
         .replace('{{DETAIL}}', '\n\n'.join(det)))
open(os.path.join(ROOT, '인수인계서.md'), 'w', encoding='utf-8').write(md)
print('인수인계서.md 생성 완료')
