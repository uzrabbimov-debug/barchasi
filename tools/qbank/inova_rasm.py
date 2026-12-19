# -*- coding: utf-8 -*-
"""INOVA savollarini xelatex bilan rasm (JPEG) qiladi — bot shu rasmni yuboradi.

Nega hamma savol rasm qilinadi, faqat chizmalilar emas. Botning o'z
kartasi (`latex_render.render_test_card_png`) Pillow bilan matn chizadi
va LaTeX'ni Unicode'ga aylantiradi. Noma'lum makroni u JIMGINA buzadi:
`\\yad{4}{2}{He}` kartada `yad42He` bo'lib chiqadi va hech qanday xato
bermaydi. Workbooklarda mavzuga xos 150 dan ortiq makro bor, shuning
uchun "qaysi savol kartaga sig'adi" degan tanlov ishonchli emas. Hamma
savol bitta yo'l bilan render qilinsa, darvoza (kompilyatsiya xatosi 0,
overflow 0) butun bazani qamraydi.

Tezlik. Bitta savolga bitta xelatex ~7 s (paketlar har safar
yuklanadi) — 6135 savol uchun soatlab. Shuning uchun MAVZU bitta
hujjat bo'lib kompilyatsiya qilinadi, har savol alohida betda. Mavzuda
xato yoki overflow chiqsa, o'sha mavzu SAVOLMA-SAVOL qayta render
qilinadi — aybdor savol aniq topiladi, qolganlari baribir tayyor bo'ladi.

Har hujjat = premium.sty ranglari/kutubxonalari + O'SHA MAVZU
preambulasidagi makrolar (bir nom turli mavzuda turlicha) + savol matni +
chizma + variantlar. Yechim, kalit va manba KIRMAYDI.

Chiqish:
    data/fizika_inova_rasm/INNOVA_NNN_QQQ.jpg
    data/fanlar/fizika/03_test_baza/inova_rasm_natija.json

Ishlatish:
    python tools/qbank/inova_rasm.py                   # hammasi (tayyor mavzular o'tkaziladi)
    python tools/qbank/inova_rasm.py --mavzu 143       # bitta mavzu
    python tools/qbank/inova_rasm.py --qayta           # tayyorlarini ham qayta
    python tools/qbank/inova_rasm.py --ishchi 4
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import io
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
PREM = ILDIZ / "fanlar" / "fizika" / "PREMIUM_INNOVA"
BAZA_PAPKA = ILDIZ / "data" / "fanlar" / "fizika" / "03_test_baza"
RASM_PAPKA = ILDIZ / "data" / "fizika_inova_rasm"
NATIJA = BAZA_PAPKA / "inova_rasm_natija.json"
MIKTEX = r"C:\Program Files\MiKTeX\miktex\bin\x64"

QOGOZ_MM = 120
KENGLIK_PX = 1080
MAVZU_TIMEOUT = 1200

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

PREAMBULA = r"""\documentclass[11pt]{article}
\usepackage[paperwidth=%(qogoz)dmm,paperheight=900mm,margin=5mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb,mathtools}
\usepackage{xcolor}
\usepackage{tikz}
\usepackage{graphicx}
\usepackage{array,booktabs,tabularx}
\usetikzlibrary{arrows.meta,positioning,calc,patterns,decorations.pathreplacing,decorations.markings}
\definecolor{navy}{HTML}{0B1F3A}
\definecolor{navy2}{HTML}{102A56}
\definecolor{aksent}{HTML}{2563EB}
\definecolor{fon}{HTML}{F4F7FB}
\definecolor{chiziq}{HTML}{D7DEEA}
\definecolor{kulrang}{HTML}{5B6577}
\definecolor{ogoh}{HTML}{B3261E}
\setmainfont{Latin Modern Roman}[Ligatures=TeX]
\newfontfamily\sarlavhashrift{Latin Modern Sans}[Ligatures=TeX]
\providecommand{\sans}{\sarlavhashrift}
\pagestyle{empty}
\setlength{\parindent}{0pt}
\setlength{\parskip}{3pt}
\linespread{1.12}
\emergencystretch=3em
\tolerance=9999
\hbadness=10000
"""


def preambula(mavzu: dict) -> str:
    papka = (PREM / mavzu["papka"]).as_posix()
    return "\n".join([PREAMBULA % {"qogoz": QOGOZ_MM},
                      R.YUNON_XARITASI,
                      mavzu["preambula"],
                      "\\graphicspath{{%s/}}" % papka])


def bet_tanasi(y: dict) -> str:
    """Bitta savolning hujjat tanasi (preambulasiz)."""
    # Bet doim hosil bo'lsin (bo'sh savol ham bet egallaydi). `\par`
    # SHART: usiz manfiy `\vspace` savol paragrafining ichiga tushadi va
    # ikkinchi qatorni birinchisining ustiga chiqarib qo'yadi
    # (001-2, 138-46 da ko'rindi).
    bolak = ["\\mbox{}\\par\\vspace{-\\baselineskip}"]

    stem = y["stem_tex"].strip()
    # Paragraf boshidagi `\\` — «There's no line here to end».
    stem = re.sub(r"^(\s*\\\\(\[[^\]]*\])?\s*)+", "", stem)
    stem = re.sub(r"(\\par|\n\s*\n)\s*\\\\(\[[^\]]*\])?", r"\1", stem)
    if stem:
        bolak.append(stem + "\\par")

    for c in y["chizmalar"]:
        c = c.strip()
        if not c.startswith("\\begin{center}"):
            c = "\\begin{center}\n" + c + "\n\\end{center}"
        bolak.append("\\medskip\n" + c)

    if y["variantlar"]:
        bolak.append("\\medskip")
        for v in y["variantlar"]:
            bolak.append("\\noindent\\hangindent=1.7em\\hangafter=1"
                         "\\makebox[1.7em][l]{\\textbf{%s)}}%s\\par"
                         % (v["id"], v["tex"]))
    if y.get("keyin_tex"):
        bolak.append("\\medskip\n" + y["keyin_tex"] + "\\par")
    return "\n".join(bolak)


def bet_rasmi(bet) -> Image.Image:
    """Betni mazmun balandligigacha qirqib, KENGLIK_PX enida rasm qiladi."""
    r = bet.rect
    past = r.y1 - 5
    y_max = r.y0
    for b in bet.get_text("blocks"):
        y_max = max(y_max, b[3])
    for d in bet.get_drawings():
        if d["rect"].y1 >= past:
            continue
        y_max = max(y_max, d["rect"].y1)
    for info in bet.get_image_info():
        y_max = max(y_max, info["bbox"][3])
    zaxira = 5 * 72 / 25.4
    clip = fitz.Rect(r.x0, r.y0, r.x1, min(r.y1, y_max + zaxira))
    zoom = KENGLIK_PX / (QOGOZ_MM * 72 / 25.4)
    pix = bet.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip, alpha=False)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def _kompilyatsiya(tex: str, w: Path) -> tuple[Path | None, str, bool]:
    """(pdf yoki None, xato matni, overflow)."""
    (w / "q.tex").write_text(tex, encoding="utf-8")
    try:
        R._xelatex_ishga_tushir(w)
    except R.RenderError as e:
        return None, str(e)[:400], False
    pdf, log = w / "q.pdf", w / "q.log"
    xato = ""
    if log.exists():
        qatorlar = log.read_text(encoding="utf-8", errors="replace").splitlines()
        for i, q in enumerate(qatorlar):
            if q.startswith("!"):
                xato = " / ".join(qatorlar[i:i + 3])
                break
    if not pdf.exists() or xato:
        return None, (xato or "pdf yo'q")[:400], False
    return pdf, "", R._detect_overflow(log)


def _saqla(bet, kalit: str) -> dict:
    img = R._watermark(bet_rasmi(bet))
    chiqish = RASM_PAPKA / (kalit + ".jpg")
    img.save(chiqish, "JPEG", quality=90, optimize=True)
    return {"ok": True, "overflow": False, "balandlik": img.height,
            "bayt": chiqish.stat().st_size,
            "yol": chiqish.relative_to(ILDIZ).as_posix()}


def mavzu_ishi(vazifa: tuple[dict, list[dict]]) -> dict[str, dict]:
    """Bitta mavzu: avval to'plam, muammo bo'lsa savolma-savol."""
    R.RENDER_TIMEOUT = MAVZU_TIMEOUT
    mavzu, ys = vazifa
    pre = preambula(mavzu)
    natija: dict[str, dict] = {}

    tex = (pre + "\n\\begin{document}\n"
           + "\n\\clearpage\n".join(bet_tanasi(y) for y in ys)
           + "\n\\end{document}\n")
    with tempfile.TemporaryDirectory() as tmp:
        pdf, xato, overflow = _kompilyatsiya(tex, Path(tmp))
        if pdf is not None and not overflow:
            doc = fitz.open(pdf)
            if len(doc) == len(ys):
                for bet, y in zip(doc, ys):
                    natija[kalit_nomi(y)] = _saqla(bet, kalit_nomi(y))
                doc.close()
                return natija
            doc.close()

    # Savolma-savol: aybdorni aniq topish uchun
    for y in ys:
        k = kalit_nomi(y)
        tex = pre + "\n\\begin{document}\n" + bet_tanasi(y) + "\n\\end{document}\n"
        with tempfile.TemporaryDirectory() as tmp:
            pdf, xato, overflow = _kompilyatsiya(tex, Path(tmp))
            if pdf is None:
                natija[k] = {"ok": False, "xato": xato}
                continue
            doc = fitz.open(pdf)
            if len(doc) != 1:
                natija[k] = {"ok": False, "xato": "bet soni %d" % len(doc)}
                doc.close()
                continue
            natija[k] = _saqla(doc[0], k)
            natija[k]["overflow"] = overflow
            doc.close()
    return natija


def kalit_nomi(y: dict) -> str:
    return "%s_%03d" % (y["canonical_id"], y["n"])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mavzu", type=int, action="append")
    ap.add_argument("--qayta", action="store_true")
    ap.add_argument("--ishchi", type=int, default=4)
    a = ap.parse_args()

    if os.path.isdir(MIKTEX) and MIKTEX not in os.environ.get("PATH", ""):
        os.environ["PATH"] = MIKTEX + os.pathsep + os.environ.get("PATH", "")

    yozuvlar = [json.loads(q) for q in
                io.open(BAZA_PAPKA / "inova_savollar.jsonl", encoding="utf-8")]
    mavzular = {m["canonical_id"]: m for m in json.load(
        io.open(BAZA_PAPKA / "inova_mavzular.json", encoding="utf-8"))}
    natija = {}
    if NATIJA.exists():
        natija = json.load(io.open(NATIJA, encoding="utf-8"))

    RASM_PAPKA.mkdir(parents=True, exist_ok=True)
    guruh = collections.OrderedDict()
    for y in yozuvlar:
        if a.mavzu and y["raqam_mavzu"] not in a.mavzu:
            continue
        guruh.setdefault(y["canonical_id"], []).append(y)

    vazifalar = []
    for cid, ys in guruh.items():
        tayyor = all(natija.get(kalit_nomi(y), {}).get("ok")
                     and (RASM_PAPKA / (kalit_nomi(y) + ".jpg")).exists()
                     for y in ys)
        if a.qayta or not tayyor:
            vazifalar.append((mavzular[cid], ys))
    # Katta mavzular avval: ishchilar teng yuklansin
    vazifalar.sort(key=lambda v: -len(v[1]))
    print("mavzu navbati:", len(vazifalar),
          "| savol:", sum(len(v[1]) for v in vazifalar))

    with cf.ProcessPoolExecutor(max_workers=a.ishchi) as ex:
        kutish = {ex.submit(mavzu_ishi, v): v[0]["canonical_id"] for v in vazifalar}
        for f in cf.as_completed(kutish):
            cid = kutish[f]
            try:
                n = f.result()
            except Exception as e:  # ishchi yiqilsa ham qolganlari davom etsin
                print("  YIQILDI", cid, e)
                continue
            natija.update(n)
            yomon = sum(1 for v in n.values() if not v.get("ok") or v.get("overflow"))
            print("  %s: %d savol, muammo %d" % (cid, len(n), yomon))
            io.open(NATIJA, "w", encoding="utf-8").write(
                json.dumps(natija, ensure_ascii=False, indent=0))

    tanlangan = [kalit_nomi(y) for ys in guruh.values() for y in ys]
    ok = [k for k in tanlangan if natija.get(k, {}).get("ok")]
    xato = [k for k in tanlangan if k in natija and not natija[k].get("ok")]
    yoq = [k for k in tanlangan if k not in natija]
    ortiq = [k for k in ok if natija[k].get("overflow")]
    baland = [k for k in ok if natija[k].get("balandlik", 0) > 2400]
    print("tayyor   :", len(ok), "/", len(tanlangan))
    print("xato     :", len(xato))
    print("yo'q     :", len(yoq))
    print("overflow :", len(ortiq), ortiq[:20])
    print("baland   :", len(baland), baland[:10])
    print("hajm     : %.1f MB" % (sum(natija[k].get("bayt", 0) for k in ok) / 1048576))
    turlar = collections.Counter(natija[k]["xato"].split(" / ")[0][:90] for k in xato)
    for t, n in turlar.most_common(15):
        print("  %4d  %s" % (n, t))
    for k in xato[:15]:
        print("  ", k, natija[k]["xato"][:220])
    return 0 if not xato and not yoq and not ortiq else 1


if __name__ == "__main__":
    sys.exit(main())
