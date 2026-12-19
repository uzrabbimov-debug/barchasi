# -*- coding: utf-8 -*-
"""UZZEHN brend kartasi: tarix 5 darajali savollarini xelatex bilan JPEG (1080 px) qiladi.

    python tools/qbank/tarix_5d_rasm.py --mavzu 8-001 --mavzu 6-001
    python tools/qbank/tarix_5d_rasm.py --hammasi            # FAIL bo'lmagan hamma savol

Kirish: `data/tarix_5d/qa/items.json` (`tarix_5d_qa.py`). FAIL holatdagi savol rasm QILINMAYDI.
Chiqish: `data/tarix_5d/rasm/G08/M001/T5D_G08_M001_Q01.jpg`, `data/tarix_5d/rasm/natija.json`.

Karta: navy (#0B1F3A) sarlavha «UZZEHN · TARIX» + «8-SINF · 1-MAVZU», savol matni, I–IV hukmlar /
moslashtirish ro'yxati, A–D variantlar (indigo #2A2E7A harf), pastki qator uzzehn.uz · @uzzehn_bot,
xira @uzzehn_bot suv belgisi. Qiyinlik darajasi, kalit, manba nomi va beti kartaga KIRMAYDI.
Gradient va 3D yo'q. Mavzu bitta hujjat bo'lib kompilyatsiya qilinadi (har savol alohida bet);
xato yoki overflow bo'lsa savolma-savol qayta — aybdor aniq topiladi.
Log'da «Missing character» bo'lsa savol XATO hisoblanadi (xelatex yo'q glifni jimgina tashlaydi).
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import json
import os
import re
import sys
import tempfile
from pathlib import Path

import fitz
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render as R  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[2]
ITEMS = ILDIZ / "data/tarix_5d/qa/items.json"
RASM = ILDIZ / "data/tarix_5d/rasm"
MIKTEX = r"C:\Program Files\MiKTeX\miktex\bin\x64"
QOGOZ_MM = 120
KENGLIK_PX = 1080
SHRIFT = "Arial"

PREAMBULA = r"""\documentclass[11pt]{article}
\usepackage[paperwidth=%(q)dmm,paperheight=700mm,margin=0mm]{geometry}
\usepackage{fontspec}
\usepackage{xcolor}
\usepackage{array}
\definecolor{navy}{HTML}{0B1F3A}
\definecolor{indigo}{HTML}{2A2E7A}
\definecolor{fon}{HTML}{F3F5F9}
\definecolor{chiziq}{HTML}{DCE1EA}
\definecolor{kulrang}{HTML}{667085}
\definecolor{oltin}{HTML}{C9A227}
\setmainfont{%(f)s}
\newfontfamily\qalin{%(f)s}[BoldFont={* Bold}]
\pagestyle{empty}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0pt}
\setlength{\fboxsep}{0pt}
\linespread{1.18}
\emergencystretch=3em
\tolerance=9999
\hbadness=10000
%% O'zbek tilida ko'chirish qoidalari yo'q — ingliz andozasi «qil-gan», «tanso-qchilar» qilib bo'lardi.
\hyphenpenalty=10000
\exhyphenpenalty=10000
\rightskip=0pt plus 1fil\relax
\newlength{\ichki}
\setlength{\ichki}{\dimexpr\paperwidth-14mm\relax}
"""


def tex(s: str) -> str:
    s = s.replace("\\", "\\textbackslash{}")
    for a, b in (("&", "\\&"), ("%", "\\%"), ("$", "\\$"), ("#", "\\#"), ("_", "\\_"), ("{", "\\{"), ("}", "\\}"),
                 ("~", "\\textasciitilde{}"), ("^", "\\textasciicircum{}")):
        s = s.replace(a, b)
    return s.replace("\\textbackslash\\{\\}", "\\textbackslash{}")


def yorliq(it: dict) -> str:
    m = re.match(r"^0*(\d+)([a-z]?)$", it["topic_id"])
    return f"{it['grade']}-SINF · {m.group(1)}{m.group(2)}-MAVZU"


TARIF_BELGI = ""          # oddiy savolda ta'rif qatori: qalin emas, indigo chiziq bilan


def stem_tanasi(stem: str) -> str:
    out = []
    for q in stem.split("\n"):
        q = q.strip()
        if not q:
            out.append("\\vspace{1.2mm}")
            continue
        if q.startswith(TARIF_BELGI):
            out.append("\\vspace{2mm}\\noindent{\\color{indigo}\\vrule width 0.9mm}\\hspace{3mm}"
                       "\\parbox[t]{\\dimexpr\\ichki-4mm}{\\rightskip=0pt plus 1fil\\relax %s}\\par" % tex(q[1:]))
            continue
        m = re.match(r"^((?:IV|III|II|I)\.|[1-4]\.|[a-d]\))\s+(.*)$", q)
        if m:
            out.append("\\vspace{0.8mm}\\noindent\\hangindent=7mm\\hangafter=1\\makebox[7mm][l]{\\textbf{\\color{indigo}%s}}%s\\par"
                       % (tex(m.group(1)), tex(m.group(2))))
        else:
            out.append("\\vspace{0.8mm}{\\fontsize{12.5}{16}\\selectfont\\textbf{%s}}\\par" % tex(q))
    return "\n".join(out)


def bet(it: dict) -> str:
    b = dict(it["brand"])
    if it["question_type"] in ("BEVOSITA_FAKT", "VOQEA→SANA") and "? " in b["stem"] and "\n" not in b["stem"]:
        savol, tarif = b["stem"].split("? ", 1)
        b["stem"] = savol + "?\n" + TARIF_BELGI + tarif
    var = []
    for k in "ABCD":
        var.append(
            "\\vspace{1.6mm}\\noindent\\colorbox{fon}{\\parbox{\\ichki}{\\vspace{2.2mm}\\hspace*{3mm}"
            "\\parbox[t]{\\dimexpr\\ichki-6mm}{\\rightskip=0pt plus 1fil\\relax\\hangindent=7.5mm\\hangafter=1"
            "\\makebox[7.5mm][l]{\\qalin\\bfseries\\color{indigo}%s)}%s\\strut}\\vspace{1.6mm}}}\\par" % (k, tex(b[k])))
    return "\n".join([
        "\\noindent\\colorbox{navy}{\\parbox[c][11mm][c]{\\paperwidth}{\\hspace*{7mm}{\\color{white}\\qalin\\bfseries\\fontsize{11}{13}\\selectfont UZZEHN · TARIX}"
        "\\hfill{\\color{white}\\fontsize{9}{11}\\selectfont %s}\\hspace*{7mm}}}\\par" % tex(yorliq(it)),
        "\\noindent{\\color{oltin}\\rule{22mm}{0.7mm}}\\par",
        "\\vspace{3mm}\\hspace*{7mm}\\begin{minipage}[t]{\\ichki}\\rightskip=0pt plus 1fil\\relax",
        "{\\fontsize{11.5}{15}\\selectfont",
        stem_tanasi(b["stem"]),
        "\\vspace{1.5mm}",
        *var,
        "}\\end{minipage}\\par",
        "\\vspace{4mm}\\noindent\\colorbox{fon}{\\parbox[c][8mm][c]{\\paperwidth}{\\hspace*{7mm}{\\color{kulrang}\\fontsize{8.5}{10}\\selectfont uzzehn.uz}"
        "\\hfill{\\color{kulrang}\\fontsize{8.5}{10}\\selectfont @uzzehn\\_bot}\\hspace*{7mm}}}\\par",
    ])


def bet_rasmi(sahifa) -> Image.Image:
    r = sahifa.rect
    y_max = r.y0
    for d in sahifa.get_drawings():
        y_max = max(y_max, d["rect"].y1)
    for bl in sahifa.get_text("blocks"):
        y_max = max(y_max, bl[3])
    clip = fitz.Rect(r.x0, r.y0, r.x1, min(r.y1, y_max))
    zoom = KENGLIK_PX / (QOGOZ_MM * 72 / 25.4)
    pix = sahifa.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip, alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def _kompil(matn: str, w: Path):
    (w / "q.tex").write_text(matn, encoding="utf-8")
    try:
        R._xelatex_ishga_tushir(w)
    except R.RenderError as e:
        return None, str(e)[:300], False
    log = (w / "q.log").read_text(encoding="utf-8", errors="replace") if (w / "q.log").exists() else ""
    xato = next((l for l in log.splitlines() if l.startswith("!")), "")
    if "Missing character" in log:
        xato = xato or "MISSING_GLYPH: " + next(l for l in log.splitlines() if "Missing character" in l)
    if xato or not (w / "q.pdf").exists():
        return None, (xato or "pdf yo'q")[:300], False
    return w / "q.pdf", "", R._detect_overflow(w / "q.log")


def suv_belgisi(img: Image.Image) -> Image.Image:
    """Faqat markazdagi xira qiya @uzzehn_bot (matn orqasida). Burchak yozuvi yo'q — pastki qatorda bor."""
    from PIL import ImageChops, ImageDraw
    w, h = img.size
    shrift = R._load_font(max(48, w // 8))
    bbox = ImageDraw.Draw(Image.new("RGB", (1, 1))).textbbox((0, 0), R.WATERMARK_TEXT, font=shrift)
    tile = Image.new("RGB", (bbox[2] - bbox[0] + 40, bbox[3] - bbox[1] + 40), (255, 255, 255))
    ImageDraw.Draw(tile).text((20, 20 - bbox[1]), R.WATERMARK_TEXT, font=shrift, fill=(246, 246, 248))
    tile = tile.rotate(28, expand=True, resample=Image.BICUBIC, fillcolor=(255, 255, 255))
    fon = Image.new("RGB", (w, h), (255, 255, 255))
    fon.paste(tile, ((w - tile.width) // 2, (h - tile.height) // 2))
    return ImageChops.darker(fon, img.convert("RGB"))


def _saqla(sahifa, it: dict) -> dict:
    img = suv_belgisi(bet_rasmi(sahifa))
    yol = RASM / f"G{it['grade']:02d}" / f"M{it['topic_id']}" / f"{it['item_id']}.jpg"
    yol.parent.mkdir(parents=True, exist_ok=True)
    img.save(yol, "JPEG", quality=90, optimize=True)
    return {"ok": True, "overflow": False, "px": list(img.size), "bayt": yol.stat().st_size,
            "yol": yol.relative_to(ILDIZ).as_posix()}


def mavzu_ishi(ys: list[dict]) -> dict:
    R.RENDER_TIMEOUT = 900
    pre = PREAMBULA % {"q": QOGOZ_MM, "f": SHRIFT}
    natija = {}
    with tempfile.TemporaryDirectory() as tmp:
        pdf, xato, ortiq = _kompil(pre + "\\begin{document}\n" + "\n\\clearpage\n".join(bet(y) for y in ys)
                                   + "\n\\end{document}\n", Path(tmp))
        if pdf and not ortiq:
            d = fitz.open(pdf)
            if len(d) == len(ys):
                for s, y in zip(d, ys):
                    natija[y["item_id"]] = _saqla(s, y)
                d.close()
                return natija
            d.close()
    for y in ys:
        with tempfile.TemporaryDirectory() as tmp:
            pdf, xato, ortiq = _kompil(pre + "\\begin{document}\n" + bet(y) + "\n\\end{document}\n", Path(tmp))
            if not pdf:
                natija[y["item_id"]] = {"ok": False, "xato": xato}
                continue
            d = fitz.open(pdf)
            natija[y["item_id"]] = _saqla(d[0], y) if len(d) == 1 else {"ok": False, "xato": f"bet soni {len(d)}"}
            natija[y["item_id"]]["overflow"] = ortiq
            d.close()
    return natija


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mavzu", action="append", help="masalan 8-001")
    ap.add_argument("--hammasi", action="store_true")
    ap.add_argument("--ishchi", type=int, default=4)
    a = ap.parse_args()
    if os.path.isdir(MIKTEX) and MIKTEX not in os.environ.get("PATH", ""):
        os.environ["PATH"] = MIKTEX + os.pathsep + os.environ.get("PATH", "")
    items = json.loads(ITEMS.read_text(encoding="utf-8"))
    tanlov = {tuple(m.split("-", 1)) for m in a.mavzu or []}
    guruh = collections.OrderedDict()
    otkazildi = []
    for it in items:
        if not a.hammasi and (str(it["grade"]), it["topic_id"]) not in tanlov:
            continue
        if it["status"] == "FAIL":
            otkazildi.append(it["item_id"])
            continue
        guruh.setdefault((it["grade"], it["topic_id"]), []).append(it)
    nf = RASM / "natija.json"
    natija = json.loads(nf.read_text(encoding="utf-8")) if nf.exists() else {}
    RASM.mkdir(parents=True, exist_ok=True)
    with cf.ProcessPoolExecutor(max_workers=a.ishchi) as ex:
        for f in cf.as_completed([ex.submit(mavzu_ishi, ys) for ys in guruh.values()]):
            n = f.result()
            natija.update(n)
            nf.write_text(json.dumps(natija, ensure_ascii=False, indent=0), encoding="utf-8")
            print("  mavzu:", len(n), "muammo:", sum(1 for v in n.values() if not v.get("ok") or v.get("overflow")))
    tanlangan = [y["item_id"] for ys in guruh.values() for y in ys]
    ok = [k for k in tanlangan if natija.get(k, {}).get("ok") and not natija[k].get("overflow")]
    xato = [k for k in tanlangan if k not in ok]
    print("rasm:", len(ok), "/", len(tanlangan), "| FAIL sabab o'tkazildi:", len(otkazildi), "| xato:", len(xato))
    for k in xato[:20]:
        print("  ", k, natija.get(k))
    return 0 if not xato else 1


if __name__ == "__main__":
    sys.exit(main())
