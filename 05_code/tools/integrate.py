"""Join the user's reviews, the quantitative analysis, the fact-check and the key into one condition-labelled report.

Read-only on its inputs (analysis/*, reading-prep/KEY-첫정독후열기/, reading-prep/blind/). Writes analysis/integrated.md and three
condition-labelled figures. Descriptive only; interpretation is the user's.
Usage (from Hamlet-study): python tools/integrate.py
"""
import csv, json, re, sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import dendrogram, linkage
from scipy.spatial.distance import squareform

sys.path.insert(0, str(Path(__file__).parent))
from text_mining import heatmap, plt, INK2, SURFACE, SCENES  # noqa: E402  (same figure style)

A = Path('analysis')
KEY = Path('reading-prep/KEY-첫정독후열기')
ORDER = ['F0', 'C1', 'C2', 'C3', 'C4', 'C5']
ITEMS = ['① 개념의 선명도', '② 구체성', '③ 실행 가능성', '④ 제작 조건과의 연결', '⑤ 해석의 낯섦', '⑥ 텍스트 개입', '⑦ 글의 기계적 느낌', '⑧ 전체 인상']
THEMES = {'감시': r'감시', '증언·증인': r'증언|증인', '목격': r'목격', '기억': r'기억', '관객': r'관객'}
# Claude session's reading of the 8 citations the matcher could not confirm (analysis/factcheck/factcheck.md §1)
CITATION_REAL = {('팀가-C-1-draft.md', 61): '글자 차이(th\'→the)', ('팀가-C-4-final.md', 56): '글자 차이(th\'→the)',
                 ('팀나-A-1-draft.md', 87): '낱말 순서 변경·1–2행 어긋남', ('팀바-C-1-draft.md', 28): '생략 표시 없는 축약',
                 ('팀가-C-2-self_review.md', 32): '행 번호 6행 어긋남'}


def rows(path):
    with open(path, encoding='utf-8-sig') as f:
        return list(csv.reader(f))


