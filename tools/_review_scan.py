import json, subprocess, time, collections, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, 'pr_state.json')
d = json.load(open(STATE))

open_prs = []
for k, v in d.items():
    if v.get('state') == 'OPEN':
        owner, rest = k.split('/', 1)
        name, num = rest.rsplit('#', 1)
        open_prs.append((owner, name, int(num)))

# 补 10-28 之后可能新开的 PR
extra = [('explodinggradients', 'ragas', 3074)]
present = {(o, n, nm) for o, n, nm in open_prs}
for e in extra:
    if e not in present:
        open_prs.append(e)

print(f"OPEN PR 候选数: {len(open_prs)}")

BATCH = 35
out = {}
for bi in range(0, len(open_prs), BATCH):
    batch = open_prs[bi:bi + BATCH]
    frags = []
    for i, (o, n, num) in enumerate(batch):
        frags.append(
            f'a{i}: repository(owner:"{o}",name:"{n}"){{pullRequest(number:{num}){{reviewDecision mergeStateStatus mergeable state}}}}'
        )
    query = 'query{' + ''.join(frags) + '}'
    qf = '/tmp/_q.graphql'
    with open(qf, 'w') as f:
        f.write(query)
    r = subprocess.run(['gh', 'api', 'graphql', '-F', f'query=@{qf}'],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(f"  [batch {bi}] gh err: {r.stderr[:200]}")
        time.sleep(3)
        continue
    try:
        res = json.loads(r.stdout)
    except Exception as ex:
        print(f"  [batch {bi}] json err: {ex} :: {r.stdout[:200]}")
        continue
    if 'errors' in res:
        print(f"  [batch {bi}] graphql err: {str(res['errors'])[:200]}")
        time.sleep(3)
        continue
    for i, (o, n, num) in enumerate(batch):
        node = res['data'][f'a{i}']['pullRequest']
        out[f'{o}/{n}#{num}'] = node
    print(f"  [batch {bi}] ok {len(batch)}")
    time.sleep(2)

respath = os.path.join(ROOT, 'tools', '_review_scan.json')
json.dump(out, open(respath, 'w'), indent=1)

c = collections.Counter(v.get('reviewDecision') for v in out.values())
print("reviewDecision 分布:", dict(c))
c2 = collections.Counter(v.get('mergeStateStatus') for v in out.values())
print("mergeStateStatus 分布:", dict(c2))
print("=== CHANGES_REQUESTED (需我改) ===")
for k, v in out.items():
    if v.get('reviewDecision') == 'CHANGES_REQUESTED':
        print(" ", k, "|", v.get('mergeStateStatus'))
print("=== DIRTY (冲突) ===")
for k, v in out.items():
    if v.get('mergeStateStatus') == 'DIRTY':
        print(" ", k)
print("=== 非 OPEN (已合/关) ===")
for k, v in out.items():
    if v.get('state') != 'OPEN':
        print(" ", k, v.get('state'))
print("done, 写:", respath)
