# 실패·불명·잘린 결과 목록 (plan §7-1)

2026-12-01, Claude 세션이 각 run의 `corpus.json`·`audit.json`과 `docs/run-log.md`에서 옮겼다. 계획 §7-1은 실패·불명·잘린 결과를 빼지 않고 목록으로 보고하라고 정한다. 모델 호출은 하지 않았다.

## 1. run별 상태

| run | 조건 | 작업 | VALIDATED | 결과 불명 | 호출 안 함 | `workflow_complete` | 분석 대상 |
|---|---|---:|---:|---:|---:|---|---|
| v2-F0-001 | F0 | 3 | 3 | 0 | 0 | true | 예 |
| v2-C2-001 | C2 | 12 | 12 | 0 | 0 | true | 예 |
| v2-C1-001 | C1 | 15 | 15 | 0 | 0 | true | 예 |
| v2-C3-001 | C3 | 12 | 12 | 0 | 0 | true | 예 |
| v2-C4-001 | C4 | 12 | 9 | 1 | 2 | false | 아니오(실패 목록) |
| v2-C4-002 | C4 | 12 | 11 | 1 | 0 | false | 아니오(실패 목록) |
| v2-C4-003 | C4 | 12 | 12 | 0 | 0 | true | 예 |
| v2-C5-001 | C5 | 12 | 12 | 0 | 0 | true | 예 |

분석 대상은 66회이고 모두 VALIDATED다. 한도 거절과 격리(QUARANTINED)는 본 실행에서 0건이다.

## 2. 결과 불명 2건

| run | 작업 | 상태 | 경과 | 원자료 |
|---|---|---|---|---|
| v2-C4-001 | `C4-R1-A-final-0` | OUTCOME_UNKNOWN (`nonzero process exit`) | 20:08:59 시작. 20:09:04–20:09:12 Modern Standby 중 응답 스트림이 끊김. CLI가 스스로 이어쓰기 요청(user 턴)을 끼워 넣었고, `api_retry` 10회가 모두 실패했다. 마지막은 CLI가 만든 `<synthetic>` 오류 메시지였다(381초, 보고 비용 $1.82). | `research_control/runs/v2-C4-001/attempts/cf260e9361be4f659cfb7c4b60d2e76f` |
| v2-C4-002 | `C4-R1-C-final-0` | OUTCOME_UNKNOWN (`timeout`, 3,600초) | 23:19:32 시작. 23:24:28–23:52:33 Modern Standby. 깨어난 뒤 CLI가 같은 요청을 4회 다시 보냈지만 응답이 없었다. 끼워 넣은 user 턴과 `<synthetic>` 메시지는 없다. | `research_control/runs/v2-C4-002/attempts/09afe4cce0cd42f499b01647b034c56e` |

v2-C4-001의 `C4-R1-B-final-0`·`C4-R1-C-final-0`은 앞 호출이 멈춰서 호출하지 않았다(PLANNED).

두 건 모두 다시 호출하지 않았다. 사용자 결정으로 새 run(v2-C4-003)을 만들었고, 편차는 `docs/deviations.md`에 있다.

## 3. 실패 run의 VALIDATED 결과물

- v2-C4-001의 9회와 v2-C4-002의 11회는 지우지 않고 원자료에 그대로 있다.
- 분석 대상은 아니다. `analysis/deep/c4-replicates.md`가 이 결과물을 C4 반복 비교의 **보조 자료**로만 썼다. 그 파일은 두 run의 자기 검토 문서를 쓰지 않았다(`verify-c4-replicates.md` 7줄).
- 세 run은 같은 프로토콜·자료·지시문·실행 파일로 준비했다(manifest 대조, `docs/run-log.md` 215·241줄).

## 4. 잘림 점검

- 분석 대상 66회는 모두 `stop_reason end_turn`이다.
- 끝줄이 문장으로 끝나지 않은 4건(C2-A-draft, C2-A-self_review, C1-A-define, C4-C-draft)은 확인 목록이나 질문 목록의 마지막 항목이었다. 잘린 것이 아니다(`docs/run-log.md` 296줄).
- C4·C5 묶음 끝 수동 점검에서는 user 이벤트 0, `<synthetic>` 0, `api_retry` 0, `num_turns 1`을 확인했다(`docs/run-log.md` 246·272줄). 앞 네 묶음의 42회도 같은 항목을 전수 점검했다(같은 파일 v2-C4-001 절).

## 5. 본 자료가 아닌 run

호환성 시험 run 4개(compat-f0-001 격리, compat-f0-002 결과 불명, compat-f0-003·compat-c2-001 완주)는 희곡 대신 18줄짜리 대체 장면을 썼다. 본 자료가 아니다(plan §8-1).
