# 預檢依據核對程式 CHK-0.4（請一字不改地執行；第 3 步判完全部條數後執行，印出「=== 核對通過 ===」才可以做第 4 步）
import os, re, json, glob, unicodedata
VER = "CHK-0.4"
ROOTS = ["/mnt/data", "/mnt/user-data/uploads"]
OUT = "/mnt/data/_ocr" if os.path.isdir("/mnt/data") and os.access("/mnt/data", os.W_OK) else "/tmp/_ocr"
RES = [p for p in ["/mnt/data/_results.json", "/tmp/_results.json", "_results.json"] if os.path.exists(p)]
NEG = re.compile(r"沒有|找不到|未找到|未填|空白|未見|沒看到|未看到|沒寫|未寫|沒列|未列|未記載|未載明|未附|缺|未提供|未含|不存在")
SKIP = re.compile(r"補件時這一條也要做到|補上後這一條要再檢查")
OKMARK = "看圖確認"


RAD = str.maketrans("⺠⻑⻝⻞⻄⻅⻆⺟⺩⻘⻤⻨⻩⻫⻬⻭⻮⻯⻰⻳⺮⺼⻊⻗⻙⻛⻜⻢⻣⻥⻦⻧", "民長食食西見角母王青鬼麥黃齊齊齒齒龍龍龜竹月足雨韋風飛馬骨魚鳥鹵")


def norm(s):
    s = unicodedata.normalize("NFKC", s).translate(RAD).replace("臺", "台")
    s = "".join(chr(ord(c) - 0xFEE0) if "！" <= c <= "～" else c for c in s)
    return re.sub(r"[^0-9A-Za-z一-鿿]", "", s)


print("=== 預檢依據核對 " + VER + " ===")
pages = {}
for f in glob.glob(os.path.join(OUT, "*.txt")):
    name = os.path.basename(f)[:-4]
    for blk in open(f, encoding="utf-8").read().split("\n=== ")[1:]:
        m = re.match(r"(.*?) 第 (\d+) 頁", blk)
        if m:
            pages.setdefault(name, {})[int(m.group(2))] = norm(blk.split("\n", 1)[1] if "\n" in blk else "")
if not pages:
    try:
        from pypdf import PdfReader
        for root in ROOTS:
            for d, _, fs in os.walk(root):
                if os.path.realpath(d).startswith(os.path.realpath(OUT)):
                    continue
                for f in fs:
                    if f.lower().endswith(".pdf") and f not in pages:
                        try:
                            rd = PdfReader(os.path.join(d, f))
                            if rd.is_encrypted:
                                rd.decrypt("")
                            pages[f] = {i + 1: norm(pg.extract_text() or "") for i, pg in enumerate(rd.pages)}
                        except Exception:
                            pass
    except Exception:
        pass
    if pages:
        print("（沒有文字辨識的文字檔，改讀 PDF 本身的文字層；圖片檔沒有核對到）")
if not RES:
    print("找不到 _results.json：請先照第 3 步把每一條的結果存進 _results.json（位置照 Skill 第 3 步寫的），再執行一次。")
elif not pages:
    print("找不到可以核對的文字（沒有文字辨識的文字檔，PDF 也沒有文字層）：直接做第 4 步。")
    print("=== 核對通過 ===")
