"""Collect the user's review forms (reading-prep/review/팀*.md, 99-전체.md) into CSV tables.

Read-only on the forms. Writes analysis/reviews/: scores.csv (long), notes.csv, teams.csv, overall.csv, and a fill-rate summary.
Usage (from Hamlet-study): python tools/parse_reviews.py [form_dir out_dir]
"""
import csv, re, sys
from pathlib import Path

SRC = Path(sys.argv[1] if len(sys.argv) > 2 else 'reading-prep/review')
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else 'analysis/reviews')
NOTE_KEYS = ['한 줄로', '기억에 남는 결정', '걸리는 점', '사실 확인이 필요한 것', '기타']
TEAM_KEYS = ['세 편의 공통점', '가장 큰 차이', '최종안에 남은 이견이 보이나', '추측의 단서']


def frontmatter(text):
    m = re.match(r'---\n(.*?)\n---\n', text, re.S)
    return {k.strip(): v.strip() for k, v in (l.split(':', 1) for l in m[1].splitlines() if ':' in l)} if m else {}


def field(block, key):
    """Value after '- **key...:**' up to the next '- **' bullet or heading; keeps numbered sub-items."""
    m = re.search(r'- \*\*' + re.escape(key) + r'[^*]*:\*\*(.*?)(?=\n- \*\*|\n## |\Z)', block, re.S)
    if not m:
        return ''
    v = m[1].replace('이 연출안은', '', 1) if key == '한 줄로' else m[1]
    lines = [re.sub(r'^\s*\d+\.\s*', '', l).strip() for l in v.strip().splitlines()]
    return ' / '.join(l for l in lines if l)


def write(path, header, rows):
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    scores, notes, teams = [], [], []
    for p in sorted(SRC.glob('팀*.md')):
        t = p.read_text(encoding='utf-8'); fm = frontmatter(t); team = fm.get('team', p.stem)
        table = re.search(r'\|\s*문항\s*\|([^\n]*)\n\|[-:| ]+\n((?:\|[^\n]*\n)+)', t)  # tolerate padded columns
        agents = [a.strip() for a in table[1].split('|') if a.strip()]
        for row in table[2].strip().splitlines():
            cells = [c.strip() for c in row.strip('|').split('|')]
            for a, v in zip(agents, cells[1:]):
                scores.append([team, a, cells[0], v])
        for a in agents:
            sec = re.search(rf'## 2-{a}\..*?(?=\n## )', t, re.S)
            notes.append([team, a] + [field(sec[0], k) if sec else '' for k in NOTE_KEYS])
        teams.append([team, fm.get('read_start', ''), fm.get('read_end', ''), fm.get('condition_guess', ''),
                      fm.get('guess_confidence', '')] + [field(t, k) for k in TEAM_KEYS])
    write(OUT / 'scores.csv', ['팀', '참가자', '문항', '값'], scores)
    write(OUT / 'notes.csv', ['팀', '참가자'] + NOTE_KEYS, notes)
    write(OUT / 'teams.csv', ['팀', '읽기 시작', '읽기 끝', '조건 추측', '확신'] + TEAM_KEYS, teams)
    ov = (SRC / '99-전체.md').read_text(encoding='utf-8')
    keys = re.findall(r'- \*\*([^*:]+)', ov)
    write(OUT / 'overall.csv', ['항목', '값'], [[k, field(ov, k)] for k in keys] + [[k, v] for k, v in frontmatter(ov).items()])
    filled = sum(1 for r in scores if r[3]); nfill = sum(1 for r in notes for v in r[2:] if v)
    guessed = sum(1 for r in teams if r[3])
    (OUT / 'fill-rate.md').write_text(f'# 후기 채움 현황\n\n- 점수 칸 {filled}/{len(scores)}\n- 편별 메모 칸 {nfill}/{len(notes) * len(NOTE_KEYS)}\n- 조건 추측 {guessed}/{len(teams)}팀\n', encoding='utf-8')
    print({'score_cells': len(scores), 'filled': filled, 'notes_filled': nfill, 'guesses': guessed})


if __name__ == '__main__':
    main()
