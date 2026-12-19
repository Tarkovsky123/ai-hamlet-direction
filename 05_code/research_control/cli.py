from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

from . import __version__
from .backends import ClaudeBackend, MockBackend, recover
from .core import (AGENTS, CONDITIONS, ControlError, Ledger, atomic_json, audit, canonical,
                   freeze, load_manifest, make_tasks, run, run_lock, sha, validate_protocol, write_new, amount)


def example_protocol():
    return {'version': 2, 'study_id': 'hamlet-six-conditions-v2', 'condition2': 'direct',
            'definition_play_timing': 'before_play',
            'context_strategy': 'fresh_explicit_replay', 'model': 'claude-opus-5-5', 'effort': 'high',
            'conditions': list(CONDITIONS), 'replicates': 1, 'discussion_rounds': 1,
            'max_workers': 1, 'order_seed': 20261026, 'max_calls': 100,
            'per_call_list_usd': '1.00', 'total_list_usd': '5.00',
            'timeout_seconds': 1200, 'max_raw_bytes': 30000000, 'max_packet_bytes': 16000000,
            'claude_command': 'REPLACE_WITH_CLAUDE_EXECUTABLE_PATH',
            'assets': {'play': {'path': 'inputs/hamlet.txt', 'media_type': 'text/plain'},
                       'theatre': [{'path': 'inputs/plan-1.png', 'media_type': 'image/png',
                                    'identity_reviewed_sha256': 'REPLACE_AFTER_REDACTION_REVIEW'}],
                       'cast': {'path': 'inputs/cast.txt', 'media_type': 'text/plain'},
                       'city': {'path': 'inputs/city.txt', 'media_type': 'text/plain'}},
            'observer': {'mode': 'artifact'}}


def demo(destination):
    destination = Path(destination).resolve()
    if destination.exists():
        raise ControlError('demo destination already exists')
    destination.mkdir(parents=True)
    p = example_protocol()
    p['study_id'] = 'SIMULATION-ONLY'
    p['discussion_rounds'] = 1
    p['total_list_usd'] = '100'
    for name, text in {'play': 'SIMULATION FIXTURE. This is not Hamlet and not a research result.',
                       'theatre': 'SIMULATION anonymous theatre layout. No city is supplied here.',
                       'cast': 'SIMULATION actor count: 6', 'city': 'SIMULATION city label: CITY_CANARY'}.items():
        path = destination / 'inputs' / (name + '.txt')
        write_new(path, text.encode('utf-8'))
        p['assets'][name] = {'path': 'inputs/' + name + '.txt', 'media_type': 'text/plain'}
    config = destination / 'protocol.json'
    write_new(config, canonical(p))
    freeze(config, destination / 'run', 'mock')
    return run(destination / 'run', MockBackend())


def doctor(protocol):
    p = json.loads(Path(protocol).read_text(encoding='utf-8'))
    validate_protocol(p, 'live')
    checks = []
    for name, executable, required in [('claude', p['claude_command'], ['--safe-mode', '--system-prompt', '--tools', '--no-session-persistence', '--input-format', '--max-budget-usd'])]:
        path = Path(executable)
        if not path.is_file():
            checks.append({'name': name, 'ok': False, 'reason': 'missing executable'}); continue
        command = [str(path), 'exec', '--help'] if name == 'observer' else [str(path), '--help']
        result = subprocess.run(command, capture_output=True, timeout=30)
        text = result.stdout.decode('utf-8', 'replace')
        missing = [f for f in required if f not in text]
        checks.append({'name': name, 'ok': result.returncode == 0 and not missing,
                       'missing_flags': missing, 'sha256': sha(path.read_bytes())})
    return {'controller': __version__, 'checks': checks, 'ok': bool(checks) and all(c['ok'] for c in checks),
            'scope': 'help-only capability check; no authentication or model call tested'}


