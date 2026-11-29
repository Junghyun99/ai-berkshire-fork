# 한국 국고채 ETF 대체자료와 운용사 벤치마크의 월말 대조

2026-11-29 · 관련 이슈 #53 및 #55

키움 148070 상품 화면의 2026-06-30, 07-31, 08-31 시장가·기준가·벤치마크를 10월 보존한 연구 입력과 비교했다. [키움 상품](https://www.kiwoometf.com/service/etf/KO02010200M?gcode=148070)은 KIS 10Y KTB Index(TR)를 지정한다. 계산에는 검색 색인에서 확인한 운용사 표의 소수점 벤치마크 값을 사용했다. KIS가 직접 배포한 종가 파일과 키움 차트의 기준점·단위 일치는 미확인이다. [KIS 산식](https://eng.bond.co.kr/conts/file/34797)

| 월 | 기존 수정가격 수익률 | 운용사 NAV 변화율 | 운용사 표시 벤치마크 변화율 | 수정가격 − 벤치마크 | NAV − 벤치마크 |
|---|---:|---:|---:|---:|---:|
| 2026-07 | −0.969359% | −1.131683% | −1.132724% | +16.3365bp | +0.1041bp |
| 2026-08 | +0.009550% | +0.012098% | +0.014594% | −0.5044bp | −0.2496bp |

7월 차이 16.3365bp 중 16.2324bp는 ETF 시장가격 변화율과 NAV 변화율 사이에서 발생했다. 두 달의 결과만으로 장기 추적 차이의 방향이나 분산을 추정하기 어렵다.

## 검산 및 범위

- 기존 재현 ZIP `ai-berkshire-korea-rebuild-20261029.zip`의 `supplement/raw/naver-bond-adjusted.txt` SHA-256이 [공개 manifest](../20261029-korea-rebuild/source-manifest.json)와 일치했다. 세 날짜의 수정종가는 운용사의 시장 종가와 각각 일치했다.
- 각 기간의 변화율은 끝값 ÷ 시작값 − 1이다. 기존 가공 패널 `experiment/inputs/monthly_returns.csv` (SHA-256 `67473443e3d1d5779f682a6e302c1d5f82cb5ac950ed4c0ccd69ef6b84a60f87`)에서 같은 달 `KR_TREASURY10Y.total_return_local`을 읽어 수정종가 재계산값과 절대차 1e−14 미만임을 확인했다. 월별 차이(bp)는 반올림 전 수익률 차이 × 10,000이다.
- 이번 확인 범위는 기존 179개월 중 2개월이다. [KIS-NET](https://www.bond.co.kr/conts/10051) 또는 [KRX ETF 일별매매정보](https://openapi.krx.co.kr/contents/OPP/USES/service/OPPUSES003_S2.cmd?BO_ID=nrEpCLaZpoLCTzPUMxuF)에서 계열·단위·날짜를 식별할 수 있는 원본을 확보한 뒤 중첩 월말로 비교 범위를 넓힌다. 분배락이 포함된 기간은 분배 재투자 조정도 함께 확인한다. 프로젝트의 기존 research_proxy 판정은 유지한다. 신규 백테스트는 수행하지 않았다.
- 주식 기대수익률 작업에서는 [KRX 지수 시세 및 PER 통계](https://data.krx.co.kr/)를 확인했다. 동일 정의의 코스피200 장기 EPS 관측열은 확보하지 못했다. 지수÷PER로 이익을 추정하려면 지수와 PER의 종목 범위, 가중 방식, 이익 정의 및 기준일을 대조해야 한다. 기존 한국 이익성장률 4.5%는 시나리오 가정으로 둔다.
