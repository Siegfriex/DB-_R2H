"""모바일 가시성 점검: 가로 넘침 · 터치 영역 · 글자 크기 · 그림 폭. 화면별 스크린샷."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

html = Path(sys.argv[1]).resolve(); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
VPS = [(390, 844, 'iphone'), (768, 1024, 'tablet')] if len(sys.argv) < 4 else [tuple(int(x) if i < 2 else x for i, x in enumerate(v.split('x'))) for v in sys.argv[3].split(',')]

JS = r"""() => {
 const vw = innerWidth, vis = e => { const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return false;
  for (let n = e; n && n !== document.body; n = n.parentElement) { const s = getComputedStyle(n); if (s.display === 'none' || s.visibility === 'hidden' || n.hidden) return false; if (n.parentElement && n.parentElement.tagName === 'DETAILS' && !n.parentElement.open && n.tagName !== 'SUMMARY') return false; } return true; };
 const path = e => { const a = []; for (let n = e; n && n !== document.body && a.length < 3; n = n.parentElement) a.unshift(n.id ? '#' + n.id : n.tagName.toLowerCase() + (typeof n.className === 'string' && n.className.trim() ? '.' + n.className.trim().split(/\s+/)[0] : '')); return a.join('>'); };
 // 가로로 화면 밖에 나간 요소 (스크롤 상자 안은 제외)
 const wide = [];
 for (const e of document.querySelectorAll('main *, header *, #app > *')) { if (!vis(e)) continue; const r = e.getBoundingClientRect();
  if (r.right > vw + 2 || r.left < -2) { let inScroll = false; for (let n = e.parentElement; n && n !== document.body; n = n.parentElement) { const s = getComputedStyle(n); if (/(auto|scroll|hidden)/.test(s.overflowX) && n.getBoundingClientRect().right <= vw + 2) { inScroll = true; break; } } if (!inScroll) wide.push({p: path(e), l: Math.round(r.left), r: Math.round(r.right), w: Math.round(r.width)}); } }
 // 바깥쪽만 남긴다
 const top = wide.filter(w => !wide.some(o => o !== w && w.p.startsWith(o.p + '>')));
 const taps = [...document.querySelectorAll('button, a[href], select, input, summary, [role=button]')].filter(vis).map(e => { const r = e.getBoundingClientRect(); return {p: path(e), t: (e.textContent || e.value || e.getAttribute('aria-label') || '').trim().slice(0, 20), w: Math.round(r.width), h: Math.round(r.height)}; }).filter(x => x.h < 32 || x.w < 32);
 const plots = [...document.querySelectorAll('.js-plotly-plot')].filter(vis).map(e => { const r = e.getBoundingClientRect(); return {id: e.id, w: Math.round(r.width), h: Math.round(r.height), l: Math.round(r.left)}; });
 return {vw, docW: document.documentElement.scrollWidth, docH: document.documentElement.scrollHeight, wide: top.slice(0, 40), nWide: top.length, smallTaps: taps.length, tapSample: taps.slice(0, 25), plots};
}"""

with sync_playwright() as pw:
    b = pw.chromium.launch(); res = {}
    for w, h, name in VPS:
        ctx = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=2, is_mobile=True, has_touch=True)
        p = ctx.new_page(); errs = []
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.goto(html.as_uri() + '?firm=005180&date=2026-11-06'); p.wait_for_function('window.__READY===true', timeout=60000); p.wait_for_timeout(1200)
        r = p.evaluate(JS); r['errs'] = errs; res[name] = r
        p.screenshot(path=str(out / f'{name}_top.png'))
        p.screenshot(path=str(out / f'{name}_full.png'), full_page=True)
        print(f"== {name} {w}x{h}: 문서 폭 {r['docW']} (화면 {r['vw']}) · 높이 {r['docH']} · 화면 밖 요소 {r['nWide']} · 작은 터치 영역 {r['smallTaps']} · 오류 {len(errs)}")
        for x in r['wide'][:15]: print('  wide', x)
        for x in r['plots']: print('  plot', x)
        ctx.close()
    b.close()
json.dump(res, open(out / 'mobile.json', 'w'), ensure_ascii=False, indent=1)
