"""用法：python3 grade_key.py key.json 報告_PRO.md
對照測試資料的答案（每條規則：問題／正常／不適用／人工，或可接受的幾種），算漏抓、多抓。
"""
import json, re, sys

MAP = {"通過": "正常", "必須修正": "問題", "建議修正": "問題", "需要人工確認": "人工", "不適用": "不適用"}
k = json.load(open(sys.argv[1], encoding="utf-8"))
R = {}
for l in open(sys.argv[2], encoding="utf-8"):
    m = re.match(r"\|\s*([A-Z]+-[A-Z]+-[\w-]+)\s*\|\s*([^|]+?)\s*\|", l)
    if m and m.group(2) in MAP:
        R[m.group(1)] = m.group(2)
ok = miss = extra = manual_on_problem = other = 0
rows = []
for cid, want in k["key"].items():
    want = want if isinstance(want, list) else [want]
    got = MAP.get(R.get(cid, ""), "沒有結果")
    if got in want:
        ok += 1
        continue
    if "問題" in want and got == "正常":
        miss += 1; tag = "漏抓"
    elif "問題" in want and got == "人工":
        manual_on_problem += 1; tag = "標給人看"
    elif "正常" in want and got == "問題":
        extra += 1; tag = "多抓"
    else:
        other += 1; tag = "其他"
    rows.append((tag, cid, "答案 " + "/".join(want), "AI " + R.get(cid, "沒有結果"), k.get("why", {}).get(cid, "")))
n = len(k["key"])
print(sys.argv[2].split("/")[-1], "條數", len(R), "/", n)
print("  對 %d／漏抓 %d／多抓 %d／標給人看 %d／其他 %d" % (ok, miss, extra, manual_on_problem, other))
for r in sorted(rows):
    print("   ", *r)
