# 預檢精簡版「一次看完」程式 ONCE-0.5（ChatGPT 路線；請一字不改）
# 用法一：python3 once.py          → 準備：清點檔案、把要看的圖全部做好存起來（不顯示）；印「準備還沒做完」就再執行一次
# 用法二：python3 once.py --show N → 顯示第 N 批圖（每批 10 張），一批一批看
# 做的事：打開壓縮檔 → 清點每個檔案 → 做圖（自評表每頁、每份檔案首末頁、全部頁 8 頁一張的縮圖）→ 圖全部直接顯示在這次的輸出裡
import os, re, sys, time, shutil, hashlib, zipfile, tempfile, subprocess
VER = "ONCE-0.5"
T0 = time.time()
LIMIT = 40
BATCH = 10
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


def has_font(res, depth=0):
    """頁面有沒有字型（有字型＝選得到字）；比逐頁抽文字快很多，結果一樣"""
    try:
        res = res.get_object() if hasattr(res, "get_object") else res
        if not res:
            return False
        if res.get("/Font"):
            return True
        if depth < 2:
            xo = res.get("/XObject")
            xo = xo.get_object() if hasattr(xo, "get_object") else xo
            for k in (xo or {}):
                o = xo[k].get_object()
                if o.get("/Subtype") == "/Form" and has_font(o.get("/Resources"), depth + 1):
                    return True
    except Exception:
        return True
    return False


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
    uniq, seen_sha = [], set()
    for name, path in sorted(items, key=lambda x: x[0]):
        h = hashlib.sha256(open(path, "rb").read()).hexdigest()
        if h in seen_sha:
            continue
        seen_sha.add(h)
        uniq.append((name, path))
    return uniq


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


