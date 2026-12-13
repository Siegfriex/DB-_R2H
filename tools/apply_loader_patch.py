"""원본 대시보드 HTML → 배포판 index.html 패치 (데이터 연결 통합).

사용 (배포 저장소 루트에서):
    cp <원본>/P3_6_Dual_AE_Constellation_v2.html index.html
    python tools/apply_loader_patch.py index.html

하는 일: 정적 <script> 4개에 ?v=<실행 id>, 지연 로드 5곳(firm · ohlc · history_close · ae · match)을
loadData() 하나로 교체, 없는 ?firm= / 옛 localStorage 기업 코드는 기본 기업으로.
원본 문구가 바뀌어 대상 문자열을 못 찾으면 AssertionError 로 멈춘다 (부분 패치 없음).
실행 id 는 constellation_v2/data/index.js 의 run 에서 읽는다.
"""
import json
import sys
from pathlib import Path

p = Path(sys.argv[1])
_idx = (p.parent / "constellation_v2/data/index.js").read_text(encoding="utf-8")
RUN = json.loads(_idx[_idx.index("=") + 1:].rstrip().rstrip(";"))["run"]
s = p.read_text(encoding="utf-8")


def rep(old, new, count=1):
    global s
    c = s.count(old)
    assert c == count, (old[:80], c)
    s = s.replace(old, new)

# 1) static tags: versioned
for f in ['plotly.min.js','labels.js','data/index.js','regime_signals.js']:
    rep(f'<script src="constellation_v2/{f}"></script>', f'<script src="constellation_v2/{f}?v={RUN}"></script>')
# 2) shared loader right after IDX defined
anchor="const IDX = window.__CONST_INDEX, CAT"
rep(anchor, """// ── 데이터 연결 한 곳 (배포판): 모든 지연 로드는 loadData() 로. 경로 = DATA_BASE + 상대 경로, ?v=<실행 id> 로 재빌드 때 브라우저 · CDN 캐시를 끊는다.
// 실패하면 한 번 다시 시도(웹 일시 오류), 그래도 실패면 null 이 아닌 false 로 끝낸다. file:// 로 열어도 같은 코드가 동작한다 (fetch 미사용)
const DATA_BASE = 'constellation_v2/', DATA_VER = (window.__CONST_INDEX && window.__CONST_INDEX.run) || '';
function dataUrl(rel) { return DATA_BASE + rel + (DATA_VER ? '?v=' + encodeURIComponent(DATA_VER) : ''); }
function loadData(rel, attrs = {}, parent = document.head, tries = 2) {
 return new Promise(res => { const go = left => { const el = document.createElement('script'); el.src = dataUrl(rel) + (left < tries ? (DATA_VER ? '&' : '?') + 'r=' + (tries - left) : ''); for (const [k, v] of Object.entries(attrs)) el.dataset[k] = v;
  el.onload = () => res(el); el.onerror = () => { el.remove(); if (left > 1) setTimeout(() => go(left - 1), 400); else { console.warn('data load failed:', rel); res(false); } }; parent.appendChild(el); }; go(tries); });
}
""" + anchor)
# 3) OHLC
rep("const s = document.createElement('script'); s.src = `constellation_v2/data_ohlc/ohlc_${code}.js`; s.dataset.ohlc = code; s.onload = () => res(OHLC[code] || null); s.onerror = () => { s.remove(); res(null); }; document.body.appendChild(s); }); }",
    "loadData(`data_ohlc/ohlc_${code}.js`, {ohlc: code}, document.body).then(() => res(OHLC[code] || null)); }); }")
# 4) firm
rep("const s = document.createElement('script'); s.src = `constellation_v2/data/firm_${code}.js`; s.dataset.firm = code; s.onload = () => { touchFirm(code); res(FIRMS[code]); }; s.onerror = () => { s.remove(); rej(Error(U_('loadFail'))); }; document.body.appendChild(s); }); }",
    "loadData(`data/firm_${code}.js`, {firm: code}, document.body).then(el => { if (el && FIRMS[code]) { touchFirm(code); res(FIRMS[code]); } else { if (el) el.remove(); rej(Error(U_('loadFail'))); } }); }); }")
# 5) close history
rep("""   const s = mk('script',{src:'constellation_v2/history_close.js'});
   s.onload = s.onerror = () => { s.remove(); loading = null; resolve(window.__CLOSE_HISTORY); };
   document.head.append(s);""",
"""   loadData('history_close.js').then(el => { if (el) el.remove(); loading = null; resolve(window.__CLOSE_HISTORY); });""")
# 6) ae history
rep("""   const el=mk('script',{src:'constellation_v2/data_ae_history/ae_'+code+'.js'});
   el.onload=el.onerror=()=>{ pending.delete(code); el.remove(); resolve(past.get(code)); };
   document.head.append(el);""",
"""   loadData('data_ae_history/ae_'+code+'.js').then(el=>{ pending.delete(code); if(el) el.remove(); resolve(past.get(code)); });""")
rep("""   const el=mk('script',{src:'constellation_v2/data_match_history/match_'+code+'.js'});
   el.onload=el.onerror=()=>{
    el.remove(); pending.delete(code); resolve(cache?.code===code ? cache : null);
   };
   document.head.append(el);""",
"""   loadData('data_match_history/match_'+code+'.js').then(el=>{
    if(el) el.remove(); pending.delete(code); resolve(cache?.code===code ? cache : null);
   });""")
# 존재하지 않는 ?firm= · 옛 localStorage 기업은 기본 기업으로 (없는 파일을 부르다 M=null 로 멈추지 않게)
rep(""" const q = new URLSearchParams(location.search); const fq = q.get('firm') || (s0 && s0.firm) || (IDX.firms.find(f => f.code === '005180') || IDX.firms[0]).code;
 $('firm').value = fq; await setFirm(fq); bindPlots();""",
""" const q = new URLSearchParams(location.search), known = c => IDX.firms.some(f => f.code === c);
 const fq = [q.get('firm'), s0 && s0.firm].find(known) || (IDX.firms.find(f => f.code === '005180') || IDX.firms[0]).code;
 $('firm').value = fq; await setFirm(fq); if (!M) { window.__READY = false; return; } bindPlots();""")
p.write_text(s, encoding="utf-8")
print("patched", p, "run", RUN)
