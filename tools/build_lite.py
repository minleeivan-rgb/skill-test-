"""產出免費版精簡包：packages-lite/<標的>/SKILL.md（一個檔案，規則表和程式都放在裡面）。
用法：python3 tools/build_lite.py
來源：packages/<標的>/rules.json（附件表、自評表欄位）＋ tools/lite/lite_template.md ＋ tools/lite/lite_program.py"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = open(os.path.join(ROOT, "tools/lite/lite_template.md"), encoding="utf-8").read()
PROG = open(os.path.join(ROOT, "tools/lite/lite_program.py"), encoding="utf-8").read()
ONCE = open(os.path.join(ROOT, "tools/lite/once_program.py"), encoding="utf-8").read()
SAVE = open(os.path.join(ROOT, "tools/lite/save_program.py"), encoding="utf-8").read()
index = json.load(open(os.path.join(ROOT, "packages/index.json"), encoding="utf-8"))
OUTDIR = os.path.join(ROOT, "packages-lite")
os.makedirs(OUTDIR, exist_ok=True)
rows = []
for t in index["targets"]:
    T = t["target"]
    r = json.load(open(os.path.join(ROOT, "packages", T, "rules.json"), encoding="utf-8"))
    items = []
    for it in r["items"]:
        grp = it["condition"] + ("（" + it["group"] + "）" if it.get("group") else "")
        sign = [c["title"] for c in it["checks"] if any(k in c["title"] for k in ("核定", "簽章", "用印", "簽名", "核章"))]
        items.append("| %s | %s | %s | %s | %s | %s | %s |" % (
            it.get("no", it["id"]), it["name"], grp,
            ("✓ " + sign[0] + ("（B 路線：簽署頁常在中間，首末頁看不到就判需要人工確認，不判必須修正）" if any(k in it["name"] for k in ("契約", "財務", "財報")) else "")) if sign else "—",
            "、".join(it.get("self_check") or []) or "—",
            "、".join(it.get("formats") or []) or "—", it.get("not_applicable_when") or "—"))
    signs = [str(it.get("no", it["id"])) for it in r["items"] if any(any(k in c["title"] for k in ("核定", "簽章", "用印", "簽名", "核章")) for c in it["checks"])]
    signlist = ("附件 " + "、".join(signs)) if signs else "沒有（這一包的附件都不用檢查核定簽章，a～c 只看自評表）"
    checks = [c for it in r["items"] for c in it["checks"]] + r.get("general_checks", [])
    ncontent = sum(1 for c in checks if c.get("type") == "內容")
    g1 = next((g["how"] for g in r.get("general_checks", []) if g["id"].endswith("-G1")), "基本資料欄位有沒有填。")
    s = (TPL.replace("__TNAME__", r.get("target_name", T)).replace("__T__", T)
         .replace("__RVER__", r.get("rules_version", "")).replace("__NCONTENT__", str(ncontent))
         .replace("__G1HOW__", g1).replace("__SIGNLIST__", signlist).replace("__ITEMS__", "\n".join(items)).replace("__PROGRAM__", PROG).replace("__ONCE__", ONCE).replace("__SAVE__", SAVE))
    assert "__" not in s.replace("__init__", "").replace("__main__", "").replace("__MACOSX", ""), T
    os.makedirs(os.path.join(OUTDIR, T), exist_ok=True)
    open(os.path.join(OUTDIR, T, "SKILL.md"), "w", encoding="utf-8").write(s)
    rows.append((T, t["industry"], t["law"], t["status"], len(s.encode("utf-8")), ncontent))
    print("  %-8s %s  %6d bytes  內容 %d 條沒查" % (T, t["status"], len(s.encode("utf-8")), ncontent))
md = ["# 免費版精簡包 Lite", "",
      "給免費版 AI 用：只查缺件、格式、漏簽漏日期漏填，不看內容。每包只有一個 SKILL.md（附件表和程式都在裡面），貼一個網址就能用。", "",
      "| 標的 | 產業 | 法規 | 狀態 | 檔案大小 | 沒查的內容條數 | 網址 |", "|---|---|---|---|---|---|---|"]
for T, ind, law, stt, size, nc in rows:
    md.append("| %s | %s | %s | %s | %d KB | %d | https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main/packages-lite/%s/SKILL.md |"
              % (T, ind, law, stt, size // 1024, nc, T))
md += ["", "產出程式：`tools/build_lite.py`（來源：packages/<標的>/rules.json、tools/lite/）。改了規則或程式，重跑一次 12 包一起更新。"]
open(os.path.join(OUTDIR, "README.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
