# AI Berkshire Agent Guide

This repository contains investment research workflows, reports, and shared
validation tools, maintained for Claude Code. (This fork removed the upstream
Codex compatibility layer — `codex-skills/`, `codex-prompts/`, and their sync
scripts. See the upstream repo if you need Codex support.)

## Project Layout

- `.claude/skills/<name>/SKILL.md`: Claude Code project skills (canonical
  workflows), loaded automatically when Claude Code runs in this repository.
- `tools/*.py`: shared financial validation and data tools.
- `reports/`: stock review reports. Store methodology documents and investment-policy outputs under `methodology/`. Do not rewrite unrelated reports while changing
  tooling or skills.
- `methodology/research/`: fund-management research, design and implementation notes.
- `methodology/ref/`: reports, data and verification scripts produced during methodology development.
- `스크리닝/`: archived screening results (upstream author's output).
- `실전기록/`: trading log kept for reference (upstream author's records).

## Compatibility Rules

- Treat `.claude/skills/<name>/SKILL.md` as the canonical workflow source.
- Keep tool paths compatible with the documented checkout path:
  `~/ai-berkshire/tools/...`
- Keep `CLAUDE.md` as the primary behavior guide; this `AGENTS.md` is a
  secondary guide for other agent tools.

## Research Quality Rules

- Financial data must come from at least two independent sources when the skill
  requires verification.
- Use exact arithmetic tools for market cap, valuation, cross-source checks, and
  scenario analysis:
  `python3 tools/financial_rigor.py ...`
- Use report audit tooling before treating generated research as publishable:
  `python3 tools/report_audit.py ...`
- Clearly label low-confidence conclusions, incomplete data, and source gaps.
- This project is for learning and research, not investment advice.

## Editing Rules

- Preserve existing report files unless the task specifically asks to change
  them.
- Keep changes scoped to the requested skill, tool, script, or documentation.
- Write new reports in Korean, following the naming rules in `CLAUDE.md`.


## ChatGPT Work Handoff (2026-10-29)

Before modifying this repository from Work or another agent runtime, read:
1. `CLAUDE.md` and this file (existing instructions remain in force).
2. `docs/PROJECT_STATUS.md` for current PR dependencies, known incomplete tests, and source of truth.
3. `methodology/README.md` for the current decision workflow. Record approved changes directly in the governing policy, methodology or operating instructions. In the PR, state what was approved and why.
4. For follow-up asset allocation research, check the reopening conditions in `methodology/research/phase2-1-strategic-asset-allocation-methodology.md`.
5. `methodology/research/phase2-2-saa-data-cma-design.md` for data-source selection and return/FX quality rules; follow its audit links for the inputs actually used.
6. `methodology/ref/policies/ai-berkshire-primary/draft-v0.5-2026-11-29.md` for latest **DRAFT, NOT ACTIVE** investment policy.

**Mandatory safety boundaries:** PR merge does not equal investment-policy approval; policy validators and the local registry are incomplete MVPs. Never infer successful tests from committed test files. Never invent actual financial data, backtest results, active policies, broker actions, or authenticated human approvals.

**Stacked research PRs:** #37 → #38 → #39. Verify each current PR state in GitHub before merging, retargeting, or editing. Use one PR per coherent change and include exact test results, citations, as-of timestamps, and unresolved limitations. Preserve existing `.claude/skills`, report labels, and Python interfaces.

## Codex/Work 정책 Skill 실행 (2026-10-31 사용자 승인)

정책 Skill의 주 실행 검증 환경은 Codex/Work다. `.claude/skills/investment-policy/SKILL.md`를 명시적으로 읽고 해당 참조·도구 계약에 따라 실행한다. Claude 전용 자동 로딩이 Codex에서 제공된다고 가정하지 않는다. 별도 복제 Skill이나 제거된 upstream 호환 계층을 재생성하지 않는다.

검증 기록에는 합성 입력, 실제 Codex 산출물, CLI 출력/종료 코드와 확인된 실행 환경을 남긴다. Claude 자동 로딩·런타임 호환성은 별도 미검증이며 Codex 결과로 대체 인증하지 않는다. 상세 기준은 `methodology/fund-management/policy-workflow-validation.md`를 참조한다.
