<div align="center">
  <h1>R2H | 주가의 상승·하락 국면을 금융 상태로 읽어 내기</h1>
  <p><strong>Dual Autoencoder · Phase Classification · Turning-Point Detection · Backtest</strong></p>
  <p>홍익대학교 2026학년도 2학기 시스템분석 2조 (R2H) · DB증권 산학협력 프로젝트</p>
  <p>
    <img src="https://img.shields.io/badge/Python-3.12.3-3776AB?style=flat-square&amp;logo=python&amp;logoColor=white" alt="Python 3.12.3">
    <img src="https://img.shields.io/badge/PyTorch-2.11.0-EE4C2C?style=flat-square&amp;logo=pytorch&amp;logoColor=white" alt="PyTorch 2.11.0">
    <img src="https://img.shields.io/badge/scikit--learn-1.9.0-F7931E?style=flat-square&amp;logo=scikitlearn&amp;logoColor=white" alt="scikit-learn 1.9.0">
    <img src="https://img.shields.io/badge/pandas-3.0.3-150458?style=flat-square&amp;logo=pandas&amp;logoColor=white" alt="pandas 3.0.3">
    <img src="https://img.shields.io/badge/NumPy-2.5.0-4DABCF?style=flat-square&amp;logo=numpy&amp;logoColor=white" alt="NumPy 2.5.0">
    <img src="https://img.shields.io/badge/SciPy-1.18.1-8CAAE6?style=flat-square&amp;logo=scipy&amp;logoColor=white" alt="SciPy 1.18.1">
    <img src="https://img.shields.io/badge/Matplotlib-3.11.1-11557C?style=flat-square" alt="Matplotlib 3.11.1">
    <img src="https://img.shields.io/badge/Jupyter-Notebook-F37626?style=flat-square&amp;logo=jupyter&amp;logoColor=white" alt="Jupyter Notebook">
  </p>
  <p>
    <img src="https://img.shields.io/badge/Train-2002.08%E2%80%932025.12-526D82?style=flat-square" alt="Training period 2002.08–2025.12">
    <img src="https://img.shields.io/badge/Test-2026.01%E2%80%932026.11-185F7A?style=flat-square" alt="Test period 2026.01–2026.11">
    <img src="https://img.shields.io/badge/Firms-21_%2B_4_unseen-387B82?style=flat-square" alt="21 firms and 4 unseen firms">
    <img src="https://img.shields.io/badge/Autoencoders-42_(leave--one--firm--out)-387B82?style=flat-square" alt="42 autoencoders, leave-one-firm-out">
    <img src="https://img.shields.io/badge/ROC_AUC-0.661-71889C?style=flat-square" alt="ROC AUC 0.661">
  </p>
  <p>
    <a href="docs/R2H_%EC%97%B0%EA%B5%AC%EB%B3%B4%EA%B3%A0%EC%84%9C.pdf"><img src="https://img.shields.io/badge/Report-PDF_27p-B5382F?style=flat-square&amp;logo=readthedocs&amp;logoColor=white" alt="Research report PDF"></a>
    <a href="docs/R2H_%EC%97%B0%EA%B5%AC%EB%AA%85%EC%84%B8.pdf"><img src="https://img.shields.io/badge/Specification-PDF_21p-B5382F?style=flat-square&amp;logo=readthedocs&amp;logoColor=white" alt="Research specification PDF"></a>
    <a href="R2H_%EC%9E%AC%ED%98%84%ED%8C%A8%ED%82%A4%EC%A7%80.zip"><img src="https://img.shields.io/badge/Reproduction_package-ZIP-2E7D5B?style=flat-square" alt="Reproduction package ZIP"></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/Code_license-MIT-64748B?style=flat-square" alt="Code license MIT"></a>
  </p>
</div>

> **개요** 주가의 고점과 저점은 지나고 나서야 확정된다. 본 연구는 미래 정보 없이 그날까지의 금융 상태만으로 상승과 하락을 판정한다. 상승 구간만 학습한 오토인코더와 하락 구간만 학습한 오토인코더에 같은 20거래일을 넣고, 두 상대 복원오차가 교차하는 지점을 매수·매도 신호로 쓴다.

| 무엇을 했나 | 무엇을 확인했나 |
|---|---|
| 상승·하락을 따로 학습한 오토인코더 42개로 국면 판정 | 복원오차만으로 상승일과 하락일을 우연보다 잘 나눔 (ROC AUC 0.661) |
| 그 신호로 2026년 백테스트 | 단순 보유보다 최대 낙폭(MDD)이 작음. 다시 학습한 모형과 처음 보는 기업에서도 같음 |
| 난수를 바꿔 세 번 재학습하고 진입·매도 모형을 바꿔 끼움 | 성과를 흔드는 원인이 진입이 아니라 **매도 GBM**임을 찾아냄 |
| PCA, 로지스틱 회귀, 20일 이동평균 등 단순한 방법과 함께 비교 | PCA나 20일 이동평균보다 낫다고 확정할 근거는 없음. 그대로 보고 |

