const now=new Date();const TODAY=new Date(now.getFullYear(),now.getMonth(),now.getDate());
const pd=s=>{const p=s.split('.').map(Number);return new Date(p[0],p[1]-1,p[2])};
const won=v=>v==null?'':v.toLocaleString('ko-KR');
const man=v=>v==null?'-':Math.round(v/10000).toLocaleString('ko-KR')+'만원';
const kw=o=>o.g?o.g.flatMap(x=>x[1]):o.k;
const DAY=864e5;
C.forEach((o,i)=>{o.i=i+1;o.left=Math.round((pd(o.e)-TODAY)/DAY);o.st=o.left<0?'done':o.left<=45?'soon':'';const a=pd(o.a),e=pd(o.e);o.prog=Math.max(0,Math.min(100,Math.round((TODAY-a)/(e-a)*100)))});
const dtxt=o=>o.left<0?'종료됨':o.left===0?'오늘 종료':'D-'+o.left;
const urgent=C.filter(o=>o.st).sort((x,y)=>x.left-y.left);
const $=id=>document.getElementById(id);
let cur=urgent.length?urgent[0].i:1;

const kwc=C.reduce((s,o)=>s+kw(o).length,0);
$('figs').innerHTML=[['19곳','담당 업체',''],[urgent.length+'곳','연장 확인 필요','hot']].map(f=>`<div class="${f[2]}"><b>${f[0]}</b><span>${f[1]}</span></div>`).join('');

$('urgT').textContent=`지금 급한 일: 계약 연장 확인 ${urgent.length}곳`;
$('urgS').textContent='45일 안에 끝나거나 이미 끝난 업체입니다. 급한 순서대로 업체에 연장 여부를 물어보세요. 누르면 업체 정보로 갑니다.';
$('dtiles').innerHTML=urgent.map(o=>`<a class="dtile ${o.st}" href="#clinics" data-go="${o.i}"><span class="dn">${o.left<0?'종료':'D-'+o.left}</span><span class="dt">${o.n}</span><span class="de">${o.e} 종료</span></a>`).join('');


const IMP={"부산암요양병원":2,"시흥한의원":1,"홍대한의원":1,"마포한의원":1,"창원한방병원":1,"원주한의원":1,"해운대한의원":1,"수원한방병원":1};
const impOwner=w=>C.find(o=>kw(o).includes(w));
$('imp').innerHTML=Object.keys(IMP).map(w=>{const o=impOwner(w);return `<a href="#clinics" data-go="${o.i}" class="${IMP[w]===2?'top':''}"><b>${IMP[w]===2?'★★ ':'★ '}${w}</b><span>${o.n}${IMP[w]===2?' · 매우 중요, 무조건 노출':''}</span></a>`}).join('');
const ASK=['사랑인한의원','익산수한의원','365탄탄한의원'];
const groups=[['red','연장 확인 필요',urgent],['','진행 중',C.filter(o=>!o.st)]];
$('list').innerHTML=groups.map(g=>`<div class="gh ${g[0]}">${g[1]} ${g[2].length}곳</div>`+g[2].map(o=>`<button type="button" role="option" data-i="${o.i}"><span>${o.n}</span><span>${ASK.includes(o.n)?'<span class="bd ask">직접 문의</span> ':''}<span class="bd ${o.st}">${dtxt(o)}</span></span></button>`).join('')).join('');
$('sel').innerHTML=groups.map(g=>`<optgroup label="${g[1]}">`+g[2].map(o=>`<option value="${o.i}">${o.n} (${dtxt(o)})</option>`).join('')+'</optgroup>').join('');

const order=groups.flatMap(g=>g[2]).map(o=>o.i);
const tag=(w,o)=>`<span class="${o.must===w?'hl':IMP[w]?'imp1':''}">${IMP[w]?'★ ':''}${w}${o.must===w?' (매우 중요·필수)':''}</span>`;
const PIECE=3500000;
const pcache=new Map();
const pieceUrl=(d,i)=>`dl/${String(d.k).padStart(2,'0')}-${String(i).padStart(3,'0')}.bin`;
const getPiece=(d,i)=>{const u=pieceUrl(d,i);if(!pcache.has(u))pcache.set(u,fetch(u).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).catch(e=>{pcache.delete(u);throw e}));return pcache.get(u)};
const getBytes=async(d,o,n)=>{const a=Math.floor(o/PIECE)+1,b=Math.floor((o+n-1)/PIECE)+1,out=new Uint8Array(n);let w=0;
 for(let i=a;i<=b;i++){const buf=new Uint8Array(await getPiece(d,i)),s=(i-1)*PIECE,f=Math.max(o,s)-s,t=Math.min(o+n,s+buf.length)-s;out.set(buf.subarray(f,t),w);w+=t-f}
 return out};
