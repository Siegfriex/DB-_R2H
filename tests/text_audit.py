"""글자 디테일 검사 (비교 화면을 연 상태): ① 같은 행에서 숫자 글자가 이름 글자보다 작음(위계 역전) ② 글자 겹침 ③ 상자 밖 넘침 · 말줄임.

사용: python tests/text_audit.py index.html tests/out 1920,1440,1280
닫힌 details · 화면 낭독기 전용(.sr) 글자는 뺀다. 스크롤 카드 안에서 잘린 글자의 겹침은 오탐으로 남을 수 있다.
"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

html = Path(sys.argv[1]).resolve(); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
widths = [int(w) for w in sys.argv[3].split(',')] if len(sys.argv) > 3 else [1920, 1440]

JS = r"""() => {
 const vis = e => { const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return false;
   for (let n = e; n && n !== document.body; n = n.parentElement) { const s = getComputedStyle(n); if (s.display === 'none' || s.visibility === 'hidden' || n.hidden || s.opacity === '0') return false; if (n.parentElement && n.parentElement.tagName === 'DETAILS' && !n.parentElement.open && n.tagName !== 'SUMMARY') return false; } return true; };
 const sr = e => e.closest('.sr, [class~="sr"]');
 const path = e => { const a = []; for (let n = e; n && n !== document.body && a.length < 4; n = n.parentElement) a.unshift(n.id ? '#' + n.id : n.tagName.toLowerCase() + (typeof n.className === 'string' && n.className.trim() ? '.' + n.className.trim().split(/\s+/)[0] : '')); return a.join('>'); };
 const isNum = t => /^[+−\-]?[\d][\d.,]*\s*(%|원|×|x|회|구간)?$/.test(t.replace(/\s/g, ''));
 const T = [];
 for (const e of document.querySelectorAll('body *')) {
  if (['SCRIPT','STYLE','OPTION'].includes(e.tagName) || e.closest('svg') || sr(e)) continue;
  const own = [...e.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim()).map(n => n.textContent.trim()).join(' ');
  if (!own || !vis(e)) continue;
  // 글자 실제 상자 (Range)
  const rg = document.createRange(); rg.selectNodeContents(e); let rr = null;
  for (const n of e.childNodes) if (n.nodeType === 3 && n.textContent.trim()) { const r2 = document.createRange(); r2.selectNodeContents(n); const b = r2.getBoundingClientRect(); rr = rr ? {l: Math.min(rr.l, b.left), t: Math.min(rr.t, b.top), r: Math.max(rr.r, b.right), b: Math.max(rr.b, b.bottom)} : {l: b.left, t: b.top, r: b.right, b: b.bottom}; }
  const s = getComputedStyle(e);
  T.push({e, text: own.slice(0, 30), fs: parseFloat(s.fontSize), num: isNum(own), box: rr, p: path(e)});
 }
 const res = {inversion: [], overlap: [], overflow: []};
 // ① 위계 역전: 같은 행(가로로 겹치는 높이, 같은 조상 3단계 안)에서 숫자 글자가 이름 글자보다 작음
 for (const a of T) { if (!a.num) continue;
  let row = a.e; for (let k = 0; k < 3 && row.parentElement; k++) { row = row.parentElement; if (/row|tr|li/i.test(row.className + row.tagName)) break; }
  const lab = T.filter(b => !b.num && b !== a && row.contains(b.e) && b.box && a.box && Math.abs((b.box.t + b.box.b) / 2 - (a.box.t + a.box.b) / 2) < 8);
  const big = lab.filter(b => b.fs > a.fs);
  if (big.length) res.inversion.push({num: a.text, fs: a.fs, label: big[0].text, lfs: big[0].fs, p: a.p}); }
 // ② 겹침: 서로 조상이 아닌 두 글자 상자가 2px 넘게 겹침
 for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) { const a = T[i], b = T[j]; if (!a.box || !b.box || a.e.contains(b.e) || b.e.contains(a.e)) continue;
  const ox = Math.min(a.box.r, b.box.r) - Math.max(a.box.l, b.box.l), oy = Math.min(a.box.b, b.box.b) - Math.max(a.box.t, b.box.t);
  if (ox > 2 && oy > 2) res.overlap.push({a: a.text, b: b.text, ox: Math.round(ox), oy: Math.round(oy), pa: a.p, pb: b.p}); }
 // ③ 넘침: 글자 상자가 자기 요소 또는 overflow 잘림 조상 밖으로 2px 넘게 나감
 for (const a of T) { if (!a.box) continue; const s = getComputedStyle(a.e);
  if (s.textOverflow === 'ellipsis') { if (a.e.scrollWidth > a.e.clientWidth + 1) res.overflow.push({kind: 'ellipsis(말줄임)', text: a.text, p: a.p, hidden: a.e.scrollWidth - a.e.clientWidth}); continue; }
  for (let n = a.e; n && n !== document.body; n = n.parentElement) { const ns = getComputedStyle(n); if (ns.overflowX === 'visible' && ns.overflowY === 'visible' && n !== a.e) continue;
   const r = n.getBoundingClientRect(); const dx = Math.max(r.left - a.box.l, a.box.r - r.right), dy = Math.max(r.top - a.box.t, a.box.b - r.bottom);
   if ((dx > 2 && n !== a.e) || (dx > 2 && n === a.e && ns.whiteSpace.includes('nowrap'))) { res.overflow.push({kind: n === a.e ? '자기 상자 밖' : '잘림 조상 밖', text: a.text, p: a.p, by: path(n), dx: Math.round(dx)}); break; }
   if (n !== a.e) break; } }
 return res;
}"""

with sync_playwright() as pw:
    b = pw.chromium.launch(); allres = {}
    for W in widths:
        p = b.new_page(viewport={'width': W, 'height': 1000})
        p.goto(html.as_uri() + '?firm=005180&date=2026-11-06'); p.wait_for_function('window.__READY===true', timeout=60000); p.wait_for_timeout(800)
        p.locator('#trTbl .trcmp').first.click(); p.wait_for_timeout(1200)
        r = p.evaluate(JS); allres[W] = r
        print(f'== {W}px  역전 {len(r["inversion"])} · 겹침 {len(r["overlap"])} · 넘침 {len(r["overflow"])}')
        for k in ['inversion', 'overlap', 'overflow']:
            seen = set()
            for x in r[k]:
                key = (x.get('p'), x.get('pa'), x.get('pb'), x.get('kind'))
                if key in seen: continue
                seen.add(key); print(' ', k, json.dumps(x, ensure_ascii=False))
        p.close()
    b.close()
json.dump(allres, open(out / 'audit2.json', 'w'), ensure_ascii=False, indent=1)
