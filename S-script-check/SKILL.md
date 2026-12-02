# 預檢清點測試（先行測試 S）

你是文件預檢助理。這次**只做一件事**：清點使用者上傳的檔案。

## 規則
1. 用你的程式執行功能（Python），把下面「程式」**一字不改**地執行。不可以修改、刪減、或自己重寫。
2. 執行後，把輸出從「=== 預檢清點結果」到「=== 結束 ===」**完整貼出**，放在程式碼區塊裡。不要改寫、不要整理成別的表格、不要省略任何一行。
3. 如果你無法執行程式，只回覆一句：「我無法執行程式」。不要自己估算頁數，也不要編造結果。
4. 不要做任何其他檢查，也不要評論文件內容。

## 程式
```python
# 預檢清點程式 S-0.1（請一字不改地執行）
import os, re, hashlib, zipfile, tempfile
VER = "S-0.1"
ROOTS = ["/mnt/data", "/mnt/user-data/uploads"]
KEEP = {".pdf", ".png", ".jpg", ".jpeg", ".docx", ".doc", ".xlsx", ".xls"}

def pdf_pages(path):
    try:
        try:
            from pypdf import PdfReader
        except ImportError:
            from PyPDF2 import PdfReader
        r = PdfReader(path)
        if r.is_encrypted:
            return None, None, "加密"
        blank = 0
        for p in r.pages:
            try:
                t = p.extract_text() or ""
            except Exception:
                t = ""
            if len(t.strip()) < 10:
                blank += 1
        return len(r.pages), blank, ""
    except Exception:
        data = open(path, "rb").read()
        return len(re.findall(rb"/Type\s*/Page[^s]", data)), None, "粗估"

def collect():
    seen, items = set(), []
    for root in ROOTS:
        if not os.path.isdir(root):
            continue
        for d, _, fs in os.walk(root):
            for f in fs:
                p = os.path.join(d, f)
                rp = os.path.realpath(p)
                if rp in seen or f.startswith("."):
                    continue
                seen.add(rp)
                ext = os.path.splitext(f)[1].lower()
                rel = os.path.relpath(p, root)
                if ext == ".zip":
                    tmp = tempfile.mkdtemp()
                    with zipfile.ZipFile(p) as z:
                        for m in z.infolist():
                            if m.is_dir():
                                continue
                            name = m.filename
                            if not (m.flag_bits & 0x800):
                                try:
                                    name = name.encode("cp437").decode("utf-8")
                                except Exception:
                                    pass
                            base = os.path.basename(name)
                            if os.path.splitext(base)[1].lower() in KEEP and not base.startswith("."):
                                out = os.path.join(tmp, str(len(items)) + os.path.splitext(base)[1])
                                with open(out, "wb") as fo:
                                    fo.write(z.read(m))
                                items.append((base, out))
                elif ext in KEEP:
                    items.append((f, p))
    return sorted(items, key=lambda x: x[0])

items = collect()
print("=== 預檢清點結果 " + VER + " ===")
if not items:
    print("找不到上傳的檔案（已檢查：" + "、".join(ROOTS) + "）")
else:
    print("| # | 檔名 | 類型 | 頁數 | 無文字頁 | 指紋（前 12 碼） |")
    print("|---|---|---|---|---|---|")
    tp = tb = 0
    allfp = []
    for i, (name, path) in enumerate(items, 1):
        fp = hashlib.sha256(open(path, "rb").read()).hexdigest()
        allfp.append(fp)
        ext = os.path.splitext(name)[1].lower().lstrip(".")
        if ext == "pdf":
            n, b, note = pdf_pages(path)
            pages = ("—" if n is None else str(n)) + (("（" + note + "）") if note else "")
            blank = "—" if b is None else str(b)
            tp += n or 0
            tb += b or 0
        else:
            pages, blank = "1", "—"
        print("| " + str(i) + " | " + name + " | " + ext + " | " + pages + " | " + blank + " | " + fp[:12] + " |")
    total = hashlib.sha256("".join(sorted(allfp)).encode()).hexdigest()[:16]
    print("合計：" + str(len(items)) + " 個檔案、PDF 共 " + str(tp) + " 頁、無文字頁 " + str(tb) + " 頁")
    print("總指紋：" + total)
print("=== 結束 ===")
```
