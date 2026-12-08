# 預檢精簡版總覽程式 LITE-0.5（請一字不改地執行）
# 用法一：python3 lite.py          → 清點全部檔案、程式讀每一頁、做 8 頁一張的縮圖；還沒做完就再執行一次
# 用法二：python3 lite.py --zoom 檔名 頁碼 頁碼 …  → 兩頁拼一張放大看；加 --single 每頁單獨一張
# 用法三：python3 lite.py --html 報告_PRO.md  → 把報告轉成業者看的網頁（同檔名去掉 _PRO 的 .html）
import os, sys, re, json, time, shutil, hashlib, zipfile, tempfile, subprocess
VER = "LITE-0.5"
T0 = time.time()
LIMIT = 80
ROOTS = ["/mnt/data", "/mnt/user-data/uploads"]
OUT = "/mnt/data/_ocr" if os.path.isdir("/mnt/data") and os.access("/mnt/data", os.W_OK) else "/tmp/_ocr"
KEEP = {".pdf", ".png", ".jpg", ".jpeg", ".docx", ".doc", ".xlsx", ".xls", ".odt", ".ods", ".csv", ".pptx", ".ppt", ".odp"}
LONG, AREA, BAR = 1568, 1150000, 30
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
                            if bext in KEEP and not base.startswith("."):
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


def reader(path):
    from pypdf import PdfReader
    r = PdfReader(path)
    note = ""
    if r.is_encrypted:
        try:
            ok = r.decrypt("")
        except Exception:
            ok = 0
        if not ok:
            return None, "要密碼"
        note = "有權限保護（不用密碼）"
    return r, note


def render(path, i, dpi, tmp):
    if not path.lower().endswith(".pdf"):
        return Image.open(path).convert("RGB")
    try:
        import fitz
        pm = fitz.open(path)[i].get_pixmap(dpi=dpi)
        return Image.frombytes("RGB", [pm.width, pm.height], pm.samples)
    except ImportError:
        pass
    if shutil.which("pdftoppm"):
        base = os.path.join(tmp, "p")
        subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(i + 1), "-l", str(i + 1), "-png", "-singlefile", path, base],
                       capture_output=True, timeout=60)
        return Image.open(base + ".png").convert("RGB")
    from pypdf import PdfReader
    imgs = list(PdfReader(path).pages[i].images)
    big = max(imgs, key=lambda im: len(im.data))
    out = os.path.join(tmp, "p" + os.path.splitext(big.name)[1])
    with open(out, "wb") as fo:
        fo.write(big.data)
    return Image.open(out).convert("RGB")


def stats(im):
    s = im.copy()
    s.thumbnail((300, 300))
    b = s.convert("RGB").tobytes()
    px = list(zip(b[0::3], b[1::3], b[2::3]))
    n = max(1, len(px))
    red = sum(1 for r, g, b in px if r > 150 and g < 110 and b < 110 and r - g > 70) / n
    ink = sum(1 for r, g, b in px if min(r, g, b) < 200) / n
    return round(red * 100, 2), round(ink * 100, 2)


def fit(can):
    w, h = can.size
    k = min(1.0, LONG / max(w, h), (AREA / (w * h)) ** 0.5)
    return can.resize((max(1, int(w * k)), max(1, int(h * k))), Image.LANCZOS) if k < 1 else can


