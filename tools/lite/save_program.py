# 預檢精簡版存檔程式 SAVE-0.2（B 路線最後一步）
# 只把整份報告貼進下面 REPORT 的三個引號之間，FILE 改成報告檔名（…_PRO.md）；其他一字不改
REPORT = """
（把整份報告貼在這裡）
"""
FILE = "預檢報告_PRO.md"
import os, re
VER = "SAVE-0.2"
OUTDIR = "/mnt/data" if os.path.isdir("/mnt/data") and os.access("/mnt/data", os.W_OK) else "/tmp"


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


md = os.path.join(OUTDIR, os.path.basename(FILE))
with open(md, "w", encoding="utf-8") as fo:
    fo.write(REPORT.strip() + "\n")
print("送件用 PRO.md → " + md)
to_html(md)
