# 분석

모든 분석은 결과를 본 뒤 만든 탐색 기준입니다. 해석은 보고서 본문에 있습니다. 문서 속 연출안 인용은 AI 생성물입니다. 추출과 집계는 Claude 보조 세션과 분석 도구(`05_code/tools/`)가 했고, 연구자가 검수했습니다.

| 파일·폴더 | 내용 | 보고서 부록 |
|---|---|---|
| `integrated.md`, `fig-*.png` | 조건 이름을 붙인 통합 정리: 정독 점수, 계량 지표, 사실 확인 | 6 |
| `failures.md` | 중단·실패한 실행 목록(C4 앞 두 회차) | 2 |
| `quant/` | 분량, 장면·인물 언급, 낱말 유사도와 군집, 특징어, 상연 시간 (`quant-report.md`부터) | 6 |
| `quant/convergence-stats.txt` | 첫 연출안 수렴, 팀 안팎 결정 일치의 순열 검정 | 11 |
| `decisions/` | 연출 결정 후보 추출(무대 형식, 겸역, 삭제 비율, 휴식, 배우 수 등) | 7 |
| `more/` | 주지 않은 조건에 대한 AI의 가정값, C1 정의 낱말의 이어짐 | 7 |
| `facts-choices/` | 사실·가정·선택 표지가 붙은 줄 464개 | 7 |
| `factcheck/` | 희곡 인용 행 번호 대조 1,984건, 자료 밖 주장의 확인 | 9 |
| `deep/` | 심층 분석(아래 표) | 3, 7–11 |

## `deep/`

추출 문서는 모두 다른 에이전트가 원문과 대조해 반박을 시도했습니다(`verify-*.md`). 종합 문서의 수치는 다시 셌습니다(`check-synth-*.md`).

| 파일 | 내용 |
|---|---|
| `chain-C{1..5}-{A,B,C}.md` | 참가자별 단계 흐름: 결정 표, 변화와 계기, 토론 태도, 받은 사실·가정·선택 |
| `f0-{A,B,C}.md` | F0의 형식, 결정, 가정, 내적 모순 |
| `c1-definitions.md` | C1 정의의 주장과 이후 적용 |
| `drawing-readings.md` | C3–C5의 도면 판독(좌석 수, 기둥, 좌우) |
| `c4-replicates.md` | C4 세 회차 비교(보조 자료) |
| `city-c5.md` | C5에서 서초동·서울이 언급된 줄 |
| `audit-{F0,C1..C5}.md`, `synth-audit.md` | 내적 오류 후보 239건과 확정 132건 |
| `a13-midstage-errors.md` | 오류가 생긴 단계 추적 |
| `a16-discussion-attitudes.md`, `a16-discussion-units.csv` | 동료 토론의 수용·비판·유보 |
| `a12-precedents.md`, `a12b-reverse-precedents.md` | 실제 공연 15편 비교, 반복 선택의 공연 역추적 |
| `table-7-3.md`, `table-7-4.md`, `principles-c2-c5.md`, `format-finals.md` | 조건별 결정표, 원칙, 최종안 형식 |
| `synth-*.md` | 조건별 종합(파일 머리의 정정 안내를 함께 볼 것) |
| `alignment-traces.md`, `alignment-quant.md` | 정렬 추론에 맞는 흔적과 어긋나는 사실, 수치 비교 |
| `critic.md` | 남은 과제 |
