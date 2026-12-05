import json, subprocess, time, collections, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def gh_api(args, retries=4, base=8):
    for attempt in range(retries):
        r = subprocess.run(['gh', 'api'] + args, capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout
        if '502' in r.stderr or 'rate' in r.stderr.lower() or 'secondary' in r.stderr.lower():
            print(f"  [retry {attempt+1}] {r.stderr[:120].strip()}")
            time.sleep(base * (attempt + 1))
            continue
        raise RuntimeError(r.stderr)
    raise RuntimeError("retry exhausted: " + str(args))

# 1) 拉完整 OPEN PR 列表
print("拉取 OPEN PR 列表 ...")
raw = gh_api(['search/issues?q=is:pr+author:inchang-ing+state:open&per_page=100&sort=updated', '--jq', '.items'])
items = json.loads(raw)
prs = []
for it in items:
    repo = it['repository_url'].split('/repos/')[1]
    owner = repo.split('/')[0]
    if owner == 'inchang-ing':
        continue  # 排除个人仓 PR（非外部贡献）
    prs.append((repo, it['number']))
print(f"外部 OPEN PR 数: {len(prs)}")

# 2) 分批 GraphQL 状态（小批次 + 502 重试）
BATCH = 12
out = {}
for bi in range(0, len(prs), BATCH):
    batch = prs[bi:bi + BATCH]
    frags = []
    for i, (o, num) in enumerate(batch):
        own, nm = o.split('/')
        frags.append(
            f'a{i}: repository(owner:"{own}",name:"{nm}"){{pullRequest(number:{num}){{reviewDecision mergeStateStatus mergeable state}}}}'
        )
    q = 'query{' + ''.join(frags) + '}'
    ok = False
    for attempt in range(4):
        r = subprocess.run(['gh', 'api', 'graphql', '-f', f'query={q}'], capture_output=True, text=True)
        if r.returncode == 0:
            try:
                res = json.loads(r.stdout)
            except Exception:
                res = None
            if res and 'errors' not in res:
                for i, (o, num) in enumerate(batch):
                    out[f'{o}#{num}'] = res['data'][f'a{i}']['pullRequest']
                ok = True
                break
        print(f"  [batch {bi} retry {attempt+1}] rc={r.returncode} {r.stderr[:120].strip()}")
        time.sleep(8 * (attempt + 1))
    if not ok:
        print(f"  [batch {bi}] 跳过（重试失败）")
    time.sleep(4)

respath = os.path.join(ROOT, 'tools', '_full_scan.json')
json.dump(out, open(respath, 'w'), indent=1)

# 3) 汇总
print("\n=== reviewDecision 分布 ===")
c = collections.Counter(v.get('reviewDecision') for v in out.values())
for k, n in c.most_common():
    print(f"  {k}: {n}")
print("=== mergeStateStatus 分布 ===")
c2 = collections.Counter(v.get('mergeStateStatus') for v in out.values())
for k, n in c2.most_common():
    print(f"  {k}: {n}")

print("\n=== 需动作项 ===")
for k, v in out.items():
    ms = v.get('mergeStateStatus'); rd = v.get('reviewDecision'); st = v.get('state')
    if st != 'OPEN':
        print(f"  [非OPEN] {k}: {st} / {rd}")
    elif ms in ('DIRTY', 'BEHIND', 'CONFLICTING'):
        print(f"  [冲突/落后] {k}: {ms} / {rd}")
    elif rd == 'CHANGES_REQUESTED':
        print(f"  [CHANGES_REQUESTED] {k}: {ms}")
print("done ->", respath)