const getImg=async x=>{const d=IMG[x.nm];const ext=x.d.split('.').pop().toLowerCase();
 return new Blob([await getBytes(d,x.o,x.n)],{type:ext==='png'?'image/png':'image/jpeg'})};
const saveBlob=(bl,name)=>{const a=document.createElement('a');a.href=URL.createObjectURL(bl);a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),8000)};
const IX=[];
const imgHtml=o=>{const d=IMG[o.n];if(!d)return '';
 const all=`<button type="button" class="btn dlall" data-nm="${o.n}">⬇ 전체 한번에 받기 (zip · ${Math.max(1,Math.round(d.size/1048576))}MB)</button>`;
 return `<section class="imgbox"><div class="ihead"><div><b>이미지 자료 <small>${d.cnt}장</small></b><span>글에 넣는 이미지예요. 사진을 누르면 크게 보이고, ‘받기’로 원본을 내려받아요.</span></div>${all}</div>
 ${d.g.map(g=>`<div class="igrp"><h4>${g[0]} <small>${g[1].length}장</small></h4><div class="igrid">${g[1].map(x=>{x.nm=o.n;const id=IX.push(x)-1;return `<figure class="icard${x.long?' long':''}"><img class="zshot" loading="lazy" src="${x.p}" data-x="${id}" alt="${o.n} ${x.t}"><figcaption><span>${x.t}<small>${x.s}</small></span><button type="button" class="dl1" data-x="${id}">받기</button></figcaption></figure>`}).join('')}</div></div>`).join('')}
 </section>`};
