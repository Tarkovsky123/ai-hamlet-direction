"""Build plan §7 reading-prep material from the six completed runs (read-only on runs).

- reading-prep/blind/<팀코드>/ : blinded copies. Only the condition label in task ids
  (e.g. 'C3-R1' in 'C3-R1-A-draft-0') is replaced by the team code; nothing else is edited.
- reading-prep/KEY-첫정독후열기/ : code -> condition key, per-file source hashes, inputs, failures.
- reading-prep/tables/ : empty templates (facts vs choices, before/after discussion, exploratory criteria).

Team codes are assigned at random once; refuses to run if reading-prep/ already exists.
Usage (from Hamlet-study): python tools/build_reading_prep.py
"""
import hashlib, json, re, secrets, sqlite3
from datetime import datetime
from pathlib import Path

RUNS = {'F0': 'v2-F0-001', 'C1': 'v2-C1-001', 'C2': 'v2-C2-001',
        'C3': 'v2-C3-001', 'C4': 'v2-C4-003', 'C5': 'v2-C5-001'}
FAILED = [('v2-C4-001', '9/12 VALIDATED, C4-R1-A-final-0 OUTCOME_UNKNOWN(절전 중 스트림 끊김), B·C final 미호출'),
          ('v2-C4-002', '11/12 VALIDATED, C4-R1-C-final-0 OUTCOME_UNKNOWN(시간 제한, 절전 뒤 무응답)')]
CODES = ['가', '나', '다', '라', '마', '바']
STAGES = {'define': (0, '정의'), 'draft': (1, '독립 초안'), 'self_review': (2, '자기 검토'),
          'discussion': (3, '토론'), 'final': (4, '최종안'), 'free': (1, '자유 생성')}
LABEL = re.compile(r'(?<![A-Za-z0-9])(C[1-5]|F0)-R1(?![0-9])')
HEAD = re.compile(r'^(#{1,2})\s+(.+?)\s*$')

root = Path('research_control/runs')
out = Path('reading-prep')
if out.exists():
    raise SystemExit('reading-prep/ already exists; not overwriting (codes would change)')
codes = CODES[:]
secrets.SystemRandom().shuffle(codes)
team = dict(zip(RUNS, codes))  # condition -> code
now = datetime.now().strftime('%Y-%m-%d %H:%M')
key_rows, inputs, index = [], {}, {}

for cond, run in RUNS.items():
    code = team[cond]
    d = out / 'blind' / f'팀{code}'
    d.mkdir(parents=True)
    db = sqlite3.connect(f'file:{root / run / "ledger.sqlite"}?mode=ro', uri=True)
    for tid, state, opath, osha in db.execute('SELECT id, state, output_path, output_sha FROM task ORDER BY id'):
        assert state == 'VALIDATED', (run, tid, state)
        _, _, agent, stage = tid.split('-')[:4]
        src = root / run / opath
        raw = src.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == osha, (run, tid)
        text = raw.decode('utf-8')
        masked, n = LABEL.subn(f'팀{code}', text)
        num, name = STAGES[stage]
        fname = f'팀{code}-{agent}-{num}-{stage}.md'
        head = (f'<!-- 정독용 가림 사본 · AI 생성물(Claude Opus 5.5) · 원문 대비 바꾼 곳: 조건 표지 {n}곳 -->\n'
                f'# 팀{code} · 참가자 {agent} · {num} {name} ({stage})\n\n'
                f'> **AI 생성물.** 인용할 때는 \'AI 생성물\'로 표시한다. 본문은 원문 그대로이며, '
                f'기록 이름 속 조건 표지만 \'팀{code}\'로 바꿨다. AI가 든 공연·인물은 실재 확인 전에는 쓰지 않는다.\n\n---\n\n')
        (d / fname).write_text(head + masked, encoding='utf-8')
        offset = head.count('\n')
        heads = [(i + 1 + offset, m.group(1), m.group(2)) for i, line in enumerate(masked.splitlines())
                 if (m := HEAD.match(line))]
        index.setdefault(code, []).append((fname, agent, num, name, len(masked), heads))
        key_rows.append((code, cond, run, tid, fname, opath, osha, n))
        # union over all stages (the definition stage alone receives no material)
        man = json.loads((src.parent / 'input-manifest.json').read_text(encoding='utf-8'))
        inputs.setdefault(code, [])
        inputs[code] += [a['id'] for a in man['assets'] if a['id'] not in inputs[code]]
    db.close()

# per-team index: files, length, top-level headings (machine-extracted, # and ## only)
for code, files in index.items():
    files.sort(key=lambda f: (f[2], f[1]))
    lines = [f'# 팀{code} 파일 목록', '',
             '> AI 생성물의 가림 사본 목록. 제목은 본문에서 `#`·`##` 줄만 기계로 뽑은 것(요약 아님). 줄 번호는 가림 사본 파일 기준.', '',
             '| 파일 | 참가자 | 단계 | 글자 수 |', '|---|---|---|---:|']
    lines += [f'| [{f}]({f}) | {a} | {num} {name} | {n:,} |' for f, a, num, name, n, _ in files]
    for f, a, num, name, n, heads in files:
        lines += ['', f'## {f}', '']
        lines += [f'- {"  " * (len(h) - 1)}{t} (줄 {i})' for i, h, t in heads] or ['- (제목 줄 없음)']
    (out / 'blind' / f'팀{code}' / '00-목록.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')

