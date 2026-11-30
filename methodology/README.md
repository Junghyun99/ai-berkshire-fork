# AI Berkshire 투자 방법론

일반계좌·ISA·연금저축·IRP를 하나의 포트폴리오로 평가한다. 목표는 10~20년에 걸쳐 하방 위험을 고려한 수익률을 개선하는 것이다.

| 단계 | 판단 기준 | 상세 문서 |
|---|---|---|
| 0. 의사결정 권한 | AI는 투자안을 제안한다. 제안을 승인된 정책과 대조하고, 최종 승인 여부는 사용자가 결정한다. | [운용 구조와 역할](fund-management/architecture.md) |
| 1. 투자정책 | 투자 목적, 적용 계좌, 기준통화, 허용 자산, 위험 한도를 투자정책서에 명시한다. 사용자 승인 후 정책을 활성화한다. | [정책 양식](fund-management/investment-policy-template.md) · [정책 초안](ref/policies/ai-berkshire-primary/draft-v0.5-2026-11-29.md) · [승인·개정 절차](fund-management/ips-lifecycle.md) |
| 2. 자산배분 | 기존 보유분과 편입 제안을 합산해 전체 자산 대비 주식 비중을 계산한다. 30~70%를 검토 범위로 쓰고, 편입 조건을 충족한 후보가 부족하면 남은 자금을 현금으로 둔다. | [배분 기준과 예외](ref/policies/ai-berkshire-primary/asset-allocation-draft.md) · [자산배분 연구](research/phase2-1-strategic-asset-allocation-methodology.md) |
| 3. 종목 판단과 자금 배정 | 보고서의 가격·사업 조건이 충족되면 해당 차수 비중을 희망액으로 환산하고 종목·이벤트 한도를 적용한다. 동시에 적격인 후보들의 희망액 합계가 가용 현금을 넘으면 희망액에 비례해 배정하는 것을 기본으로 한다. | [보고서 적용](fund-management/skill-reuse-and-handoff.md) · [편입액 산정](fund-management/initial-position-sizing.md) · [동시 배정](fund-management/simultaneous-entry-sizing.md) · [보유 재검토](fund-management/holding-review.md) · [교체 재원](fund-management/replacement-funding.md) |
| 4. 판단의 사후 평가 | 판단 시점의 근거와 가능한 대안을 기록한다. 재검토 시점에 절차 준수 여부, 새 증거가 투자 논지에 미친 영향, 대안 대비 성과를 각각 평가한다. | [사후 평가 기준](fund-management/decision-outcome-review.md) |
