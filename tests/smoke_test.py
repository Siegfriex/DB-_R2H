"""배포판 HTTP 스모크 테스트 — file:// 가 아니라 실제 웹 서버로 연다.

사용:
    python tests/smoke_test.py                 # 로컬 http.server 를 띄워 검사
    python tests/smoke_test.py --url https://<배포 주소>/ [--share "<_vercel_share 링크>"]   # 이미 떠 있는 배포를 검사

통과 조건: 콘솔 error 0 · 페이지 예외 0 · HTTP ≥400 응답 0 · 모든 단계 OK.
결과표와 스크린샷은 tests/out/ 에 남긴다 (git 제외).
"""
from __future__ import annotations

import argparse
import functools
import http.server
import json
import re
import socketserver
import sys
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "tests" / "out"


def static_checks() -> list[tuple[str, bool, str]]:
    """서버 없이 파일만 보고 확인: 참조된 자료 파일 존재 · 실행 id 일치 · 절대 경로 없음."""
    res = []
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    idx_txt = (ROOT / "constellation_v2/data/index.js").read_text(encoding="utf-8")
    idx = json.loads(idx_txt[idx_txt.index("=") + 1:].rstrip().rstrip(";"))
    run, codes = idx["run"], [f["code"] for f in idx["firms"]]
    missing = []
    for c in codes:
        for rel in (f"data/firm_{c}.js", f"data_ohlc/ohlc_{c}.js",
                    f"data_ae_history/ae_{c}.js", f"data_match_history/match_{c}.js"):
            if not (ROOT / "constellation_v2" / rel).is_file():
                missing.append(rel)
    for rel in ("plotly.min.js", "labels.js", "regime_signals.js", "history_close.js"):
        if not (ROOT / "constellation_v2" / rel).is_file():
            missing.append(rel)
    res.append(("자료 파일 존재 (21개사 × 4종 + 공통 4)", not missing, ", ".join(missing) or f"{len(codes)}개사"))
    bad_run = []
    for sub in ("data_ae_history/ae_", "data_match_history/match_"):
        for c in codes:
            head = (ROOT / f"constellation_v2/{sub}{c}.js").read_text(encoding="utf-8")[:400]
            m = re.search(r'"run":\s*"([0-9_]+)"', head)
            if not m or m.group(1) != run:
                bad_run.append(f"{sub}{c}")
    res.append(("실행 id 일치 (" + run + ")", not bad_run, ", ".join(bad_run) or "42/42"))
    leak = [p.name for p in [ROOT / "index.html", *ROOT.glob("constellation_v2/**/*.js")]
            if re.search(r"/home/|[A-Z]:\\\\Users|sk-[A-Za-z0-9]{20}", p.read_text(encoding="utf-8", errors="ignore")[:2_000_000])]
    res.append(("로컬 절대 경로 · 키 문자열 없음", not leak, ", ".join(leak) or "0건"))
    res.append(("HTML 의 자료 경로가 상대 경로", "src=\"/" not in html and "file:///" not in html, ""))
    return res


def serve() -> tuple[str, socketserver.TCPServer]:
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k):
            pass
    handler = functools.partial(Quiet, directory=str(ROOT))
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{httpd.server_address[1]}/", httpd