def render_plan(pdf, output, poppler, dpi=160, max_pages=20):
    pdf, output, poppler = Path(pdf).resolve(), Path(output).resolve(), Path(poppler).resolve()
    if output.exists() or not pdf.is_file():
        raise ControlError('PDF must exist and output directory must be new')
    if not 72 <= dpi <= 300:
        raise ControlError('DPI must be 72..300')
    info = subprocess.run([str(poppler / 'pdfinfo.exe' if sys.platform == 'win32' else poppler / 'pdfinfo'), str(pdf)],
                          capture_output=True, timeout=30, check=True).stdout.decode('utf-8', 'replace')
    import re
    hit = re.search(r'^Pages:\s+(\d+)', info, re.M)
    if not hit or not 1 <= int(hit.group(1)) <= max_pages:
        raise ControlError('PDF page count unavailable/over limit; no silent page omission')
    output.mkdir(parents=True)
    converter = poppler / ('pdftoppm.exe' if sys.platform == 'win32' else 'pdftoppm')
    subprocess.run([str(converter), '-png', '-r', str(dpi), str(pdf), str(output / 'plan')], check=True, capture_output=True, timeout=120)
    pages = sorted(output.glob('plan-*.png'))
    if len(pages) != int(hit.group(1)):
        raise ControlError('rendered page count differs from source PDF')
    report = {'source_pdf': str(pdf), 'source_sha256': sha(pdf.read_bytes()), 'dpi': dpi,
              'renderer_sha256': sha(converter.read_bytes()),
              'pages': [{'path': str(x), 'sha256': sha(x.read_bytes()), 'identity_reviewed_sha256': None} for x in pages],
              'warning': 'All pages retained. Review city/name/address/annotations before marking each image reviewed.'}
    write_new(output / 'render-manifest.json', canonical(report))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description='Claude participant / observer-only research controller')
    sub = parser.add_subparsers(dest='command', required=True)
    s = sub.add_parser('init'); s.add_argument('output')
    s = sub.add_parser('plan'); s.add_argument('protocol')
    s = sub.add_parser('doctor'); s.add_argument('protocol')
    s = sub.add_parser('prepare'); s.add_argument('protocol'); s.add_argument('run_dir'); s.add_argument('--mode', choices=['mock', 'live'], required=True)
    s = sub.add_parser('run'); s.add_argument('run_dir'); s.add_argument('--mode', choices=['mock', 'live'], required=True)
    for name in ('audit', 'status', 'recover', 'stop'):
        s = sub.add_parser(name); s.add_argument('run_dir')
    s = sub.add_parser('clear-stop'); s.add_argument('run_dir'); s.add_argument('--reason', required=True)
    s = sub.add_parser('demo'); s.add_argument('output')
    s = sub.add_parser('render-plan'); s.add_argument('pdf'); s.add_argument('output'); s.add_argument('--poppler-bin', required=True); s.add_argument('--dpi', type=int, default=160); s.add_argument('--max-pages', type=int, default=20)
    args = parser.parse_args(argv)
    try:
        if args.command == 'init':
            write_new(args.output, canonical(example_protocol())); result = {'created': str(Path(args.output).resolve()), 'note': 'Example budgets are placeholders, not a cost prediction. No model was called.'}
        elif args.command == 'plan':
            p = json.loads(Path(args.protocol).read_text(encoding='utf-8')); validate_protocol(p, 'mock'); tasks = make_tasks(p)
            result = {'tasks': len(tasks), 'agents_per_condition': len(AGENTS), 'discussion_rounds': p['discussion_rounds'],
                      'reservation_sum_list_usd': str(amount(p['per_call_list_usd']) * len(tasks)), 'total_declared_list_usd': p['total_list_usd'],
                      'note': 'Claude CLI estimates may overshoot; subscription credit debit is unknown. No evaluator model is called.'}
        elif args.command == 'doctor':
            result = doctor(args.protocol)
        elif args.command == 'prepare':
            m = freeze(args.protocol, args.run_dir, args.mode); result = {'prepared': str(Path(args.run_dir).resolve()), 'mode': m['mode'], 'tasks': len(m['tasks'])}
        elif args.command == 'run':
            m = load_manifest(args.run_dir)
            if args.mode != m['mode']:
                raise ControlError('requested mode differs from frozen run')
            result = run(args.run_dir, MockBackend() if args.mode == 'mock' else ClaudeBackend())
        elif args.command == 'demo':
            result = demo(args.output)
        elif args.command == 'audit':
            result = audit(args.run_dir)
        elif args.command == 'recover':
            result = recover(args.run_dir)
        elif args.command == 'status':
            result = {'tasks': [{k: r[k] for k in ('id', 'state', 'reason', 'cost')} for r in Ledger(args.run_dir).rows()]}
        elif args.command == 'stop':
            root = Path(args.run_dir).resolve(); load_manifest(root)
            if not (root / 'STOP').exists():
                write_new(root / 'STOP', b'User requested stop. Do not dispatch new calls.\n')
            result = {'stopping': str(root), 'note': 'A request killed after spawn remains outcome-unknown.'}
        elif args.command == 'clear-stop':
            root = Path(args.run_dir).resolve()
            with run_lock(root):
                load_manifest(root)
                if not args.reason.strip() or any(r['state'] not in ('PLANNED', 'VALIDATED') for r in Ledger(root).rows()):
                    raise ControlError('record a reason and resolve invalid/unknown tasks before clearing STOP')
                (root / 'STOP').unlink(missing_ok=True)
                Ledger(root).event('stop_cleared', {'reason': args.reason})
            result = {'cleared': str(root), 'reason': args.reason}
        else:
            result = render_plan(args.pdf, args.output, args.poppler_bin, args.dpi, args.max_pages)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if isinstance(result, dict) and (result.get('complete') is False or result.get('workflow_complete') is False or result.get('ok') is False):
            return 1
        return 0
    except (ControlError, OSError, ValueError, subprocess.SubprocessError) as exc:
        print(json.dumps({'error': type(exc).__name__, 'message': str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


