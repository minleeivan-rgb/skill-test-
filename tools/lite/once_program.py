# 預檢精簡版「一次看完」程式 ONCE-0.1（ChatGPT 路線；整個預檢只執行這一次，請一字不改）
# 做的事：打開壓縮檔 → 清點每個檔案 → 做圖（自評表每頁、其他每份檔案的第一頁和最後一頁）→ 圖全部直接顯示在這次的輸出裡
import os, re, sys, time, shutil, hashlib, zipfile, tempfile, subprocess
VER = "ONCE-0.1"
ROOTS = ["/mnt/data", "/mnt/user-data/uploads"]
OUT = "/mnt/data/_ocr" if os.path.isdir("/mnt/data") and os.access("/mnt/data", os.W_OK) else "/tmp/_ocr"
KEEP = {".pdf", ".png", ".jpg", ".jpeg", ".docx", ".doc", ".xlsx", ".xls", ".odt", ".ods", ".csv", ".pptx", ".ppt", ".odp"}
SELF = ("自評表", "自我評估", "檢核表", "自評")
from PIL import Image, ImageDraw, ImageFont


def font(n):
    try:
        return ImageFont.load_default(size=n)
    except Exception:
        return ImageFont.load_default()


def collect():
    skip = os.path.realpath(OUT)
    seen, items = set(), []
    for root in ROOTS:
        if not os.path.isdir(root):
            continue
        for d, _, fs in os.walk(root):
            if os.path.realpath(d).startswith(skip):
                continue
            for f in fs:
                p = os.path.join(d, f)
                rp = os.path.realpath(p)
                if rp in seen or f.startswith("."):
                    continue
                seen.add(rp)
                ext = os.path.splitext(f)[1].lower()
                if ext == ".zip":
                    with zipfile.ZipFile(p) as z:
                        for m in z.infolist():
                            if m.is_dir():
                                continue
                            n = m.filename
                            if not (m.flag_bits & 0x800):
                                try:
                                    n = n.encode("cp437").decode("utf-8")
                                except Exception:
                                    pass
                            base = os.path.basename(n)
                            bext = os.path.splitext(base)[1].lower()
                            if bext in KEEP and not base.startswith(".") and "__MACOSX" not in n:
                                out = os.path.join(OUT, "_zip", hashlib.md5(n.encode()).hexdigest()[:12] + bext)
                                if not os.path.exists(out):
                                    os.makedirs(os.path.dirname(out), exist_ok=True)
                                    with open(out, "wb") as fo:
                                        fo.write(z.read(m))
                                items.append((base, out))
                elif ext in KEEP:
                    items.append((f, p))
    return sorted(items, key=lambda x: x[0])


def render(path, i, tmp):
    if not path.lower().endswith(".pdf"):
        return Image.open(path).convert("RGB")
    try:
        import fitz
        pm = fitz.open(path)[i].get_pixmap(dpi=110)
        return Image.frombytes("RGB", [pm.width, pm.height], pm.samples)
    except ImportError:
        pass
    if shutil.which("pdftoppm"):
        base = os.path.join(tmp, "p")
        subprocess.run(["pdftoppm", "-r", "110", "-f", str(i + 1), "-l", str(i + 1), "-png", "-singlefile", path, base],
                       capture_output=True, timeout=60)
        return Image.open(base + ".png").convert("RGB")
    from pypdf import PdfReader
    imgs = list(PdfReader(path).pages[i].images)
    big = max(imgs, key=lambda im: len(im.data))
    out = os.path.join(tmp, "p" + os.path.splitext(big.name)[1])
    with open(out, "wb") as fo:
        fo.write(big.data)
    return Image.open(out).convert("RGB")


