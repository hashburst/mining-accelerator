"""One local AI1 cycle with expiring, atomic output for the Node policy adapter."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import stat
import tempfile
import time

# Load the sibling distribution only. The operator owns the immutable program directory.
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import accelerator as engine


def evaluate(inputs, now):
    if engine.VERSION != '0.1.4':
        raise ValueError('unsupported engine')
    policy = engine.read_json(inputs / 'policy.json')
    market = engine.read_json(inputs / 'market.json')
    with closing(engine.existing_database(inputs / 'history.sqlite')) as db:
        db.execute('BEGIN')
        if db.execute('PRAGMA quick_check').fetchall() != [('ok',)]:
            raise ValueError('history integrity')
        plan = engine.recommend(db, policy, market, now)
        health = {w: (t, h) for w, t, h in db.execute('SELECT worker,collected,healthy FROM worker_health')}
    if (plan['mode'] != 'shadow' or plan['apply_supported'] is not False
            or plan['schema'] != 'hashburst-accelerator-shadow-v1'):
        raise ValueError('unexpected engine contract')
    expiry = min(plan['expires_at'], market['expires_at'], now + 90)
    for row in plan['decisions']:
        if row['action'] == 'hold':
            continue
        if row['action'] != 'recommend_profile':
            raise ValueError('unknown action')
        observed, healthy = health[row['worker']]
        if healthy != 1 or max(observed, row['sampled']) > now:
            raise ValueError('worker clock or health')
        expiry = min(expiry, min(observed, row['sampled']) + policy['max_age_seconds'])
    if market['observed_at'] > now or expiry <= now:
        raise ValueError('expired observation')
    plan['expires_at'] = expiry
    return plan


def publish(inputs, output, clock=time.time):
    output = Path(output).absolute()
    info = output.lstat()
    if (output.resolve() != output or not stat.S_ISDIR(info.st_mode)
            or info.st_uid != os.geteuid() or stat.S_IMODE(info.st_mode) != 0o700):
        raise ValueError('private output directory required')
    dest = output / 'recommendations.json'
    # systemd serializes the one-shot service. Withdraw the old publication before reading.
    dest.unlink(missing_ok=True)
    plan = evaluate(Path(inputs), int(clock()))
    raw = (engine.canonical(plan) + '\n').encode()
    if len(raw) > engine.MAX_BYTES:
        raise ValueError('report too large')
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        pending = Path(tmp) / 'new'
        with pending.open('xb') as f:
            os.fchmod(f.fileno(), 0o600)
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        if not plan['created_at'] <= int(clock()) < plan['expires_at']:
            raise ValueError('publication expired')
        os.replace(pending, dest)
    return dict(observed=len(plan['decisions']), expires_at=plan['expires_at'],
                recommended=sum(d['action'] == 'recommend_profile' for d in plan['decisions']),
                production_apply=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(publish(args.inputs, args.output), sort_keys=True))
    except Exception:
        raise SystemExit('AI1 cycle unavailable. No application attempted.') from None
