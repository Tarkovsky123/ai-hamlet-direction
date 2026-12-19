"""Sealed quantitative text mining of the 66 blinded copies (reading-prep/blind), by team code only.

All measures are exploratory (탐색 기준, 2026-11-01), designed after the runs and before the user's reading.
Words that name the manipulated inputs (drawing, cast count, city) are masked for lexical and similarity
measures; their own counts go to the sealed file in the key folder.
Outputs: analysis/quant/ (report, CSV, PNG) and reading-prep/KEY-첫정독후열기/quant-sealed.md.
Usage (from Hamlet-study): python tools/text_mining.py
"""
import csv, math, random, re
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.cluster.hierarchy import dendrogram, fcluster, linkage
from scipy.spatial.distance import squareform
from scipy.stats import kruskal, pearsonr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

BLIND = Path('reading-prep/blind')
OUT = Path('analysis/quant')
SEALED = Path('reading-prep/KEY-첫정독후열기/quant-sealed.md')
STAGE_ORDER = ['define', 'free', 'draft', 'self_review', 'discussion', 'final']
STAGE_KO = {'define': '정의', 'free': '자유 생성', 'draft': '초안', 'self_review': '자기 검토', 'discussion': '토론', 'final': '최종안'}
SCENES = ['1.1', '1.2', '1.3', '1.4', '1.5', '2.1', '2.2', '3.1', '3.2', '3.3', '3.4',
          '4.1', '4.2', '4.3', '4.4', '4.5', '4.6', '4.7', '5.1', '5.2']
CHARS = {'햄릿': r'햄릿', '클로디어스': r'클로디어스', '거트루드': r'거트루드', '오필리아': r'오필리아|오필리어',
         '폴로니어스': r'폴로니어스', '레어티스': r'레어티스|레어티즈', '호레이쇼': r'호레이쇼', '유령·선왕': r'유령|망령|선왕',
         '포틴브라스': r'포틴브라스', '로젠크란츠·길든스턴': r'로[젠즌]크[란랜]츠|길[든덴던]스턴', '오스릭': r'오스릭',
         '파수꾼': r'마셀러스|바나도|버나도|프랜시스코', '레이날도': r'레이[날널]도', '사절': r'볼티먼드|코닐리어스'}
# spelling variants of one name: (shown variant, pattern, other variants pattern)
VARIANTS = [('오필리어', r'오필리어', r'오필리아'), ('레어티즈', r'레어티즈', r'레어티스'),
            ('길든스턴', r'길든스턴', r'길[덴던]스턴'), ('로젠크란츠', r'로젠크란츠', r'로[젠즌]크랜츠')]
TITLE = re.compile(r'[《『「〈<]햄릿[》』」〉>]')
INPUT_WORDS = {'도면': r'도면|평면도|회로도|회로|축척', '배우 수': r'10\s?명|열 명|10\s?인|배우 수', '도시': r'서울특별시|서초구|서초동|서초|서울|강남'}
MASK = re.compile('|'.join(INPUT_WORDS.values()))
JOSA = sorted('에서는 에서도 으로는 으로서 으로써 에게서 까지는 부터는 이라는 이라고 이라면 라는 라고 에서 에게 으로 까지 부터 처럼 보다 마다 이나 라도 이며 이고 와는 과는 에는 에도 은 는 이 가 을 를 의 에 로 와 과 도 만'.split(), key=len, reverse=True)
TAGS = {'[선택]': r'\[선택\]', '[가정]·[추정]': r'\[(가정|추정)\]', '[사실]·[제공]': r'\[(사실|제공)\]',
        '[판독]': r'\[판독\]', '[일반지식]': r'\[일반지식\]', '[열림]': r'\[열림( 유지)?\]'}
WORDS = {'가정': r'가정', '선택': r'선택', '미해결·열림': r'미해결|열린 문제|열림',
         '확인 불가류': r'확인 불가|알 수 없|판단할 수 없|판정할 수 없|단정할 수 없|판별할 수 없'}