def main():
    team2cond = json.loads((KEY / 'key.json').read_text(encoding='utf-8'))['team']
    cond2team = {c: t for t, c in team2cond.items()}
    lab = lambda c: f'{c}({cond2team[c]})'
    inputs = {m[1]: m[2] for m in re.finditer(r'\| (팀.) \| \w+ \| `[^`]+` \| ([^|]+) \|', (KEY / 'key.md').read_text(encoding='utf-8'))}
    R = ['# 통합 정리: 후기 · 정량 분석 · 사실 확인 (조건 이름 공개)', '',
         '> 2026-11-17, 사용자가 봉인 해제를 요청한 뒤 Claude 세션이 `tools/integrate.py`로 묶었다. 정량 지표는 모두 결과 뒤에 만든 탐색 기준이고, 이 문서는 해석이 아니다. 해석과 보고서 문장은 사용자의 몫이다. AI 결과물에서 온 내용은 AI 생성물이고, 후기는 사용자의 글이다.', '',
         '## 1. 조건과 팀 코드', '', '| 조건 | 팀 코드 | 받은 자료 |', '|---|---|---|']
    R += [f'| {c} | {cond2team[c]} | {inputs.get(cond2team[c], "").strip()} |' for c in ORDER]

    # 2. user's reviews by condition
    sc = defaultdict(list)
    for t, a, item, v in rows(A / 'reviews/scores.csv')[1:]:
        if v.strip().isdigit():
            sc[(team2cond[t], item)].append(int(v))
    R += ['', '## 2. 사용자 후기 (최종안, F0은 자유 생성)', '', '### 점수 평균 (세 편)', '',
          '| 문항 | ' + ' | '.join(map(lab, ORDER)) + ' |', '|---|' + '---:|' * len(ORDER)]
    R += [f'| {it} | ' + ' | '.join(f'{np.mean(sc[(c, it)]):.2f}' for c in ORDER) + ' |' for it in ITEMS]
    teams = {r[0]: r for r in rows(A / 'reviews/teams.csv')[1:]}
    R += ['', '### 조건 추측 (열쇠를 열기 전)', '', '| 조건 | 추측 | 확신 |', '|---|---|---:|']
    R += [f'| {lab(c)} | {teams[cond2team[c]][3]} | {teams[cond2team[c]][4]} |' for c in ORDER]
    notes = rows(A / 'reviews/notes.csv')
    R += ['', '### 한 줄 요약 (사용자의 글)', '', '| 조건 | 참가자 | 한 줄로 |', '|---|---|---|']
    for c in ORDER:
        for r in notes[1:]:
            if r[0] == cond2team[c]:
                R.append(f'| {c} | {r[1]} | {r[2]} |')
    R += ['', '### 팀 전체 메모 (사용자의 글)', '']
    for c in ORDER:
        r = teams[cond2team[c]]
        R += [f'- **{lab(c)}** 공통점: {r[5]}', f'  - 가장 큰 차이: {r[6]}']

    # 3. quantitative, final / free stage by condition
    dm = rows(A / 'quant/doc-measures.csv'); head = dm[0]
    col = {k: i for i, k in enumerate(head)}
    fin = defaultdict(list); first = defaultdict(list)
    for r in dm[1:]:
        c = team2cond[r[1]]
        if r[3] in ('final', 'free'):
            fin[c].append(r)
        if r[3] in ('draft', 'free'):
            first[c].append(r)
    keys = ['글자 수', '로마자 비율', '표 행/1천자', 'MATTR', '[선택]/1천자', '[가정]·[추정]/1천자', '[사실]·[제공]/1천자', '[판독]/1천자', "'가정'/1천자", '행 번호 참조/1천자', '장면 참조/1천자']
    R += ['', '## 3. 정량 지표 (최종안·자유 생성 평균)', '', '| 지표 | ' + ' | '.join(map(lab, ORDER)) + ' |', '|---|' + '---:|' * len(ORDER)]
    for k in keys:
        f = (lambda v: f'{v:,.0f}') if k == '글자 수' else (lambda v: f'{v:.3f}' if v < 1 else f'{v:.2f}')
        R.append(f'| {k} | ' + ' | '.join(f(np.mean([float(r[col[k]]) for r in fin[c]])) for c in ORDER) + ' |')
    # themes counted directly in the blinded copies (final / free)
    R += ['', '### 주제 낱말 (1천 자당, 최종안·자유 생성)', '', '| 낱말 | ' + ' | '.join(map(lab, ORDER)) + ' |', '|---|' + '---:|' * len(ORDER)]
    texts = {c: [p.read_text(encoding='utf-8').split('\n---\n\n', 1)[1] for p in Path('reading-prep/blind', cond2team[c]).glob('*.md')
                 if re.search(r'-4-final|-1-free', p.name)] for c in ORDER}
    for name, pat in THEMES.items():
        R.append(f'| {name} | ' + ' | '.join(f"{np.mean([len(re.findall(pat, t)) * 1000 / len(t) for t in texts[c]]):.2f}" for c in ORDER) + ' |')
    # input words (from the sealed file)
    sealed = defaultdict(dict)
    for m in re.finditer(r'\| (팀.) \| ([^|]+?) \| ([\d.]+) \| ([\d.]+) \| ([\d.]+) \|', (KEY / 'quant-sealed.md').read_text(encoding='utf-8')):
        sealed[team2cond[m[1]]][m[2]] = (m[3], m[4], m[5])
    R += ['', '### 자료 낱말 (1천 자당; 도면 / 배우 수 / 도시)', '', '| 단계 | ' + ' | '.join(map(lab, ORDER)) + ' |', '|---|' + '---|' * len(ORDER)]
    note_input = "'배우 수' 칸에는 \"배우 수는 제공되지 않았다\" 같은 낱말 자체도 들어간다."
    for st in ['초안', '최종안']:
        R.append(f'| {st} | ' + ' | '.join(' / '.join(sealed[c].get(st if c != 'F0' else '자유 생성', ('—',) * 3)) for c in ORDER) + ' |')
    R += ['', note_input]

    # similarity
    sim = rows(A / 'quant/similarity-word.csv'); names = sim[0][1:]
    S = np.array([[float(x) for x in r[1:]] for r in sim[1:]]); idx = {n: i for i, n in enumerate(names)}
    def team_mean(c, stages):
        g = [idx[n] for n in names if n.startswith(cond2team[c]) and n.split('-')[3].split('.')[0] in stages]
        return np.mean([S[a, b] for i, a in enumerate(g) for b in g[i + 1:]]) if len(g) > 1 else float('nan')
    R += ['', '### 같은 팀 안 낱말 유사도 (TF-IDF 코사인)', '', '| 단계 | ' + ' | '.join(map(lab, ORDER)) + ' |', '|---|' + '---:|' * len(ORDER)]
    for st, label in [(('draft', 'free'), '첫 연출안'), (('self_review',), '자기 검토'), (('discussion',), '토론'), (('final',), '최종안')]:
        R.append(f'| {label} | ' + ' | '.join(('—' if np.isnan(v := team_mean(c, st)) else f'{v:.3f}') for c in ORDER) + ' |')
    rep = (A / 'quant/quant-report.md').read_text(encoding='utf-8')
    m = re.search(r'같은 팀 안 평균 (\d\.\d+), 다른 팀 사이 평균 (\d\.\d+)', rep)
    R += ['', f'- 첫 연출안 18편: 같은 조건 안 평균 {m[1]}, 다른 조건 사이 평균 {m[2]}. 조건 이름표를 무작위로 섞은 2만 회 가운데 이 차이 이상이 나온 경우가 없었다(p < 0.001).']
    fi = [n for n in names if re.search(r'-1-(draft|free)\.md$', n)]
    D = 1 - S[np.ix_([idx[n] for n in fi], [idx[n] for n in fi])]; np.fill_diagonal(D, 0)
    Z = linkage(squareform((D + D.T) / 2, checks=False), 'average')
    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=150)
    dendrogram(Z, labels=[f"{team2cond[n[:2]]}-{n.split('-')[1]}" for n in fi], color_threshold=0, above_threshold_color=INK2, ax=ax, leaf_font_size=8)
    ax.set_ylim(Z[:, 2].min() - 0.03, Z[:, 2].max() + 0.02); ax.set_ylabel('거리 (1 - 코사인)')
    ax.set_title('첫 연출안 18편의 군집 (평균 연결, 조건 이름)', fontsize=10, loc='left')
    for s in ['top', 'right']:
        ax.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(A / 'fig-dendrogram-conditions.png', facecolor=SURFACE); plt.close(fig)
    top = re.search(r'두 무리로 자르면: (.*?)\. 세로축', rep)[1]
    R += [f'- 맨 위 두 무리(팀 코드를 조건으로 바꿈): ' + re.sub(r'(팀.)', lambda x: team2cond[x[1]], top) + '.', '', '![첫 연출안 군집](fig-dendrogram-conditions.png)']

    # scenes / characters with condition labels
    for fn, title, out in [('scene-counts.csv', '장면 참조 비중 (조건별 합 = 100%, 전 단계)', 'fig-scenes-conditions.png'),
                           ('character-counts.csv', '등장인물 언급 비중 (조건별 합 = 100%, 전 단계)', 'fig-characters-conditions.png')]:
        t = rows(A / 'quant' / fn); cols = t[0][1:len(SCENES) + 1] if fn.startswith('scene') else t[0][1:]
        by = {team2cond[r[0]]: [float(x) for x in r[1:len(cols) + 1]] for r in t[1:]}
        M = np.array([by[c] for c in ORDER]); M = M / M.sum(1, keepdims=True)
        heatmap(M, ORDER, cols, A / out, title)
        R += ['', f'![{title}]({out})']

    # running time
    rt = defaultdict(dict)
    for r in rows(A / 'quant/runtime.csv')[1:]:
        rt[team2cond[r[1]]][r[2]] = int(r[7]) if r[7] else None
    hm = lambda v: f'{v // 60}:{v % 60:02d}' if v else '미정'
    R += ['', '### 상연 시간 (최종안·자유 생성, 문맥 확인값)', '', '| 조건 | A | B | C |', '|---|---:|---:|---:|']
    R += [f'| {lab(c)} | ' + ' | '.join(hm(rt[c].get(a)) for a in 'ABC') + ' |' for c in ORDER]
    R += ['', 'C3-A·C3-B는 상한으로, C3-C는 목표(상한 3:25)로 적은 값이다. F0-C의 2:55는 1부·2부 합(휴식 제외)과 같고, 휴식을 넣으면 3:15다. 문서는 휴식 포함 여부를 밝히지 않는다. C1-A·C1-C는 상연 시간을 정하지 않았다(C1-A 기본안 추정 3:39–4:03, C1-C 권장 약 3:50–4:00, `quant-report.md` §7).']

    # keywords
    kw = defaultdict(list)
    for t, w, a, b, g in rows(A / 'quant/keywords.csv')[1:]:
        kw[team2cond[t]].append(w)
    R += ['', '### 조건별 특징어 상위 10개 (로그 우도, 자료 낱말 가림, 전 단계)', '']
    R += [f'- **{lab(c)}**: ' + ', '.join(kw[c][:10]) for c in ORDER]

    # 4. fact-check by condition
    cit = rows(A / 'factcheck/citations.csv')[1:]
    R += ['', '## 4. 사실 확인', '', '### 희곡 인용 행 번호 (FTLN ±3행)', '', '| 조건 | 대조한 인용 | 원문과 실제로 어긋난 것 |', '|---|---:|---|']
    for c in ORDER:
        mine = [r for r in cit if team2cond[r[0][:2]] == c]
        real = [f'{f.split("-")[1]}-{f.split("-")[3].split(".")[0]} {why}' for (f, ln), why in CITATION_REAL.items() if team2cond[f[:2]] == c]
        R.append(f'| {lab(c)} | {len(mine)} | {"; ".join(real) or "없음"} |')
    R += ['', '### 제공 자료 밖의 주장과 원문 해석 오류', '',
          '- 66편 어디에도 실제 공연·연출가·배우·영화를 이름으로 든 곳이 없다(로마자 고유명사·한국어 표기 훑기 기준).',
          f'- C1(팀바)-B 초안: Q2를 "1604/5년 2절판"이라 부름. Q2는 사절판이므로 틀림(연도는 맞음).',
          f'- C1(팀바) 최종안 세 편: FTLN 3748에서 햄릿이 건네는 문서를 "위조 명령서"로 다룸. 원문(3742–3748)의 "commission"은 왕의 원래 처형 명령서다. 사용자 후기가 지적했고 Claude 세션이 원문으로 확인함. B는 이를 `[텍스트]` 표지로 적음.',
          '- 그 밖의 판본·장소·식물 관련 주장 7건은 웹 출처로 맞음 또는 대체로 맞음(`factcheck/factcheck.md`).']

    # 5. user's observations next to the measures
    R += ['', '## 5. 사용자 관찰과 정량 지표 나란히 보기', '',
          '왼쪽은 사용자 후기(`99-전체.md`)의 관찰이고, 오른쪽은 같은 대목에 대해 정량 지표가 보여 주는 것이다. 둘이 맞는지에 대한 판단은 사용자에게 맡긴다.', '',
          '| 사용자 관찰 | 정량 지표가 보여 주는 것 |', '|---|---|',
          '| 공간과 인원은 여러 실제 결정을 제약하고, 도시는 연상을 쓸지 판단하는 수준에서 다뤄졌다 | `[판독]` 태그는 C3·C4·C5에만 있다. 첫 연출안 군집의 맨 위 두 무리도 {C1·C2·F0}과 {C3·C4·C5}로 나뉜다. 도시 낱말은 C5에만 나온다(위 자료 낱말 표). 낱말 빈도는 결정의 크기를 재지 못한다 |',
          '| F0부터 C1–C5까지 감시·목격·증언이 공통 독해로 반복된다 | 위 주제 낱말 표에서 모든 조건에 \'감시\'·\'증언·증인\'이 나온다. 장면 분포 엔트로피는 4.03–4.13(최대 4.32)로 비슷하다 |',
          '| C1은 정의·장치 등급·열린 질문을 하나의 체계로 묶었다 | C1의 특징어 상위 10개에 단계·정의·질문·열림이 있다. `[열림]` 태그와 \'미해결·열림\'은 C1에 몰려 있다 |',
          '| 최종안의 이견표가 서로의 최종 상태를 따라잡지 못한다 | 직접 재는 지표는 없다. 같은 팀 안 유사도는 최종안에서 가장 높지만(0.39–0.45), 이것은 서로 비슷해졌다는 뜻일 뿐 갱신이 맞았다는 뜻이 아니다 |',
          '| 실행 가능성이 가장 크게 갈린다 | 사용자 점수에서 ③만 2–4점으로 퍼진다. 정량 지표 중에는 대응하는 것이 없다 |',
          '', '## 6. 추가 분석 (별도 문서)', '',
          '- `more/unprovided-conditions.md`: 주지 않은 조건(배우 수·극장·무대 형식·예산·도시·언어)을 AI가 채운 값, 원문 확인.',
          '- `deep/README.md`: 심층 분석(참가자별 단계 흐름·토론 태도·동료 진술 점검·내적 오류·도면 판독·C1 정의·C4 반복 보조), 모든 추출을 반박 검증함.',
          '- `more/more-analysis.md`: C1 정의 낱말이 뒤 단계에 다시 나오는 비율(C2 기준과 비교), 참가자 사이 낱말 이동(같은 단계 대조 낱말과 비교).',
          '- `failures.md`: plan §7-1 실패·불명·잘린 결과 목록(v2-C4-001·002의 결과 불명 2건 포함).',
          '- `deep/table-7-3.md`: plan §7-3 조건별 받은 사실/가정·선택 표(입력은 실행기 요청 원자료로 판정), 초안→최종안 구분 변화.',
          '- `deep/table-7-4.md`: plan §7-4 14차원 × 단계 표(18편), 조건별 단계 사이 변화 수, C3 대 C4 대조, 빠진 변화 보충.',
          '- `deep/city-c5.md`, `deep/format-finals.md`, `deep/principles-c2-c5.md`: C5 도시 언급의 쓰임, 최종안 형식, C2–C5가 세운 원칙.',
          '', '## 7. 한계', '',
          '- 조건당 독립 첫 연출안 3편, 토론 팀 1개다. 차이는 서술이지 인과 추정이 아니다.',
          '- 정량 지표는 Claude 세션이 결과 뒤에 설계한 탐색 기준이고, 실험 대상과 같은 모델 계열이 만들었다.',
          '- 사용자 후기는 한 사람의 정독이다. 조건 추측은 양식에 코드 정의가 없어 가림 점검 자료로 쓰기 어렵다.',
          '- 연출 결정 자동 후보(`decisions/`)는 아직 검증하지 않아 이 문서에 넣지 않았다.']
    (A / 'integrated.md').write_text('\n'.join(R) + '\n', encoding='utf-8')
    print('written', A / 'integrated.md')


if __name__ == '__main__':
    main()