document.addEventListener('click',async ev=>{
 const all=ev.target.closest('button.dlall');
 if(all){const d=IMG[all.dataset.nm];if(all.disabled)return;const t=all.textContent;all.disabled=true;
  try{const parts=[];for(let i=1;i<=d.np;i++){all.textContent=`받는 중… ${i}/${d.np}`;const r=await fetch(pieceUrl(d,i));if(!r.ok)throw 0;parts.push(await r.arrayBuffer())}
   saveBlob(new Blob(parts,{type:'application/zip'}),d.zn+'_이미지.zip');all.textContent='완료'}catch(e){all.textContent='실패 — 잠시 후 다시'}
  setTimeout(()=>{all.textContent=t;all.disabled=false},2500);return}
 const b=ev.target.closest('button.dl1');
 if(b){const x=IX[+b.dataset.x];const t=b.textContent;b.textContent='받는 중…';b.disabled=true;
  try{saveBlob(await getImg(x),x.d);b.textContent='완료'}catch(e){b.textContent='실패'}
  setTimeout(()=>{b.textContent=t;b.disabled=false},1800);return}
 const z=ev.target.closest('img.zshot');
 if(z){const x=IX[+z.dataset.x];const li=lb.querySelector('img');lb.classList.toggle('tall',x.long);li.src=x.p;lb.hidden=false;lb.scrollTop=0;
  try{const bl=await getImg(x);if(!lb.hidden)li.src=URL.createObjectURL(bl)}catch(e){}}
});
const show=i=>{
 cur=i;const o=C[i-1];const list=kw(o);
 const kwHtml=!list.length?'<p class="empty">키워드가 아직 없습니다. 입력 필요</p>':o.g?o.g.map(g=>`<div class="grp">${g[0]}</div><div class="tags">${g[1].map(w=>tag(w,o)).join('')}</div>`).join(''):`<div class="tags">${list.map(w=>tag(w,o)).join('')}</div>`;
 const pos=order.indexOf(i),prev=order[pos-1],next=order[pos+1];
 $('detail').innerHTML=`<article class="detail ${o.st}">
  <div class="dhead"><div><div class="no">No.${o.i} · ${o.r} · ${o.t}</div><h2>${o.n}</h2></div><span class="bigbadge ${o.st}">${o.left<0?'계약 종료됨':o.left===0?'오늘 종료':'종료까지 D-'+o.left}</span></div>
  ${o.must?`<p class="alert red">‘${o.must}’ 키워드는 무조건 노출되어야 합니다</p>`:''}
  ${ASK.includes(o.n)?'<p class="alert ask">키워드는 매번 직접 물어봐야 합니다. 아래 키워드는 참고용이에요.</p>':''}${o.st?`<p class="alert warn">${o.left<0?'종료일이 지났습니다. 연장 여부를 바로 확인하세요.':'계약이 곧 끝납니다. 업체에 연장 여부를 확인하세요.'}</p>`:''}
  <div class="kpis"><div><b>${o.c}건</b><span>계약 건수</span></div><div><b>${o.m}개월</b><span>계약 기간</span></div><div><b>${man(o.mon)}</b><span>월광고비</span></div></div>
  <div class="prog"><div class="lab"><span>${o.a} 시작</span><span><b>${o.prog}%</b> 지남</span><span>${o.e} 종료</span></div><div class="pbar"><i style="width:${o.prog}%"></i></div></div>
  <dl class="facts"><dt>총광고비</dt><dd>${o.tot==null?'시트에 없음':won(o.tot)+'원'}</dd><dt>영업자</dt><dd>${o.s}</dd><dt>관리 시트</dt><dd>드라이브 › 하니탑 › <b>${parseInt(o.f)}.${o.n==='원주모아한의원'?'모아한의원':o.n}</b></dd><dt>사진 폴더</dt><dd>2. 하니탑 › <b>${o.f}</b></dd>${o.n==='숨쉬는한의원'?'<dt>목표</dt><dd>통합검색 7위 이내 (지식인·홈페이지 링크 제외)</dd>':''}${o.note?`<dt>확인 필요</dt><dd style="color:var(--red)">${o.note}</dd>`:''}</dl>
  <div class="thumbbox">${IMG[o.n]?`<img src="${IMG[o.n].g[0][1][0].p}" alt="${o.n} 대표 이미지" style="max-width:240px">`:`<img src="thumbs/${o.i}.png" alt="${o.n} 대표 썸네일" onerror="this.replaceWith(Object.assign(document.createElement('div'),{className:'slot',innerHTML:'<span class=\\'code\\'>캡처 T-${o.i}</span><b>${o.n} 대표 썸네일</b><span>검색 결과에서 우리 글을 알아보는 기준 이미지</span>'}))">`}</div>
  <div class="kwbox"><div class="lab"><b>발행 키워드</b>${list.length?'<button type="button" class="btn" id="cp">키워드 전체 복사</button>':''}</div>${kwHtml}</div>
  ${imgHtml(o)}
  <div class="nav2">${prev?`<button type="button" class="btn" data-i="${prev}">← ${C[prev-1].n}</button>`:'<span></span>'}${next?`<button type="button" class="btn" data-i="${next}">${C[next-1].n} →</button>`:'<span></span>'}</div>
 </article>`;
 for(const b of $('list').querySelectorAll('button'))b.setAttribute('aria-selected',String(+b.dataset.i===i));
 $('sel').value=String(i);
 const cp=$('cp');if(cp)cp.addEventListener('click',()=>{const fin=ok=>{cp.textContent=ok?'복사했어요':'복사 안 됨';setTimeout(()=>{cp.textContent='키워드 전체 복사'},1500)};try{navigator.clipboard.writeText(list.join('\n')).then(()=>fin(true),()=>fin(false))}catch(e){fin(false)}});
};
$('list').addEventListener('click',ev=>{const b=ev.target.closest('button[data-i]');if(b)show(+b.dataset.i)});
$('detail').addEventListener('click',ev=>{const b=ev.target.closest('.nav2 button[data-i]');if(b){show(+b.dataset.i);$('detail').scrollIntoView({block:'start'})}});
$('sel').addEventListener('change',()=>show(+$('sel').value));
document.addEventListener('click',ev=>{const a=ev.target.closest('[data-go]');if(a)show(+a.dataset.go)});
show(cur);

$('tbl').innerHTML=C.map(o=>`<tr><td class="n">${o.i}</td><td>${o.n}</td><td>${o.r}</td><td>${o.t}</td><td>${o.s}</td><td class="d">${o.a}</td><td class="d">${o.e}</td><td class="n">${o.m}</td><td class="n">${o.c}</td><td class="n">${won(o.tot)}</td><td class="n">${won(o.mon)}</td><td class="n">${kw(o).length?kw(o).length+'개':'입력 필요'}</td><td class="note">${o.note||''}</td></tr>`).join('');
$('folders').innerHTML=[...C].sort((x,y)=>parseInt(x.f)-parseInt(y.f)).map(o=>`<tr><td>${o.f}</td><td>${o.n}</td></tr>`).join('');