## 01. Overview

지그재그 규칙은 고점에서 주가가 15% 내린 뒤에야 그날을 고점으로 확정한다. 사후 정의이므로 오늘의 매매에는 쓸 수 없다. 실제로 2026년에 이 규칙대로 사고팔면 21개 기업에서 10.1%의 손실이 난다. 본 연구는 추세, 과열도, 가격 위치, 모멘텀, 거래량, 변동성, 수축을 함께 본 **금융 상태**에서 당일에 쓸 수 있는 신호를 찾는다.

- **RQ1. 국면 분류** 하루하루를 상승과 하락으로 얼마나 잘 나누는가?
- **RQ2. 전환 탐지** 저점과 고점을 제때 알아채는가?
- **RQ3. 백테스트** 신호대로 사고팔면 수익과 손실은 어떻게 달라지는가?

## 02. Key Results

<p align="center"><img src="assets/figures/fig_01_error_crossing.png" width="820" alt="SK hynix 2026: price, relative reconstruction errors of two autoencoders, percentile gap"></p>
<p align="center"><sub>Figure 1. SK하이닉스의 2026년. 위: 수정종가. 가운데: 상승·하락 오토인코더의 상대 복원오차. 아래: 두 오차의 백분위 차이. 부호가 바뀌는 곳이 신호다.</sub></p>

**백테스트 (2026년, 편도 수수료 0.1%)**

| 전략 | 21개 기업 누적 수익률 | 21개 기업 MDD | 처음 보는 4개사 누적 수익률 | 처음 보는 4개사 MDD |
|---|---:|---:|---:|---:|
| 단순 보유 | 16.0% | −44.9% | 23.0% | −44.0% |
| 20일 이동평균 | 50.7% | −15.7% | 36.5% | −20.3% |
| **오토인코더 진입 + GBM 매도** (기본 모형) | 50.3% | −9.0% | 61.9% | −15.9% |
| **오토인코더 진입 + GBM 매도** (재학습 3회) | 31.9 ~ 43.5% | −12.7 ~ −20.0% | 45.1 ~ 67.4% | −14.6 ~ −15.5% |

<p align="center"><img src="assets/figures/fig_03_backtest_equity.png" width="850" alt="Backtest equity curves in 2026"></p>
<p align="center"><sub>Figure 2. 2026년 평가액의 흐름. 시작을 1로 두었다.</sub></p>

- **단순 보유보다 덜 잃는다.** 기본 모형과 재학습한 세 모형, 21개 기업과 처음 보는 4개사 모두에서 MDD가 작았다.
- **20일 이동평균보다 낫다고 확정할 수 없다.** 21개 기업에서 MDD는 네 모형 중 셋이 작았지만 누적 수익률은 네 모형 모두 낮았다. 처음 보는 4개사에서는 네 모형 모두 나았다.
- **전환점을 맞혀서 얻은 이득이 아니다.** 전환점은 222개 중 73개(32.9%)만 잡았다. 하락 구간에서 주식을 적게 들고 있었던 결과로 본다.

## 03. Dataset & Split

| 쓰임 | 기업 | 기간 | 확인하려는 것 |
|---|---|---|---|
| 학습 | 21개 기업 | 2002.08 ~ 2025.12 | |
| 평가 1 | 같은 21개 기업 | 2026.01.02 ~ 11.06 | 학습하지 않은 기간에서도 통하는가 |
| 평가 2 | DB그룹 4개사 | 2026.01.02 ~ 09.11 | 처음 보는 기업에서도 통하는가 |

- 21개 기업은 DB증권이 제시한 급등 사례 26건에 나온 기업이다. 급등한 때만이 아니라 전체 기간을 쓴다.
- 평가 1에서도 판정할 기업은 학습에서 뺀다(leave-one-firm-out). 21개 기업 × 2 = 오토인코더 42개.
- 상승과 하락의 정답은 15% 지그재그 규칙으로 정하고, 학습과 채점에만 쓴다. 2026년의 신호를 계산할 때는 쓰지 않는다.

## 04. Method

```mermaid
flowchart TD
    A[Daily prices and KOSPI index] --> B[25 indicators in 7 categories]
    B --> C1[Channel 1: firm state]
    B --> C2[Channel 2: similarity to market]
    C1 --> D[20-day window: 2 x 7 x 20 = 280 values]
    C2 --> D
    D --> U[Up-phase autoencoder]
    D --> W[Down-phase autoencoder]
    U --> E[Relative reconstruction error]
    W --> E
    E --> F[Percentile within past 3 years]
    F --> G[Percentile gap and cutoff]
    G -->|entry| S[Trading rule]
    F --> H[Gradient boosting on error state]
    H -->|exit| S
    G --> T1[Phase classification]
    G --> T2[Turning-point detection]
    S --> T3[Backtest]
```