def sheet(ims, labels):
    bar, gap = 30, 20
    h = max(im.height for im in ims)
    can = Image.new("RGB", (sum(im.width for im in ims) + gap * (len(ims) - 1), h + bar), "white")
    dr = ImageDraw.Draw(can)
    x = 0
    for im, lab in zip(ims, labels):
        dr.rectangle([x, 0, x + im.width, bar - 4], fill=(225, 238, 250))
        dr.text((x + 8, 3), lab, fill=(10, 40, 80), font=font(22))
        can.paste(im, (x, bar))
        x += im.width + gap
    w, hh = can.size
    k = min(1.0, 1568 / max(w, hh), (1150000 / (w * hh)) ** 0.5)
    return can.resize((int(w * k), int(hh * k)), Image.LANCZOS) if k < 1 else can


def show(img, path, title):
    img.save(path)
    print("\n### " + title)
    try:
        from IPython.display import display
        display(img)
    except Exception:
        print("（圖存在 " + path + "）")


print("=== 預檢精簡版一次看完 " + VER + " ===")
os.makedirs(OUT, exist_ok=True)
items = collect()
if not items:
    print("找不到任何檔案：請業者上傳文件（一個 zip 也可以）。")
    sys.exit(0)
from pypdf import PdfReader
rows, shas, plan = [], [], []
for k, (name, path) in enumerate(items):
    fid = "F%02d" % (k + 1)
    shas.append(hashlib.sha256(open(path, "rb").read()).hexdigest())
    pages, text, note = 0, 0, ""
    if path.lower().endswith(".pdf"):
        try:
            r = PdfReader(path)
            if r.is_encrypted:
                try:
                    ok = r.decrypt("")
                except Exception:
                    ok = 0
                note = "要密碼" if not ok else "有權限保護（不用密碼）"
                if not ok:
                    r = None
            if r:
                pages = len(r.pages)
                for pg in r.pages:
                    try:
                        if len((pg.extract_text() or "").strip()) >= 20:
                            text += 1
                    except Exception:
                        pass
        except Exception:
            note = "打不開"
    elif os.path.splitext(name)[1].lower() in (".png", ".jpg", ".jpeg"):
        pages = 1
    else:
        note = "不是 PDF 或圖片，程式不看內容"
    rows.append((fid, name, pages, text, note or "—"))
    if pages:
        if any(w in name for w in SELF):
            want = list(range(1, pages + 1))
            plan += [(fid, name, path, want[j:j + 2], "自評表") for j in range(0, len(want), 2)]
        else:
            want = [1] if pages == 1 else [1, pages]
            plan.append((fid, name, path, want, "首末頁"))
print("檔案核對碼：" + hashlib.sha256("".join(sorted(shas)).encode()).hexdigest()[:16])
print("合計：%d 個檔案、%d 頁" % (len(rows), sum(r[2] for r in rows)))
print("\n| 編號 | 檔名 | 頁數 | 選得到字的頁 | 備註 |\n|---|---|---|---|---|")
for r in rows:
    print("| %s | %s | %d | %d | %s |" % r)
tmp = tempfile.mkdtemp()
idir = os.path.join(OUT, "_once")
os.makedirs(idir, exist_ok=True)
print("\n下面共 %d 張圖。自評表每頁都在；其他檔案是第一頁和最後一頁（左右並排，上方標頁碼）。" % len(plan))
for n, (fid, name, path, pg, kind) in enumerate(plan):
    try:
        ims = [render(path, p - 1, tmp) for p in pg]
        img = sheet(ims, ["%s p.%d" % (fid, p) for p in pg])
        show(img, os.path.join(idir, "%02d_%s.png" % (n + 1, fid)), "%s %s（%s：第 %s 頁）" % (fid, name, kind, "、".join(map(str, pg))))
    except Exception as e:
        print("\n### %s %s：做圖失敗（%s）" % (fid, name, str(e)[:60]))
shutil.rmtree(tmp, ignore_errors=True)
print("\n=== 一次看完完成：%d 張圖都在上面。接下來不要再執行任何程式，直接看圖判斷 ===" % len(plan))