const views=['start','howto','clinics','supplies'];
const route=()=>{const h=location.hash.slice(1);const v=views.includes(h)?h:'start';for(const x of views)$('v-'+x).classList.toggle('on',x===v);for(const a of document.querySelectorAll('.tabs a')){if(a.dataset.v===v)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')}window.scrollTo(0,0)};
window.addEventListener('hashchange',route);
route();

/* report maker */
const rcl=$('rcl'),rdt=$('rdt'),rpa=$('rpa'),rmo=$('rmo'),rk=$('rk'),rout=$('rout');
rcl.innerHTML=C.filter(o=>kw(o).length).map(o=>`<option value="${o.i}">${o.n}</option>`).join('');
rdt.value=(TODAY.getMonth()+1)+'/'+TODAY.getDate();
const monthIdx=o=>{const a=pd(o.a);let m=(TODAY.getFullYear()-a.getFullYear())*12+TODAY.getMonth()-a.getMonth();if(TODAY.getDate()<a.getDate())m--;return Math.max(1,Math.min(o.m,m+1))};
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const addRow=(sel)=>{const o=C[+rcl.value-1];const d=document.createElement('div');d.className='krow';
 d.innerHTML=`<div><label>키워드</label><select class="k">${kw(o).map(w=>`<option${w===sel?' selected':''}>${esc(w)}</option>`).join('')}</select></div><div><label>순위</label><input class="r" type="number" min="1" max="30" value="1"></div><div class="u"><label>글 링크</label><input class="l" type="url" placeholder="https://blog.naver.com/..."></div><button type="button" aria-label="이 줄 지우기">×</button>`;
 rk.appendChild(d)};
const build=()=>{const o=C[+rcl.value-1];if(!o)return;
 const rows=[...rk.querySelectorAll('.krow')].map(r=>`☑ ${r.querySelector('.k').value}_${r.querySelector('.r').value||'?'}위\n${r.querySelector('.l').value||'(글 링크)'}`);
 rout.textContent=`[${rdt.value}_${o.n}_하니탑_(${rpa.value||'05/05'})]\n*${o.m}개월 중 ${rmo.value||1}개월차\n\n안녕하세요!\n포스팅 작업내역 보고드립니다.\n\n`+rows.join('\n\n')};
const resetMaker=()=>{const o=C[+rcl.value-1];rmo.value=monthIdx(o);rmo.max=o.m;rk.innerHTML='';addRow(kw(o)[0]);build()};
rcl.addEventListener('change',resetMaker);
$('radd').addEventListener('click',()=>{const o=C[+rcl.value-1];const n=rk.children.length;addRow(kw(o)[n%kw(o).length]);build()});
rk.addEventListener('click',ev=>{const b=ev.target.closest('.krow>button');if(b){b.parentElement.remove();build()}});
document.querySelector('.maker').addEventListener('input',build);
document.querySelector('.maker').addEventListener('change',build);
$('rcp').addEventListener('click',()=>{const b=$('rcp');const fin=ok=>{b.textContent=ok?'복사했어요':'복사 안 됨';setTimeout(()=>{b.textContent='문구 복사'},1500)};try{navigator.clipboard.writeText(rout.textContent).then(()=>fin(true),()=>fin(false))}catch(e){fin(false)}});
{const g=C.find(o=>o.n==='경희그랜드한의원');rcl.value=String(g.i);rmo.value=monthIdx(g);rmo.max=g.m;addRow('삼성동한의원');addRow('선정릉역한의원');const rs=rk.querySelectorAll('.r');rs[0].value=2;rs[1].value=2;const ls=rk.querySelectorAll('.l');ls[0].value='https://blog.naver.com/qqt7puwtwg/224485506764';ls[1].value='https://blog.naver.com/qqt7puwtwg/224485516635';rdt.value='11/23';rpa.value='05/05';build()}

/* schedule checker */
const cres=$('cres');
const calc=()=>{const n=+$('c1').value||0,d=+$('c2').value||0,m=+$('c3').value||0,c=+$('c4').value||0;
 if(!m||!n){cres.className='cres';cres.innerHTML='<b>숫자를 넣어 주세요</b>';return}
 const cc=Math.min(c,m),should=Math.ceil(n*cc/m-1e-9),left=Math.max(0,n-d),lm=Math.max(0,m-cc),late=should-d;
 const per=lm>0?Math.ceil(left/lm):left;
 cres.className='cres'+(late>0?' late':'');
 cres.innerHTML=`<b>${late>0?late+'건 밀렸어요':'일정대로 가고 있어요'}</b><span>지금까지 했어야 할 건수 ${should}건 (= ${n} × ${cc} ÷ ${m}) · 실제 ${d}건</span><span>남은 건수 ${left}건 · 남은 기간 ${lm}개월 → ${left===0?'남은 건 없음':lm>0?'한 달에 '+per+'건씩':'이번 달 안에 '+left+'건'}</span>`};
['c1','c2','c3','c4'].forEach(id=>$(id).addEventListener('input',calc));calc();
document.addEventListener('click',ev=>{const a=ev.target.closest('[data-scroll]');if(a){ev.preventDefault();$(a.dataset.scroll).scrollIntoView({block:'start'})}});

/* accounts */
const ACCT=[
["금솔 BMS (마스터)","kumsolbms.com","admin","!1633kumsol@@"],
["마스터 계정","—","kumsol","!~1633Kums#@"],
["5팀 구글 (가제트 · 시트)","Google","kumsolcommunication5@gmail.com","ks7611633@5"],
["클로드 코드","Claude","ai@kumsolmedia.com","!ai1234@"],
["GPT 프로","ChatGPT","lawyermailsvc@gmail.com","!kumsol1633"],
["동영상 (슈퍼쇼츠 · 비스킷 구글 로그인)","Google","kumsoldata@gmail.com","!kumsol1633"],
["VPN 옥션","vpnauction.com","kumsol-42","1633@42"],
["클립아트코리아","clipartkorea.co.kr","kumsol","!1633kumsol"],
["미리캔버스","miricanvas.com","miri03@kumsolmedia.com","!kumsol16333"],
["크몽","kmong.com","jtkim@kumsolmedia.com","kumsol1633"],
["엔사이드","—","marketing1","ks7611633"],
["카카오톡","—","beautyccong@naver.com","kums1357!!"],
["알바몬","albamon.com","kumsol79","rkwk365"],
["대표님 카페","네이버 카페","bigmama544","!!!ks7611633"],
["이사님 카페","네이버 카페","youngwan5790","kumsol1633"]];
const MASK='••••••••';
$('acct').innerHTML=ACCT.map((a,i)=>`<tr><td>${esc(a[0])}</td><td>${esc(a[1])}</td><td><span class="mono">${esc(a[2])}</span> <button type="button" class="cp" data-v="id" data-i="${i}">복사</button></td><td><span class="mono pw" data-i="${i}">${MASK}</span> <button type="button" class="reveal" data-i="${i}">보기</button> <button type="button" class="cp" data-v="pw" data-i="${i}">복사</button></td></tr>`).join('');
const setPw=(i,on)=>{const s=document.querySelector(`.pw[data-i="${i}"]`);s.textContent=on?ACCT[i][3]:MASK;s.dataset.on=on?'1':'';const r=document.querySelector(`.reveal[data-i="${i}"]`);r.textContent=on?'숨기기':'보기'};
$('acct').addEventListener('click',ev=>{const b=ev.target.closest('button');if(!b)return;const i=+b.dataset.i;
 if(b.classList.contains('reveal')){setPw(i,!document.querySelector(`.pw[data-i="${i}"]`).dataset.on);return}
 const txt=b.dataset.v==='pw'?ACCT[i][3]:ACCT[i][2];
 const fin=ok=>{b.textContent=ok?'복사됨':'실패';b.classList.toggle('done',ok);setTimeout(()=>{b.textContent='복사';b.classList.remove('done')},1300)};
 try{navigator.clipboard.writeText(txt).then(()=>fin(true),()=>fin(false))}catch(e){fin(false)}});
let allOn=false;$('pwall').addEventListener('click',()=>{allOn=!allOn;ACCT.forEach((a,i)=>setPw(i,allOn));$('pwall').textContent=allOn?'비밀번호 모두 숨기기':'비밀번호 모두 보기'});

/* lightbox */
const lb=$('lb');
document.addEventListener('click',ev=>{const img=ev.target.closest('img.shot');if(img){const li=lb.querySelector('img');lb.classList.toggle('tall',!!img.closest('.long'));li.src=img.dataset.full||img.src;lb.scrollTop=0;lb.hidden=false;return}if(ev.target.closest('#lb'))lb.hidden=true});
document.addEventListener('keydown',ev=>{if(ev.key==='Escape')lb.hidden=true});
