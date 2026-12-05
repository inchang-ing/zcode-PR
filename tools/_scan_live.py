import json, subprocess, time, collections

def sh(args):
    return subprocess.run(args, capture_output=True, text=True)

# 1) 拉实时 OPEN PR 列表
r = sh(['gh','api','search/issues?q=is:pr+author:inchang-ing+state:open&per_page=100&sort=updated'])
if r.returncode != 0:
    print("search err:", r.stderr[:200]); raise SystemExit(1)
items = json.loads(r.stdout)['items']
prs = []
for it in items:
    repo = it['repository_url'].split('repos/',1)[1]
    if repo.startswith('inchang-ing/'):
        continue  # 跳过个人仓
    prs.append((repo.split('/',1)[0], repo.split('/',1)[1], it['number']))
print(f"外部 OPEN PR: {len(prs)}")

# 2) 批量 GraphQL 扫描
BATCH = 10
out = {}
for bi in range(0, len(prs), BATCH):
    batch = prs[bi:bi+BATCH]
    frags = [f'a{i}: repository(owner:"{o}",name:"{n}"){{pullRequest(number:{num}){{reviewDecision mergeStateStatus mergeable state title}}}}'             for i,(o,n,num) in enumerate(batch)]
    query = 'query{' + ''.join(frags) + '}'
    ok=False
    for attempt in range(4):
        rr = sh(['gh','api','graphql','-f',f'query={query}'])
        if rr.returncode==0 and 'errors' not in rr.stdout:
            try:
                res=json.loads(rr.stdout)
                for i,(o,n,num) in enumerate(batch):
                    out[f'{o}/{n}#{num}']=res['data'][f'a{i}']['pullRequest']
                ok=True; break
            except Exception as ex:
                print(f"  [b{bi}] parse err {ex}")
        time.sleep(3+attempt*3)
    print(f"  [b{bi}] {'ok' if ok else 'FAILED'}")
    time.sleep(1.0)

print("reviewDecision:", dict(collections.Counter(v.get('reviewDecision') for v in out.values())))
print("mergeStateStatus:", dict(collections.Counter(v.get('mergeStateStatus') for v in out.values())))
print("总覆盖:", len(out))
for tag, cond in [("CHANGES_REQUESTED", lambda v: v.get('reviewDecision')=='CHANGES_REQUESTED'),
                  ("DIRTY", lambda v: v.get('mergeStateStatus')=='DIRTY'),
                  ("BEHIND", lambda v: v.get('mergeStateStatus')=='BEHIND'),
                  ("非OPEN", lambda v: v.get('state')!='OPEN')]:
    print(f"=== {tag} ===")
    for k,v in out.items():
        if cond(v):
            print(" ", k, "|", v.get('mergeStateStatus'), "|", v.get('reviewDecision'), "|", v.get('state'))