# key (open only after first blinded reading)
k = out / 'KEY-첫정독후열기'
k.mkdir()
inv = {v: c for c, v in team.items()}
kl = [f'# 가림 열쇠 (첫 정독 뒤에 열기)', '', f'만든 때: {now} (Claude 세션, `tools/build_reading_prep.py`, 팀 코드는 무작위 배정)', '',
      '## 팀 코드 → 조건', '', '| 팀 코드 | 조건 | run | 받은 자료(입력 manifest) |', '|---|---|---|---|']
kl += [f'| 팀{c} | {inv[c]} | `{RUNS[inv[c]]}` | {", ".join(inputs[c])} |' for c in sorted(inv)]
kl += ['', '## 파일 대응표', '', '| 가림 사본 | 작업 id | 원문(run 기준 경로) | 원문 SHA256 | 바꾼 곳 |', '|---|---|---|---|---:|']
kl += [f'| 팀{c}/{f} | {t} | `{r}/{p}` | {s} | {n} |' for c, _, r, t, f, p, s, n in sorted(key_rows)]
kl += ['', '## 실패·불명 목록 (plan §7-1, 분석 대상 아님·지우지 않음)', '']
kl += [f'- `{r}`: {why}' for r, why in FAILED]
kl += ['- 분석 대상 66회 가운데 CLI 내부 재전송이 있었던 호출: `C3-R1-B-final-0` 1건(run-log). 끼워 넣은 user 턴: 없음.']
(k / 'key.md').write_text('\n'.join(kl) + '\n', encoding='utf-8')
(k / 'key.json').write_text(json.dumps({'created': now, 'team': {f'팀{v}': c for c, v in team.items()},
                                        'files': [dict(code=f'팀{c}', condition=cd, run=r, task=t, blind=f, source=p, sha256=s, substitutions=n)
                                                  for c, cd, r, t, f, p, s, n in sorted(key_rows)]},
                                       ensure_ascii=False, indent=1), encoding='utf-8')

# templates
t = out / 'tables'
t.mkdir()
items = ['공간(극장 형식·무대/객석 배치·치수)', '배우 수·겸역', '공연 장소·도시·관객', '상연 시간·막 구성',
         '대본(삭제·번역·재배열)', '시대·배경·세계 설정', '디자인(무대·조명·의상·소리)', '제작 여건(예산·기간·인력)',
         '연출 개념·정의', '기타']
fv = ['# 받은 사실 / AI가 고르거나 가정한 것 (plan §7-3)', '',
      '- 가림 상태에서 채운다. \'AI가 받은 사실로 적은 것\'은 AI가 본문에서 제공·주어진 것이라고 밝힌 내용이다. 실제 입력과의 대조는 첫 정독 뒤 열쇠의 \'받은 자료\' 열로 한다.',
      '- 항목은 Claude 세션이 plan §2·§4·§7에서 뽑아 정독 전에 넣은 제안이다(점검 중 깃발 걸린 문장 몇 줄은 봤음). 읽으며 항목을 바꾸면 그 기준은 날짜와 함께 `탐색-기준.md`에 적는다.',
      '- AI 생성물을 옮겨 적을 때는 \'AI 생성물\'로 표시하고 근거 위치(파일·줄)를 남긴다.']
for code in sorted(index):
    fv += ['', f'## 팀{code}', '', '| 항목 | AI가 받은 사실로 적은 것 | AI가 고르거나 가정한 것 | 근거 위치(파일·줄) | 메모 |', '|---|---|---|---|---|']
    fv += [f'| {i} |  |  |  |  |' for i in items]
(t / '받은사실-선택가정.md').write_text('\n'.join(fv) + '\n', encoding='utf-8')
ba = ['# 토론 전후 대응표 (plan §7-4)', '',
      '- 독립 초안·자기 검토(토론 전)와 최종안(토론 후)의 변화를 적는다. **토론의 효과로 주장하지 않는다**(같은 참가자가 단계마다 새 호출로 이전 기록을 다시 받는다).',
      '- \'정의\' 열은 정의 단계가 있는 팀만 쓴다. 자유 생성 팀은 단계가 없어 이 표를 쓰지 않는다.',
      '- 변화 칸: 유지 / 수정 / 추가 / 철회 가운데 하나와 짧은 메모. 결정 항목은 읽으며 정한다(정한 기준은 `탐색-기준.md`).']
for code in sorted(index):
    if all(f[3] == '자유 생성' for f in index[code]):
        continue
    ba += ['', f'## 팀{code}']
    for agent in 'ABC':
        ba += ['', f'### 참가자 {agent}', '', '| 결정 항목 | 정의 | 초안 | 자기 검토 | 토론 발언 | 최종안 | 변화 | 근거 위치 |', '|---|---|---|---|---|---|---|---|']
        ba += ['|  |  |  |  |  |  |  |  |'] * 5
(t / '토론전후-대응표.md').write_text('\n'.join(ba) + '\n', encoding='utf-8')
(t / '탐색-기준.md').write_text('\n'.join([
    '# 탐색 기준 기록 (plan §7-5)', '', '결과를 본 뒤 만든 기준은 여기에 날짜와 함께 적는다.', '',
    '| 날짜 | 기준 | 계기(무엇을 읽고) | 적용 범위 |', '|---|---|---|---|', '|  |  |  |  |']) + '\n', encoding='utf-8')
print(json.dumps({'teams': len(index), 'files': len(key_rows), 'substitutions': sum(r[7] for r in key_rows)}, ensure_ascii=False))
