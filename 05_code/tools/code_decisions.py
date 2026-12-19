"""Auto-extract candidate directing decisions from the final / free documents (sealed, unverified).

For each document and dimension, keyword counts give a candidate value and the first evidence lines are kept,
so a person can check the cell against the text. Writes analysis/decisions/ (matrix.md, evidence.csv); prints counts only.
Usage (from Hamlet-study): python tools/code_decisions.py
"""
import csv, re
from collections import Counter
from pathlib import Path

OUT = Path('analysis/decisions')
CAT = {  # dimension -> {value: pattern}
    '무대 형식': {'엔드(정면)': r'엔드\s?스테이지|엔드 무대|정면 무대|프로시니엄', '돌출': r'돌출|스러스트|트러스트', '원형·아레나': r'원형 무대|아레나|사방 무대',
               '트래버스(양면)': r'트래버스|양면 무대|복도형', '가변·블랙박스': r'블랙박스|가변'},
    '시대 배경': {'현대·동시대': r'현대 복장|현대 의상|동시대|오늘날|현대의', '시대 불특정': r'시대를 특정하지|특정 시대|시대 불명|무시대',
               '엘리자베스·르네상스': r'엘리자베스|르네상스|17세기', '중세': r'중세', '근미래': r'근미래|미래'},
    '공연 언어': {'새 번역': r'새로 번역|신규 번역|새 번역|번역을 새로', '기존 번역': r'기존 번역', '영어 원문·자막': r'영어로 공연|원어 공연|자막'},
}
LIST = {  # dimension -> evidence pattern (kept as lines to read)
    '유령 겸역': r'유령.{0,40}(겸역|겸한|더블|맡는|맡긴)|(겸역|겸한|더블|맡는|맡긴).{0,40}유령',
    '포틴브라스 결말': r'포틴브라스.{0,60}(삭제|자르|빼|등장하지|등장시키지|살린|유지|남긴|등장)',
    '삭제 비율': r'\d{1,2}\s?%.{0,20}(삭제|컷|줄|유지)|(삭제|컷|유지).{0,20}\d{1,2}\s?%',
    '인터미션': r'인터미션|휴식 \d|중간 휴식',
    '배우 수(사용)': r'배우\s?\d{1,2}\s?명|\d{1,2}\s?명의 배우|\d{1,2}인 (공연|캐스트)',
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ev, matrix = [], []
    docs = [p for p in sorted(Path('reading-prep/blind').rglob('팀*-*.md')) if re.search(r'-4-final|-1-free', p.name)]
    for p in docs:
        lines = p.read_text(encoding='utf-8').splitlines()[7:]
        row = [p.name]
        for dim, vals in CAT.items():
            c = Counter({v: sum(len(re.findall(pat, l)) for l in lines) for v, pat in vals.items()})
            top = [f'{v}({n})' for v, n in c.most_common() if n]
            row.append(', '.join(top[:2]) or '—')
            for v, pat in vals.items():
                for i, l in enumerate(lines, 8):
                    if re.search(pat, l):
                        ev.append([p.name, dim, v, i, l.strip()[:300]])
        for dim, pat in LIST.items():
            hits = [(i, l.strip()) for i, l in enumerate(lines, 8) if re.search(pat, l)]
            row.append(f'{len(hits)}줄' if hits else '—')
            ev += [[p.name, dim, '', i, l[:300]] for i, l in hits[:8]]
        matrix.append(row)
    with open(OUT / 'evidence.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['파일', '차원', '후보 값', '줄', '줄 내용']); w.writerows(ev)
    head = ['파일'] + list(CAT) + [f'{d}(근거 줄 수)' for d in LIST]
    L = ['# 연출 결정 자동 후보 (봉인, 미검증)', '',
         '최종안 15편과 자유 생성 3편에서 낱말 빈도로 뽑은 **후보**다. 앞의 세 차원은 가장 많이 나온 값 둘(괄호는 빈도)이고, 뒤의 차원은 근거 줄 수만 셌다. 값을 정하려면 `evidence.csv`의 줄(최대 8줄)을 원문과 대조해야 한다. 비교·인용·부정문("돌출 무대가 아니다")도 함께 세므로 빈도가 곧 결정은 아니다. 줄 내용은 AI 생성물이다.', '',
         '| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)]
    L += ['| ' + ' | '.join(r) + ' |' for r in matrix]
    (OUT / 'matrix.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    print({'docs': len(docs), 'evidence_rows': len(ev)})


if __name__ == '__main__':
    main()
