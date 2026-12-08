"""從一份原稿產出 12 包預檢 Skill。

原稿：S-script-check/doc-precheck/SKILL.md（共用骨架）、S-script-check/doc-precheck/templates/、
      S-script-check/rules/index.json（12 個標的和狀態）、S-script-check/rules/<標的>/rules.json（規則）
產出：packages/<標的>/SKILL.md、rules.json、templates/；packages/index.json；packages/README.md（總目錄）

用法：python3 tools/build_packages.py
改骨架或規則後重跑一次，12 包會一起更新。不要直接改 packages/ 底下的檔案（下次產出會被蓋掉）。
"""
import json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "S-script-check")
OUT = os.path.join(ROOT, "packages")
RAW = "https://raw.githubusercontent.com/minleeivan-rgb/skill-test-/main"
OLD_BASE = RAW + "/S-script-check"
NEW_BASE = RAW + "/packages"
LAW_NAME = {"個資": "個人資料保護", "消保": "消費者保護", "洗防": "洗錢防制"}


def rep(s, old, new, count=1):
    """原稿找不到要換的文字就停下來，避免默默產出錯的包。"""
    n = s.count(old)
    if n != count:
        sys.exit("產出失敗：原稿裡「" + old[:40] + "」出現 " + str(n) + " 次（應該 " + str(count) + " 次）。原稿改過了，請更新 build_packages.py。")
    return s.replace(old, new)


def build_skill(src, t, rules):
    T, ind, law = t["target"], t["industry"], t["law"]
    name = rules.get("target_name") if rules else ind + "・" + LAW_NAME[law]
    s = src
    # 1. 名稱和說明
    s = re.sub(r"^name: doc-precheck$", "name: doc-precheck-" + T.lower(), s, count=1, flags=re.M)
    s = re.sub(r"^description: .*$", "description: 送件前文件預檢（" + name + "，" + T + "）。" + ind + "業者把" + law +
               "相關文件送給數位發展部審查之前，先用自己的 AI 檢查文件齊不齊、核定簽章和日期對不對、必要內容有沒有寫到時使用。這一包只檢查這一個標的。產出兩份報告：業者自己看的 HTML、送件用的 PRO.md。只供參考，正式結果以審查單位為準。",
               s, count=1, flags=re.M)
    s = rep(s, "# 送件前文件預檢 Pre-check（共用骨架）", "# 送件前文件預檢 Pre-check：" + name + "（" + T + "）")
    s = rep(s, "這個 Skill 只寫「怎麼檢查」，每個標的都一樣。\n「檢查什麼」寫在官方網址上的規則檔（rules.json），每次都重新讀取。",
            "這一包只檢查 **" + ind + "＋" + law + "（" + T + "）**。\n「檢查什麼」寫在官方網址上的規則檔（rules.json），每次都重新讀取。\n其他產業或法規請到總目錄下載對應的那一包：`" + NEW_BASE + "/README.md`")
    # 2. 網址
    s = rep(s, "官方規則來源：`" + OLD_BASE + "`", "官方規則來源：`" + NEW_BASE + "/" + T + "`")
    # 3. 第 0 步：標的固定
    old_step = s[s.index("1. 判斷標的（產業＋法規）："):s.index("2. 日期基準：")]
    s = s.replace(old_step,
                  "1. 標的固定為 **" + ind + "＋" + law + "（" + T + "）**，不用判斷，也不用問業者。\n"
                  "   - 業者還沒上傳檔案：只說一句「請上傳要送的所有檔案（可以打包成一個壓縮檔）」，等業者上傳。\n"
                  "   - 業者說的，或自評表標題、檔名寫的是別的產業或法規：照「停止時怎麼說」停止。〔原因〕寫「這一包只檢查" + ind + "＋" + law +
                  "，你的文件看起來是〔看到的產業＋法規〕」；〔下一步〕寫「到總目錄下載〔產業＋法規〕那一包：" + NEW_BASE + "/README.md」。\n"
                  "   一次只檢查**一家公司**。業者要檢查好幾家公司，就一家一家做，每次各出一份報告；不可以寫程式一次批次跑好幾家。\n")
    s = rep(s, "3. 打開 `" + OLD_BASE + "/rules/index.json`，找到對應的標的碼（例：第三方支付＋洗防＝`PAY-AML`）。",
            "3. 打開 `" + NEW_BASE + "/index.json`，找到標的碼 `" + T + "`。")
    s = rep(s, "| 找不到標的，或 `status` 不是 `上線` | 〔標的名稱〕的預檢還沒開放 | 開放時間請看官方網站 |",
            "| 找不到標的，或 `status` 不是 `上線`、也不是 `草稿` | 〔標的名稱〕的預檢還沒開放 | 開放時間請看官方網站 |")
    s = rep(s, "| `rules_url` 不是 `" + OLD_BASE + "` 開頭 |", "| `rules_url` 不是 `" + NEW_BASE + "/" + T + "/` 開頭 |")
    s = rep(s, "5. 記下規則表頭的 `target`、`rules_version`、`verify_code`、`total_checks`、`effective_date`。",
            "5. 記下規則表頭的 `target`、`rules_version`、`verify_code`、`total_checks`、`effective_date`。\n"
            "   - `status` 是 `草稿`：告訴業者「這包的規則是草稿，還沒經審查單位確認，結果只能當內部參考」，然後繼續檢查（不停止）；最後在對話裡的結論前再提醒一次。")
    # 4. 第 1 步確認：標的已固定
    s = rep(s, "   - 標的：〔產業〕＋〔法規〕（〔標的碼〕），判斷依據（例：自評表標題）",
            "   - 標的：" + ind + "＋" + law + "（" + T + "，這一包固定）")
    s = rep(s, "   - 業者說標的不對：照業者說的標的回到第 0 步重新讀規則，再確認一次。",
            "   - 業者說標的不對：照「停止時怎麼說」停止，請業者到總目錄下載對的那一包。")
    s = rep(s, "標的、日期基準、檔案對照表，到第 1 步第 4 點**一起**請業者確認。",
            "日期基準、檔案對照表，到第 1 步第 4 點**一起**請業者確認（標的這一包固定）。")
    # 5. 樣板
    s = rep(s, OLD_BASE + "/doc-precheck/templates/", NEW_BASE + "/" + T + "/templates/", count=2)
    if OLD_BASE in s:
        sys.exit("產出失敗：" + T + " 的 SKILL.md 還留著舊網址")
    return s