def browser_checks(base: str, prime: str | None = None) -> list[tuple[str, bool, str]]:
    res, errors, bad = [], [], []
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        pg.on("console", lambda m: m.type == "error" and errors.append(m.text))
        pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
        pg.on("response", lambda r: r.status >= 400 and bad.append(f"{r.status} {r.url}"))
        ready = "() => window.__READY === true"
        if prime:   # 보호된 Vercel 배포: _vercel_share 링크를 한 번 열어 인증 쿠키를 받는다
            pg.goto(prime, wait_until="load")

        # 1) 지정 기업 · 날짜로 열기
        t0 = time.time()
        pg.goto(base + "?firm=005180&date=2026-08-26", wait_until="load")
        pg.wait_for_function(ready, timeout=60_000)
        name = pg.locator("#tkName").inner_text()
        date = pg.locator("#dateText").inner_text()
        res.append(("?firm=005180&date=2026-08-26 열기", "빙그레" in name and "2026-08-26" in date.replace(".", "-"),
                    f"{name} · {date} · {time.time() - t0:.1f}s"))
        pg.screenshot(path=str(OUT / "01_open.png"))

        # 2) 기업 5번 바꾸기 (LRU 4개 넘김)
        codes = pg.evaluate("() => IDX.firms.map(f => f.code)")
        seq = [c for c in codes if c != "005180"][:5]
        ok = True
        for c in seq:
            pg.select_option("#firm", c)
            pg.wait_for_function(f"() => F && F.code === '{c}' && M && M.dates.length > 0", timeout=60_000)
        kept = pg.evaluate("() => FORDER.length")
        tags = pg.evaluate("() => document.querySelectorAll('script[data-firm]').length")
        ok = kept <= 4 and tags <= 4
        res.append(("기업 5회 전환 (LRU ≤ 4)", ok, f"보관 {kept} · script 태그 {tags} · 마지막 {seq[-1]}"))

        # 3) 캔들 방식 (data_ohlc 지연 로드)
        pg.click("#pxBtns [data-px=candle]")
        pg.wait_for_function(f"() => !!OHLC['{seq[-1]}']", timeout=30_000)
        res.append(("캔들 전환 (data_ohlc)", True, seq[-1]))
        pg.click("#pxBtns [data-px=close]")

        # 4) 지연 자료 4종을 공용 로더로 직접 부르기
        c = seq[-1]
        r = pg.evaluate("""async c => {
            const a = await loadData('history_close.js'); const b = await loadData('data_ae_history/ae_' + c + '.js');
            const m = await loadData('data_match_history/match_' + c + '.js'); const x = await loadData('data/없는파일.js', {}, document.head, 1);
            return {close: !!a && !!window.__CLOSE_HISTORY, ae: !!b, match: !!m, missingIsFalse: x === false}; }""", c)
        res.append(("loadData: history_close · ae · match · 없는 파일=false", all(r.values()), json.dumps(r)))
        bad[:] = [u for u in bad if "%EC%97%86" not in u and "없는파일" not in u]   # 일부러 부른 404 는 뺀다
        # 같은 이유의 콘솔 줄: 로컬은 'Failed to load resource: 404', Vercel 은 404 쪽(text/plain + nosniff)의 MIME 거부
        errors[:] = [e for e in errors if "404" not in e and "%EC%97%86" not in e and "없는파일" not in e]

        # 5) 패턴 검색: 가격 그림을 끌어 구간 선택 → 검색 결과 열림
        pg.reload(wait_until="load")
        pg.wait_for_function(ready, timeout=60_000)
        box = pg.locator("#v1 .nsewdrag").first.bounding_box()
        y = box["y"] + box["height"] * 0.3
        pg.mouse.move(box["x"] + box["width"] * 0.55, y)
        pg.mouse.down()
        for k in range(1, 16):
            pg.mouse.move(box["x"] + box["width"] * (0.55 + 0.02 * k), y)
            time.sleep(0.02)
        pg.mouse.up()
        try:
            pg.wait_for_function("() => !document.getElementById('simOpen').hidden", timeout=30_000)
            n_cards = pg.locator("#simCards > *").count()
            res.append(("패턴 검색 (history_close)", n_cards > 0, f"결과 카드 {n_cards}"))
        except Exception as e:  # noqa: BLE001
            res.append(("패턴 검색 (history_close)", False, str(e)[:120]))
        pg.screenshot(path=str(OUT / "02_search.png"))

        # 6) 없는 ?firm= 는 기본 기업으로 (저장된 설정이 없는 새 브라우저 맥락)
        pg = b.new_context(viewport={"width": 1920, "height": 1080}).new_page()
        pg.on("console", lambda m: m.type == "error" and errors.append(m.text))
        pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
        pg.on("response", lambda r: r.status >= 400 and bad.append(f"{r.status} {r.url}"))
        if prime:
            pg.goto(prime, wait_until="load")
        pg.goto(base + "?firm=999999", wait_until="load")
        pg.wait_for_function(ready, timeout=60_000)
        res.append(("없는 ?firm= → 기본 기업", pg.evaluate("() => F.code") == "005180", pg.evaluate("() => F.code")))
        b.close()
    res.append(("콘솔 error · 페이지 예외 0", not errors, " | ".join(errors[:5])))
    res.append(("HTTP ≥400 응답 0", not bad, " | ".join(bad[:5])))
    return res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", help="이미 떠 있는 배포 주소 (없으면 로컬 서버)")
    ap.add_argument("--share", help="보호된 배포의 _vercel_share 링크 (쿠키를 먼저 받음)")
    a = ap.parse_args()
    rows = static_checks() if not a.url else []
    httpd = None
    base = a.url
    if not base:
        base, httpd = serve()
    elif not base.endswith("/"):
        base += "/"
    try:
        rows += browser_checks(base, a.share)
    finally:
        if httpd:
            httpd.shutdown()
    OUT.mkdir(parents=True, exist_ok=True)
    lines = [f"# smoke test · {base} · {time.strftime('%Y-%m-%d %H:%M')}", "", "| 결과 | 항목 | 내용 |", "|---|---|---|"]
    lines += [f"| {'OK' if ok else 'FAIL'} | {n} | {d} |" for n, ok, d in rows]
    (OUT / "result.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0 if all(ok for _, ok, _ in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
