"""用法：python3 grade.py A|C|D 報告1 [報告2]（PRO.md 或 HTML）
對照初審 16 項評分；給兩份時列出兩次判得不一樣的規則。"""
import re, sys
from collections import Counter

M = {'1.1': ['01'], '2.2': ['03'], '2.5': ['06'], '3.1': ['07'], '3.2': ['08'], '3.3': ['09'], '3.5': ['11'],
     '4.x': ['12'], '5.1': ['13-2'], '6.2': ['16-2'],
     '2.1': ['02'], '2.3': ['20'], '2.4': ['05'], '3.4': ['10'], '6.1': ['14-3'], '6.3': ['19']}
BAD = {'1.1', '2.2', '2.5', '3.1', '3.2', '3.3', '3.5', '4.x', '5.1', '6.2'}
if sys.argv[1] == 'D':
    M = {'1.1': ['01'], '2.1': ['02'], '2.2': ['03'], '2.3': ['20'], '2.4': ['04', '05'], '2.5': ['06'], '3.1': ['07'],
         '3.2': ['08'], '3.3': ['09'], '3.4': ['10'], '3.5': ['11'], '4.x': ['12'], '5.1': ['13-2'], '6.1': ['14-3'],
         '6.2': ['16-2'], '6.3': ['19']}
    BAD = {'1.1', '2.2', '3.1'}
if sys.argv[1] == 'C':
    M = {'1.1': ['01'], '2.1': ['02'], '2.2': ['03'], '2.3': ['20'], '2.4': ['04', '05'], '2.5': ['06'], '3.1': ['07'],
         '3.2': ['08'], '3.3': ['09'], '3.4': ['10'], '3.5': ['11'], '4.x': ['12'], '5.1': ['13-2'], '6.1': ['14-3'],
         '6.2': ['16-2'], '6.3': ['19']}
    BAD = {'1.1', '3.1', '3.2', '3.4', '3.5'}
OK = ('通過', '必須修正', '建議修正', '需要人工確認', '不適用')


def load(p):
    R = {}
    if p.endswith('.html'):
        h = open(p, encoding='utf-8').read()
        import json
        m = re.search(r'<script type="application/json" id="report-data">(.*?)</script>', h, re.S)
        try:
            def walk(o):
                if isinstance(o, dict):
                    if str(o.get('id', '')).startswith('PAY-AML-') and o.get('result') in OK:
                        R[o['id']] = o['result']
                    for v in o.values(): walk(v)
                elif isinstance(o, list):
                    for v in o: walk(v)
            walk(json.loads(m.group(1)))
        except Exception:
            # 讀不到 JSON 時退回逐筆找（欄位順序不拘）
            for blk in re.findall(r'\{[^{}]*"id"\s*:\s*"PAY-AML-[^{}]*\}', h):
                i = re.search(r'"id"\s*:\s*"(PAY-AML-[\w-]+)"', blk); v = re.search(r'"result"\s*:\s*"([^"]+)"', blk)
                if i and v: R[i.group(1)] = v.group(1)
        fp = re.search(r'"total_fp"\s*:\s*"([0-9a-f]{16})"', h)
        return R, (fp.group(1) if fp else '?')
    for l in open(p, encoding='utf-8'):
        m = re.match(r'\|\s*(PAY-AML-[\w-]+)\s*\|\s*([^|]+?)\s*\|', l)
        if m and m.group(2) in OK:
            R[m.group(1)] = m.group(2)
    fp = re.search(r'total_fing(?:er)?print["\s:：]*"?([0-9a-f]{16})', open(p, encoding='utf-8').read())
    return R, (fp.group(1) if fp else '?')


def grade(R):
    c = Counter(); notes = []
    for k, pf in M.items():
        rs = [v for i, v in R.items() if any(i.startswith('PAY-AML-' + p) for p in pf)]
        bad = any(x in ('必須修正', '建議修正') for x in rs); man = '需要人工確認' in rs
        if k in BAD:
            g = '一致' if bad else ('標給人看' if man else '漏抓')
        else:
            g = '多抓' if bad else ('標給人看' if man else '一致')
        c[g] += 1
        if g != '一致':
            notes.append(f'{k} {g} {[(i, v) for i, v in R.items() if any(i.startswith("PAY-AML-" + p) for p in pf) and v != "通過"]}')
    return c, notes


FILES = sys.argv[2:]
runs = [load(p) for p in FILES]
for p, (R, fp) in zip(FILES, runs):
    c, notes = grade(R)
    print(p.split('/')[-1], '條數', len(R), '指紋', fp, dict(Counter(R.values())))
    print('  一致/標給人看/多抓/漏抓 =', c['一致'], c['標給人看'], c['多抓'], c['漏抓'])
    for n in notes:
        print('   ', n)
if len(runs) == 2:
    a, b = runs[0][0], runs[1][0]
    d = [i for i in a if a.get(i) != b.get(i)]
    print('兩次不同', len(d))
    for i in d:
        print(' ', i, a.get(i), '->', b.get(i))
