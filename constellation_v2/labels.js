// 표시명 사전 — 화면에 보이는 모든 이름 · 문구는 이 파일 한 곳에서만 만든다 (SPEC_v4 A2)
//   - 키(이벤트 type · 모형 · 국면 UP/DOWN · 채널 · 범주 · CSV 열 · data-* · localStorage)는 그대로 두고 표시명만 여기서 바꾼다
//   - 용어 안(D4)은 TERM 한 줄로 바꾼다: 1 = 상승국면 모형 · 복원 오차 · 상대 오차율 · 국면 우위 · 공동 이탈도 (잠정 적용)
//                                       2 = 강세 · 약세 국면 모형 · 국면 적합도 차 · 동시 설명 불능도
//   - 검사 스크립트(check_browser.py)도 window.__LABELS 를 읽어 기대값을 만든다
(function () {
 'use strict';
 const TERM = 1;
 const TERMS = {
  1: {up: '상승국면 모형', upS: '상승모형', down: '하락국면 모형', downS: '하락모형', E: '복원 오차', Q: '상대 오차율', S: '국면 우위', U: '공동 이탈도', Ushort: '공동 이탈', Eboth: '동시 이탈'},
  2: {up: '강세국면 모형', upS: '강세모형', down: '약세국면 모형', downS: '약세모형', E: '복원 오차', Q: '상대 오차율', S: '국면 적합도 차', U: '동시 설명 불능도', Ushort: '동시 설명 불능', Eboth: '동시 초과'}
 };
 const T = TERMS[TERM];
 const P5 = '상위 5%';
 window.__LABELS = {
  term: TERM, terms: TERMS,
  app: {title: '국면 모형 이탈 모니터', sub: `${T.up} · ${T.down} ${T.E} 비교`, research: '연구명: Dual-AE Constellation (R2H P3.6)'},
  // 국면(UP/DOWN) = 모형. 색 = 모형이며 주가 등락이 아님
  regime: {
   UP: {name: T.up, short: T.upS, glyph: '▲', code: 'UP'},
   DOWN: {name: T.down, short: T.downS, glyph: '▼', code: 'DOWN'},
   both: {name: '두 모형', short: '두 모형', glyph: '◆'}
  },
  model: {
   '2D-AE': {name: '비선형 모형', short: '비선형', tip: '2차원 잠재공간 오토인코더', code: '2D-AE'},
   PCA: {name: '선형 모형', short: '선형', tip: '주성분 분석', code: 'PCA'}
  },
  mode: {LOCO: {name: '종목 제외 학습', tip: '이 종목을 학습에서 빼고 나머지 종목으로 만든 모형입니다. 이번 자료에는 이 방식의 결과만 있습니다', code: 'LOCO'}},
  market: {'': '전체 시장', KOSPI: '코스피', KOSDAQ: '코스닥'},
  metric: {
   E: {name: T.E, short: '오차', tip: '직전 20거래일 · 14개 지표군 상태를 모형이 되살리지 못한 정도(평균제곱오차). 클수록 그 모형으로 설명되지 않습니다', code: 'E = 20일 창 MSE'},
   Q: {name: T.Q, short: '오차율', tip: `${T.E}를 그날 상태의 크기로 나눈 비율`, code: 'Q = E ÷ max(창 에너지, 하한)'},
   S: {name: T.S, short: '우위', tip: `+ 이면 ${T.up}이, − 이면 ${T.down}이 그날 상태를 더 잘 설명합니다`, code: 'S = log((E_DOWN+ε)/(E_UP+ε))'},
   U: {name: T.U, short: T.Ushort, tip: `두 모형의 ${T.Q} 중 작은 쪽. 높으면 어느 모형으로도 설명되지 않는 상태입니다`, code: 'U = min(Q_UP, Q_DOWN)'},
   level: {name: '수준 오차', tip: '20일 평균 높이를 틀린 몫', code: 'level'},
   variation: {name: '흐름 오차', tip: '20일 동안의 움직임 모양을 틀린 몫', code: 'variation'},
   window_mse: {name: '지표군 오차', tip: '이 지표군 하나만 본 20일 복원 오차', code: 'window_mse'},
   relative_error: {name: '지표군 오차율', tip: '지표군 오차를 그 지표군 상태 규모로 나눈 값', code: 'relative_error'},
   residual: {name: '괴리', tip: '실제 − 모형 추정치', code: 'residual'},
   rec: {name: '모형 추정치', short: '추정'},
   actual: {name: '실제', short: '실제'},
   contrib: {name: '오차 기여', tip: '그날 14개 지표군 오차 합에서 이 지표군의 몫'},
   p95: {name: `${P5}(95백분위)`, short: P5, code: 'p95'},
   p99: {name: '상위 1%(99백분위)', short: '상위 1%', code: 'p99'}
  },
  // 두 모형 동시 판정 — 측정마다 이름 하나 (D3: 어느 측정을 띠로 쓸지는 지금 그대로 U)
  joint: {
   E: {name: `${T.E} ${T.Eboth}`, short: T.Eboth, tip: `두 모형의 ${T.E}가 모두 ${P5}를 넘은 날`},
   U: {name: `${T.Ushort} 구간`, short: T.Ushort, tip: `두 모형의 ${T.Q}이 모두 자기 ${P5}를 넘은 날`},
   axis: {name: '이 지표군에서 두 모형 모두 이탈', short: '두 모형 이탈'}
  },
  channel: {
   Company: {name: '종목 자체', short: '종목', tip: '이 종목의 가격 · 거래량으로 만든 지표', code: 'Company'},
   'Market cosine': {name: '시장 동조', short: '동조', tip: '이 종목의 지표 패턴이 시장 전체와 같은 방향인 정도(코사인 유사도). 시장 자체의 상태가 아닙니다', code: 'Market cosine'}
  },
  category: {
   '추세': {name: '추세', row: '추세(이평)', rowS: '추세', paren: '이평 괴리 · 기울기', ind: 'dev5 · dev20 · dev60 · dev120 · align · slope20 · slope60 · macdh'},
   '과열도': {name: '과열도', row: '과열도(RSI·%B)', rowS: '과열도', paren: 'RSI · %B', ind: 'pctB · rsi14'},
   '가격 위치': {name: '고점 대비 위치', row: '고점 대비(낙폭)', rowS: '고점 대비', paren: '20일 고점 대비 낙폭', ind: 'dd20'},
   '모멘텀': {name: '모멘텀', row: '모멘텀(초과수익)', rowS: '모멘텀', paren: '초과수익 · 상승일 비율', ind: 'ex5 · ex20 · ex60 · accel · upratio', indMkt: 'accel · upratio'},
   '거래량': {name: '거래량', row: '거래량(배수)', rowS: '거래량', paren: '평균 대비 배수', ind: 'vx5 · vx20 · vpcorr'},
   '변동성': {name: '변동성', row: '변동성(ATR)', rowS: '변동성', paren: '20일 변동성 · ATR · 밴드폭', ind: 'vol20 · vratio · bbw · atr'},
   '수축': {name: '변동성 수축', row: '밴드 수축', rowS: '밴드 수축', paren: '밴드폭 축소', ind: 'bbw_shrink120 · shrink_max60'}
  },
  // 가격 위 표식 12종 — 키는 build_constellation.py · CSV 의 type 과 같다
  ev: {
   S_cross: {name: `${T.S} 역전(첫날)`, short: '우위 역전', tip: '두 모형 중 더 잘 맞는 쪽이 바뀐 첫날 — 그날 알 수 있음', layer: 'now'},
   S_persist: {name: `${T.S} 전환 확인`, short: '우위 전환', tip: '바뀐 우위가 설정한 거래일 수만큼 이어진 날 — 첫날로부터 며칠 뒤 확인', layer: 'lag'},
   E95_UP_only: {name: `${T.upS}만 ${T.E} ${P5} 초과`, short: `${T.upS}만 초과`, tip: `${T.up}의 ${T.E}만 ${P5}를 넘은 날`, layer: 'now'},
   E95_DOWN_only: {name: `${T.downS}만 ${T.E} ${P5} 초과`, short: `${T.downS}만 초과`, tip: `${T.down}의 ${T.E}만 ${P5}를 넘은 날`, layer: 'now'},
   E95_both: {name: `${T.E} ${T.Eboth}(두 모형 ${P5})`, short: T.Eboth, tip: `두 모형의 ${T.E}가 모두 ${P5}를 넘은 날`, layer: 'now'},
   U_surge: {name: `${T.Ushort} 구간 시작`, short: `${T.Ushort} 시작`, tip: `두 모형의 ${T.Q}이 함께 ${P5}에 들기 시작한 첫날`, layer: 'now'},
   Q_localmax_UP: {name: `${T.upS} ${T.Q} 정점(사후)`, short: `${T.upS} 정점`, tip: '앞뒤 10거래일 중 가장 높고 상위 5%도 넘은 날 — 뒤 10거래일을 써서 정함', layer: 'post'},
   Q_localmax_DOWN: {name: `${T.downS} ${T.Q} 정점(사후)`, short: `${T.downS} 정점`, tip: '앞뒤 10거래일 중 가장 높고 상위 5%도 넘은 날 — 뒤 10거래일을 써서 정함', layer: 'post'},
   E_jump_UP: {name: `${T.upS} ${T.E} 급변(사후 기준)`, short: `${T.upS} 급변`, tip: '하루 사이 오차 변화가 올해 전체 하루 변화의 상위 5%를 넘은 날', layer: 'post'},
   E_jump_DOWN: {name: `${T.downS} ${T.E} 급변(사후 기준)`, short: `${T.downS} 급변`, tip: '하루 사이 오차 변화가 올해 전체 하루 변화의 상위 5%를 넘은 날', layer: 'post'},
   zz_pivot: {name: '사후 고점 · 저점(ZigZag)', short: '사후 고점 · 저점', tip: '15% 이상 되돌림으로 정한 고점 · 저점. 이후 가격을 봐야 정해지는 사후 표시', layer: 'post'},
   zz_confirm: {name: '사후 전환 확인일(ZigZag)', short: '사후 확인일', tip: '그 고점 · 저점이 15% 되돌림으로 확정된 날', layer: 'post'}
  },
  layer: {now: '그날 알 수 있음', lag: '며칠 뒤 확인', post: '사후(미래 가격 사용)'},
  zzkind: {HIGH: '고점', LOW: '저점'},
  dir: {UP: `${T.up} 우위로`, DOWN: `${T.down} 우위로`, BOTH: '두 모형'},
  kind: {none: '두 모형 모두 기준 안', up: `${T.upS}만 이탈`, down: `${T.downS}만 이탈`, both: '두 모형 모두 이탈', na: '자료 없음'},
  etype: {
   abs: {name: '지표군 오차', opt: '절대: 지표군 오차(20일 창)'},
   rel: {name: '지표군 오차율', opt: '상대: 지표군 오차 ÷ 상태 규모'},
   signed: {name: '마지막 날 괴리 크기', opt: '방향: 마지막 날 괴리'}
  },
  thr: {p95: `${P5}(95백분위, 저장 기준)`, p99: '상위 1%(복원 오차 · 상대 오차율에만)', custom: '직접 입력 기준'},
  cmode: {pl: '점 + 선', p: '점', l: '선', res: '괴리만(실제 − 추정)', diff: `두 추정의 차이(${T.upS} − ${T.downS})`, hl: '기준 초과만 강조'},
  fail: {all: '전체', both: '두 모형 모두 이탈만', up: `${T.upS}만 이탈`, down: `${T.downS}만 이탈`},
  chan: {all: '전체', Company: '종목 자체', 'Market cosine': '시장 동조'},
  speed: {'600': '느리게', '300': '보통', '120': '빠르게'},
  ui: {
   disclaimer: '탐색용 — 예측 · 매매 신호가 아닙니다 · ZigZag 고점 · 저점과 "(사후)" 표식은 미래 가격으로 정한 사후 표시입니다',
   disclaimerMore: '자세히',
   colorNote: `색은 모형을 뜻합니다: 빨강 = ${T.up}(주가 상승이 아님) · 파랑 = ${T.down} · 보라 = 두 모형 모두. ZigZag 고점 · 저점 · 확인일과 "(사후)" 표식은 이후 가격으로 정한 사후 표시입니다.`,
   tkNote: '수정종가', base: '기준일', period: '평가 기간', src: '출처', srcText: '수정종가 · 자체 계산 지표(20일 창, 2023–2025 보정)',
   firm: '대상 종목', model: '모형', mkt: '시장', mode: '학습 방식', date: '선택 거래일', prev: '이전 거래일', next: '다음 거래일',
   evPrev: '◀ 후보', evNext: '후보 ▶', evPrevT: '이전 변화 후보로', evNextT: '다음 변화 후보로', jumpMax: '최대 오차일', jumpMaxT: `두 모형 ${T.E} 중 가장 큰 날`,
   play: '▶ 재생', pause: '❚❚ 멈춤', speed: '재생 속도', win: '보는 구간', winAll: '전체', winT: '선택일 전후 거래일', win5: '1주', win20: '1개월', win60: '3개월', win120: '6개월', winStepT: '보는 구간 단계 (+ / − 키)', homeView: '처음 보기', homeViewT: '3개월 · 마지막 거래일 · 지점 해제로 되돌립니다',
   pinSel: '지점 고정 (P)', pinSelT: '선택일을 지점 카드로 고정합니다 (단축키 P)', unpinAll: '고정 해제', unpinAllT: '지점 1 · 2 카드를 모두 닫습니다',
   settings: '더보기', setMove: '이동 · 지점', anTitle: '선택일 분석', anLead: '판정', anS: '국면 우위 값', anE: '두 모형 오차 · 기준', anU: '공동 이탈도', anTop: '가장 어긋난 지표군', anHint: '두 번째 날짜를 고정하면 여기에 지점 ②가 표시됩니다.', setShow: '표시', setJudge: '판정 기준', setExport: '저장 · 내보내기',
   chan: '채널', cats: '지표군', series: `계열(지표군 추이)`, sAct: '실제', sConn: '괴리 연결선', cmode: '지표군 추이 표시', fail: '이탈 필터(행렬 · 강조)',
   etype: '오차 척도(행렬 진하기 · 커서 카드 순위)', thr: '기준', cut: '기준값', kday: `${T.S} 전환 지속`, mind: '최소 우위 폭', days: '거래일',
   saveCfg: '설정 저장', loadCfg: '설정 복원', resetAll: '전체 초기화', png: '그림 저장(PNG)', svg: '그림 저장(SVG)', csvDay: '선택일 14개 지표군 CSV', csvEv: '변화 후보 CSV',
   evPop: '가격 위 표식', evPopNote: '켠 표식은 가격선 위에 놓입니다. 눌러서 켜고 끕니다.', aux: '보조 지표', auxT: `펼치기: ${T.Q} · ${T.S} · ${T.U} · 흐름 오차`, howto: '읽는 법',
   howtoText: `가격 점 · 행렬 칸에 커서를 올리면 그날 오차가 큰 지표군 3개를 보여 줍니다. 그림 어디를 눌러도 그 위치에서 가장 가까운 거래일이 선택일이 되고 지점 카드가 열립니다(첫 번째 = ①, 두 번째 = ②, 날짜순). 같은 날을 다시 누르면 그 지점이 풀립니다. Esc = 마지막 지점 해제. 끌어서 확대하지 않습니다 — 보는 구간은 1주 · 1개월 · 3개월 · 6개월 · 전체 단계(+ / − 키)이고, 아래 막대로 위치를 옮깁니다. '처음 보기'로 되돌립니다. 회색 띠는 평가가 없는 날(시장 지수 자료가 끝난 뒤, 가격만 표시)입니다.`,
   v1: '가격 · 지표군 이탈 · 복원 오차', v1Sub: '', v1Aria: '수정종가, 14개 지표군 이탈 행렬, 두 모형의 복원 오차 그림',
   v1Table: '표로 보기 (보이는 구간)', rbar: '보는 구간 막대 — 끌거나 누르거나 ← → 키로 위치만 옮깁니다(폭은 보는 구간 단계)',
   legPrice: '가격선', legUp: `${T.upS} 우위`, legDown: `${T.downS} 우위`, legNa: '평가 없음', legEv: '표식',
   matrix: '축별 이탈 — 하루 전체 복원 오차가 기준 안이어도 개별 축은 벗어날 수 있음',
   matrixLeg: `진하기 5단계 = 평가기간 전체 기준 상대 순위(사후 정규화)`, matrixDownHatch: '빗금', matrixIn: '기준 안',
   ePanel: `${T.E} — 실선 ${T.E} · 점선 수준 오차 · 두 선의 간격 = 흐름 오차`,
   eThr: '기준(상위 5%)', eThr99: '기준(상위 1%)', eBarLeg: '위 = ' + T.up + ' · 아래 = ' + T.down + ' · 기준(' + P5 + ') 대비 배수', eBarLeg99: '위 = ' + T.up + ' · 아래 = ' + T.down + ' · 기준(상위 1%) 대비 배수', eUnit: '× 기준', dBand: '모형 오차 차', dBandLo: '하락 모형 오차 큼', dBandHi: '상승 모형 오차 큼', dBandMax: '최대 대비', eBarInfo: '막대 높이 = 그날 ' + T.E + ' ÷ 그 모형의 기준값(보정 기간 오차의 상위 5% 경계). 1 = 기준선', auxE: '보조 · ' + T.E + ' 원값(점선) · 가는 점선 = 각 모형 기준',
   topDev: '선택일 이탈 큰 순', topHi: '모형 예상보다 높음', topLo: '모형 예상보다 낮음', topNone: '기준을 넘은 지표군 없음',
   auxQ: `보조 · ${T.Q}`, auxS: `보조 · ${T.S} (+ = ${T.upS}가 더 잘 맞음)`, auxU: `보조 · ${T.U}`, auxV: '보조 · 흐름 오차(실선) · 수준 오차(점선)',
   noWin: '평가 없음', noWinNote: '평가 없는 날(시장 지수 자료가 끝난 뒤)이라 고정할 수 없습니다', noWinSel: '평가 없는 날이라 선택할 수 없습니다',
   loading: '불러오는 중…', loadFail: '이 종목 자료를 찾을 수 없습니다', saved: '설정을 저장했습니다(이 브라우저).', savedCfg: '설정을 저장했습니다 — "설정 복원"으로 되돌립니다.', noSaved: '저장된 설정이 없습니다.',
   kpiVerdict: '선택일 판정', kpiExceed: `${T.E} ${P5} 초과일`, kpiEboth: `${T.E} ${T.Eboth}`, kpiU: `${T.Ushort} 구간`, kpiTrans: `${T.S} 전환 확인`, kpiMax: `최대 ${T.E}`,
   v2: '지표군 추이(보는 구간)', v2Sub: `세로축은 표준화 상태(창 마지막 날 값, −1~+1). 괴리 연결선은 같은 날 실제와 모형 추정치 사이입니다. 세로 실선 = 선택일, 파선 = 지점 ① ②, 점선 = 가격 위에 켠 표식. 점 · 선을 누르면 그 지표군에 초점이 갑니다.`,
   v2Eyebrow: '7개 지표군 × 종목 자체 · 시장 동조', v2Empty: '표시할 지표군이 없습니다 — 설정에서 지표군을 하나 이상 켜세요',
   v4: '선택일 지표 단면', v4Eyebrow: '선택일의 14개 지표군', v4Sub: '레이더는 값에 1을 더해 그렸습니다(반지름 1 = 값 0, 굵은 원). 정확한 비교는 덤벨 · 표로 합니다. 오차 기여 = 그날 14개 지표군 오차 합에서 그 지표군의 몫.',
   v5: '국면 지도', v5Eyebrow: `가로 ${T.S} × 세로 ${T.U}`, v5Sub: `점 하나 = 거래일, 선 = 시간 순서. 오른쪽 = ${T.up}이 더 잘 맞음, 왼쪽 = ${T.down}이 더 잘 맞음, 위 = 두 모형 모두 ${T.Q}이 큼. 보라 점 = 두 모형의 ${T.Q}이 모두 ${P5}를 넘은 날. 점선 = 두 기준 중 큰 값. 국면 이름이나 신호가 아닙니다.`,
   v5X: `← ${T.down}이 더 잘 맞음 · ${T.S} · ${T.up}이 더 잘 맞음 →`, v5Y: `${T.U} (0 = 두 모형 모두 잘 맞음)`,
   evList: '현재 설정의 변화 후보 (누르면 그날로 이동)', none: '없음',
   trList: `${T.S} 전환 · 앞뒤 비교`, trSub: '"비교" = 최초 역전 전날(① 앞)과 확인일(② 뒤)을 지점 카드로 열고, 아래 앞뒤 비교 절을 켭니다. 이후 수익률은 사후입니다.',
   pairDetail:'당일 후보와 주요 이탈', diffJump:'변화량 보기 ↓', pairRank:'실제 변화 상위 3개', pairValues:'추정값', pairErrors:'지표군 오차',
   pairReset:'선택 해제', pairBack:'↑ 변화표로', pairHint:'행을 누르면 20일 추이를 봅니다', pairSingle:'행을 누르면 시계열에서 강조합니다',
   pairLegend:`○ 앞 → ● 뒤   ·   ▲ ${T.upS} 추정   ▼ ${T.downS} 추정`, pairFocus:'선택한 지표', pairMap:'표시 구간', pairDay:'선택일',
   matchBase:'기준 구간', matchNth:'일차', matchAlign:'두 구간에서 비교할 거래일 순서',
   matchPrompt:'순위를 누르면 기준 구간과 주가·복원 오차·지표를 비교합니다.',
   matchCompare:'구간 비교', matchScale:'첫날 대비 등락률 · 같은 순서의 거래일 비교',
   matchStats:'구간 요약', matchHigh:'최고 수정종가', matchLow:'최저 수정종가', matchAvgErr:'평균 오차',
   matchActual:'해당 일자 지표값', matchFeatures:'지표군별 차이', matchPrices:'가격 지표 차이',
   matchExpand:'행을 눌러 일별 차이 보기', matchMeanBase:'기준 평균', matchMeanPast:'과거 평균', matchGap:'평균 차이',
   matchPeak:'최대 차이', matchDaily:'해당 일자 / 구간 평균', matchReturn:'첫날 대비', matchDayRet:'전일 대비', matchDraw:'고점 대비',
   matchLoad:'과거 모형 자료를 불러오지 못했습니다.', matchNone:'복원 자료 없음', matchSince:'부터 제공', matchDays:'복원 자료가 있는 거래일',
   matchDesc:'같은 일차의 실제 지표값 차이를 절댓값으로 평균한 순',
   matchFallback:'두 구간에 공통된 복원 자료가 없어 수정종가로 계산한 지표를 비교합니다. 차이는 일별 절댓값의 평균입니다.',
   simPrice:'수정종가', simAE:'2D-AE 복원값', simAxes:'지표군', simMatrix:'일별 복원값', simInspect:'칸에 마우스를 올리면 같은 거래일 순서의 복원값을 함께 볼 수 있습니다.',
   simPriceBrief:'가격 모양이 비슷한 순 · 상관이 1에 가까울수록 유사', simAEBrief:'두 모형의 일별 복원값 28개로 검색 · RMSE가 작을수록 유사',
   simAENote:'동결된 2D-AE로 과거를 다시 계산한 결과입니다. 가격선은 비교용입니다.',
   simMissing:'선택 범위에 2D-AE 복원값이 없는 날이 있습니다. 다른 기간을 선택하거나 수정종가로 검색하세요.',
   simAEMethod:'선택 구간과 같은 종목·같은 길이의 이전 구간을 대조합니다. 각 거래일에 끝나는 20거래일 창에서 두 2D-AE 모형이 복원한 마지막 값(종목 7개와 시장 동조 7개씩)을 사용합니다. 날짜 순서대로 대응하는 복원값 차이를 제곱하고, 그 평균의 제곱근(RMSE)을 구한 뒤, 값이 작은 순으로 겹치지 않는 구간을 최대 3개 표시합니다. 아래 모형 전환은 행렬 표시에만 적용됩니다. 2025년 말 기준으로 고정한 모형을 과거에 적용한 회고 비교입니다. 당시 예측 결과가 아닙니다.',
   simTitle:'과거 유사 구간', simHint:'좌우로 5거래일 이상 드래그해 유사 구간 검색 · 길게 누르고 드래그하면 결과로 이동', simLink:'결과 보기 ↓',
   simShort:'5거래일 이상 드래그해 주세요.', simInvalid:'가격이 비었거나 변동이 없는 구간입니다. 다른 기간을 선택해 주세요.',
   simBusy:'과거 구간 검색 중…', simRemove:'검색 지우기', simBack:'↑ 차트로', simShape:'모양 비교', simScale:'첫날 = 100',
   simCorr:'상관', simRank:'위', simOriginal:'선택 구간', simPast:'과거 구간', simCount:'개 구간 검색',
   simNote:'수정종가 패턴의 유사도이며 이후 수익률을 뜻하지 않습니다.', simHelp:'검색 기준',
   simMethod:'같은 종목에서 선택 시작일 전에 끝나는 같은 길이의 구간을 검색합니다. 로그 수정종가의 피어슨 상관계수(−1~1)가 높은 순으로 날짜가 겹치지 않는 구간을 최대 3개 표시합니다. 결측·거래 정지·가격 변동이 없는 구간은 제외합니다. 모양 비교는 각 구간의 로그 가격을 평균 0, 표준편차 1로 바꿉니다. 첫날 = 100은 실제 등락 폭을 보여줍니다.',
   simNone:'비교 가능한 과거 구간이 없습니다. 더 짧은 범위를 선택해 보세요.', simLimited:'장기 자료를 불러오지 못해 차트 안에서만 검색했습니다.',
   ruleSpan:'규칙기반 상승구간', aeUp:'AE 상승지점', gbmUp:'AE&GBM 상승지점', aeDrop:'AE 급락지점', gbmDrop:'AE&GBM 급락지점',
   ruleInfo:'15% 지그재그 규칙으로 상승 판정이 이어진 기간입니다. 평가 첫날부터 상승인 구간도 포함합니다.',
   riseInfo:'하락에서 상승으로 판정이 바뀐 날입니다. 날짜를 누르면 해당 거래일로 이동합니다.',
   dropInfo:'하락 전환일의 수정종가보다 이후 5거래일 안에 10% 이상 낮은 종가가 나온 경우입니다. 전환일 → 첫 충족일과 등락률을 표시하며 한 전환당 한 번 셉니다.',
   noFollow:'관측 부족으로 제외한 전환 수 ', spanUnit:'구간', eventUnit:'회', postMark:'(사후)', noPoints:'해당 지점 없음', noSignalData:'저장된 판정 자료 없음',
   aeTransition:'AE_국면전환지점',
   sourceNote:'연구용 자료 · 예측이나 매매 신호가 아닙니다', sourceMenu:'자료 및 유의사항', sliceTitle:'지표군 이탈', sliceAxis:'지표군', ratioLabel:'배수',
   pinToday:'선택일 고정  (P)', pinSteps:'차트에서 두 날짜를 차례로 누르면 앞뒤를 비교할 수 있습니다.',
   trLess:'최근 2건만', trMore:'전체 보기', trCount:'건', trShort:'최초 역전 전날과 확인일을 비교합니다. 수익률은 사후 값입니다.',
   slot1: '그림 어디든 누르면 그 날짜의 지점 ① 카드가 여기에 열립니다(키보드: P)', slot2: '한 날짜를 더 누르면 지점 ② 카드가 열리고, 아래에 앞뒤 비교가 함께 열립니다',
   cmpTitle: '앞뒤 비교', toList: '↑ 전환 목록',
   yFit: '세로 맞춤', yFitT: '가격 세로축을 지금 보는 구간에 한 번 맞춥니다(종목 전체 기준이 기본)',
   front: '앞', back: '뒤', trListOff: `${T.S} 전환`, cmpModel: '모형 추정 겹치기', cmpJump: '앞뒤 비교 보기 ↓', cmpDelta: '①→② 변화 (② − ①)',
   cmpTrLeg: `칸마다 한 시간축(① − 19 ~ ②) · 검정 = 실제 · 점선 옅게 = ① 창 복원 · 실선 = ② 창 복원(빨강 ${T.upS} · 파랑 ${T.downS}) · 음영 = 두 창이 겹치는 날 · 두 날짜가 20거래일 이상 떨어지면 ① | ② 나란히`,
   cdTitle: '지표군별 앞뒤 차이', cdTop: '가장 크게 달라진 지표군', cdLead: '두 모형 우위', cdAct: '실제', cdUp: '높아짐', cdDown: '낮아짐', cdSame: '변화 없음', cdBetter: '더 잘 맞게 됨', cdWorse: '덜 맞게 됨', cdShift: '우위 이동',
   cdLeg: `가로축 = 표준화 상태(종목 전체 기간 범위로 고정) · 가운데 화살표 = 실제 앞○ → 뒤●(빨강 = 증가 · 파랑 = 감소, 굵기 ∝ |변화|) · 위 ▲ = ${T.upS} 추정 앞→뒤 · 아래 ▼ = ${T.downS} 추정 앞→뒤 · 1 2 3 = 변화 큰 순 · 행에 커서 = 모든 값`, cdBase5: '5거래일 전', cdBase20: '20거래일 전', cdBaseTurn: '직전 우위 전환일', cdBaseL: '비교 기준', cdSel: '선택일', sTitle: `${T.S} 막대`, sInfo: `${T.S} = log(${T.downS} ${T.E} ÷ ${T.upS} ${T.E}). + = ${T.upS} 오차가 더 작음 · − = ${T.downS} 오차가 더 작음. 세로축 −1 ~ +1 고정(넘는 값은 끝에서 자름)`, matTitle: '지표군 행렬', tblTitle: '표 보기 (보이는 구간)',
   pxMode: '가격 표시 방식', pxRegime: '국면 색 선', pxClose: '수정종가 선', pxCandle: '캔들',
   cmpClose: '지점 해제(비교 끝)', cmpRadar: '지표군별 변화', cmpLegColor: `● 실제   ·   ▲ ${T.upS} 추정   ·   ▼ ${T.downS} 추정`, cmpLegLine: '① 앞 날짜는 점선   ·   ② 뒤 날짜는 실선',
   cmpTrend: '20일 창 복원 비교', cmpTop: '변화 큰 지표군', cmpEnd: '로 끝나는 20거래일', cmpMap: '국면 지도 · ① 전 10거래일부터 ② 후 10거래일까지',
   cmpSteps: '주요 이동', stepBig: '크게 이동', stepUp: `${T.Ushort} 상승`, stepPost: '② 이후(사후)', stepLen: '이동',
   hoverDumb: `그날 지표 단면 — 덤벨(● 실제 · ▲ ${T.upS} 추정 · ▼ ${T.downS} 추정)`,
   trConfirm: '확인일', trFirst: '최초 역전', trDir: '방향', trClose: '확인일 수정종가', trR5: '+5거래일(사후)', trR20: '+20거래일(사후)', trCmp: '비교',
   pinBadge: '지점', pinClose: '닫기', cardLegCell: '지표군 오차 칸의 ◆ ▲ ▼ = 기준 초과', cardDelta: '지점 1 대비 상태 변화가 큰 지표군', cardTable: '표 보기',
   dayCand: '그날 후보', topN: '오차 상위 3', pointedAx: '지금 가리킨 지표군', pointedCell: '가리킨 칸', strength: '이탈 강도', strengthOf: '5단계 중', noStrength: '강도 없음', exceed: '기준 초과', within: '기준 안',
   meta: '자료 · 산식', foot: '자료: 내부 연구 데이터',
   verdictLead: '판정', since: '부터', tradingDays: '거래일', ongoing: '진행 중', mostOff: '가장 어긋난 상태', times: '배', basis: '기준',
   lead: '우위', stillInside: '두 모형 모두 기준 안', exceedBoth: '두 모형 모두 상위 5% 초과', exceedOnly: '만 상위 5% 초과',
   chgPrice: '수정종가', chgDays: '거래일', chgLead: '우위 변화',
   tableDate: '날짜', tableClose: '수정종가', tableRet: '등락률', tableLead: '우위 모형', tableEu: `${T.upS} 오차`, tableEd: `${T.downS} 오차`, tableU: `${T.Ushort}`, tableFail: '이탈 지표군 수', tableEv: '그날 후보'
  },
  fmt: {minus: '−', unit: '원', tick: 'MM-DD', hover: '%Y-%m-%d'}
 };
})();
