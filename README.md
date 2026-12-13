# DB-_R2H · Dual-AE Financial Regime Constellation v2

26-2 DB증권 산학협력 프로젝트 — 상승 전용 · 하락 전용 2D-AE(와 PCA)의 2026 복원 결과를 거래일 단위로 탐색하는 정적 대시보드.

> 모든 변화 후보는 **탐색용**이며 예측 · 매매 신호가 아니다.

## 구성

| 경로 | 내용 |
|---|---|
| `index.html` | 대시보드 (원본 `p3_zigzag_regime/P3_6_Dual_AE_Constellation_v2.html` 의 배포판) |
| `constellation_v2/plotly.min.js` · `labels.js` · `regime_signals.js` | 그림 라이브러리 · 표시명 사전 · 국면 신호 |
| `constellation_v2/data/index.js` · `data/firm_<code>.js` | 목차 · 기업별 번들 (21개사, 각 약 3 MB, 선택할 때만 로드) |
| `constellation_v2/data_ohlc/` | 캔들 방식용 OHLC |
| `constellation_v2/history_close.js` · `data_ae_history/` · `data_match_history/` | 패턴 검색용 과거 수정종가 · AE 복원 이력 · 매칭 이력 |
| `vercel.json` | 정적 배포 설정 (빌드 없음, 자료 캐시 헤더) |
| `tests/smoke_test.py` | HTTP 스모크 테스트 (Playwright) |
| `tests/text_audit.py` · `mobile_audit.py` · `read_audit.py` | 글자 위계 · 겹침 · 넘침 / 모바일 가로 넘침 · 터치 영역 / 모바일 글자 대비 · 크기 검사 |
| `tools/apply_loader_patch.py` | 원본 HTML → 배포판 `index.html` 패치 (데이터 연결 통합) |

실행 id: `20261213_135645_855297` (빌드 2026-12-13 14:09). 원자료(CSV · npz · parquet)와 빌드 스크립트는 올리지 않는다 — 여기에는 화면이 읽는 파생 JS 번들만 있다.

## 데이터 연결

- 모든 자료는 `<script>` 태그로 읽는다 (fetch 미사용) → 웹 서버와 `file://` 양쪽에서 같은 코드로 동작
- 지연 로드는 `index.html` 의 `loadData(rel)` 한 곳을 거친다: 경로 = `DATA_BASE`(`constellation_v2/`) + 상대 경로 + `?v=<실행 id>`.
  자료를 다시 빌드하면 `data/index.js` 의 `run` 이 바뀌어 브라우저 · CDN 캐시가 자동으로 끊긴다. 실패하면 한 번 다시 시도하고, 그래도 실패면 `false`
- 정적 `<script>` 4개의 `?v=` 는 손으로 맞춘다 (자료 갱신 때 `index.html` 에서 실행 id 를 바꿈)
- `?firm=<code>&date=YYYY-MM-DD` 로 기업 · 날짜 지정. 없는 기업 코드는 기본 기업(005180)으로

## 로컬에서 열기 · 테스트

```bash
python -m http.server 8000            # http://127.0.0.1:8000/?firm=005180&date=2026-08-26
python tests/smoke_test.py            # 로컬 서버를 띄워 검사 (playwright 필요)
python tests/smoke_test.py --url https://<배포 주소>/
```

## 자료 갱신

1. 원 저장소에서 `build_constellation.py --run <RUN>` 등으로 다시 만든 뒤 `constellation_v2/` 아래 같은 이름의 파일을 덮어쓴다
2. 화면(HTML)이 바뀌었으면 원본을 다시 복사하고 로더 패치를 적용한다 — 실행 id 는 `data/index.js` 에서 읽어 정적 태그 `?v=` 까지 맞춘다
   ```bash
   cp <원본>/p3_zigzag_regime/P3_6_Dual_AE_Constellation_v2.html index.html
   python tools/apply_loader_patch.py index.html
   ```
   (화면은 그대로이고 자료만 바뀌었으면 `index.html` 정적 태그 4개의 `?v=` 만 새 실행 id 로 바꾼다)
3. `python tests/smoke_test.py` 를 통과시키고 PR 을 연다

## 배포

Vercel 프로젝트 `db-r2h` 가 이 저장소에 연결돼 있다. production 브랜치는 `main` (https://db-r2h.vercel.app/), 다른 브랜치 · PR 은 preview (Vercel 로그인 필요)로 배포된다.
