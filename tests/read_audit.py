"""모바일 가독성 검사: 글자 대비(WCAG) · 실제 크기 · 줄 간격 · 말줄임 · SVG 글자 축소."""
import json, sys, collections
from pathlib import Path
from playwright.sync_api import sync_playwright

html = Path(sys.argv[1]).resolve(); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
W = int(sys.argv[3]) if len(sys.argv) > 3 else 390

JS = r"""() => {
 const vis = e => { const r = e.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return false;
  for (let n = e; n && n !== document.body; n = n.parentElement) { const s = getComputedStyle(n); if (s.display === 'none' || s.visibility === 'hidden' || n.hidden || +s.opacity === 0) return false; if (n.parentElement && n.parentElement.tagName === 'DETAILS' && !n.parentElement.open && n.tagName !== 'SUMMARY') return false; if (n.classList && n.classList.contains('sr')) return false; } return true; };
 const rgb = c => { const m = c.match(/[\d.]+/g); return m ? m.map(Number) : [0, 0, 0, 1]; };
 const lum = ([r, g, b]) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
 const bgOf = e => { let acc = null; for (let n = e; n; n = n.parentElement) { const c = rgb(getComputedStyle(n).backgroundColor); if ((c[3] ?? 1) > 0.5) return c; } return [255, 255, 255]; };
 const path = e => { const a = []; for (let n = e; n && n !== document.body && a.length < 3; n = n.parentElement) a.unshift(n.id ? '#' + n.id : n.tagName.toLowerCase() + (typeof n.className === 'string' && n.className.trim() ? '.' + n.className.trim().split(/\s+/)[0] : '')); return a.join('>'); };
 const R = [];
 for (const e of document.querySelectorAll('body *')) {
  if (['SCRIPT', 'STYLE', 'OPTION'].includes(e.tagName) || e.closest('svg')) continue;
  const own = [...e.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim()).map(n => n.textContent.trim()).join(' ');
  if (!own || !vis(e)) continue;
  const s = getComputedStyle(e), fg = rgb(s.color), bg = bgOf(e), a = fg[3] ?? 1, mix = fg.slice(0, 3).map((v, i) => v * a + bg[i] * (1 - a));
  const L1 = lum(mix), L2 = lum(bg), cr = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05), fs = parseFloat(s.fontSize), fw = +s.fontWeight;
  const lh = s.lineHeight === 'normal' ? fs * 1.2 : parseFloat(s.lineHeight), multi = e.getClientRects().length > 1 || e.getBoundingClientRect().height > lh * 1.6;
  R.push({kind: 'html', t: own.slice(0, 32), p: path(e), fs, fw, cr: +cr.toFixed(2), lh: +(lh / fs).toFixed(2), multi, ell: s.textOverflow === 'ellipsis' && e.scrollWidth > e.clientWidth + 1});
 }
 for (const t of document.querySelectorAll('svg text')) { if (!t.textContent.trim() || !vis(t)) continue;
  const r = t.getBoundingClientRect(), fsS = parseFloat(t.style.fontSize || getComputedStyle(t).fontSize), svg = t.ownerSVGElement, vb = svg && svg.viewBox && svg.viewBox.baseVal, sc = vb && vb.width ? svg.getBoundingClientRect().width / vb.width : 1;
  R.push({kind: 'svg', t: t.textContent.trim().slice(0, 32), p: path(svg.parentElement) , fs: +(fsS * sc).toFixed(1), cr: null}); }
 return R;
}"""

with sync_playwright() as pw:
    b = pw.chromium.launch(); ctx = b.new_context(viewport={'width': W, 'height': 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
    p = ctx.new_page(); p.goto(html.as_uri() + '?firm=005180&date=2026-11-06'); p.wait_for_function('window.__READY===true', timeout=60000); p.wait_for_timeout(1000)
    R = p.evaluate(JS)
    # 비교 화면도
    p.locator('#trTbl .trcmp').first.click(); p.wait_for_timeout(1500)
    R2 = p.evaluate(JS); b.close()
allR = R + R2
H = [r for r in allR if r['kind'] == 'html']
low = {}
for r in H:
    big = r['fs'] >= 18.66 or (r['fs'] >= 14 and r['fw'] >= 700)
    need = 3 if big else 4.5
    if r['cr'] < need: low.setdefault((r['p'], r['cr'], r['fs']), r['t'])
print(f'== {W}px  HTML 글자 {len(H)} · SVG 글자 {len(allR) - len(H)}')
print('-- 크기 분포', sorted(collections.Counter(r['fs'] for r in H).items()))
print('-- SVG 실제 크기 < 12px', sorted({(r['p'], r['fs'], r['t']) for r in allR if r['kind'] == 'svg' and r['fs'] < 12})[:15])
print(f'-- 대비 부족 {len(low)}종')
for (p_, cr, fs), t in sorted(low.items(), key=lambda kv: kv[0][1])[:30]: print(f'   {cr:4.2f}  {fs:4.1f}px  {p_}  | {t}')
print('-- 여러 줄인데 줄 간격 < 1.3', sorted({(r['p'], r['lh']) for r in H if r['multi'] and r['lh'] < 1.3})[:12])
print('-- 말줄임', sorted({(r['p'], r['t']) for r in H if r['ell']})[:12])
json.dump(allR, open(out / f'read_{W}.json', 'w'), ensure_ascii=False)
