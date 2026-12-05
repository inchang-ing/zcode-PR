import json, subprocess, time, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, 'pr_state.json')
OUT = os.path.join(ROOT, 'tools', '_scan_all.json')

d = json.load(open(STATE))
open_prs = []
for k, v in d.items():
    if v.get('state') == 'OPEN':
        owner, rest = k.split('/', 1)
        name, num = rest.rsplit('#', 1)
        open_prs.append((owner, name, int(num)))
present = {(o, n, nm) for o, n, nm in open_prs}
for e in [('explodinggradients', 'ragas', 3074)]:
    if e not in present:
        open_prs.append(e)
print(f"OPEN PR 总数: {len(open_prs)}")

BATCH = 10
out = {}
for bi in range(0, len(open_prs), BATCH):
    batch = open_prs[bi:bi + BATCH]
    frags = [f'a{i}: repository(owner:"{o}",name:"{n}"){{pullRequest(number:{num}){{reviewDecision mergeStateStatus mergeable state}}}}'
             for i, (o, n, num) in enumerate(batch)]
    query = 'query{' + ''.join(frags) + '}'
    ok = False
    for attempt in range(4):
        r = subprocess.run(['gh', 'api', 'graphql', '-f', f'query={query}'], capture_output=True, text=True)
        if r.returncode == 0 and 'errors' not in r.stdout:
            try:
                res = json.loads(r.stdout)
                for i, (o, n, num) in enumerate(batch):
                    out[f'{o}/{n}#{num}'] = res['data'][f'a{i}']['pullRequest']
                ok = True
                break
            except Exception as ex:
                print(f"  [batch {bi}] parse err: {ex}")
        time.sleep(3 + attempt * 3)
    print(f"  [batch {bi}] {'ok' if ok else 'FAILED'}")
    time.sleep(1.2)

try:
    json.dump(out, open(OUT, 'w'), indent=1)
except Exception as ex:
    print("(skip dump:", ex, ")")
print("reviewDecision:", dict(collections.Counter(v.get('reviewDecision') for v in out.values())))
print("mergeStateStatus:", dict(collections.Counter(v.get('mergeStateStatus') for v in out.values())))
print("总覆盖:", len(out))
for tag, cond in [("CHANGES_REQUESTED", lambda v: v.get('reviewDecision') == 'CHANGES_REQUESTED'),
                  ("DIRTY", lambda v: v.get('mergeStateStatus') == 'DIRTY'),
                  ("BEHIND", lambda v: v.get('mergeStateStatus') == 'BEHIND'),
                  ("非OPEN", lambda v: v.get('state') != 'OPEN')]:
    print(f"=== {tag} ===")
    for k, v in out.items():
        if cond(v):
            print(" ", k, "|", v.get('mergeStateStatus'), "|", v.get('reviewDecision'), "|", v.get('state'))