def thumbs(tiles):
    cw, ch, bar = 330, 467, 30
    can = Image.new("RGB", (cw * 4 + 18, (ch + bar) * 2 + 6), "white")
    dr = ImageDraw.Draw(can)
    for k, (lab, im) in enumerate(tiles):
        x, y = (k % 4) * (cw + 6), (k // 4) * (ch + bar + 6)
        im = im.copy()
        im.thumbnail((cw, ch))
        dr.rectangle([x, y, x + cw, y + bar - 3], fill=(225, 238, 250))
        dr.text((x + 8, y + 4), lab, fill=(10, 40, 80), font=font(20))
        can.paste(im, (x, y + bar))
        dr.rectangle([x, y + bar, x + cw - 1, y + bar + ch - 1], outline=(170, 170, 170))
    w, h = can.size
    k = min(1.0, 1568 / max(w, h), (1150000 / (w * h)) ** 0.5)
    return can.resize((int(w * k), int(h * k)), Image.LANCZOS) if k < 1 else can


def file_thumbs(path, n, tmp, tag):
    """一個檔案只叫一次轉圖程式，直接轉成縮圖大小（每頁約 330 點寬），存到 _once_t"""
    tdir = os.path.join(OUT, "_once_t")
    os.makedirs(tdir, exist_ok=True)
    outs = [os.path.join(tdir, "%s_p%03d.jpg" % (tag, p + 1)) for p in range(n)]
    if all(os.path.exists(o) for o in outs):
        return outs
    if not path.lower().endswith(".pdf"):
        im = Image.open(path).convert("RGB")
        im.thumbnail((330, 467))
        im.save(outs[0], quality=80)
        return outs
    try:
        import fitz
        doc = fitz.open(path)
        for p in range(n):
            pm = doc[p].get_pixmap(dpi=40)
            Image.frombytes("RGB", [pm.width, pm.height], pm.samples).save(outs[p], quality=80)
        return outs
    except ImportError:
        pass
    if shutil.which("pdftoppm"):
        base = os.path.join(tmp, tag)
        subprocess.run(["pdftoppm", "-r", "40", "-jpeg", path, base], capture_output=True, timeout=120)
        got = sorted(f for f in os.listdir(tmp) if f.startswith(tag + "-"))
        for p, f in enumerate(got[:n]):
            shutil.move(os.path.join(tmp, f), outs[p])
        return outs
    for p in range(n):
        im = render(path, p, tmp)
        im.thumbnail((330, 467))
        im.save(outs[p], quality=80)
    return outs


def red(im):
    s = im.copy()
    s.thumbnail((300, 300))
    b = s.convert("RGB").tobytes()
    n = max(1, len(b) // 3)
    return sum(1 for r, g, bb in zip(b[0::3], b[1::3], b[2::3]) if r > 150 and g < 110 and bb < 110 and r - g > 70) / n * 100


def show(img, path, title):
    print("\n### " + title)
    try:
        from IPython.display import display
        display(img)
    except Exception:
        print("（圖存在 " + path + "）")



IDIR = os.path.join(OUT, "_once")
MAN = os.path.join(OUT, "once_manifest.json")
import json


def prepare():
    print("=== 預檢精簡版一次看完（準備） " + VER + " ===")
    os.makedirs(IDIR, exist_ok=True)
    items = collect()
    if not items:
        print("找不到任何檔案：請業者上傳文件（一個 zip 也可以）。")
        return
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
                        if has_font(pg.get("/Resources")):
                            text += 1
            except Exception:
                note = "打不開"
        elif os.path.splitext(name)[1].lower() in (".png", ".jpg", ".jpeg"):
            pages = 1
        else:
            note = "不是 PDF 或圖片，程式不看內容"
        rows.append([fid, name, pages, text, note or "—"])
        if pages:
            if any(w in name for w in SELF):
                want = list(range(1, pages + 1))
                plan += [[fid, k, want[j:j + 2], "自評表"] for j in range(0, len(want), 2)]
            else:
                plan.append([fid, k, [1] if pages == 1 else [1, pages], "首末頁"])
    tmp = tempfile.mkdtemp()
    late = False
    imgs = []
    # 1) 清楚版：自評表每頁、每份檔案首末頁
    for n, (fid, k, pg, kind) in enumerate(plan):
        out = os.path.join(IDIR, "C%02d_%s.png" % (n + 1, fid))
        title = "%s %s（%s：第 %s 頁）" % (fid, items[k][0], kind, "、".join(map(str, pg)))
        imgs.append([out, title])
        if os.path.exists(out):
            continue
        if time.time() - T0 > LIMIT:
            late = True
            continue
        try:
            sheet([render(items[k][1], p - 1, tmp) for p in pg], ["%s p.%d" % (fid, p) for p in pg]).save(out)
        except Exception as e:
            print("做圖失敗：%s（%s）" % (title, str(e)[:60]))
    # 2) 全部頁縮圖（每張 8 頁）
    reds, tiles = {}, []
    for k, (name, path) in enumerate(items):
        fid, n = rows[k][0], rows[k][2]
        if not n:
            continue
        if time.time() - T0 > LIMIT:
            late = True
            break
        try:
            outs = file_thumbs(path, n, tempfile.mkdtemp(), fid)
        except Exception:
            outs = []
        reds[fid] = [str(p + 1) for p, o in enumerate(outs) if os.path.exists(o) and red(Image.open(o)) >= 0.08]
        tiles += [("%s p.%d" % (fid, p + 1), o) for p, o in enumerate(outs) if os.path.exists(o)]
    if not late:
        for j in range(0, len(tiles), 8):
            part = tiles[j:j + 8]
            out = os.path.join(IDIR, "S%02d.png" % (j // 8 + 1))
            imgs.append([out, "縮圖 S%02d（%s ～ %s）" % (j // 8 + 1, part[0][0], part[-1][0])])
            if not os.path.exists(out):
                if time.time() - T0 > LIMIT + 10:
                    late = True
                    break
                thumbs([(lab, Image.open(o)) for lab, o in part]).save(out)
    shutil.rmtree(tmp, ignore_errors=True)
    if late:
        print("=== 準備還沒做完（已做好的圖會留著）。請在同一次回覆裡馬上再執行一次 python3 once.py ===")
        return
    nb = (len(imgs) + BATCH - 1) // BATCH
    json.dump({"imgs": imgs}, open(MAN, "w", encoding="utf-8"), ensure_ascii=False)
    print("檔案核對碼：" + hashlib.sha256("".join(sorted(shas)).encode()).hexdigest()[:16])
    print("合計：%d 個檔案、%d 頁（重複上傳的同一個檔案只算一次）" % (len(rows), sum(r[2] for r in rows)))
    print("\n| 編號 | 檔名 | 頁數 | 選得到字的頁 | 可能有紅色印章的頁 | 備註 |\n|---|---|---|---|---|---|")
    for r in rows:
        print("| %s | %s | %d | %d | %s | %s |" % (r[0], r[1], r[2], r[3], "、".join(reds.get(r[0], [])) or "沒有", r[4]))
    print("\n要看的圖共 %d 張，分 %d 批（每批 %d 張）：" % (len(imgs), nb, BATCH))
    for b in range(nb):
        part = imgs[b * BATCH:(b + 1) * BATCH]
        print("  第 %d 批：python3 once.py --show %d（%s ～ %s）" % (b + 1, b + 1, os.path.basename(part[0][0]), os.path.basename(part[-1][0])))
    print("=== 準備完成。接著依序執行 --show 1、--show 2 … 到第 %d 批，每批的圖都要看完 ===" % nb)


def show_batch(b):
    print("=== 預檢精簡版一次看完（第 %d 批） %s ===" % (b, VER))
    if not os.path.exists(MAN):
        print("圖不見了（執行環境可能重置過）：請先再執行一次 python3 once.py 準備；壓縮檔也不見了，才請業者重新上傳。")
        return
    imgs = json.load(open(MAN, encoding="utf-8"))["imgs"]
    nb = (len(imgs) + BATCH - 1) // BATCH
    part = imgs[(b - 1) * BATCH:b * BATCH]
    if not part:
        print("沒有第 %d 批，總共只有 %d 批。" % (b, nb))
        return
    if not all(os.path.exists(p) for p, _ in part):
        print("圖不見了（執行環境可能重置過）：請先再執行一次 python3 once.py 準備，再顯示這一批。")
        return
    for p, title in part:
        show(Image.open(p), p, title)
    if b < nb:
        print("\n=== 第 %d／%d 批顯示完。看完這批，接著執行 python3 once.py --show %d ===" % (b, nb, b + 1))
    else:
        print("\n=== 第 %d／%d 批顯示完，這是最後一批，全部 %d 張都顯示過了。不要再執行這支程式，開始判斷 ===" % (b, nb, len(imgs)))


if "--show" in sys.argv:
    try:
        show_batch(int(sys.argv[sys.argv.index("--show") + 1]))
    except (IndexError, ValueError):
        print("用法：python3 once.py --show 批次號碼（例：--show 1）")
else:
    prepare()