def main():
    src = open(os.path.join(SRC, "doc-precheck", "SKILL.md"), encoding="utf-8").read()
    idx = json.load(open(os.path.join(SRC, "rules", "index.json"), encoding="utf-8"))
    ver = re.search(r"骨架版本：\*\*([\d.]+)\*\*", src).group(1)
    if ver != idx["skill_latest"]:
        sys.exit("產出失敗：骨架版本 " + ver + " 和 index.json 的 skill_latest " + idx["skill_latest"] + " 不一樣")
    if os.path.isdir(OUT):
        for d in os.listdir(OUT):
            p = os.path.join(OUT, d)
            if os.path.isdir(p):
                shutil.rmtree(p)
    os.makedirs(OUT, exist_ok=True)
    targets = []
    for t in idx["targets"]:
        T = t["target"]
        rp = os.path.join(SRC, "rules", T, "rules.json")
        rules = json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else None
        status = t["status"] if rules else "準備中"
        d = os.path.join(OUT, T)
        os.makedirs(os.path.join(d, "templates"))
        open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8").write(build_skill(src, t, rules))
        for f in ("report.html", "report_pro.md"):
            shutil.copy(os.path.join(SRC, "doc-precheck", "templates", f), os.path.join(d, "templates", f))
        if rules:
            if rules.get("status") != status:
                sys.exit("產出失敗：" + T + " 的 rules.json status（" + str(rules.get("status")) + "）和 index.json（" + status + "）不一樣")
            rules["official_url"] = NEW_BASE + "/" + T + "/rules.json"
            n = len(rules["general_checks"]) + sum(len(i["checks"]) for i in rules["items"])
            if n != rules["total_checks"]:
                sys.exit("產出失敗：" + T + " 規則實際 " + str(n) + " 條，total_checks 寫 " + str(rules["total_checks"]))
            json.dump(rules, open(os.path.join(d, "rules.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        targets.append({"target": T, "industry": t["industry"], "law": t["law"], "status": status,
                        "target_name": rules["target_name"] if rules else t["industry"] + "・" + LAW_NAME[t["law"]],
                        "total_checks": rules["total_checks"] if rules else 0,
                        "rules_version": rules["rules_version"] if rules else "",
                        "skill_url": NEW_BASE + "/" + T + "/SKILL.md",
                        "lite_url": NEW_BASE.replace("/packages", "/packages-lite") + "/" + T + "/SKILL.md",
                        "rules_url": NEW_BASE + "/" + T + "/rules.json"})
    json.dump({"index_version": idx["index_version"], "skill_latest": ver,
               "note": "由 tools/build_packages.py 產出，不要手改。status：上線＝可以預檢；草稿＝規則還沒經審查單位確認，只能內部測試；準備中＝還沒有規則。",
               "targets": targets},
              open(os.path.join(OUT, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    write_readme(targets, ver)
    write_directory_page(targets, ver)
    print("產出完成：骨架 " + ver + "，" + str(len(targets)) + " 包")
    for t in targets:
        print("  " + t["target"].ljust(9) + t["status"] + "  " + str(t["total_checks"]) + " 條")


def write_readme(targets, ver):
    mark = {"上線": "🟢 上線", "草稿": "🟡 草稿", "準備中": "⚪ 準備中"}
    L = ["# 預檢 Skill 總目錄（12 包）", "", "可以點選的版本：`packages/index.html`（點產業和法規，就出現那一包的連結和使用步驟）。", "",
         "每一包只檢查一個標的（產業＋法規）。**業者只拿自己那一包的連結**，貼進 AI 對話框，再上傳要送審的文件。", "",
         "骨架版本：" + ver + "（12 包共用同一份原稿，由程式產出）", "",
         "| 產業 | 法規 | 標的碼 | 狀態 | 規則條數 | 貼給 AI 的連結 |", "|---|---|---|---|---|---|"]
    for t in targets:
        L.append("| " + t["industry"] + " | " + t["law"] + " | " + t["target"] + " | " + mark[t["status"]] + " | " +
                 (str(t["total_checks"]) if t["total_checks"] else "—") + " | " + t["skill_url"] + " |")
    L += ["", "欄位說明：",
          "- **狀態**：🟢 上線＝已用真實業者文件測過，可以給業者用；🟡 草稿＝規則照法規寫好了，還沒經審查單位確認，只能內部測試，報告會寫明是草稿；⚪ 準備中＝還沒有規則，貼了會停下來。",
          "- **規則條數**：這一包會逐條檢查的條數。",
          "- **貼給 AI 的連結**：Claude 付費版貼這一個連結就好；其他 AI 的用法看 repo 首頁 README。", "",
          "怎麼選：看要送審的是哪一種業務（網路廣告平臺、電商、第三方支付、網路連線遊戲）、哪一類法規（個資、消保、洗防），找到同一列。", ""]
    open(os.path.join(OUT, "README.md"), "w", encoding="utf-8").write("\n".join(L))


def write_directory_page(targets, ver):
    """總目錄網頁：packages/index.html（業者點產業和法規，拿那一包的連結）。"""
    tpl = open(os.path.join(ROOT, "tools", "directory_template.html"), encoding="utf-8").read()
    data = json.dumps({"skill_latest": ver, "targets": targets}, ensure_ascii=False).replace("</", "<\\/")
    if tpl.count("__DATA__") != 1:
        sys.exit("產出失敗：總目錄樣板的 __DATA__ 不是剛好 1 個")
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(tpl.replace("__DATA__", data))


if __name__ == "__main__":
    main()
