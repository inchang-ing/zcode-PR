#!/usr/bin/env python3
# 批量查所有 OPEN PR 的 mergeableState,挑出需要 rebase/解冲突的(BEHIND/CONFLICTING/BLOCKED/DIRTY)
import json, subprocess, time, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]
STATE = json.load(open(ROOT / 'pr_state.json'))
prs = []
for k, v in STATE.items():
    if v.get('state') == 'OPEN':
        rep, num = k.rsplit('#', 1)
        prs.append((rep, int(num)))

def run(q):
    r = subprocess.run(['gh', 'api', 'graphql', '-f', f'query={q}'],
                       capture_output=True, text=True, timeout=180)
    return r.stdout

def chunks(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i:i+n]

out = {}
for bi, batch in enumerate(chunks(prs, 20)):
    aliases = []
    for i, (rep, num) in enumerate(batch):
        owner, name = rep.split('/')
        aliases.append(
            f'a{i}: repository(owner:"{owner}", name:"{name}"){{ pullRequest(number:{num}){{ mergeStateStatus reviewDecision }} }}')
    q = 'query{' + ''.join(aliases) + '}'
    res = run(q)
    try:
        d = json.loads(res).get('data', {})
    except Exception:
        print('ERR batch', bi, res[:200]); time.sleep(3); continue
    for i, (rep, num) in enumerate(batch):
        node = (d.get(f'a{i}') or {}).get('pullRequest')
        if node:
            out[f'{rep}#{num}'] = node
            ms = node.get('mergeStateStatus')
            if ms in ('BEHIND', 'CONFLICTING', 'BLOCKED', 'DIRTY'):
                print('ACTION', rep, num, ms, node.get('reviewDecision'))
    time.sleep(2)

json.dump(out, open(ROOT / 'tools' / '_behind_result.json', 'w'), indent=1)
print('DONE total', len(out))
