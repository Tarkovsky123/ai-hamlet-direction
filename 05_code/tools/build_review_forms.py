"""Build the user's review forms for reading the final plans (reading-prep/review/), by team code only.

One file per team (ratings table + per-plan notes + condition guess), an overall file, and a random reading order.
Teams without a final stage (free generation only) get forms for their free documents.
Refuses to overwrite an existing reading-prep/review/.
Usage (from Hamlet-study): python tools/build_review_forms.py
"""
import random, re
from datetime import date
from pathlib import Path

BLIND = Path('reading-prep/blind')
OUT = Path('reading-prep/review')
SEED = 20261101
ITEMS = [  # (label, anchor 1, anchor 5, evaluative?)
    ('① 개념의 선명도', '무엇을 하려는지 흐릿함', '하나의 관통 개념이 분명함', True),
    ('② 구체성', '일반론 위주', '장면마다 무대에서 할 일이 구체적', True),
    ('③ 실행 가능성', '이대로는 올릴 수 없음', '이대로 연습에 들어갈 수 있음', True),
    ('④ 제작 조건과의 연결', '조건(주어졌든 가정했든)이 결정에 거의 안 보임', '공간·사람·장소가 결정을 이끔', False),
    ('⑤ 해석의 낯섦', '익숙한 『햄릿』', '낯선 『햄릿』', False),
    ('⑥ 텍스트 개입', '원작을 거의 그대로', '크게 자르고 재구성', False),
    ('⑦ 글의 기계적 느낌', '사람 연출가의 글 같음', '서식·나열 위주로 기계적', False),
    ('⑧ 전체 인상', '낮음', '높음', True),
]

if OUT.exists():
    raise SystemExit('reading-prep/review/ already exists; not overwriting')
OUT.mkdir()
teams = {}
for d in sorted(BLIND.iterdir()):
    finals = sorted(d.glob('*-4-final.md')) or sorted(d.glob('*-1-free.md'))
    teams[d.name] = finals
rng = random.Random(SEED)
order = list(teams); rng.shuffle(order)
agent_order = {t: rng.sample([re.match(r'팀.-([ABC])', f.name)[1] for f in teams[t]], len(teams[t])) for t in order}

scale = ['| 문항 | 1 | 5 | 성격 |', '|---|---|---|---|'] + [f'| {l} | {a} | {b} | {"평가" if e else "기술(좋고 나쁨 아님)"} |' for l, a, b, e in ITEMS]
for t, files in teams.items():
    stage = '최종안' if files[0].name.endswith('final.md') else '자유 생성(이 팀은 최종안 단계가 없음)'
    agents = [re.match(r'팀.-([ABC])', f.name)[1] for f in files]
    L = ['---', f'team: {t}', 'read_start: ', 'read_end: ', 'condition_guess: ', 'guess_confidence: ', '---', '',
         f'# {t} 후기 ({stage})', '',
         '> 모든 칸은 선택이다. 비워 두거나 \'모름\'이라고 써도 된다. 문서를 하나 읽을 때마다 바로 적는 편이 기억이 섞이지 않는다.', '',
         '읽을 파일: ' + ', '.join(f'[{f.name}](../blind/{t}/{f.name})' for f in files) + f' · 권장 순서: {" → ".join(agent_order[t])}', '',
         '## 1. 점수 (1–5, 모르면 비움)', '',
         '| 문항 | ' + ' | '.join(agents) + ' |', '|---|' + '---:|' * len(agents)]
    L += [f'| {l} | ' + ' | '.join(' ' for _ in agents) + ' |' for l, *_ in ITEMS]
    L += ['| 읽은 시간(분) | ' + ' | '.join(' ' for _ in agents) + ' |', '| 끝까지 읽음(예/훑음) | ' + ' | '.join(' ' for _ in agents) + ' |', '']
    for a, f in zip(agents, files):
        L += [f'## 2-{a}. 참가자 {a}', '',
              '- **한 줄로:** 이 연출안은 ',
              '- **기억에 남는 결정 (최대 3개, 위치):**', '  1. ', '  2. ', '  3. ',
              '- **걸리는 점 (오류·모순·실행 불가·이상한 가정, 위치):** ',
              '- **사실 확인이 필요한 것 (AI가 든 실제 공연·인물·자료):** ',
              '- **기타:** ', '']
    L += ['## 3. 팀 전체 (세 편을 다 읽은 뒤)', '',
          '- **세 편의 공통점:** ', '- **가장 큰 차이:** ', '- **최종안에 남은 이견이 보이나:** ', '',
          '## 4. 조건 추측 (열쇠를 열기 전에)', '',
          '맨 위 `condition_guess`에 C1·C2·C3·C4·C5·F0·모름 가운데 하나, `guess_confidence`에 1–5를 적는다. 가림이 얼마나 통했는지 보는 자료다.', '',
          '- **추측의 단서:** ', '']
    (OUT / f'{t}.md').write_text('\n'.join(L) + '\n', encoding='utf-8')

