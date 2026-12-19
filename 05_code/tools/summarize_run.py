"""Per-call table (tokens, time, list-price estimate, rate-limit snapshot) for one research_control run.

Read-only. Kept outside research_control/ so the runner fingerprint (runtime_sha256) does not change.
Usage: python tools/summarize_run.py <run_dir>
"""
import json
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

KST = timezone(timedelta(hours=9))


def kst(ts):
    return datetime.fromtimestamp(int(ts), KST).strftime('%m-%d %H:%M') if ts else ''


def events(path):
    if not path.is_file():
        return []
    out = []
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            out.append({'type': '_unparsed'})
    return out


def main(run_dir):
    root = Path(run_dir)
    db = sqlite3.connect(root / 'ledger.sqlite')
    db.row_factory = sqlite3.Row
    print('| 작업 | 상태 | 사유 | 입력 | 캐시 생성 | 캐시 읽기 | 출력 | 프로세스 초 | API 초 | 정가 추정 $ | 5시간 (리셋) | 주간 (리셋) | 한도 상태 | 재전송 | 끼워넣기 |')
    print('|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---:|---:|')
    totals = [0, 0, 0, 0, 0.0, 0.0]
    for r in db.execute('SELECT * FROM task ORDER BY id'):
        folder = root / 'attempts' / r['attempt'] if r['attempt'] else None
        ev = events(folder / 'stdout.jsonl') if folder else []
        result = next((e for e in ev if e.get('type') == 'result'), {})
        usage = result.get('usage') or {}
        limits = [e.get('rate_limit_info', {}) for e in ev if e.get('type') == 'rate_limit_event']
        info = limits[-1] if limits else {}
        windows = info.get('unifiedWindows') or {}
        five, week = windows.get('five_hour', {}), windows.get('seven_day', {})
        exit_path = folder / 'exit.json' if folder else None
        secs = json.loads(exit_path.read_text(encoding='utf-8')).get('duration_seconds') if exit_path and exit_path.is_file() else None
        nums = [usage.get(k) or 0 for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens', 'output_tokens')]
        api, cost = result.get('duration_api_ms'), result.get('total_cost_usd')
        totals = [t + n for t, n in zip(totals, nums + [secs or 0, float(cost or 0)])]
        cells = [r['id'], r['state'], r['reason'] or ''] + [f'{n:,}' for n in nums] + [
            f'{secs:.0f}' if secs is not None else '', f'{api / 1000:.0f}' if api else '',
            str(cost) if cost is not None else '',
            f"{five.get('utilization', '')} ({kst(five.get('resetsAt'))})",
            f"{week.get('utilization', '')} ({kst(week.get('resetsAt'))})", info.get('status', ''),
            # CLI-internal resends, and turns the runner never sent (CLI resume prompt / synthetic error)
            str(sum(e.get('type') == 'system' and e.get('subtype') == 'api_retry' for e in ev)),
            str(sum(e.get('type') == 'user' or (e.get('type') == 'assistant' and e.get('message', {}).get('model') == '<synthetic>') for e in ev))]
        print('| ' + ' | '.join(cells) + ' |')
    print('| 합계 |  |  | ' + ' | '.join(f'{n:,}' for n in totals[:4]) + f' | {totals[4]:.0f} |  | {totals[5]:.6f} |  |  |  |  |  |')


if __name__ == '__main__':
    main(sys.argv[1])
