import json, subprocess, time, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, 'pr_state.json')
SCAN = os.path.join(ROOT, 'tools', '_review_scan.json')

d = json.load(open(STATE))
open_prs = []
for k, v in d.items():
    if v.get('state') == 'OPEN':
        owner, rest = k.split('/', 1)
        name, num = rest.rsplit('#', 1)
        open_prs.append((owner, name, int(num)))
extra = [('explodinggradients', 'ragas', 3074)]
present = {(o, n, nm) for o, n, nm in open_prs}
for e in extra:
    if e not in present:
        open_prs.append(e)

have = {}
if os.path.exists(SCAN):
    have = json.load(open(SCAN))
todo = [(o, n, nm) for (o, n, nm) in open_prs if f'{o}/{n}#{nm}' not in have]
print(f"已覆盖 {len(have)}，待补 {len(todo)}")

BATCH = 20
done = 0
for bi in range(0, len(todo), BATCH):
    batch = todo[bi:bi + BATCH]
    frags = []
    for i, (o, n, num) in enumerate(batch):
        frags.append(
            f'a{i}: repository(owner:"{o}",name:"{n}"){{pullRequest(number:{num}){{reviewDecision mergeStateStatus mergeable state}}}}'
        )
    query = 'query{' + ''.join(frags) + '}'
    qf = '/tmp/_q2.graphql'
    open(qf, 'w').write(query)
    ok = False
    for attempt in range(3):
        r = subprocess.run(['gh', 'api', 'graphql', '-F', f'query=@{qf}'],
                           capture_output=True, text=True)
        if r.returncode == 0 and 'errors' not in r.stdout:
            try:
                res = json.loads(r.stdout)
                for i, (o, n, num) in enumerate(batch):
                    node = res['data'][f'a{i}']['pullRequest']
                    have[f'{o}/{n}#{num}'] = node
                print(f"  [batch {bi}] ok {len(batch)} (attempt {attempt+1})")
                ok = True
                break
            except Exception as ex:
                print(f"  [batch {bi}] parse err: {ex}")
        time.sleep(4 + attempt * 3)
    if not ok:
        print(f"  [batch {bi}] FAILED after retries (含 {batch[0]}..{batch[-1]})")
    time.sleep(2)

json.dump(have, open(SCAN, 'w'), indent=1)
print("done, 总覆盖:", len(have))