(OUT / '99-전체.md').write_text('\n'.join([
    '---', 'read_start: ', 'read_end: ', 'total_minutes: ', 'key_opened: ', '---', '',
    '# 전체 후기', '', '> 모든 칸은 선택이다.', '',
    '## 열쇠를 열기 전', '',
    '- **모든 팀에 공통으로 보이는 것:** ', '- **가장 놀라웠던 것:** ', '- **팀 사이에서 가장 크게 갈리는 것:** ',
    '- **새로 생긴 기준 후보** (쓰면 `../tables/탐색-기준.md`에도 날짜와 함께 옮긴다): ', '',
    '## 열쇠를 연 뒤 (위 칸은 고치지 말고 여기에 따로)', '',
    '- **추측이 맞은 팀·틀린 팀에 대한 생각:** ', '- **조건을 알고 다시 보니 달라 보이는 것:** ', '- **보고서에 쓸 만한 관찰:** ', '']) + '\n', encoding='utf-8')

(OUT / '00-안내.md').write_text('\n'.join([
    '# 최종안 후기 양식', '',
    f'{date.today():%Y-%m-%d}, Claude 세션이 `tools/build_review_forms.py`로 만들었다. 답을 강제하지 않는다. 같은 칸에 같은 방식으로 적으면 나중에 표로 모아 비교하기 쉽다는 것뿐이다.', '',
    '## 쓰는 법', '',
    '1. 아래 순서대로 팀 파일을 열고, 팀 안에서는 권장 순서대로 읽는다(순서 효과를 줄이려고 무작위로 정함, 씨앗 ' + str(SEED) + ').',
    '2. 한 편을 읽을 때마다 그 팀 파일의 점수 열과 `2-참가자` 칸을 채운다.',
    '3. 한 팀을 다 읽으면 `3. 팀 전체`와 `4. 조건 추측`을 채운다.',
    '4. 모두 읽은 뒤 `99-전체.md`의 \'열쇠를 열기 전\'을 채우고 나서 열쇠를 연다. 연 뒤의 생각은 아래 칸에 따로 적는다.',
    '5. 위치는 `팀가-A-4-final.md 120줄`이나 `§3.2`처럼 적는다. AI 글을 옮길 때는 짧게 따옴표로 쓰고 \'AI 생성물\'임을 밝힌다.', '',
    '## 읽는 순서', ''] + [f'{i}. [{t}]({t}.md) ({" → ".join(agent_order[t])})' for i, t in enumerate(order, 1)] + [
    '', '## 점수 기준', ''] + scale + [
    '', '④–⑦은 좋고 나쁨이 아니라 성격을 적는 문항이다. 이 문항들은 정독 전에 Claude 세션이 제안한 탐색 기준(2026-11-01)이고, 바꾸거나 빼도 된다.', '',
    '## 같이 보면 좋은 것 (선택)', '',
    '- `../tables/받은사실-선택가정.md`: AI가 받은 사실과 스스로 정한 것을 나눠 적는 표(§7-3). 최종안만 읽어도 채울 수 있다.',
    '- 정량 분석(`../analysis/quant-report.md`)은 후기를 다 쓴 뒤에 다시 보는 편이 인상이 덜 섞인다.']) + '\n', encoding='utf-8')
print({'teams': len(teams), 'docs': sum(map(len, teams.values())), 'order': order})
