"""Extract the values the AI assumed for production conditions it was not given (cast, seats, stage form, rehearsal,
budget, language), from first plans (draft/free) and finals. Keyword/number heuristics; prints a compact table.
Usage (from Hamlet-study): python tools/unprovided.py
"""
import json, re
from collections import Counter
from pathlib import Path

t2c = json.loads(Path('reading-prep/KEY-첫정독후열기/key.json').read_text(encoding='utf-8'))['team']
FORM = {'엔드·정면': r'엔드\s?스테이지|엔드 무대|정면 무대|프로시니엄|단방향', '돌출': r'돌출|스러스트|트러스트', '양면': r'양면|트래버스',
        '삼면': r'삼면|3면', '원형·아레나': r'원형 무대|아레나|사방'}


def nums(pat, t, lo, hi):
    return Counter(int(n) for m in re.finditer(pat, t) for n in m.groups() if n and lo <= int(n) <= hi)


def main():
    out = []
    for p in sorted(Path('reading-prep/blind').rglob('팀*-*.md'), key=lambda p: (['F0','C1','C2','C3','C4','C5'].index(t2c[p.name[:2]]), p.name)):
        if not re.search(r'-1-(draft|free)|-4-final', p.name):
            continue
        t = p.read_text(encoding='utf-8').split('\n---\n\n', 1)[1]
        cast = nums(r'배우\s?(\d{1,2})\s?명|(\d{1,2})\s?명의 배우|(\d{1,2})\s?인 (?:공연|앙상블|캐스트|극단)|배우 수[^\n|]{0,12}?(\d{1,2})\s?명', t, 4, 40)
        seats = nums(r'(\d{2,4})\s?석', t, 30, 2000)
        form = Counter({k: len(re.findall(v, t)) for k, v in FORM.items()})
        weeks = nums(r'연습[^\n]{0,15}?(\d{1,2})\s?주|(\d{1,2})\s?주[^\n]{0,6}연습', t, 2, 20)
        money = [m.group(0) for m in re.finditer(r'\d[\d,.]*\s?(?:억|천만|백만|만)\s?원', t)][:2]
        lang = '번역' if re.search(r'번역', t) else ('영어' if re.search(r'영어로 공연|원어', t) else '')
        f = lambda c: ', '.join(f'{k}×{n}' for k, n in c.most_common(2) if n) or '—'
        out.append((t2c[p.name[:2]], p.name[3:-3], f(cast), f(seats), f(form), f(weeks), '; '.join(money) or '—', lang))
    print('| 조건 | 파일 | 배우 수(빈도) | 객석(빈도) | 무대 형식(빈도) | 연습 주(빈도) | 예산 | 언어 |')
    for r in out:
        print('| ' + ' | '.join(r) + ' |')


if __name__ == '__main__':
    main()
