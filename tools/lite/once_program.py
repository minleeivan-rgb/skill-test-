# 預檢精簡版「一次看完」程式 ONCE-0.4（ChatGPT 路線；請一字不改；印出「還沒做完」時，請業者打「繼續」後再執行一次，程式會接著做）
# 做的事：打開壓縮檔 → 清點每個檔案 → 做圖（自評表每頁、每份檔案首末頁、全部頁 8 頁一張的縮圖）→ 圖全部直接顯示在這次的輸出裡
import os, re, sys, time, shutil, hashlib, zipfile, tempfile, subprocess
VER = "ONCE-0.4"
T0 = time.time()
LIMIT = 45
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
                    if has_font(pg.get("/Resources")):
                        text += 1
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
tmp = tempfile.mkdtemp()
sf = os.path.join(OUT, "once_state.json")
import json
st = json.load(open(sf, encoding="utf-8")) if os.path.exists(sf) else {"shown": [], "reds": {}}
tiles, reds, late = [], st["reds"], False
from concurrent.futures import ThreadPoolExecutor
todo = [(k, name, path) for k, (name, path) in enumerate(items) if rows[k][2]]
outs_by = {}
ex = ThreadPoolExecutor(max_workers=4)
if True:
    futs = {}
    for k, name, path in todo:
        futs[k] = ex.submit(file_thumbs, path, rows[k][2], tempfile.mkdtemp(), rows[k][0])
    for k, name, path in todo:
        left = LIMIT - (time.time() - T0)
        try:
            outs_by[k] = futs[k].result(timeout=max(1, left))
        except Exception:
            late = True
            break
ex.shutdown(wait=False, cancel_futures=True)
for k, name, path in todo:
    fid = rows[k][0]
    outs = outs_by.get(k, [])
    if not outs or not all(os.path.exists(o) for o in outs):
        late = True
        continue
    if fid not in reds:
        reds[fid] = [str(p + 1) for p, o in enumerate(outs) if red(Image.open(o)) >= 0.08]
    for p, o in enumerate(outs):
        tiles.append(("%s p.%d" % (fid, p + 1), o))
st["reds"] = reds
json.dump(st, open(sf, "w", encoding="utf-8"), ensure_ascii=False)
print("\n| 編號 | 檔名 | 頁數 | 選得到字的頁 | 可能有紅色印章的頁 | 備註 |\n|---|---|---|---|---|---|")
for r in rows:
    print("| %s | %s | %d | %d | %s | %s |" % (r[0], r[1], r[2], r[3], "、".join(reds.get(r[0], [])) or ("還沒讀" if late else "沒有"), r[4]))
idir = os.path.join(OUT, "_once")
os.makedirs(idir, exist_ok=True)
total_pages = sum(r[2] for r in rows)
nsheet = (total_pages + 7) // 8
print("\n全部共 %d 張圖：自評表和每份檔案首末頁 %d 張（比較清楚），全部頁的縮圖 %d 張（每張 8 頁）。" % (len(plan) + nsheet, len(plan), nsheet))
shown = set(st["shown"])
for n, (fid, name, path, pg, kind) in enumerate(plan):
    key = "P%02d" % (n + 1)
    if key in shown:
        continue
    if time.time() - T0 > LIMIT:
        late = True
        break
    try:
        ims = [render(path, p - 1, tmp) for p in pg]
        img = sheet(ims, ["%s p.%d" % (fid, p) for p in pg])
        show(img, os.path.join(idir, "%02d_%s.png" % (n + 1, fid)), "%s %s（%s：第 %s 頁）" % (fid, name, kind, "、".join(map(str, pg))))
    except Exception as e:
        print("\n### %s %s：做圖失敗（%s）" % (fid, name, str(e)[:60]))
    shown.add(key)
    st["shown"] = sorted(shown)
    json.dump(st, open(sf, "w", encoding="utf-8"), ensure_ascii=False)
if not late:
    for k in range(0, len(tiles), 8):
        key = "S%02d" % (k // 8 + 1)
        if key in shown:
            continue
        if time.time() - T0 > LIMIT:
            late = True
            break
        part = tiles[k:k + 8]
        show(thumbs([(lab, Image.open(o)) for lab, o in part]), os.path.join(idir, key + ".png"), "縮圖 %s（%s ～ %s）" % (key, part[0][0], part[-1][0]))
        shown.add(key)
        st["shown"] = sorted(shown)
        json.dump(st, open(sf, "w", encoding="utf-8"), ensure_ascii=False)
st["shown"] = sorted(shown)
json.dump(st, open(sf, "w", encoding="utf-8"), ensure_ascii=False)
shutil.rmtree(tmp, ignore_errors=True)
done_s = len([x for x in shown if x.startswith("S")])
if late or done_s < nsheet:
    print("\n=== 還沒做完：已顯示 %d／%d 張。上面的圖先看完並記下來，然後結束這次回覆，請業者打「繼續」；業者打繼續後再執行一次這支程式（一字不改），會從沒顯示的地方接著做，不會重複 ===" % (len(shown), len(plan) + nsheet))
else:
    print("\n=== 一次看完完成：%d 張圖都顯示了（自評表和首末頁 %d 張、縮圖 %d 張）。接下來不要再執行這支程式，直接看圖判斷 ===" % (len(plan) + nsheet, len(plan), nsheet))