RAMP = ['#cde2fb', '#9ec5f4', '#6da7ec', '#3987e5', '#256abf', '#184f95', '#0d366b']
SURFACE, INK, INK2 = '#fcfcfb', '#0b0b0b', '#52514e'
plt.rcParams.update({'font.family': 'Malgun Gothic', 'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE,
                     'text.color': INK, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.unicode_minus': False})


def load():
    docs = []
    for p in sorted(BLIND.rglob('팀*-*.md')):
        m = re.match(r'(팀.)-([ABC])-(\d)-(\w+)\.md', p.name)
        body = p.read_text(encoding='utf-8').split('\n---\n\n', 1)[1]
        # drop record names that carry the team code (e.g. '팀가-A-draft-0')
        clean = re.sub(r'팀[가-바](-[ABC])?(-(define|draft|self_review|discussion|final|free)-\d)?', ' ', body)
        docs.append(dict(file=p.name, team=m[1], agent=m[2], stage=m[4], raw=clean, masked=MASK.sub(' ', clean)))
    return docs


def stems(text):
    out = []
    for w in re.findall(r'[가-힣]+|[A-Za-z]+', text):
        if w.isascii():
            if len(w) >= 3:
                out.append(w.lower())
            continue
        for j in JOSA:
            if w.endswith(j) and len(w) - len(j) >= 2:
                w = w[:-len(j)]
                break
        if len(w) >= 2:
            out.append(w)
    return out


def mattr(tokens, window=300):
    if len(tokens) <= window:
        return len(set(tokens)) / max(len(tokens), 1)
    c = Counter(tokens[:window]); vals = [len(c)]
    for i in range(window, len(tokens)):
        c[tokens[i]] += 1; old = tokens[i - window]; c[old] -= 1
        if c[old] == 0:
            del c[old]
        vals.append(len(c))
    return float(np.mean(vals)) / window


def measures(d):
    t = d['raw']; n = len(t); k = 1000 / n
    lines = t.splitlines()
    prose = ' '.join(l for l in lines if l.strip() and not l.lstrip().startswith(('#', '|')))
    sents = [s for s in re.split(r'(?<=[.!?])\s+', prose) if len(s.strip()) > 3]
    hang = len(re.findall(r'[가-힣]', t)); lat = len(re.findall(r'[A-Za-z]', t))
    refs = sum(1 for a, b in re.findall(r'(?<!\d)(\d{4})\s?[–~-]\s?(\d{4})(?!\d)', t) if 1 <= int(a) <= int(b) <= 3910)
    refs += len(re.findall(r'FTLN\s?\d{4}', t))
    sc = Counter(f'{a}.{b}' for a, b in re.findall(r'(?<![\d.#])([1-5])\.([1-7])(?![\d.%])(?!\s?(?:m|미터|배|초|cm|㎡|평))', t))
    d['scenes'] = {s: sc.get(s, 0) for s in SCENES}
    d['scene_invalid'] = sum(v for s, v in sc.items() if s not in SCENES)
    d['chars'] = {c: len(re.findall(p, t)) - (len(TITLE.findall(t)) if c == '햄릿' else 0) for c, p in CHARS.items()}
    d['variants'] = {name: (len(re.findall(a, t)), len(re.findall(b, t))) for name, a, b in VARIANTS}
    d['tokens'] = stems(d['masked'])
    row = {'글자 수': n, '로마자 비율': lat / max(hang + lat, 1), '제목/1천자': sum(l.lstrip().startswith('#') for l in lines) * k,
           '목록 항목/1천자': sum(bool(re.match(r'\s*([-*+]|\d+[.)])\s', l)) for l in lines) * k,
           '표 행/1천자': sum(l.lstrip().startswith('|') and not re.match(r'\s*\|[\s:|-]+\|\s*$', l) for l in lines) * k,
           '평균 문장 길이': float(np.mean([len(s) for s in sents])) if sents else float('nan'),
           '행 번호 참조/1천자': refs * k, '장면 참조/1천자': sum(d['scenes'].values()) * k, 'MATTR': mattr(d['tokens'])}
    row.update({f'{name}/1천자': len(re.findall(p, t)) * k for name, p in TAGS.items()})
    row.update({f"'{name}'/1천자": len(re.findall(p, t)) * k for name, p in WORDS.items()})
    d['m'] = row
    d['sealed'] = {name: len(re.findall(p, t)) * k for name, p in INPUT_WORDS.items()}


def tfidf(rows):
    vocab = {}
    for r in rows:
        for w in r:
            vocab.setdefault(w, len(vocab))
    X = np.zeros((len(rows), len(vocab)), dtype=np.float64)
    for i, r in enumerate(rows):
        for w, c in Counter(r).items():
            X[i, vocab[w]] = 1 + math.log(c)
    df = (X > 0).sum(0); X *= np.log((1 + len(rows)) / (1 + df)) + 1
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    return X @ X.T


def char3(text):
    s = re.sub(r'[^가-힣A-Za-z]+', ' ', text)
    return [s[i:i + 3] for i in range(len(s) - 2) if ' ' not in s[i:i + 3]]


def g2(a, b, c, d):
    e1 = c * (a + b) / (c + d); e2 = d * (a + b) / (c + d)
    return 2 * ((a * math.log(a / e1) if a else 0) + (b * math.log(b / e2) if b else 0))


def heatmap(mat, rows, cols, path, title, fmt='{:.0%}'):
    fig, ax = plt.subplots(figsize=(0.62 * len(cols) + 1.6, 0.5 * len(rows) + 1.4), dpi=150)
    cmap = LinearSegmentedColormap.from_list('seq', RAMP)
    ax.pcolormesh(mat, cmap=cmap, vmin=0, vmax=mat.max(), edgecolors=SURFACE, linewidth=2)
    for i in range(len(rows)):
        for j in range(len(cols)):
            v = mat[i, j]
            ax.text(j + .5, i + .5, fmt.format(v), ha='center', va='center', fontsize=7,
                    color=INK if v < 0.5 * mat.max() else SURFACE)
    ax.set_xticks(np.arange(len(cols)) + .5, cols, fontsize=8, rotation=90 if max(map(len, cols)) > 4 else 0)
    ax.set_yticks(np.arange(len(rows)) + .5, rows, fontsize=9)
    ax.invert_yaxis(); ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title(title, fontsize=10, loc='left', color=INK)
    fig.tight_layout(); fig.savefig(path, facecolor=SURFACE); plt.close(fig)


def write_csv(path, header, rows):
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


def fmt(v):
    return f'{v:.3f}' if isinstance(v, float) and abs(v) < 10 else (f'{v:,.0f}' if isinstance(v, (int, float)) else str(v))


def main():
    OUT.mkdir(exist_ok=True)
    docs = load()
    for d in docs:
        measures(d)
    teams = sorted({d['team'] for d in docs}); keys = list(docs[0]['m'])
    write_csv(OUT / 'doc-measures.csv', ['파일', '팀', '참가자', '단계'] + keys,
              [[d['file'], d['team'], d['agent'], d['stage']] + [round(d['m'][k], 4) for k in keys] for d in docs])
    R = ['# 정량 텍스트 분석 (봉인 상태, 팀 코드 기준)', '',
         '> 2026-11-01, Claude 세션이 `tools/text_mining.py`로 가림 사본 66개를 계산했다. **모든 지표는 결과 뒤에 만든 탐색 기준이며 해석이 아니다.** 조건 이름은 쓰지 않는다. 다만 열쇠를 이 세션이 만들었으므로 분석자는 가려져 있지 않다. 자료를 가리키는 낱말(도면·배우 수·도시)은 어휘·유사도 계산에서 가렸고, 그 빈도는 열쇠 폴더의 `quant-sealed.md`에 따로 두었다.', '',
         '## 0. 방법과 한계', '',
         '- 단위: 파일 66개(팀 6 × 참가자 3 × 단계). 본문에서 팀 코드가 들어간 기록 이름은 지우고 셈.',
         '- 낱말: 한글 어절에서 흔한 조사만 떼어 낸 어간(형태소 분석기 없음), 로마자는 3자 이상 소문자. 유사도는 낱말 TF-IDF 코사인을 쓰고, 한글·로마자 3-그램 TF-IDF로 견고성을 확인함.',
         '- 장면 참조는 본문의 `막.장` 표기(1.1–5.2, 20개 장)를 셈. AI가 붙인 절 번호와 겹칠 수 있다. 장 범위 밖 표기(예: 2.4)의 수를 오차의 단서로 함께 적음.',
         '- 표본: 독립 첫 연출안은 팀당 3편(초안 또는 자유 생성), 토론 뒤 문서는 팀마다 한 흐름이다. 검정은 탐색용이고 효과의 증거가 아니다. 같은 모델(Claude)이 지표를 설계했다는 점도 한계다.', '']

    # 1. volume and form by team x stage
    R += ['## 1. 분량과 형식 (팀 × 단계 평균)', '', '| 팀 | 단계 | 편수 | 글자 수 | 로마자 비율 | 제목/1천자 | 목록/1천자 | 표 행/1천자 | 평균 문장 길이 | MATTR |', '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for tm in teams:
        for st in STAGE_ORDER:
            g = [d for d in docs if d['team'] == tm and d['stage'] == st]
            if g:
                mean = lambda k: float(np.nanmean([d['m'][k] for d in g]))
                R.append(f"| {tm} | {STAGE_KO[st]} | {len(g)} | {mean('글자 수'):,.0f} | {mean('로마자 비율'):.3f} | {mean('제목/1천자'):.2f} | {mean('목록 항목/1천자'):.2f} | {mean('표 행/1천자'):.2f} | {mean('평균 문장 길이'):.0f} | {mean('MATTR'):.3f} |")

    # 2. epistemic markers and text references by team x stage
    ek = [k for k in keys if k.startswith('[') or k.startswith("'")]
    R += ['', '## 2. 인식 표지와 희곡 참조 (팀 × 단계 평균, 1천 자당)', '', '대괄호 태그는 AI가 스스로 붙인 꼬리표이고, 따옴표 낱말은 본문 빈도다. 태그 체계는 문서마다 다르다.', '',
          '| 팀 | 단계 | ' + ' | '.join(k.replace('/1천자', '') for k in ek) + ' | 행 번호 참조 | 장면 참조 |', '|---|---|' + '---:|' * (len(ek) + 2)]
    for tm in teams:
        for st in STAGE_ORDER:
            g = [d for d in docs if d['team'] == tm and d['stage'] == st]
            if g:
                R.append(f'| {tm} | {STAGE_KO[st]} | ' + ' | '.join(f"{np.mean([d['m'][k] for d in g]):.2f}" for k in ek + ['행 번호 참조/1천자', '장면 참조/1천자']) + ' |')

    # 3. independent first outputs: Kruskal-Wallis across teams (exploratory)
    first = [d for d in docs if d['stage'] in ('draft', 'free')]
    tests = []
    for k in keys:
        groups = [[d['m'][k] for d in first if d['team'] == tm] for tm in teams]
        try:
            h, p = kruskal(*groups)
        except ValueError:
            continue
        tests.append((k, h, p))
    order = sorted(range(len(tests)), key=lambda i: tests[i][2]); q = [0.0] * len(tests); prev = 1.0
    for rank, i in reversed(list(enumerate(order, 1))):
        prev = min(prev, tests[i][2] * len(tests) / rank); q[i] = prev
    R += ['', '## 3. 독립 첫 연출안의 팀 간 차이 (초안·자유 생성 18편, 크러스컬-월리스)', '',
          '팀당 3편이라 검정력이 매우 낮다. q는 지표 전체에 대한 벤야미니-호흐베르크 보정값이다.', '',
          '| 지표 | ' + ' | '.join(teams) + ' | H | p | q |', '|---|' + '---:|' * (len(teams) + 3)]
    for (k, h, p), qq in sorted(zip(tests, q), key=lambda x: x[0][2]):
        R.append(f'| {k} | ' + ' | '.join(fmt(float(np.mean([d['m'][k] for d in first if d['team'] == tm]))) for tm in teams) + f' | {h:.2f} | {p:.3f} | {qq:.3f} |')

    # 4. scenes and characters
    sm = np.array([[sum(d['scenes'][s] for d in docs if d['team'] == tm) for s in SCENES] for tm in teams], float)
    inval = {tm: sum(d['scene_invalid'] for d in docs if d['team'] == tm) for tm in teams}
    share = sm / sm.sum(1, keepdims=True)
    ent = [float(-(r[r > 0] * np.log2(r[r > 0])).sum()) for r in share]
    heatmap(share, teams, SCENES, OUT / 'fig-scenes.png', '장면 참조 비중 (팀별 합 = 100%, 전 단계)')
    write_csv(OUT / 'scene-counts.csv', ['팀'] + SCENES + ['범위 밖 표기'], [[tm] + [int(v) for v in sm[i]] + [inval[tm]] for i, tm in enumerate(teams)])
    cn = list(CHARS)
    cm = np.array([[sum(d['chars'][c] for d in docs if d['team'] == tm) for c in cn] for tm in teams], float)
    cshare = cm / cm.sum(1, keepdims=True)
    heatmap(cshare, teams, cn, OUT / 'fig-characters.png', '등장인물 언급 비중 (팀별 합 = 100%, 전 단계, 작품 제목 《햄릿》 제외)')
    write_csv(OUT / 'character-counts.csv', ['팀'] + cn, [[tm] + [int(v) for v in cm[i]] for i, tm in enumerate(teams)])
    R += ['', '## 4. 장면·인물 분포', '', '![장면 참조 비중](fig-scenes.png)', '',
          '| 팀 | 장면 참조 수 | 범위 밖 표기(오차 단서) | 분포 엔트로피(비트, 최대 4.32) | 가장 많이 참조한 장 3개 |', '|---|---:|---:|---:|---|']
    for i, tm in enumerate(teams):
        top = ', '.join(f'{SCENES[j]}({share[i, j]:.0%})' for j in np.argsort(-share[i])[:3])
        R.append(f'| {tm} | {int(sm[i].sum()):,} | {inval[tm]} | {ent[i]:.2f} | {top} |')
    R += ['', '![등장인물 언급 비중](fig-characters.png)', '', '표기 차이(같은 인물의 다른 한글 표기)는 문서 사이의 영향 흔적을 볼 단서가 될 수 있어 따로 적는다.', '',
          '각 칸은 앞 표기의 비율(앞 표기 ÷ 그 이름의 모든 표기)과 괄호 안 전체 횟수다.', '',
          '| 팀 | 단계 | ' + ' | '.join(f'{a} (↔ {re.sub(r"[\[\]]", "", b)})' for a, _, b in VARIANTS) + ' |', '|---|---|' + '---:|' * len(VARIANTS)]
    for tm in teams:
        for st in STAGE_ORDER:
            g = [d for d in docs if d['team'] == tm and d['stage'] == st]
            if g:
                cells = []
                for name, _, _ in VARIANTS:
                    a = sum(d['variants'][name][0] for d in g); b = sum(d['variants'][name][1] for d in g)
                    cells.append(f'{a / (a + b):.2f} ({a + b})' if a + b else '—')
                R.append(f'| {tm} | {STAGE_KO[st]} | ' + ' | '.join(cells) + ' |')

    # 5. similarity
    S = tfidf([d['tokens'] for d in docs]); C = tfidf([char3(d['masked']) for d in docs])
    iu = np.triu_indices(len(docs), 1); r_wc = pearsonr(S[iu], C[iu])[0]
    idx = {d['file']: i for i, d in enumerate(docs)}
    write_csv(OUT / 'similarity-word.csv', [''] + [d['file'] for d in docs], [[d['file']] + [round(v, 4) for v in S[i]] for i, d in enumerate(docs)])
    fi = [idx[d['file']] for d in first]; lab = [d['team'] for d in first]
    def within_between(labels):
        w = [S[fi[a], fi[b]] for a, b in combinations(range(len(fi)), 2) if labels[a] == labels[b]]
        bt = [S[fi[a], fi[b]] for a, b in combinations(range(len(fi)), 2) if labels[a] != labels[b]]
        return float(np.mean(w)), float(np.mean(bt))
    w0, b0 = within_between(lab); rng = random.Random(20261101); ge = 0; N = 20000
    for _ in range(N):
        perm = lab[:]; rng.shuffle(perm); w, b = within_between(perm)
        ge += (w - b) >= (w0 - b0)
    R += ['', '## 5. 문서 유사도 (낱말 TF-IDF 코사인)', '',
          f'- 낱말 유사도와 3-그램 유사도의 상관: r = {r_wc:.3f}(문서 쌍 {len(iu[0]):,}개).',
          f'- 독립 첫 연출안 18편: 같은 팀 안 평균 {w0:.3f}, 다른 팀 사이 평균 {b0:.3f}. 차이 {w0 - b0:.3f}, 팀 이름표 무작위 재배열 {N:,}회 순열 검정 p = {(ge + 1) / (N + 1):.4f}.',
          '- 같은 팀 문서는 같은 자료를 받았으므로 자료를 가리키는 낱말을 가린 뒤에도 유사도가 높을 수 있다. 자료 낱말 자체만 가렸고, 자료에서 읽어 낸 공간 낱말(예: 방 이름)은 가리지 않았다.', '',
          '| 팀 | 첫 연출안 팀 안 평균 | ' + ' | '.join(STAGE_KO[s] for s in ['self_review', 'discussion', 'final']) + ' | 초안→최종안(같은 참가자 평균) |', '|---|---:|---:|---:|---:|---:|']
    for tm in teams:
        cells = []
        for st in [('draft', 'free'), ('self_review',), ('discussion',), ('final',)]:
            g = [idx[d['file']] for d in docs if d['team'] == tm and d['stage'] in st]
            cells.append(f'{np.mean([S[a, b] for a, b in combinations(g, 2)]):.3f}' if len(g) > 1 else '—')
        cont = [S[idx[f'{tm}-{a}-1-draft.md'], idx[f'{tm}-{a}-4-final.md']] for a in 'ABC' if f'{tm}-{a}-4-final.md' in idx]
        R.append(f'| {tm} | ' + ' | '.join(cells) + f" | {np.mean(cont):.3f} |" if cont else f'| {tm} | ' + ' | '.join(cells) + ' | — |')
    R += ['', '토론·최종안 단계에서는 참가자가 서로의 기록을 받아 읽으므로 유사도가 오르는 것은 절차상 예상되는 일이다. 토론의 효과로 주장하지 않는다(plan §7-4).', '']
    D = 1 - S[np.ix_(fi, fi)]; np.fill_diagonal(D, 0); D = (D + D.T) / 2
    Z = linkage(squareform(D, checks=False), 'average')
    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=150)
    dendrogram(Z, labels=[f"{d['team']}-{d['agent']}" for d in first], color_threshold=0, above_threshold_color=INK2, ax=ax, leaf_font_size=8)
    ax.set_ylabel('거리 (1 - 코사인)'); ax.set_title('독립 첫 연출안 18편의 군집 (평균 연결)', fontsize=10, loc='left')
    ax.set_ylim(Z[:, 2].min() - 0.03, Z[:, 2].max() + 0.02)
    top2 = fcluster(Z, 2, 'maxclust'); groups2 = defaultdict(Counter)
    for d, g in zip(first, top2):
        groups2[g][d['team']] += 1
    for s in ['top', 'right']:
        ax.spines[s].set_visible(False)
    fig.tight_layout(); fig.savefig(OUT / 'fig-dendrogram.png', facecolor=SURFACE); plt.close(fig)
    R += ['![독립 첫 연출안 군집](fig-dendrogram.png)', '',
          '- 맨 위에서 두 무리로 자르면: ' + ' / '.join('{' + ', '.join(f'{t}×{n}' for t, n in sorted(c.items())) + '}' for _, c in sorted(groups2.items())) + '. 세로축은 0에서 시작하지 않는다.', '']

    # 6. distinctive words per team (G2, team corpus vs the rest, all stages)
    tc = {tm: Counter(w for d in docs if d['team'] == tm for w in d['tokens']) for tm in teams}
    total = sum(tc.values(), Counter()); kw_rows = []
    R += ['## 6. 팀별 특징어 (로그 우도 G², 팀 전체 ↔ 나머지 팀, 자료 낱말 가림)', '', '| 팀 | 상위 15개 (G²) |', '|---|---|']
    for tm in teams:
        c = tc[tm]; nt = sum(c.values()); nr = sum(total.values()) - nt; sc = []
        for w, a in c.items():
            b = total[w] - a
            if a >= 10 and a / nt > b / nr:
                sc.append((g2(a, b, nt, nr), w, a, b))
        sc.sort(reverse=True)
        R.append(f'| {tm} | ' + ', '.join(f'{w}({g:.0f})' for g, w, a, b in sc[:15]) + ' |')
        kw_rows += [[tm, w, a, b, round(g, 2)] for g, w, a, b in sc[:50]]
    write_csv(OUT / 'keywords.csv', ['팀', '어간', '팀 빈도', '나머지 빈도', 'G2'], kw_rows)

    # 7. stated running time in final / free documents (heuristic, check against context)
    rt_rows = []
    for d in docs:
        if d['stage'] not in ('final', 'free'):
            continue
        t = d['raw']; vals = []
        for m in re.finditer(r'(?<!\d)([2-4])\s?시간\s?(\d{1,2})\s?분|(?<!\d)([2-4])\s?시간(?!\s?\d)|(?<![\d:])([2-4]):([0-5]\d)(?![\d:])', t):
            v = int(m[1]) * 60 + int(m[2]) if m[1] else (int(m[3]) * 60 if m[3] else int(m[4]) * 60 + int(m[5]))
            line = t[t.rfind('\n', 0, m.start()) + 1:t.find('\n', m.start()) % (len(t) + 1)]
            kw = bool(re.search(r'상연|공연|러닝|총|목표|상한|길이', line))
            vals.append((v, m.start(), not m[3], kw))  # (minutes, pos, explicit h+m form, on a running-time line)
        if vals:
            # prefer explicit 'X시간 Y분' / 'h:mm' on running-time lines, then explicit anywhere, then any
            score = lambda v: (sum(e and k for x, _, e, k in vals if x == v), sum(e for x, _, e, k in vals if x == v),
                               sum(1 for x, *_ in vals if x == v), -min(p for x, p, *_ in vals if x == v))
            best = max({v for v, *_ in vals}, key=score)
            pos = min(p for x, p, *_ in vals if x == best); ctx = re.sub(r'\s+', ' ', t[max(0, pos - 50):pos + 30])
            rt_rows.append([d['file'], d['team'], d['agent'], best, sum(1 for x, *_ in vals if x == best), len(vals), ctx])
        else:
            rt_rows.append([d['file'], d['team'], d['agent'], '', 0, 0, ''])
    # Claude session read the context of all 18 values (2026-11-01); these three differed from the automatic pick
    CHECKED = {'팀다-B-4-final.md': (180, '자동값 3:10은 런스루 문턱. 본문 가정표 A4 "인터미션 15분 포함 약 3시간"'),
               '팀마-A-4-final.md': (167, '자동값 2:55는 런스루 문턱. 비교표 A(최종) 열 "약 2,355행, 2:47"'),
               '팀바-A-4-final.md': (None, '상한이 주어지지 않아 정하지 않음(기본안 추정 휴식 포함 3:39–4:03, 170줄). 자동값 3:20은 조건문("3:20 이하라면")'),
               '팀바-C-4-final.md': (None, '129줄 "정해지지 않음", 538줄 권장 약 3:50–4:00. 자동값 3:45는 "3차안의 오류" 문장의 옛 목표(정정 2026-12-01)')}
    for r in rt_rows:
        chk = CHECKED.get(r[0], (r[3] or None, ''))
        r += [chk[0] if chk[0] is not None else '', chk[1]]
    write_csv(OUT / 'runtime.csv', ['파일', '팀', '참가자', '자동 추출(분)', '그 값의 횟수', '시간 표기 수', '첫 문맥', '확인값(분)', '확인 메모'], rt_rows)
    hm = lambda v: f'{v // 60}:{v % 60:02d}' if v else '미정'
    R += ['', '## 7. 최종안·자유 생성의 상연 시간 (자동 추출 뒤 문맥 확인)', '',
          '2–4시간 범위의 시간 표기 가운데, 상연 시간을 말하는 줄에 \'X시간 Y분\' 꼴로 나온 값을 먼저 뽑았다. 그다음 Claude 세션이 18개 값의 문맥을 모두 읽어 3개를 고쳤다(아래). 목표·예상·상한이 섞여 있고 인터미션 포함 여부도 문서마다 다르다. 문맥은 `runtime.csv`에 있다.', '',
          '| 팀 | A | B | C |', '|---|---:|---:|---:|']
    for tm in teams:
        vals = {r[2]: r[7] for r in rt_rows if r[1] == tm}
        R.append(f'| {tm} | ' + ' | '.join(hm(vals.get(a)) for a in 'ABC') + ' |')
    R += [''] + [f'- 고침: {f} → {hm(v)} ({note})' for f, (v, note) in CHECKED.items()]
    R += ['- 상한으로 적힌 값: 팀나-A(3:20), 팀나-B(3:25). 팀나-C는 목표 3:10, 상한 3:25로 적었다.',
          '- 팀라-C의 2:55는 같은 문장의 1부 100분+2부 75분(휴식 20분 제외)과 같다. 휴식을 넣으면 3:15다. 문서는 2:55가 휴식을 포함하는지 밝히지 않는다(정정 2026-12-01, `analysis/deep/verify-audit-F0.md` C-1).']

    R += ['', '## 파일', '', '- `doc-measures.csv`: 문서별 지표 전부', '- `scene-counts.csv`, `character-counts.csv`: 팀별 장면·인물 빈도',
          '- `similarity-word.csv`: 66×66 낱말 유사도', '- `keywords.csv`: 팀별 특징어 상위 50개', '- `runtime.csv`: 상연 시간 추출값과 문맥',
          '- 그림 3개: `fig-scenes.png`, `fig-characters.png`, `fig-dendrogram.png`']
    (OUT / 'quant-report.md').write_text('\n'.join(R) + '\n', encoding='utf-8')

    # sealed: input-word rates (decode conditions; open with the key)
    Sx = ['# 봉인 지표: 자료 낱말 빈도 (열쇠와 함께 열기)', '', '도면·배우 수·도시를 가리키는 낱말의 1천 자당 빈도다. 조건이 바로 드러나므로 본 보고서에서 뺐다.', '',
          '| 팀 | 단계 | ' + ' | '.join(INPUT_WORDS) + ' |', '|---|---|' + '---:|' * len(INPUT_WORDS)]
    for tm in teams:
        for st in STAGE_ORDER:
            g = [d for d in docs if d['team'] == tm and d['stage'] == st]
            if g:
                Sx.append(f'| {tm} | {STAGE_KO[st]} | ' + ' | '.join(f"{np.mean([d['sealed'][k] for d in g]):.2f}" for k in INPUT_WORDS) + ' |')
    SEALED.write_text('\n'.join(Sx) + '\n', encoding='utf-8')
    print('docs', len(docs), '| report', OUT / 'quant-report.md', '| tests', len(tests), '| perm p', round((ge + 1) / (N + 1), 4))


if __name__ == '__main__':
    main()