**1. 두 오토인코더.** 상승 구간과 하락 구간을 따로 학습한다. 가중치 W는 10,610개이고, 280개 값을 16개로 줄였다가 복원하며 다음 손실을 줄인다.

```math
L(W)=\frac{1}{280}\sum_{i}\left(x_i-\hat{x}_i\right)^2,\qquad \hat{x}=f(x;W)
```

**2. 상대 복원오차와 백분위.** 복원오차를 입력의 크기로 나누고, 그 기업의 과거 3년에서 차지하는 백분위로 바꾼다. 분포 가정은 없다.

```math
r=\frac{\sum_i (x_i-\hat{x}_i)^2}{\sum_i x_i^2},\qquad p=\frac{1}{T}\sum_{t=1}^{T}\mathbf{1}\left[\,r_t\le r_{\mathrm{today}}\,\right]
```

여기서 T는 과거 3년의 거래일 수다. 입력의 크기가 아주 작은 날에는 나누는 값에 하한을 둔다.

**3. 교차.** 하락 오토인코더의 백분위에서 상승 오토인코더의 백분위를 뺀 값이 컷오프 이상이면 상승, 아니면 하락으로 판정한다. 컷오프는 2025년 자료로 고른다.

<p align="center"><img src="assets/figures/fig_05_input_window.png" width="760" alt="One model input: two channels, seven categories, twenty trading days"></p>
<p align="center"><sub>Figure 3. 모형에 들어가는 입력 하나. 왼쪽은 종목 상태, 오른쪽은 시장 유사도.</sub></p>

계산식과 조건은 [연구 명세](docs/R2H_%EC%97%B0%EA%B5%AC%EB%AA%85%EC%84%B8.pdf)에 모두 적었다.

## 05. Evaluation Design

| 원칙 | 구현 |
|---|---|
| 미래 정보 차단 | 2025년 말까지의 자료로 학습·표준화·컷오프 선택. 2026년은 평가에만 사용 |
| 기업을 외우지 않게 | 판정할 기업을 빼고 학습. 학습에 없던 4개사로 한 번 더 평가 |
| 공정한 비교 | 비교 방법마다 설정 후보 6개와 컷오프 후보 13개를 같은 조건으로 선택 |
| 실행 가능한 체결 | 종가로 판정하고 다음 거래일 시가에 체결. 수수료, 가격제한폭 근처의 미체결 반영 |
| 우연 가늠 | 20거래일 블록 부트스트랩 1,000회로 95% 신뢰구간 |
| 학습의 흔들림 | 난수를 바꿔 오토인코더 126개와 GBM을 처음부터 재학습 |

## 06. Findings

**국면 분류 (21개 기업, 3,912건)**

| 방법 | ROC AUC | 95% 신뢰구간 |
|---|---:|---|
| 오토인코더 (상대 복원오차) | 0.661 | 0.608 ~ 0.695 |
| PCA (종목+시장) | 0.639 | 0.577 ~ 0.681 |
| 로지스틱 회귀 | 0.711 | 0.659 ~ 0.746 |
| 상태 지표 GBM (오토인코더 없음) | 0.819 | 0.786 ~ 0.841 |

<p align="center"><img src="assets/figures/fig_02_phase_auc.png" width="820" alt="ROC AUC with 95% confidence intervals by method"></p>
<p align="center"><sub>Figure 4. 방법별 ROC AUC와 95% 신뢰구간.</sub></p>

오토인코더는 상승과 하락을 직접 나누도록 학습하지 않았는데도 국면을 나눈다. 다만 PCA와의 차이(+0.022)는 신뢰구간이 0을 포함하고, 분류만 놓고 보면 지표를 바로 배운 GBM이 더 정확하다.

**성과를 흔드는 것은 매도다.** 재학습하면 ROC AUC는 비슷한데 MDD는 −9.0%에서 −20.0%까지 벌어진다. 네 모형의 진입과 매도를 서로 바꿔 16가지로 짝지어 원인을 가렸다.

| MDD (행: 진입 오토인코더, 열: 매도 GBM) | 기본 모형 | 난수 42 | 난수 102 | 난수 202 |
|---|---:|---:|---:|---:|
| 기본 모형 | −9.0% | −22.4% | −13.5% | −11.0% |
| 난수 42 | −10.2% | −20.0% | −13.5% | −10.5% |
| 난수 102 | −9.5% | −20.6% | −12.8% | −14.2% |
| 난수 202 | −10.4% | −22.4% | −14.0% | −12.7% |

