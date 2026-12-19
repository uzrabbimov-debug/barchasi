# -*- coding: utf-8 -*-
"""Milliy sertifikat testini BIZNING dizaynda varaqa qiladi (PDF).

Nega. Manba PDF lari har xil ko'rinishda: kimdir skan, kimdir ikki
ustun, javoblari alohida faylda yoki oxirgi betda. O'quvchi uchun
hammasi bir xil ko'rinishi va **to'g'ri javob shu yerning o'zida
belgilangan** bo'lishi kerak.

Kirish — `tarix_import.partiya()` chiqargan JSON (savol matni,
variantlar, `answer_key`). Chiqish — `data/test_varaqalari/<nom>.pdf`.

To'g'ri variant yashil fonda, chap chetida ✓ bilan chiziladi; kaliti
yo'q savol umuman chizilmaydi (yolg'on javob ko'rsatgandan ko'ra
tashlab ketgan ma'qul).

    python tools/qollanma/test_varaq.py partiya.json
    python tools/qollanma/test_varaq.py --papka <partiya papkasi>
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import varaq as V  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[2]
CHIQISH = ILDIZ / "data" / "test_varaqalari"

CSS = V.CSS + """
body { font-size: 12pt; padding: 12mm 12mm 3mm 12mm; }
p.manba { text-align: center; font-size: 10pt; color: #555; margin: 0 0 12px; }
div.savol { margin: 0 0 11px; break-inside: avoid; page-break-inside: avoid; }
div.savol > p.matn { margin: 0 0 5px; text-align: justify; }
div.savol > p.matn span.raqam {
  display: inline-block; min-width: 26px; font-weight: 700; color: #1F4E79; }
table.variant { width: 100%; border-collapse: separate; border-spacing: 0 3px; }
table.variant td { padding: 3px 8px; border: 1px solid #bbb; border-radius: 6px; }
table.variant td.belgi { width: 22px; border: none; text-align: center;
  font-weight: 700; color: #2E7D32; padding: 0; }
table.variant tr.togri td.javob {
  background: #E8F5E9; border-color: #2E7D32; font-weight: 700; }
p.kalit { margin: 3px 0 0; font-size: 10pt; color: #2E7D32; font-weight: 700; }
"""

HARF = ("A", "B", "C", "D", "E", "F")
# Manba PDF larida qatorlar `-` bilan uzilgan holda keladi.
BOSH_RAQAM = re.compile(r"^\s*\d{1,3}\s*[.)]\s*")

# Manba PDF larida apostrof `to„siq`, `bo‘lgan` kabi turli belgilar
# bilan keladi. `stem_text` tozalangan, `variantlar` esa xom qoladi —
# shu sababli variant matni ham shu yerda bir xil apostrofga keltiriladi.
APOSTROF = {"„": "'", "“": "'", "”": "'", "‘": "'",
            "’": "'", "ʻ": "'", "ʼ": "'", "`": "'"}


def _tozala(s: str) -> str:
    for eski, yangi in APOSTROF.items():
        s = s.replace(eski, yangi)
    return s


def _q(s: str) -> str:
    return html.escape((s or "").strip())


# VARIANT UZUNLIGI DARVOZASI.
#
# Ajratuvchi ba'zan keyingi savolning matnini oxirgi variantga qo'shib
# yuboradi (o'lchandi 06.09.2026, TMS.11-MART 2-savol: D variantiga
# butun bir jadval tushib qolgan). Bunday savol varaqaga chiqsa
# o'quvchi nima o'qiyotganini tushunmaydi — shuning uchun chiqarilmaydi.
# Chegara real variantlardan olindi: kalitli savollarning 99 foizida
# variant 120 belgidan qisqa.
MAKS_VARIANT = 180


def sifatli(s: dict) -> bool:
    """Varaqaga chiqarish mumkinmi."""
    if not s.get("toliq") or not (s.get("answer_key") or "").strip():
        return False
    v = s.get("variantlar") or s.get("options") or {}
    if len(v) < 2:
        return False
    if any(len(str(x)) > MAKS_VARIANT for x in v.values()):
        return False
    kalit = (s.get("answer_key") or "").strip().upper()[:1]
    return kalit in v or kalit.lower() in v


def _savol(n: int, s: dict) -> str:
    matn = BOSH_RAQAM.sub("", _tozala(s.get("stem_text") or ""))
    variantlar = s.get("variantlar") or s.get("options") or {}
    if isinstance(variantlar, str):
        variantlar = json.loads(variantlar)
    kalit = (s.get("answer_key") or "").strip().upper()[:1]
    qatorlar = []
    for h in HARF:
        v = variantlar.get(h) or variantlar.get(h.lower())
        if not v:
            continue
        togri = h == kalit
        qatorlar.append(
            '<tr class="%s"><td class="belgi">%s</td>'
            '<td class="javob"><b>%s)</b> %s</td></tr>'
            % ("togri" if togri else "", "&#10003;" if togri else "",
               h, _q(_tozala(v))))
    return ('<div class="savol"><p class="matn">'
            '<span class="raqam">%d.</span>%s</p>'
            '<table class="variant">%s</table></div>'
            % (n, _q(matn), "".join(qatorlar)))


def html_yasa(sarlavha: str, manba: str, savollar: list[dict]) -> str:
    tana = "".join(_savol(i, s) for i, s in enumerate(savollar, 1))
    return ("<!doctype html><meta charset='utf-8'><style>%s</style>"
            "<h1 class='mavzu'>%s</h1><p class='manba'>%s</p>%s"
            % (CSS, _q(sarlavha), _q(manba), tana))


def yasa(partiya: dict, nom: str | None = None,
         sarlavha: str | None = None,
         manba: str | None = None) -> Path | None:
    savollar = [s for s in partiya["savollar"] if sifatli(s)]
    if not savollar:
        return None
    test = sarlavha or Path(partiya["test_fayli"]).stem
    nom = nom or re.sub(r"[^0-9A-Za-z]+", "-", test).strip("-").lower()[:70]
    manba = manba or "Manba: %s  ·  kalit: %s  ·  %d ta javobi belgilangan savol" % (
        Path(partiya["test_fayli"]).name,
        Path(partiya["kalit_fayli"]).name if partiya.get("kalit_fayli")
        else "savol varag'ining o'zida",
        len(savollar))
    from playwright.sync_api import sync_playwright          # noqa: PLC0415
    CHIQISH.mkdir(parents=True, exist_ok=True)
    yol = CHIQISH / (nom + ".pdf")
    with sync_playwright() as p:
        b = p.chromium.launch()
        sahifa = b.new_page(viewport={"width": 794, "height": 1123})
        sahifa.set_content(html_yasa(test, manba, savollar), wait_until="load")
        sahifa.pdf(path=str(yol), format="A4", print_background=True,
                   display_header_footer=True,
                   header_template=V.BOSH_QISM, footer_template=V.BET_ALTI,
                   margin={"top": "0", "bottom": "11mm",
                           "left": "0", "right": "0"})
        b.close()
    return yol


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("mazmun", nargs="?")
    p.add_argument("--papka")
    a = p.parse_args(argv)
    fayllar = (sorted(Path(a.papka).glob("*.json")) if a.papka
               else [Path(a.mazmun)])
    jami = 0
    for f in fayllar:
        d = json.loads(f.read_text(encoding="utf-8-sig"))
        yol = yasa(d)
        if yol is None:
            print("kalitli savol yo'q:", f.name)
            continue
        n = len([s for s in d["savollar"] if sifatli(s)])
        jami += n
        print("%-62s %3d savol" % (yol.name, n))
    print("\nJami %d varaqa, %d savol" % (len(fayllar), jami))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
