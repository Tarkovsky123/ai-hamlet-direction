# 코드와 실행 설정

## `research_control/` 실행 프로그램(v2)

조건별 실행 순서, 지시문, 제공 자료, 단계별로 공개할 이전 기록을 고정해 두고 Claude Code CLI를 호출한 프로그램입니다. 한도 거절, 결과 불명, 잘린 답이 나오면 자동으로 다시 부르지 않고 멈춥니다.

| 파일 | 내용 |
|---|---|
| `core.py` | 지시문(`SYSTEM`, `PROMPTS`), 작업 순서, 입력 묶음 만들기, 이전 기록 공개 규칙 |
| `backends.py` | CLI 호출과 결과 수집. 앞선 설계(v1)에서 쓰던 외부 관찰자 기능은 v2에서 호출하면 오류를 내도록 막혀 있어, 이 실험에는 쓰이지 않았습니다 |
| `cli.py`, `__main__.py` | 명령(`prepare`, `run`, `status`, `recover` 등) |
| `winjob.py` | Windows에서 자식 프로세스를 묶어 정리 |

## `protocols/`

여섯 조건의 실행 설정입니다. 실행 파일과 설정 폴더, 희곡 파일의 로컬 경로는 설명으로 바꾸었습니다.

## `tools/` 분석 도구

| 파일 | 내용 |
|---|---|
| `summarize_run.py` | 실행별 호출 표(토큰, 시간, 정가 환산) |
| `build_reading_prep.py` | 가림 사본과 가림 열쇠 만들기 |
| `build_review_forms.py`, `parse_reviews.py` | 정독 양식 만들기와 집계 |
| `text_mining.py` | 계량 분석(분량, 장면·인물, 유사도, 특징어) |
| `check_citations.py` | 희곡 인용 행 번호 대조(희곡 본문 `play.txt`가 따로 필요) |
| `code_decisions.py` | 연출 결정 후보 추출 |
| `unprovided.py`, `more_analysis.py` | 주지 않은 조건의 가정값, 정의 낱말의 이어짐 |
| `integrate.py` | 조건 이름을 붙인 통합 정리 |
| `quality_audit.py` | 66회 호출의 형식 점검(지시 준수 표지, 언어, 되묻기·거절, 끝맺음) |
| `convergence_stats.py` | 수렴 통계와 순열 검정 |
