# 주식이 자국 국채를 앞서기 위한 10년 이익성장률

2026-11-29 작성. 11월 25일 기준 [네 자산 시나리오](scenarios.md)와 같은 배당수익률, 국채 금리, 투자기간, 진입·청산 비용을 쓴다. 금리 유지 조건에서 주식과 자국 국채의 세전 원화 기말가치가 같아지는 명목 주당이익 성장률을 역산했다. 미국 주식과 미국채는 같은 달러 환노출을 가져 양쪽 환산에 적용하는 환율이 상쇄된다.

| 10년 뒤 PER / 시작 PER | 한국 주식 대 한국 국채 | 미국 주식 대 미국 국채 |
|---|---:|---:|
| 0.8배 | 연 4.89% | 연 6.04% |
| 1.0배 | 연 2.58% | 연 3.70% |
| 1.2배 | 연 0.72% | 연 1.83% |

각 열의 성장률을 넘으면 해당 주식 모형의 수익률이 더 높다. 연 4.5% 성장 가정에서는 종료 PER이 초기의 한국 83.04%, 미국 92.63%까지 하락하면 국채와 같아진다. 이전 중간 가정에서 미국 주식의 우위는 약 7.37%의 배수 하락으로 소진된다. 이 수치는 위험 프리미엄과 하방 변동을 보상하기 전의 단순 수익률 손익분기점이다.

## 실증 근거와 남은 불확실성

- DWS가 집계한 S&P 500 지수 EPS는 2014년 118.82달러에서 2024년 242.73달러로 증가해 연복리 약 7.4%였다. 이 한 구간은 기존 2~7% 실험 범위의 상단을 소폭 넘어선다. 7%를 경험적 상한으로 간주할 근거는 없다. 기간을 바꾸거나 이익 정의를 바꾸면 성장률도 달라진다. [DWS S&P 500 EPS 표](https://download.dws.com/download/asset/inline/49221af1-0106-4b46-a4cd-2bcae5fec944?tenant=Dwscom)
- 11월 20일 FactSet 자료의 S&P 500 선행 PER은 17.1배, 최근 10년 평균은 19.1배다. 과거 평균과 당시 배수의 비는 약 1.12배로 이전 민감도 범위(0.8~1.2배) 안에 있다. 평균으로 복귀할 확률은 이 비교로 판단할 수 없다. 당시 후행 PER은 22.9배여서 선행·후행 수치를 섞으면 해석이 달라진다. [FactSet Earnings Insight](https://insight.factset.com/hubfs/Website/Resources%20Section/Research%20Desk/Earnings%20Insight/EarningsInsight_112026.pdf)
- 한국은 11월 6일 코스피200 PER 7.86배를 실은 KRX 재인용 자료를 찾았다. 11월 25일과 날짜가 다르며, 미래에셋의 11월 자료는 코스피 전체의 선행 EPS와 PER을 다룬다. 코스피200의 10년 동일 정의 EPS 관측열은 이번 점검에서 확보하지 못했다. 한국 4.5%는 민감도 계산에만 사용한다. [코스피200 관측 자료](https://moneypoint.co.kr/kospi-per-pbr-valuation-market-position/) · [미래에셋 시장전략](https://securities.miraeasset.com/bbs/maildownload/20261109173913877_156)

## 한국 국채의 추가 검증 경로

KRX ETF 일별매매정보는 서비스 전체가 2010-01-04부터이며 API 요청에 인증키를 사용한다. 공개 필드 명세에는 ETF의 기초지수 이름(IDX_IND_NM)과 종가(OBJ_STKPRC_IDX)가 있다. 권한 있는 응답에서 148070 행을 선택해 지수 유형이 KIS 10Y KTB 총수익 계열인지 먼저 확인하고, 양수인 연속 월말 값 두 개 이상으로 수익률을 계산해 동일 월 ETF 수정가격과 비교할 수 있다. 종목 상장 전 기간, 지수명 변경, 누락일, 사용권을 확인해야 한다. 이번에는 인증된 원본 행을 확보하지 못해 #53을 유지한다. [거래소 서비스](https://openapi.krx.co.kr/contents/OPP/USES/service/OPPUSES003_S2.cmd?BO_ID=nrEpCLaZpoLCTzPUMxuF) · [필드 명세 대조](https://seungdols.github.io/krxon/)

공개 자료로 확인한 148070의 2026-11-24 기준 1년 누적 수익률은 분배금 재투자 NAV +0.10%, 시장 종가 −2.98%로 차이는 3.08%p였다. 두 값은 같은 ETF의 서로 다른 측정치다. 이 차이를 ETF와 KIS 지수 사이의 추적 차이로 처리할 수 없다. 또한 11월 값은 기존 표본(9월 종료) 밖이므로 기존 수익률의 수치 검증에 사용하지 않았다. [기간별 수익률 표](https://to-plus.co.kr/discover/etf/product/KR5206A65050)

## 재현

국채 기말가치를 B, 시작 배당수익률을 d, 종료/시작 PER을 m이라고 하면 손익분기 성장률은 (B/m)^(1/10)/(1+d)−1이다. 같은 진입·청산 비용은 양쪽에서 상쇄된다. 다음을 이 문서의 디렉터리에서 실행한다. 계산값을 원래 주식 모형에 대입해 국채와 같아지는지 검산한다.

```python
from math import isclose
from scenarios import YEARS, KR_DIV, US_DIV, KR_YIELD, US_YIELD, bond_wealth, equity_wealth, net_rate

for market, dividend, y, tenor in [("KR", KR_DIV, KR_YIELD, 10), ("US", US_DIV, US_YIELD, 8)]:
    target = bond_wealth(y, tenor, 0)
    for multiple in [0.8, 1.0, 1.2]:
        growth = (target / multiple) ** (1 / YEARS) / (1 + dividend) - 1
        assert isclose(net_rate(equity_wealth(dividend, growth, multiple)), net_rate(target))
        print(market, multiple, f"{growth:.4%}")
    ratio = target / equity_wealth(dividend, 0.045, 1)
    assert isclose(equity_wealth(dividend, 0.045, ratio), target)
    print(market, "PER ratio", f"{ratio:.4%}")
```

#55의 미래 구간 검증과 공식 국채 시계열 재실행은 미실시다. 기존 자산배분 정책 초안과 위험균형 교체 보류 판단은 유지한다.