진입만 바꾸면 MDD가 평균 2.2%p 달라지지만, 매도만 바꾸면 11.6%p 달라진다. 다음 과제는 매도 GBM을 안정시키는 것이다.

**가설 판정**

| 가설 | 판정 (기본 모형) | 재학습한 세 모형 |
|---|---|---|
| 1. 오토인코더가 PCA보다 국면을 더 잘 나눈다 | 지지되지 않음 | 3개 중 1개에서 지지 |
| 2. 교차 신호가 지그재그 규칙보다 전환점을 더 많이, 더 일찍 잡는다 | 지지되지 않음 | 모두 지지되지 않음 |
| 3-1. 우리 전략이 단순 보유와 20일 이동평균보다 MDD와 효율이 낫다 | 지지됨 | 3개 중 1개에서 지지 |
| 3-2. 매도를 GBM에 맡기면 MDD가 줄어든다 | 지지되지 않음 | 모두 지지되지 않음 |

해석과 전체 결과는 [연구 보고서](docs/R2H_%EC%97%B0%EA%B5%AC%EB%B3%B4%EA%B3%A0%EC%84%9C.pdf)에 있다.

## 07. Notebooks & Reproducibility

연구 전체가 노트북 하나(`R2H_국면분류_연구.ipynb`, 코드 셀 41개)로 이어진다. 저장해 둔 중간 결과를 지우고 비교 방법과 재학습을 처음부터 다시 계산했을 때, 중간 결과 84개와 결과표 22개가 저장된 값과 차이 0으로 일치했다(같은 컴퓨터 기준).

| Component | Version |
|---|---|
| OS | WSL2 / Ubuntu 24.04 |
| Python | 3.12.3 |
| PyTorch | 2.11.0 (CPU 실행) |
| scikit-learn | 1.9.0 |
| pandas / NumPy / SciPy | 3.0.3 / 2.5.0 / 1.18.1 |
| Matplotlib | 3.11.1 |

| 실행 방법 | 걸리는 시간 |
|---|---|
| ZIP을 풀고 그대로 실행 (저장된 중간 결과를 읽음) | 약 4분 |
| 처음부터 모두 계산 (프로세스 3개) | 약 1시간 |

## 08. Repository Layout & Quick Start

```text
DB-_R2H/ (DB_1220)
├── README.md
├── LICENSE
├── R2H_재현패키지.zip             # everything: data, notebook, models, results, documents
├── docs/
│   ├── R2H_연구보고서.pdf         # results and interpretation
│   └── R2H_연구명세.pdf           # data, formulas, decision rules
└── assets/figures/               # figures used in this README
```

```bash
git clone -b DB_1220 https://github.com/Siegfriex/DB-_R2H.git
cd DB-_R2H
unzip R2H_재현패키지.zip
cd R2H_재현패키지
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
jupyter lab R2H_국면분류_연구.ipynb
```

ZIP 하나에 주가 자료, 노트북, 학습된 모형, 결과표, 보고서와 명세가 모두 들어 있다. 노트북에는 실행 결과가 저장되어 있어 열어 보기만 해도 모든 표와 그림을 볼 수 있고, Run All을 누르면 약 4분 만에 같은 결과를 다시 만든다. 패키지 안의 `중간결과/` 폴더를 지우고 실행하면 비교 방법과 재학습까지 주가 자료에서부터 모두 다시 계산한다(약 1시간).

## 09. Limitations & Data Access

- **표본 선정.** 21개 기업은 크게 오른 적이 있어 골라졌고, 6개는 평가 기간인 2026년에 끝난 급등 사례로만 뽑혔다. 21개 기업의 수익률은 그만큼 좋게 나온 값이다.
- **수익의 쏠림.** 기본 모형의 누적 수익률 50.3% 가운데 39.7%p가 두 기업에서 나왔다.
- **평가 기간.** 2026년 한 해의 결과다. 이 자료는 연구를 진행하며 여러 번 봤으므로 실제 성과는 더 낮을 수 있다.
- **재학습.** 난수 세 가지로만 확인했다.
- **자료.** 21개 기업의 주가는 KRX Open API와 ValueSearch, DB그룹 4개사의 주가는 FinanceDataReader와 Yahoo에서 받았다. 자료는 연구 목적으로만 쓰며, 다시 이용할 때는 각 제공처의 이용 조건을 따라야 한다.

본 연구의 결과는 투자 권유가 아니다.

## 10. License & Attribution

저장소의 자체 작성 코드와 문서는 [MIT License](LICENSE)를 따른다. 패키지에 든 주가 자료는 MIT License의 대상이 아니며 각 제공처의 이용 조건을 따른다.

Data source: KRX Open API, ValueSearch, FinanceDataReader, Yahoo Finance. 급등 사례 26건은 DB증권이 제시했다. 본 프로젝트는 학술 연구이며 자료 제공처나 DB증권의 공식 견해가 아니다.
