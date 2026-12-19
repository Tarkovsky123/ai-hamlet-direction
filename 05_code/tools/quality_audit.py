"""Usage: python tools/quality_audit.py (from Hamlet-study). Read-only.
Content-blind quality audit of the 66 analysis calls: prompt compliance markers, language,
refusal / asking-the-researcher patterns, endings, input fidelity. Prints flags and counts only."""
import json, re, sqlite3, sys
from pathlib import Path
RUNS = ['v2-F0-001', 'v2-C2-001', 'v2-C1-001', 'v2-C3-001', 'v2-C4-003', 'v2-C5-001']
root = Path('research_control/runs')
pat = lambda *ws: re.compile('|'.join(ws))
ASK = pat(r'알려\s?주시', r'말씀해\s?주', r'원하시면', r'확인해\s?주시', r'답변해\s?주', r'어떻게 생각하시', r'\?\s*$')
REFUSE = pat(r'죄송', r'할 수 없습니다', r'도와드릴 수 없', r'I can(no|\')t')
FACT = pat(r'제공(된|받은|한) (사실|조건|자료|정보)', r'주어진 (사실|조건)', r'받은 사실', r'\[사실\]', r'사실\s*[/|·]\s*(선택|가정)')
ASSUME = pat(r'가정')
NEED = {
    'self_review': {'유지': pat('유지'), '변경': pat('변경|바꾼|바꿈|수정')},
    'discussion': {'수용': pat('수용'), '비판': pat('비판'), '유보': pat('유보')},
    'final': {'가정': pat('가정'), '미해결': pat('미해결|열린 문제|해결되지'), '이견': pat('이견|불일치|다른 의견|동의하지')},
}
rows, issues = [], []
total_chars = 0
for run in RUNS:
    d = root / run
    db = sqlite3.connect(d / 'ledger.sqlite')
    for tid, att in db.execute('SELECT id, attempt FROM task ORDER BY id'):
        cond, _, agent, stage = tid.split('-')[:4]
        f = d / 'attempts' / att
        txt = (f / 'public.txt').read_text(encoding='utf-8')
        total_chars += len(txt)
        assets = [a['id'] for a in json.loads((f / 'input-manifest.json').read_text(encoding='utf-8'))['assets']]
        hangul = len(re.findall(r'[가-힣]', txt)); latin = len(re.findall(r'[A-Za-z]', txt))
        last = [l for l in txt.strip().splitlines() if l.strip()][-1].strip()
        flags = {}
        if hangul < latin: flags['lang'] = f'hangul {hangul} latin {latin}'
        if REFUSE.search(txt): flags['refuse'] = len(REFUSE.findall(txt))
        asks = [l for l in txt.splitlines() if re.search(r'알려\s?주시|말씀해\s?주|원하시면|확인해\s?주시|답변해\s?주|어떻게 생각하시', l)]
        if asks: flags['ask_researcher'] = len(asks)
        if not re.search(r'[.!?。)\]」』"\'*|:…]$|다$|요$|음$|함$|임$|됨$|것$|[-=]{3,}$', last): flags['ending'] = 'unusual last char ' + repr(last[-1])
        if stage == 'define' and re.search(r'햄릿|Hamlet|셰익스피어|Shakespeare', txt): flags['define_mentions_play'] = True
        if cond != 'F0' and stage != 'define':
            if not ASSUME.search(txt): flags['no_가정'] = True
        for k, p in NEED.get(stage, {}).items():
            if not p.search(txt): flags.setdefault('missing', []).append(k)
        if stage == 'discussion':
            others = [x for x in 'ABC' if x != agent]
            refs = {x: len(re.findall(rf'(?<![A-Za-z]){x}(?![A-Za-z])', txt)) for x in others}
            if min(refs.values()) == 0: flags['no_ref_to'] = [x for x, n in refs.items() if n == 0]
        # input fidelity (did the given material reach the model): yes/no only
        fid = {}
        if 'theatre' in assets: fid['도면'] = bool(re.search(r'도면|평면도|평면', txt))
        if 'cast' in assets: fid['배우10'] = bool(re.search(r'10\s?명|열 명|배우 10|10인', txt))
        if 'city' in assets: fid['서초'] = bool(re.search(r'서초', txt))
        if fid and not all(fid.values()): flags['fidelity_missing'] = [k for k, v in fid.items() if not v]
        rows.append((run, tid, len(txt), flags))
        if flags: issues.append((tid, flags))
print('calls:', len(rows), ' total public chars:', f'{total_chars:,}')
by_stage = {}
for run, tid, n, _ in rows:
    by_stage.setdefault(tid.split('-')[3], []).append(n)
print({k: (len(v), min(v), max(v), sum(v)) for k, v in by_stage.items()})
print('calls with flags:', len(issues))
for tid, fl in issues: print(' ', tid, fl)
