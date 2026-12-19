"""Check the AI's line citations against the provided play text (sealed fact-check).

For every English quotation with an FTLN number or range written just before it (e.g. 2587 "Nothing at all") or, failing that, just after it ("x"(2401)),
test whether the quotation occurs within ±3 lines of the cited line(s) in Hamlet/input/play.txt (stage directions are attached
to the preceding FTLN line). Writes analysis/factcheck/citations.csv and prints only counts.
Usage (from Hamlet-study): python tools/check_citations.py
"""
import csv, re
from pathlib import Path

PLAY = Path('play.txt')  # Folger 『햄릿』 본문(FTLN 0001–4167). 저장소에는 넣지 않았다.
OUT = Path('analysis/factcheck/citations.csv')
QQ = re.compile(r'["“]([^"“”\n]{4,120})["”]')
PRE = re.compile(r'(\d{4})(?:\s?[–~-]\s?(\d{2,4}))?\s*\(?\s*\\?$')  # number written just before the quote (the usual style)
POST = re.compile(r'\s*[(,]?\s*(?:FTLN\s?)?(\d{4})(?:\s?[–~-]\s?(\d{2,4}))?')


def norm(s):
    s = s.replace('’', '').replace('‘', '').replace("'", '').lower()  # apostrophes and quote marks vary between texts
    return re.sub(r'[^a-z ]+', ' ', s)


def main():
    blocks, cur = {}, None
    for line in PLAY.read_text(encoding='utf-8').splitlines():
        m = re.match(r'FTLN (\d{4})\s+(.*)', line)
        if m:
            cur = int(m[1]); blocks[cur] = m[2]
        elif cur is not None and line.strip():
            blocks[cur] += ' ' + line.strip()
    rows = []
    for p in sorted(Path('reading-prep/blind').rglob('팀*-*.md')):
        for i, line in enumerate(p.read_text(encoding='utf-8').splitlines(), 1):
            for m in QQ.finditer(line):
                q = m[1].rstrip('\\')  # markdown-escaped quotes leave a trailing backslash
                if re.search(r'[가-힣]', q) or len(re.findall(r'[A-Za-z]+', q)) < 2:
                    continue  # only English quotations of two or more words
                pre = PRE.search(line[max(0, m.start() - 16):m.start()])
                post = POST.match(line[m.end():m.end() + 20])
                num, side = (pre, 'before') if pre else ((post, 'after') if post else (None, ''))
                if not num:
                    continue
                a = int(num[1]); b = num[2]
                b = (int(str(a)[:4 - len(b)] + b) if len(b) < 4 else int(b)) if b else a
                if not (1 <= a <= 4167) or b < a or b - a > 60:
                    continue
                parts = [' '.join(x) for x in (norm(s).split() for s in re.split(r'…|\.\.\.|/', q)) if x]
                def found(k):
                    window = ' '.join(norm(' '.join(blocks.get(n, '') for n in range(a - k, b + k + 1))).split())
                    return all(x in window for x in parts)
                verdict = 'match' if found(3) else ('near(±10)' if found(10) else ('far' if found(4167) else 'not in play'))
                rows.append([p.name, i, q, a, b, side, verdict])
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['파일', '줄', '인용', '인용 행 시작', '끝', '번호 위치', '판정']); w.writerows(rows)
    from collections import Counter
    print({'citations_checked': len(rows), **Counter(r[6] for r in rows), 'files': len({r[0] for r in rows})})


if __name__ == '__main__':
    main()
