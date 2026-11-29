# AI Berkshire — SAA 데이터 출처 및 품질 계약

## 한국 10년 국고채 벤치마크 자료 점검 (2026-11-29)

공식 원본의 우선 수집 후보는 [KIWOOM 국고채10년(148070)](https://www.kiwoometf.com/service/etf/KO02010200M?gcode=148070)의 기초지수인 KIS 10Y KTB Index(TR)다. 지수 기준일은 2010-09-01이다. 이번 점검에서 공식 장기 일별 지수값은 확보하지 못했다. [KIS의 액티브 ETF용 유사 명칭 지수](https://www.bond.co.kr/conts/file/37229)는 기준일이 2020-12-31이고 바스켓 교체 일정도 다르므로 별도 계열로 취급한다.

[기존 자료 감사](../reports/saa/20261031-data-audit/README.md)에서 확인한 2011-11~2026-09의 179개월은 148070 수정가격 기반 연구용 대체자료다. 공식 지수와 ETF 수익률 사이에는 보수·추적오차 및 시장가격과 순자산가치의 차이가 생길 수 있다. 다음 수집 시 제공사 계열 식별자와 첫 실측일을 확인하고 일자별 원본을 확보한 뒤 ETF와 겹치는 기간을 대조한다.


## 데이터 감사 갱신 — 2026-11-01

#64 병합 및 #52 Codex 주 경로 검증 종료. #53의 [자산별 출처·기간 및 D01–D12 대응표](../reports/saa/20261031-data-audit/README.md)를 작성했다. 원본 8개·보완 16개 파일 해시와 가공 입력 일치를 확인했고 219개 테스트가 통과했다. 공통 입력 179개월, 전 1,254행 available_at 누락이다. 한국 국채 공식 장기 TR 접근 제약과 source gate는 유지하며 #53 전체는 미완료다. 새 시계열이 없어 백테스트를 반복하지 않았다. 다음은 #54 가용시점·빈티지 계약 보완이다. 이번 보고서는 PR 병합 전 작업 브랜치 기준이다.


## 현재 데이터 판정 — 2026-10-30

현재는 미수집 상태가 아니라 **실제 관측 자료 기반의 부분 검증 연구 프록시**를 보유한 상태다. [Phase 2-3 잠정 결론](../reports/saa/20261030-phase2-3-conclusion/README.md)의 자료별 완료/미해결 표를 우선 참고한다. 한국 주식 공식 가격·분배 재구성 및 한국 국채 공식 분배 12건 대조는 수행했으나 한국 국채 공식 장기 TR은 미확보다. 해시·수치 대조·자동 테스트는 전수 출처 인증과 다르다. 기존 차단 경로 및 research_proxy 라벨 유지. 아래 최초 후보 목록은 역사적 계획이며 뒤의 수집 갱신 기록을 함께 읽는다.

> 최초 작성: 2026-10-29. **수집 후보 목록이며 실제 데이터 다운로드·검증 완료 목록이 아니다.** 현재 확보된 CSV/검증된 장기 수익률 데이터셋이 있다고 가정하지 않는다.

## 최소 필요 데이터(Phase 2-3)

| 구분 | 자산/지표 | 1차 출처 후보 | 보조/연구용 프록시 | 주요 검증 |
| --- | --- | --- | --- | --- |
| 주식 TR | KOSPI200 (배당 포함) | 한국거래소 지수·공식 TR 제공 | **EWY** ETF는 한국 전체 주가 지수의 대체가 아님 | 공식 TR 여부·산출일·환율·ETF 비용 |
| 주식 TR | S&P500 / NASDAQ100 | S&P Dow Jones/나스닥 공식 총수익지수 | **SPY / QQQ** 수정 가격 | 상장일·배당 재투자·분배금 |
| 주식 TR | 미국 외 글로벌 주식 | MSCI 등 공식 총수익 지수 | 해당 지수 추종 ETF | 지수 라이선스·커버리지 |
| 국채 TR | 한국 국채 총수익지수 | KRX/한국채권평가 등 지수 제공사 | 국채 ETF | 쿠폰 재투자·듀레이션 |
| 국채 TR | 미국 국채 총수익지수 | Treasury 관련 총수익 제공기관 | **IEF / SHY** 수정 가격 | 듀레이션·배당·장기 프록시 |
| FX | USD/KRW | 한국은행 ECOS | [FRED DEXKOUS](https://fred.stlouisfed.org/series/DEXKOUS) | `KRW per USD` 방향/공표시각/월말 기준 |
| USD RF | 미국 3개월 단기 금리 | [FRED DGS3MO](https://fred.stlouisfed.org/series/DGS3MO) 또는 [GS3M](https://fred.stlouisfed.org/series/GS3M) | 직접 ETF 수익률과 혼동 금지 | 연율 금리를 기간 수익률로 변환 |
| KRW RF | 국내 단기 금리 | [한국은행 ECOS](https://ecos.bok.or.kr/) | 검증된 원화 단기상품 지표 | 기준금리 ≠ 실제 투자 가능 현금 수익 |
| ETF 구성 | 국내상장 해외주식형 ETF, 환헤지, 레버리지 | 운용사 상품 설명서·구성·거래소 공시 | 공개 거래 플랫폼 | 기초 노출·헤지·상장시장 분리 |
| 가격·매매 | 실제 거래 ETF 가격·분배금 | 운용사·거래소 | yfinance 등 | 조정종가 vs 총수익·상폐·생존자 편향 |

**공식 기관/제공사의 실제 API 주소, 시리즈 코드, 라이선스, 접근 가능 여부는 수집 시점에 확인해야 한다.** ECOS의 한국 국채 총수익 데이터나 ETF 전체 상품 가능 여부를 현재 확보했다고 주장하지 않는다.

## 수집 규칙

1. 가급적 **15~20년**의 일별 원시값을 확보하고 월간 공통 Total Return 패널로 정규화. 상장 전 과거는 실제 ETF 실적이라 표기 금지.
2. 원본 불변 보존 + `source_url, vendor, symbol/series_id, retrieval_at, observation_at, available_at, currency, units, license, sha256, quality` 기록.
3. 배당/분배/분할 재투자 조건·지수 Gross/Net/Price 유형 명시. 단순 Close 사용으로 총수익 과대/과소평가 방지.
4. 환율: 월별 현지통화 수익률과 FX 수익률 복리 결합 `(1+r_local)*(1+r_fx)-1`. USD/원화 보조 평가 각각 계산.
5. 달러/원화 각각 적절한 기준금리와 총수익 벤치마크를 사용. FRED 이자율 숫자를 직접 국채 투자 월간 수익률로 취급 금지.
6. 관측일(`as_of`)과 최초 가용일(`available_at`) 구분. 워크포워드 학습 시 **당시 가용했던 데이터**만 사용. 발표·수정 데이터는 FRED/ALFRED vintage 활용을 고려.
7. missing, duplicate, stale, biased sample, calendar alignment, suspension/상폐, 구성 교체, index methodology 변경 검사. 자료 길이가 짧으면 연구용 proxy 표시.
8. 수집·가공·테스트 성공 로그와 소스 라이선스가 없는 데이터셋은 **검증완료로 출고하지 않는다**. `quality=verified` 자체는 암호학적 인증이 아니다.

## 프로그램/산출물 현황

- `tools/saa_data_quality.py` (PR #38): 표준 월별 CSV 기본 검증·KRW 공분산/상관. **모든 D01~D12 구현 보장 아님**.
- `tools/saa_backtest.py` (PR #39): 검증 CSV 입력 월별 OOS 전략 비교 연구 엔진. **실제 데이터 평가 결과 없음**.
- 예상 산출물: `data/raw/<source>/...` (라이선스·용량·민감성 확인 후 저장여부 결정), `data/processed/monthly_returns.csv`, `data/manifest.json`, `reports/saa/<run-id>.md`. 이는 **권장 경로이며 현재 존재한다고 보장하지 않는다**.
- 이전 채팅에서 ZIP 수집 가이드를 만들어 공유했지만 **GitHub 커밋/실행 여부 확인 안 됨**. Work가 파일 접근 가능 시 소스 재검토하고 공식 파이프라인으로 전환할 것.
- 실데이터 사용 전 `README`, 데이터 출처, 기간, 품질 검사·hash, 실패 이유를 같은 PR에 남긴다.

## 공식 도구·문서 참고

- [FRED API 관측치/빈티지](https://fred.stlouisfed.org/docs/api/fred/series_observations.html)
- [FRED DEXKOUS](https://fred.stlouisfed.org/series/DEXKOUS)
- [FRED DGS3MO](https://fred.stlouisfed.org/series/DGS3MO)
- [한국은행 ECOS](https://ecos.bok.or.kr/)
- `research/phase2-2-saa-data-cma-design.md`(Phase 2-2 브랜치에서 확인).


## 2026-10-29 Work 실데이터 예비 비교 업데이트

이 절은 위 최초 인계 시점의 미수집/미실행 상태를 갱신한다. #37~39 main 병합 후 FRED 4종과 ETF 4종을 실제 다운로드했고, 5자산 공통 2011-11~2026-09 입력으로 2017-01~2026-09 OOS 예비 비교를 수행했다. 한국 국채 제외 및 미국 자산 장기 비교, 비용 0/10/30bp, 동일 OOS 학습 36/60/120개월 민감도도 산출했다.

- 상세: [실증 예비 보고서](../reports/saa/20261029/README.md), [원본 출처·해시](../reports/saa/20261029/source-manifest.json), [계산 결과](../reports/saa/20261029/results-summary.json).
- 새 도구: `saa_market_data.py`, `saa_real_experiment.py`; 기존 엔진은 선택적 RF·신호 공백 기능을 추가하고 기본 인터페이스를 유지.
- 신규 검증 포함 자동 테스트 146개 통과. #41의 기존 파일 종료 경고 수정은 별도 PR.
- **완료 범위:** 실제 관측 자료 수집·월별 가공·부분 교차검증·프록시 시뮬레이션. **미완료:** 전체 공식 TR 데이터, 20년 한국 국채 공통 표본, 전수 검증·역사적 가용시점·독립 홀드아웃·운용 제약. `research_proxy`이며 `verified` 아님.
- 원본 공개 재배포 권한은 미확정이므로 개인 스냅샷 보존, GitHub에는 코드·요약·manifest를 기록. IPS v0.4 DRAFT 유지.


## 2026-10-29 독립 검증 갱신

#41 병합 완료. #42는 한국 ETF 월말/분배 원자료 문제로 병합 보류. 120개 성과 항목의 독립 계산은 일치했으나 데이터 정확성을 보증하지 않는다. [검증 보고서](../reports/saa/20261029-validation/README.md) 및 소스 차단/미국 자산 37개 비교를 참조. 기존 한국 포함 성과는 보존용으로 표시하고 새 실행은 source gate에서 차단한다. 공식 한국 가격과 부분 분배 내역은 확보했으며, 전체 TR 복원 및 한국 국채 자료 재확인 후 5자산 재평가가 다음 작업이다. 152개 테스트 통과, 정책 DRAFT 유지.

## 2026-10-29 한국 자료 재구성 보완

`saa_korea_rebuild.py`는 기존 스냅샷을 보존하며 운용사 KODEX 200 가격 XLS와 과거 공식 분배 표를 대조한다. 2010-01~2026-09의 50건 분배 기록에서 분배락일을 운용사 거래일 달력으로 계산하고 공식 기준가격 조정과 대조했다. 2021-04/07 일부 기록은 웹 도구가 읽은 공식 PDF 표 전사이며 직접 내려받은 원본 PDF와 구분한다. 분배락일 종가 재투자와 수정가격 관행의 차이도 계산했다.

국고채10년의 공식 장기 다운로드는 아직 실패 상태다. 네이버의 실제 수정가격 관측 3,673일을 **secondary_adjusted_price_TR_proxy**로 분리해 잠정 비교했다. Yahoo와 겹치는 3,639일 최대 상대차 0.006253%, 한국 운용사 가격 날짜와 거래일 집합 일치. 공급자 간 일치는 독립 공식 TR 인증이 아니다. 2023-07-31 비조정 가격을 추정·보간해 채우지 않았다.

사용 자료의 해시·출처·수집 시각은 [보완 manifest](../reports/saa/20261029-korea-rebuild/source-manifest.json), 수익률 계산·가격/분배 원자료 구분과 미완료 검증은 [후속 보고서](../reports/saa/20261029-korea-rebuild/README.md)에 기록했다. 기존 실험의 차단은 해제하지 않았으며 별도 `saa_rebuilt_experiment.py`에서만 잠정 입력을 사용한다.
