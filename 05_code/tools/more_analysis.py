"""Two follow-up measures on the blinded copies, reported with condition names (after unsealing).

1. Definition carry-over (C1): share of each C1 participant's distinctive definition words that reappear in their later
   stages, against the same words' presence in C2 plans (C2 wrote no definition).
2. Cross-participant adoption: words only one participant used in their independent draft, and how often the other two
   participants of the same team use them at each later stage. Self-review is the baseline (peers' records not yet shown).
Descriptive only. Writes analysis/more/more-analysis.md and CSVs.
Usage (from Hamlet-study): python tools/more_analysis.py
"""
import csv, json, math, re, sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from text_mining import stems, MASK  # noqa: E402

OUT = Path('analysis/more')
t2c = json.loads(Path('reading-prep/KEY-첫정독후열기/key.json').read_text(encoding='utf-8'))['team']
c2t = {c: t for t, c in t2c.items()}
STAGES = ['define', 'draft', 'self_review', 'discussion', 'final']


def load():
    docs = {}
    for p in Path('reading-prep/blind').rglob('팀*-*.md'):
        m = re.match(r'(팀.)-([ABC])-\d-(\w+)\.md', p.name)
        body = p.read_text(encoding='utf-8').split('\n---\n\n', 1)[1]
        body = re.sub(r'팀[가-바](-[ABC])?(-(define|draft|self_review|discussion|final|free)-\d)?', ' ', body)
        docs[(t2c[m[1]], m[2], m[3])] = Counter(stems(MASK.sub(' ', body)))
    return docs


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    docs = load()
    N = len(docs); df = Counter(w for c in docs.values() for w in c)
    R = ['# 추가 분석: 정의의 이어짐, 참가자 사이 낱말 이동 (2026-11-17)', '',
         '> Claude 세션이 `tools/more_analysis.py`로 가림 사본을 계산했다. 결과 뒤에 만든 탐색 기준이고 해석이 아니다. 낱말은 조사만 떼는 간이 어간이며, 자료 낱말(도면·배우 수·도시)과 팀 코드는 가렸다.', '']

    # 1. definition carry-over
    R += ['## 1. C1 정의의 낱말이 뒤 단계에 다시 나오는 비율', '',
          '각 C1 참가자의 정의(define)에서 두 번 이상 쓰였고 66편 가운데 절반 미만에만 나오는 낱말을, TF-IDF 상위 30개까지 골랐다. 그 낱말이 같은 참가자의 뒤 단계에 나오는 비율을 셌다. 비교 기준은 같은 낱말이 C2(정의 단계 없음) 같은 단계 세 편에 나오는 평균 비율이다.', '',
          '| 참가자 | 정의 낱말 수 | 초안 | 자기 검토 | 토론 | 최종안 | C2 초안(기준) | C2 최종안(기준) |', '|---|---:|---:|---:|---:|---:|---:|---:|']
    carry_rows = []
    for a in 'ABC':
        d = docs[('C1', a, 'define')]
        cand = [(c * math.log(N / df[w]), w) for w, c in d.items() if c >= 2 and df[w] < N / 2]
        top = [w for _, w in sorted(cand, reverse=True)[:30]]
        share = lambda bag: sum(1 for w in top if bag[w]) / len(top) if top else float('nan')
        own = [share(docs[('C1', a, s)]) for s in STAGES[1:]]
        base = [np.mean([share(docs[('C2', b, s)]) for b in 'ABC']) for s in ('draft', 'final')]
        R.append(f'| C1-{a} | {len(top)} | ' + ' | '.join(f'{v:.2f}' for v in own + base) + ' |')
        carry_rows.append([a, ' '.join(top)] + [round(v, 3) for v in own + base])
    with open(OUT / 'definition-words.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['참가자', '정의 낱말(상위 30)', '초안', '자기 검토', '토론', '최종안', 'C2 초안', 'C2 최종안']); w.writerows(carry_rows)
    rate = lambda cond, st, word: np.mean([docs[(cond, a, st)][word] * 1000 / sum(docs[(cond, a, st)].values()) for a in 'ABC'])
    R += ['', "낱말 '정의'의 빈도(어간 1천 개당):", '', '| 조건 | 초안 | 자기 검토 | 토론 | 최종안 |', '|---|---:|---:|---:|---:|']
    for c in ['C1', 'C2', 'C3', 'C4', 'C5']:
        R.append(f'| {c} | ' + ' | '.join(f"{rate(c, s, '정의'):.2f}" for s in STAGES[1:]) + ' |')
    R += ['', '정의 낱말 목록은 `definition-words.csv`에 있다.', '']

    # 2. cross-participant adoption
    R += ['## 2. 한 참가자만 쓴 낱말이 다른 참가자에게 옮겨 가는 비율', '',
          '같은 팀에서 한 참가자의 초안에만 두 번 이상 나오고 다른 두 참가자의 초안에는 없는 낱말을 그 참가자의 \'고유 낱말\'로 보았다. 다른 두 참가자가 뒤 단계에서 그 낱말을 쓰는 비율을 셌다. 자기 검토 단계에서는 동료의 기록을 아직 받지 않으므로, 이 단계 값이 우연히 같은 낱말을 쓰는 기준선이다. 토론·최종안에서는 동료의 기록을 받는다. 오른 만큼을 토론의 효과라고 주장하지 않는다.', '',
          '| 조건 | 고유 낱말 수(세 참가자 합) | 자기 검토: 동료 낱말 | 자기 검토: 대조 낱말 | 토론: 동료 낱말 | 최종안: 동료 낱말 | 최종안: 대조 낱말 |', '|---|---:|---:|---:|---:|---:|---:|']
    conds = ['C1', 'C2', 'C3', 'C4', 'C5']
    uniq = {(c, a): [w for w, n in docs[(c, a, 'draft')].items() if n >= 2 and all(docs[(c, b, 'draft')][w] == 0 for b in 'ABC' if b != a)]
            for c in conds for a in 'ABC'}
    share = lambda words, bag: sum(1 for w in words if bag[w]) / len(words) if words else float('nan')
    adopt_rows = []
    for c in conds:
        vals = {s: [] for s in ('self_review', 'discussion', 'final')}
        for a in 'ABC':
            for b in [x for x in 'ABC' if x != a]:
                for s in vals:
                    v = share(uniq[(c, a)], docs[(c, b, s)]); vals[s].append(v)
                    adopt_rows.append([c, a, b, s, len(uniq[(c, a)]), round(v, 3)])
        # control words: unique to a participant of another condition AND absent from all three drafts of this team
        # (the same selection as the teammates' unique words, but never shown to this team)
        ctrl = [w for c2 in conds if c2 != c for a2 in 'ABC' for w in uniq[(c2, a2)] if all(docs[(c, b, 'draft')][w] == 0 for b in 'ABC')]
        ctrl = sorted(set(ctrl))
        cross = {s: float(np.mean([share(ctrl, docs[(c, b, s)]) for b in 'ABC'])) for s in ('self_review', 'final')}
        m = {s: float(np.mean(v)) for s, v in vals.items()}
        total = sum(len(uniq[(c, a)]) for a in 'ABC')
        R.append(f"| {c} | {total} | {m['self_review']:.3f} | {cross['self_review']:.3f} | {m['discussion']:.3f} | {m['final']:.3f} | {cross['final']:.3f} |")
    R += ['', "'동료 낱말'은 같은 팀 다른 참가자의 고유 낱말이고, 토론·최종안 단계에서는 그 참가자의 기록을 받는다. '대조 낱말'은 다른 조건 참가자의 고유 낱말 가운데 이 팀 세 초안에 모두 없는 것이라 이 팀은 본 적이 없다. 같은 단계에서 둘을 비교하면 문서 길이와 일반 어휘의 영향을 어느 정도 덜 수 있다."]
    with open(OUT / 'adoption.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['조건', '낱말 주인', '받는 참가자', '단계', '고유 낱말 수', '쓰는 비율']); w.writerows(adopt_rows)
    R += ['', '참가자 쌍별 값은 `adoption.csv`에 있다. F0은 단계가 없어 계산하지 않았다.']
    (OUT / 'more-analysis.md').write_text('\n'.join(R) + '\n', encoding='utf-8')
    print('written', OUT / 'more-analysis.md')


if __name__ == '__main__':
    main()
