# 3개월 하락 저항선 돌파 리서치 inbox

ChatGPT Work의 정기 작업이 이 저장소의 `main`을 읽고 진행 상태를 저장한다. 원천은 `teams-jh/give-me-the-money`의 한국·미국 `trend_sim` JSON이다. 원천 저장소의 Slack 설정과 별도로 동작한다.

1. 최신 main에서 `python3 tools/trend_inbox.py sync`를 실행한다. 최초 실행은 시장별 최신 3개월 결과부터 시작한다. 이후에는 마지막으로 처리한 커밋 이후의 수정본도 시간순으로 읽는다. 신호의 최초·최근 관측일은 결과 파일 날짜이며, 원천 링크는 커밋에 고정된다. 같은 시장·티커는 한 번만 대기열에 들어간다.
2. `python3 tools/trend_inbox.py list pending`으로 대기 종목을 확인한다. 최초 관측일이 오래된 항목부터 저장소의 `.claude/skills/quality-screen/SKILL.md`를 수행한다. 종목의 시장 코드와 티커를 요약표에 그대로 사용한다. 새 스크리닝 또는 최초 관측일 이후 같은 종목의 검증된 발행본을 사용한다. `python3 tools/trend_inbox.py screen KEY screening/파일.md`를 실행해 판독 결과를 저장한다. `통과`와 `면제 통과`는 ready, `배제`는 excluded, 자료 부족과 보류는 hold가 된다. 새 근거가 확보되면 hold를 같은 명령으로 재검사한다.
3. `python3 tools/trend_inbox.py list ready`가 보고서 작성 대상이다. 각 종목에 `.claude/skills/investment-team/SKILL.md`의 관점별 분석, 최종보고서, 출고 검사, 판단원장 기록까지 수행한다. 종목을 선택한 돌파 신호가 리포트 결론을 미리 정하지 않는다. 작성 도중 재개할 때는 기존 작업 브랜치의 작성일과 산출물을 사용한다.
4. `python3 tools/trend_inbox.py publish KEY reports/회사명/YYYYMMDD-최종보고서.md`로 원장과 종목을 대조한다. 검사에 통과한 보고서·판단원장·상태 파일을 같은 커밋으로 발행한다. 기존 Pages 워크플로가 보고서를 반영한다.

수집, 스크리닝, 종목별 보고서 발행은 각각 완료된 단위로 저장한다. 실패한 항목의 상태를 완료로 바꾸지 않고 다음 항목을 진행한다. 단일 작업자가 실행하며 Git 쓰기는 최신 main 기준 fast-forward로만 한다. 원격이 앞서면 최신 상태에서 해당 명령을 다시 실행한다. 동일 후보를 다른 실행이 이미 처리했으면 기존 결과를 유지한다. 장시간 작성 중인 산출물은 종목별 작업 브랜치에 체크포인트를 두고 다음 실행에서 이어간다.
