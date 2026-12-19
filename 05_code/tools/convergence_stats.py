# 수렴의 크기 재기 (2026-12-15, 탐색 기준). 모델 호출 없음. 실행: python -I tools/convergence_stats.py
import re, sys, random, csv, itertools as it
from math import comb, log
from collections import Counter
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
R = Path(__file__).resolve().parent.parent
random.seed(20261215)
def fisher(a, b, c, d):           # 양측
    n1, n2, k = a+b, c+d, a+c; N = comb(n1+n2, k)
    p = lambda x: comb(n1, x)*comb(n2, k-x)/N
    p0 = p(a); return min(1, sum(p(x) for x in range(max(0, k-n2), min(n1, k)+1) if p(x) <= p0*(1+1e-9)))
def wilson(k, n, z=1.96):
    q = k/n; m = (q+z*z/2/n)/(1+z*z/n); h = z*((q*(1-q)/n+z*z/4/n/n)**.5)/(1+z*z/n); return m-h, m+h
print('## 1. 유령 배우가 극중 왕도 맡는 비율: AI 대 실제 무대 공연(ISE)')
S = R/'docs/precedent-sources/reverse-1204'
def load(f):
    o = {}
    for l in open(S/f, encoding='utf-8'):
        m = re.match(r'(.+)\((\d{4}, [^()]*(?:\([^()]*\))?[^()]*)\)\s*$', l.strip())
        if m: o.setdefault(m.group(2), []).append(m.group(1))
    return o
rows = [l.strip().split(' # ') for l in open(S/'ise-ghost-links.txt', encoding='utf-8') if ' # ' in l]
stage = {re.search(r'\((\d{4}, .*)\)$', t).group(1) for u, t in rows if u.startswith('stage') and re.search(r'\((\d{4}, .*)\)$', t)}
P = load('ise-c-players.txt')
king = re.compile(r'Player \(?King|First Player|1st Player|Player King|First Actor|Actor King', re.I)
listed = {p for p in stage if any(king.search(x) for x in P.get(p, []))}
print('무대 공연', len(stage), '/ 극중 왕·첫째 배우의 배역이 적힌 공연', len(listed))
for nm, n2 in [('전체', len(stage)), ('극중 왕 배역이 확인되는 공연만', None)]:
    merged = 4  # 한 칸에 겸역으로 적힌 4편(a12b §2-1)
    if n2 is None:
        own = {re.search(r'\((\d{4}, .*)\)$', t).group(1) for u, t in rows if u.startswith('stage') and re.search(r'Player', t)}
        n2 = len(listed | own); print('  합친 분모', n2)
    print(f'  {nm}: 실제 15/{n2} = {15/n2:.1%} (95% {wilson(15,n2)[0]:.0%}–{wilson(15,n2)[1]:.0%}), AI 15/18 = {15/18:.1%} (95% {wilson(15,18)[0]:.0%}–{wilson(15,18)[1]:.0%}), Fisher p = {fisher(15,3,15,n2-15):.4g}')
    print(f'  {nm}, C4·C5(10명) 제외 AI 11/12: p = {fisher(11,1,15,n2-15):.4g}')
print('\n## 2. 결정 범주의 쏠림과 조건의 몫 (최종 18편, synth-decisions §2)')
L = open(R/'analysis/deep/synth-decisions.md', encoding='utf-8').read().split('\n')
h = next(i for i, l in enumerate(L) if l.startswith('| 편 | 2 형식'))
cols = [c.strip() for c in L[h].strip('|').split('|')][1:]
M = [[c.strip() for c in l.strip().strip('|').split('|')] for l in L[h+2:h+20]]
cond = [r[0][:2] for r in M]; X = [r[1:] for r in M]; assert len(X) == 18
pairs = list(it.combinations(range(18), 2))
def agree(lab, cset):
    w = []; b = []
    for i, j in pairs: (w if lab[i] == lab[j] else b).append(sum(X[i][k] == X[j][k] for k in cset)/len(cset))
    return sum(w)/len(w), sum(b)/len(b)
def perm(lab, f, N=20000):
    o = f(lab); ge = 0; l = lab[:]
    for _ in range(N): random.shuffle(l); ge += f(l) >= o-1e-12
    return (ge+1)/(N+1)
given = [cols.index(c) for c in cols if c.startswith(('2 ', '3 '))]
free = [k for k in range(len(cols)) if k not in given]
for nm, cs in [('전체 13항목', range(len(cols))), ('받은 조건과 바로 닿는 2·3번을 뺀 11항목', free)]:
    cs = list(cs); w, b = agree(cond, cs)
    print(f'{nm}: 같은 조건 안 일치 {w:.1%}, 다른 조건 사이 일치 {b:.1%}, 차이 {w-b:.1%}p, 순열 p = {perm(cond, lambda l: (lambda q: q[0]-q[1])(agree(l, cs))):.5f}')
for k, c in enumerate(cols):
    ct = Counter(r[k] for r in X); n = 18; print(f'  {c}: 범주 {len(ct)}, 최다 {ct.most_common(1)[0][1]}/18, 유효 선택지 수 {1/sum((v/n)**2 for v in ct.values()):.2f}')
print('\n## 3. 독립 첫 연출안 18편의 낱말 유사도 (quant/similarity-word.csv)')
T = list(csv.reader(open(R/'analysis/quant/similarity-word.csv', encoding='utf-8-sig'))); nm = T[0][1:]
D = {(r[0], nm[j]): float(v) for r in T[1:] for j, v in enumerate(r[1:])}
first = [x for x in nm if '-1-' in x]; assert len(first) == 18
ww = [D[a, b] for a, b in it.combinations(first, 2) if a[:2] == b[:2]]; bb = [D[a, b] for a, b in it.combinations(first, 2) if a[:2] != b[:2]]
mw, mb = sum(ww)/len(ww), sum(bb)/len(bb)
print(f'같은 조건 {mw:.3f}, 다른 조건 {mb:.3f}; 다른 조건 사이에도 남는 비율 {mb/mw:.0%}')
print('\n## 4. 첫 연출안 18편에서 같은 선택을 한 비율과 95% 구간')
for t, k in [('중심 개념이 보기·엿듣기·증언', 18), ('유령과 극중 왕 겸역', 15), ('수첩이 호레이쇼 손으로', 10)]:
    a, b = wilson(k, 18); print(f'{t}: {k}/18 = {k/18:.0%} (95% {a:.0%}–{b:.0%})')
print('\n## 5. 정렬 전후 비교에 필요한 편 수 (양측 5%, Fisher, 검정력)')
def power(p1, p2, n):
    B = lambda p: [comb(n, x)*p**x*(1-p)**(n-x) for x in range(n+1)]; b1, b2 = B(p1), B(p2)
    return sum(b1[x]*b2[y] for x in range(n+1) for y in range(n+1) if b1[x]*b2[y] > 1e-12 and fisher(x, n-x, y, n-y) < .05)
for p1, p2 in [(.9, .5), (.9, .6), (.55, .2)]:
    print(f'{p1:.0%} 대 {p2:.0%}: ' + ', '.join(f'n={n} → {power(p1, p2, n):.0%}' for n in (20, 30, 40, 50)))