else:
    data = json.load(open(RES[0], encoding="utf-8"))
    results = data.get("results", data) if isinstance(data, dict) else data
    names = sorted(pages)

    def files_for(ref):
        r = norm(ref)
        m = re.match(r"附件(\d+)$", r)
        out = []
        for n in names:
            nn = norm(n)
            if m:
                if re.match(r"附件" + m.group(1) + r"(?!\d)", nn):
                    out.append(n)
            elif r and (r in nn or nn.startswith(r)):
                out.append(n)
        return out

    stems = sorted({re.sub(r"\.(pdf|png|jpe?g)$", "", n, flags=re.I) for n in names}, key=len, reverse=True)
    FREF = re.compile("|".join(re.escape(s) + r"(?:\.pdf|\.png|\.jpe?g)?" for s in stems) +
                      r"|附件\s*\d+(?!\d)|附件\.組織圖|自評表")
    PREF = re.compile(r"第\s*([0-9０-９][0-9０-９～~、,，\-\s]*)\s*頁")
    QREF = re.compile(r"「([^「」]{2,80})」|“([^“”]{2,80})”")
    NREF = re.compile(r"\d[\d,]{3,}\d")

    def parse_pages(s):
        s = "".join(chr(ord(c) - 0xFEE0) if "０" <= c <= "９" else c for c in s)
        got = set()
        for a, b in re.findall(r"(\d+)\s*(?:[～~\-]\s*(\d+))?", s):
            a = int(a)
            b = int(b) if b else a
            got |= set(range(a, min(b, a + 60) + 1))
        return got

    def where(q, fl):
        hit = []
        for n in fl:
            for p, t in pages.get(n, {}).items():
                if q in t:
                    hit.append((n, p))
        return hit

    def fuzzy_in(q, fl, pg):
        if len(q) < 5:
            return False
        grams = {q[i:i + 2] for i in range(len(q) - 1)}
        for n in fl:
            for p, t in pages.get(n, {}).items():
                if pg and not any(abs(p - x) <= 1 for x in pg):
                    continue
                if sum(1 for g in grams if g in t) >= 0.75 * len(grams):
                    return True
        return False

    bad, negs, nq, nn_ = [], [], 0, 0
    for r in results:
        rid, res, seen = r.get("id", "?"), r.get("result", ""), r.get("seen", "") or ""
        segs = re.split(r"[；;。\n]", seen)
        pos, cur_f, cur_p = 0, None, set()
        for seg in segs:
            marked = OKMARK in seg or "搜尋" in seg
            qspans = [(m.start(), m.end(), m.group(1) or m.group(2)) for m in QREF.finditer(seg)]
            ev = []
            for m in FREF.finditer(seg):
                if not any(a <= m.start() < b for a, b, _ in qspans):
                    ev.append((m.start(), "f", m.group(0)))
            for m in PREF.finditer(seg):
                if not any(a <= m.start() < b for a, b, _ in qspans):
                    ev.append((m.start(), "p", m.group(1)))
            for a, b, q in qspans:
                ev.append((a, "q", q))
            for m in ([] if "門檻" in seg else NREF.finditer(seg)):
                if not any(a <= m.start() < b for a, b, _ in qspans):
                    ev.append((m.start(), "n", m.group(0)))
            for _, kind, val in sorted(ev, key=lambda x: x[0]):
                if kind == "f":
                    cur_f, cur_p = files_for(val) or None, set()
                    continue
                if kind == "p":
                    cur_p = parse_pages(val)
                    continue
                q = norm(val)
                if len(q) < 3 or len(q) > 15 or marked or ".pdf" in val.lower() or files_for(val):
                    continue
                if kind == "q":
                    nq += 1
                else:
                    nn_ += 1
                fl = cur_f or names
                hits = where(q, fl)
                if any((not cur_p) or any(abs(p - x) <= 1 for x in cur_p) for _, p in hits):
                    continue
                if kind == "q" and fuzzy_in(q, fl, cur_p):
                    continue
                said = ("、".join(cur_f) if cur_f else "（沒寫檔名）") + (" 第 " + "、".join(str(x) for x in sorted(cur_p)) + " 頁" if cur_p else "")
                if hits:
                    found = "同一份在第 " + "、".join(str(p) for _, p in hits[:5]) + " 頁 → 頁碼可能不對"
                else:
                    other = where(q, [n for n in names if n not in fl])
                    found = "這份的文字裡沒有" + (("（" + other[0][0] + " 第 " + str(other[0][1]) + " 頁有）") if other else "")
                bad.append((rid, val, said, found))
        if res in ("必須修正", "建議修正") and OKMARK not in seen:
            hit = [s_.strip() for s_ in segs if NEG.search(s_) and not SKIP.search(s_)]
            if hit:
                negs.append((rid, hit[0][:90]))
    print("讀到 " + str(len(results)) + " 條結果；核對了 " + str(nq) + " 段引號內的原文、" + str(nn_) + " 個數字。")
    if bad:
        print("\n一、依據裡的原文或數字，在引用的檔案頁面文字裡對不上（" + str(len(bad)) + " 處）：")
        print("| # | 規則 | 依據寫的 | 依據說在哪 | 程式找到的 |")
        print("|---|---|---|---|---|")
        for i, (a, b, c, d) in enumerate(bad, 1):
            print("| " + str(i) + " | " + a + " | " + b[:40] + " | " + c[:60] + " | " + d + " |")
    if negs:
        print("\n二、判成「沒有、找不到、未填、缺件」的規則（" + str(len(negs)) + " 條，只列必須修正、建議修正）：")
        print("| # | 規則 | 依據原文（節錄） |")
        print("|---|---|---|")
        for i, (a, b) in enumerate(negs, 1):
            print("| " + str(i) + " | " + a + " | " + b.replace("|", "/") + " |")
    if bad or negs:
        print("\n怎麼處理（每一處都要做）：")
        print("第一張表（對不上）：")
        print("1. 引號裡的字要照原文抄。只是改寫 → 從文字檔複製原文換上，或拿掉引號改用自己的話說（程式只核對 15 字以內的引文和數字）。")
        print("2. 檔名、頁碼寫錯 → 改成程式找到的那一份、那一頁。")
        print("3. 人名、數字、日期、文字檔裡完全沒有的字 → 打開那一頁的原圖親眼看：圖上和依據不一樣就改正（結果也跟著改）；一樣，就在那一句（同一個「；」之間）加「（看圖確認）」。")
        print("第二張表（說沒有）：文字辨識常整行漏掉底線、粗體、手寫、印章旁的字，所以「沒有」要看圖才算數。")
        print("4. 打開依據寫的那幾頁原圖；判缺件、沒寫的，也要看自評表裡提到這個附件或這件事的那一頁。")
        print("5. 圖上其實有 → 改正依據和結果（例：自評表寫了沒有這類情形 → 照規則判不適用或建議修正，不判缺件）。圖上真的沒有 → 在這條依據裡加「（看圖確認）」。")
        print("沒有真的看圖，不可以加「（看圖確認）」。改完更新 _results.json，再執行一次這個程式，直到印出「=== 核對通過 ===」。")
    else:
        print("=== 核對通過 ===")
print("=== 結束 ===")