def tile_sheet(tiles):
    cw, ch = 330, 467
    can = Image.new("RGB", (cw * 4 + 6 * 3, (ch + BAR) * 2 + 6), "white")
    dr = ImageDraw.Draw(can)
    for k, (lab, path) in enumerate(tiles):
        x, y = (k % 4) * (cw + 6), (k // 4) * (ch + BAR + 6)
        im = Image.open(path)
        im.thumbnail((cw, ch))
        dr.rectangle([x, y, x + cw, y + BAR - 3], fill=(225, 238, 250))
        dr.text((x + 8, y + 4), lab, fill=(10, 40, 80), font=font(20))
        can.paste(im, (x, y + BAR))
        dr.rectangle([x, y + BAR, x + cw - 1, y + BAR + ch - 1], outline=(170, 170, 170))
    return fit(can)


def zoom(args):
    single = "--single" in args
    args = [a for a in args if a != "--single"]
    print("=== 預檢精簡版放大 " + VER + " ===")
    if len(args) < 2:
        print("用法：python3 lite.py --zoom 檔名 頁碼 頁碼 ……（加 --single 每頁單獨一張）")
        return
    name, path = args[0], None
    for n, p in collect():
        if n == name:
            path = p
    if not path:
        print("找不到檔案：" + name + "（檔名要和總覽表格裡的一樣）")
        return
    total = 1
    if path.lower().endswith(".pdf"):
        r, _ = reader(path)
        total = len(r.pages) if r else 0
    pages = []
    for a in args[1:]:
        m = re.fullmatch(r"(\d+)-(\d+)", a)
        for n in (range(int(m.group(1)), int(m.group(2)) + 1) if m else ([int(a)] if a.isdigit() else [])):
            if 1 <= n <= total and n not in pages:
                pages.append(n)
    tmp = tempfile.mkdtemp()
    zdir = os.path.join(OUT, "_zoom")
    os.makedirs(zdir, exist_ok=True)
    tag = hashlib.md5(name.encode()).hexdigest()[:8]
    groups = [[n] for n in pages] if single else [pages[k:k + 2] for k in range(0, len(pages), 2)]
    for g in groups:
        ims = [render(path, n - 1, 150, tmp) for n in g]
        h = max(im.height for im in ims)
        can = Image.new("RGB", (sum(im.width for im in ims) + 24 * (len(ims) - 1), h + BAR), "white")
        dr = ImageDraw.Draw(can)
        x = 0
        for im, n in zip(ims, g):
            dr.rectangle([x, 0, x + im.width, BAR - 4], fill=(225, 238, 250))
            dr.text((x + 10, 3), "p." + str(n), fill=(10, 40, 80), font=font(24))
            can.paste(im, (x, BAR))
            x += im.width + 24
        out = os.path.join(zdir, tag + "_p" + "-".join(map(str, g)) + ("_s" if single else "") + ".png")
        fit(can).save(out)
        print(name + " 第 " + "、".join(map(str, g)) + " 頁 → " + out)
    shutil.rmtree(tmp, ignore_errors=True)
    print("=== 放大完成：" + str(len(pages)) + " 頁 → " + str(len(groups)) + " 張 ===")


def main():
    print("=== 預檢精簡版總覽 " + VER + " ===")
    os.makedirs(OUT, exist_ok=True)
    tdir, sdir = os.path.join(OUT, "_thumbs"), os.path.join(OUT, "_sheets")
    os.makedirs(tdir, exist_ok=True)
    sf = os.path.join(OUT, "lite_state.json")
    st = json.load(open(sf, encoding="utf-8")) if os.path.exists(sf) else {}
    items = collect()
    tmp = tempfile.mkdtemp()
    stop = False
    for k, (name, path) in enumerate(items):
        fid = "F%02d" % (k + 1)
        s = st.setdefault(name, {"id": fid, "pages": 0, "note": "", "text": 0, "done": [], "red": {}, "ink": {}})
        s["id"] = fid
        if "sha" not in s:
            s["sha"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
            ext = os.path.splitext(name)[1].lower()
            if ext == ".pdf":
                try:
                    r, note = reader(path)
                    s["note"] = note
                    if r:
                        s["pages"] = len(r.pages)
                        for pg in r.pages:
                            if has_font(pg.get("/Resources")):
                                s["text"] += 1
                except Exception:
                    s["note"] = "打不開"
            elif ext in (".png", ".jpg", ".jpeg"):
                s["pages"] = 1
            else:
                s["note"] = "不是 PDF 或圖片，程式不看內容"
        for i in range(s["pages"]):
            if i + 1 in s["done"]:
                continue
            if time.time() - T0 > LIMIT:
                stop = True
                break
            try:
                im = render(path, i, 60, tmp)
                red, ink = stats(im)
                s["red"][str(i + 1)], s["ink"][str(i + 1)] = red, ink
                im.thumbnail((330, 467))
                im.save(os.path.join(tdir, fid + "_p%03d.png" % (i + 1)))
            except Exception:
                s["red"][str(i + 1)], s["ink"][str(i + 1)] = -1, -1
            s["done"].append(i + 1)
        json.dump(st, open(sf, "w", encoding="utf-8"), ensure_ascii=False)
        if stop:
            break
    shutil.rmtree(tmp, ignore_errors=True)
    done = sum(len(st[n]["done"]) for n, _ in items)
    total = sum(st[n]["pages"] for n, _ in items)
    if stop:
        print("還沒做完：已讀 %d／%d 頁。請在同一次回覆裡馬上再執行一次（不要停下來問業者）。" % (done, total))
        return
    if os.path.isdir(sdir):
        shutil.rmtree(sdir)
    os.makedirs(sdir)
    tiles = []
    for name, _ in items:
        s = st[name]
        for p in range(1, s["pages"] + 1):
            f = os.path.join(tdir, s["id"] + "_p%03d.png" % p)
            if os.path.exists(f):
                tiles.append(("%s p.%d" % (s["id"], p), f))
    sheets = []
    for k in range(0, len(tiles), 8):
        out = os.path.join(sdir, "S%02d.png" % (k // 8 + 1))
        tile_sheet(tiles[k:k + 8]).save(out)
        sheets.append((out, tiles[k][0], tiles[min(k + 7, len(tiles) - 1)][0]))
    code = hashlib.sha256("".join(sorted(st[n]["sha"] for n, _ in items)).encode()).hexdigest()[:16]
    print("檔案核對碼：" + code)
    print("合計：%d 個檔案、%d 頁" % (len(items), total))
    print("")
    print("| 編號 | 檔名 | 頁數 | 選得到字的頁 | 可能有紅色印章的頁 | 空白頁 | 備註 |")
    print("|---|---|---|---|---|---|---|")
    for name, _ in items:
        s = st[name]
        reds = [p for p, v in s["red"].items() if v >= 0.08]
        blank = [p for p, v in s["ink"].items() if 0 <= v < 0.3]
        print("| %s | %s | %d | %d | %s | %s | %s |" % (s["id"], name, s["pages"], s["text"],
              "、".join(reds) or "沒有", "、".join(blank) or "—", s["note"] or "—"))
    print("")
    print("縮圖（每張 8 頁，上方標「編號 p.頁碼」）：")
    for out, a, b in sheets:
        print("  " + out + "（" + a + " ～ " + b + "）")
    print("=== 總覽完成：%d 頁 → %d 張縮圖；請逐張看完 ===" % (total, len(sheets)))


def to_html(md_path):
    import html as H
    print("=== 預檢精簡版網頁報告 " + VER + " ===")
    if not os.path.exists(md_path):
        print("找不到報告檔：" + md_path)
        return
    lines = open(md_path, encoding="utf-8").read().splitlines()
    TAG = {"必須修正": "r", "建議修正": "a", "需要人工確認": "b", "不適用": "n", "有附": "g", "通過": "g"}

    def inl(t):
        t = H.escape(t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
        for k, c in TAG.items():
            t = re.sub(r"(?<![\w>])" + k + r"(?![\w<])", '<i class="t ' + c + '">' + k + "</i>", t)
        return t
    body, title, i, sec = [], "預檢精簡報告", 0, False
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("# "):
            title = ln[2:].strip()
        elif ln.startswith("## "):
            if sec:
                body.append("</div></details>")
            body.append("<details" + ("" if "清點" in ln else " open") + "><summary>" + inl(ln[3:]) + "</summary><div class='in'>")
            sec = True
        elif ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.fullmatch(r"\|[\s\-:|]+\|?", lines[i].strip()):
                    rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            if rows:
                body.append("<div class='tw'><table><tr>" + "".join("<th>" + inl(c) + "</th>" for c in rows[0]) + "</tr>" +
                            "".join("<tr>" + "".join("<td>" + inl(c) + "</td>" for c in r) + "</tr>" for r in rows[1:]) + "</table></div>")
            continue
        elif ln.startswith(">"):
            body.append("<div class='warn'>" + inl(ln.lstrip("> ")) + "</div>")
        elif re.match(r"^\s*(-|\d+\.)\s", ln):
            tag = "ol" if re.match(r"^\s*\d+\.", ln) else "ul"
            items = []
            while i < len(lines) and re.match(r"^\s*(-|\d+\.)\s", lines[i]):
                items.append("<li>" + inl(re.sub(r"^\s*(-|\d+\.)\s", "", lines[i])) + "</li>")
                i += 1
            body.append("<" + tag + ">" + "".join(items) + "</" + tag + ">")
            continue
        elif ln.strip():
            body.append("<p>" + inl(ln) + "</p>")
        i += 1
    if sec:
        body.append("</div></details>")
    txt = "\n".join(lines)
    cnt = []
    for k, c in (("必須修正", "r"), ("建議修正", "a"), ("需要人工確認", "b")):
        m = re.search(k + r"[（(](\d+)\s*項", txt)
        cnt.append((k, c, m.group(1) if m else "—"))
    cards = "".join("<div class='card %s'><b>%s</b><span>%s</span></div>" % (c, n, k) for k, c, n in cnt)
    css = ("body{margin:0;font-family:-apple-system,'Noto Sans TC','PingFang TC','Microsoft JhengHei',sans-serif;background:#f3f7fb;color:#243b53}"
           ".wrap{max-width:1000px;margin:0 auto;padding:24px 16px 60px}h1{font-size:24px;color:#163a5c;margin:0 0 14px}"
           ".cards{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:0 0 14px}"
           ".card{border-radius:16px;padding:16px;background:#fff;border:1px solid #dde7f0;display:flex;align-items:baseline;gap:10px}"
           ".card b{font-size:40px;line-height:1}.card.r b{color:#c0392b}.card.a b{color:#c98a0b}.card.b b{color:#2c6fb0}"
           "details{background:#fff;border:1px solid #dde7f0;border-radius:16px;margin:12px 0;overflow:hidden}"
           "summary{cursor:pointer;padding:14px 18px;font-weight:800;font-size:17px;color:#163a5c;background:#f7fbff}"
           ".in{padding:4px 18px 16px}.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}"
           "th{background:#eef4fa;text-align:left;padding:8px 10px;white-space:nowrap}td{padding:8px 10px;border-top:1px solid #edf2f7;vertical-align:top}"
           ".warn{background:#fff6e2;border:1px solid #f1d9a6;color:#7a5a12;border-radius:12px;padding:12px 14px;margin:0 0 12px;line-height:1.6}"
           "p,li{line-height:1.7}code{background:#eef4fa;padding:1px 5px;border-radius:5px}"
           ".t{font-style:normal;font-weight:800;font-size:12.5px;border-radius:999px;padding:2px 9px;white-space:nowrap}"
           ".t.r{background:#fde8e5;color:#b03a2e}.t.a{background:#fff1d6;color:#9a6a06}.t.b{background:#e3effb;color:#245f99}"
           ".t.n{background:#eef1f4;color:#6b7c8c}.t.g{background:#e5f6ec;color:#1d6b4f}"
           "@media(max-width:640px){.cards{grid-template-columns:minmax(0,1fr)}}")
    stem = os.path.splitext(md_path)[0]
    out = (stem[:-4] if stem.endswith("_PRO") else stem) + ".html"
    with open(out, "w", encoding="utf-8") as fo:
        fo.write("<!DOCTYPE html><html lang='zh-Hant'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
                 "<title>" + H.escape(title) + "</title><style>" + css + "</style></head><body><div class='wrap'><h1>" + H.escape(title) +
                 "</h1><div class='cards'>" + cards + "</div>" + "\n".join(body) + "</div></body></html>")
    print("網頁報告 → " + out)
    print("=== 網頁報告完成 ===")


if "--html" in sys.argv:
    to_html(sys.argv[sys.argv.index("--html") + 1])
elif "--zoom" in sys.argv:
    zoom(sys.argv[sys.argv.index("--zoom") + 1:])
else:
    main()
