# AI Berkshire 투자 방법론

AI Berkshire는 장기 위험 대비 수익률(Sharpe·Sortino) 개선을 목표로 투자 판단을 연구한다. 전체 자산에서 주식에 배정할 몫을 먼저 검토하고, 그 안을 기존 분석 스킬로 선별한 개별 종목으로 구성한다. 특정 종목을 고르기 어렵고 테마 노출이 필요할 때는 지수·테마 ETF도 검토한다.

## 목차와 개요

| 단계 | 이 단계에서 답할 질문 | 먼저 읽을 문서 |
|---|---|---|
| 0. 의사결정 구조 | 기업 연구가 투자 제안이 된 뒤, 정책 검증과 사용자 승인은 어디에서 이루어지는가? | [운용 구조와 역할](fund-management/architecture.md) |
| 1. 투자정책 | 무엇을 위해, 어떤 기간·자산·통화·제약 아래 판단하는가? | [IPS 작성 양식](fund-management/investment-policy-template.md) · [프로젝트 투자정책 통합 초안 v0.5](../reports/policies/ai-berkshire-primary/draft-v0.5-2026-11-29.md) |
| 2. 자산배분 | 전체 자산 중 주식 비중을 얼마나 둘 것인가? 방어자산을 함께 두면 낙폭과 위험조정수익은 어떻게 달라지는가? | [자산배분 방법론](../research/phase2-1-strategic-asset-allocation-methodology.md) · [백테스트의 잠정 결론](../reports/saa/20261120-allocation-handoff/README.md) |
| 3. 개별 종목 판단과 포트폴리오 구성 | 어떤 기업을 어떤 조건에서 살 것인가? 첫 비중과 매수 재원은 어떻게 정하고, 보유 후 무엇이 바뀌면 줄일 것인가? | [기업 분석 결과를 투자 판단에 연결하는 방법](fund-management/skill-reuse-and-handoff.md) · [첫 편입액과 최대 비중](fund-management/initial-position-sizing.md) |
| 4. 판단의 사후 검증 | 당시 근거와 가능한 대안을 놓고 보면 판단은 타당했는가? 이후 어떤 증거로 다시 평가하는가? | [매수·관망·보유·매도·교체의 사후 검증 기준 v1.0](fund-management/decision-outcome-review.md) |

**현재 위치 · 2026-11-30.** 투자정책 통합 초안 v0.5는 DRAFT다. Phase 2 자산배분 방법론 초안은 완성했다. 기존 5자산 표본에서 위험균형은 동일가중보다 최대낙폭이 작았지만 Sortino와 Sharpe가 낮아 전략 교체를 보류했다. 이 판단은 현재 표본에 한정한다. [자산배분 초안](../reports/policies/ai-berkshire-primary/asset-allocation-draft.md)은 주식 비중에 고정 목표를 두지 않고 30~70%를 검토 기준으로 삼는다. Phase 3 개별주 편입·보유·축소·교체 방법론 초안을 완성했다. Phase 4는 사후 검증 기준 v1.0을 확정했다. 개별 판단의 결과는 원장에 기록된 재검토 사건이 도래할 때 평가한다. [프로젝트 상태](../docs/PROJECT_STATUS.md) · [사용자 결정 기록](../docs/DECISIONS.md)

## 질문별 상세 문서

### 투자정책을 작성하거나 검토할 때

- 정책 초안을 평가하고 개정·승인 이력을 남긴다. [IPS 품질 기준](fund-management/ips-quality-criteria.md) · [작성·검토·승인·개정 절차](fund-management/ips-lifecycle.md)
- 정책 도구가 검사하는 항목, 등록 기록을 복구하는 방법, 기존 스킬과의 연동 기준을 확인한다. [정책 검증 항목](fund-management/policy-gate-implementation.md) · [등록 기록의 무결성](fund-management/policy-registry-integrity.md) · [스킬 연동 검증](fund-management/policy-workflow-validation.md)

### 주식 비중의 근거를 확인할 때

- 어떤 자산군·통화·수익률 자료로 배분안을 비교했고 백테스트를 어떻게 설계했는지 확인한다. [자산군 자료와 가정](../research/phase2-2-saa-data-cma-design.md) · [백테스트 설계](../research/phase2-3-saa-backtest-design.md)

### 개별 종목을 검토할 때

| 상황 | 판단 순서와 문서 |
|---|---|
| 관심 기업을 처음 본다 | [투자 체크리스트](../.claude/skills/investment-checklist/SKILL.md)로 선별하고 [investment-team](../.claude/skills/investment-team/SKILL.md)으로 심층 분석한다. 결과를 넘길 때는 [현재 적용 규칙](fund-management/skill-reuse-and-handoff.md)을 우선한다. [초기 판단 설계](fund-management/research-decision-contract.md)는 설계 경위를 확인할 때 읽는다. |
| 한 종목 또는 여러 종목의 매수 조건이 충족됐다 | 한 기업의 [최대 비중과 첫 편입액](fund-management/initial-position-sizing.md)을 구한 뒤, 후보가 여럿이면 [같은 시점의 자금 배정](fund-management/simultaneous-entry-sizing.md)을 검토한다. |
| 매수 재원이 부족하다 | 당시 포트폴리오에서 무엇을 얼마나 줄일지 비교한다. 일괄 소폭 매도, 같은 업종 내 조정, 가치평가에 따른 축소 등은 그때의 근거와 함께 검토한다. [교체·매도 재원 후보](fund-management/replacement-funding.md) |
| 이미 보유한 기업에 새 공시나 가격 변화가 생겼다 | 논지·가치·노출이 어떻게 바뀌었는지 확인하고 추가 매수·유지·축소를 판단한다. [보유 이후 재검토](fund-management/holding-review.md) |

### 과거의 판단을 돌아볼 때

판단 당시 이용할 수 있었던 자료와 가능한 대안을 고정한다. 재검토 시점에 **당시 절차를 지켰는지**, **새 증거가 투자 논지를 지지했는지**, **선택한 행동이 대안보다 어떤 결과를 냈는지**를 각각 기록한다. [확정 기준과 판단별 비교안](fund-management/decision-outcome-review.md) · [관망 사례](../reports/integration/20261128-nflx-wait/README.md) · [교체 사례](../reports/integration/20261128-msft-adbe-switch/README.md)
