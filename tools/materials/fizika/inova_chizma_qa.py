"""DIAGRAM QA — chizma manbadagidek TO'LIQ tushganini tekshiradi.

Fayl bor bo'lishi yoki hash mos kelishi to'liqlikni isbotlamaydi:
kesilgan chizmaning ham fayli bor, hashi ham barqaror. Shuning uchun
bu yerda manba beti geometriyasi bilan solishtiriladi — savolning
manbadagi hududidagi HAR BIR grafik obyekt va HAR BIR yorliq
kesimning ichida to'liq turibdimi.

Ishlatish:  python tools/materials/fizika/inova_chizma_qa.py 10
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))

import inova_chizma as chizma  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[3]
FIZIKA = ILDIZ / "fanlar" / "fizika"
MANBA = FIZIKA / "INOVA" / "Innova to'plam 2023.pdf"
# Chizmadan tashqaridagi mayda nuqta (kolontitul chizig'i, bo'sh
# ramka) hududni cheksiz kengaytirmasin.
ENG_KICHIK_OBYEKT = 4.0
# Nisbat farqi shu foizdan oshsa — chizma cho'zilgan.
NISBAT_CHIDAM = 0.06


def _savol_matni(bet: fitz.Page, yolak: fitz.Rect) -> list[fitz.Rect]:
    """Savolning o'z matn qatorlari (yorliqlar emas — ular kengroq)."""
    qatorlar = []
    for blok in bet.get_text("dict")["blocks"]:
        if blok.get("type") != 0:
            continue
        for qator in blok["lines"]:
            quti = fitz.Rect(qator["bbox"])
            if quti.width > chizma.ENG_KENG_YORLIQ and quti.intersects(yolak):
                qatorlar.append(quti)
    return qatorlar


def _obyektlar(bet: fitz.Page, yolak: fitz.Rect) -> list[fitz.Rect]:
    """Yo'lakdagi chizma obyektlari.

    Matn qatori ustidagi vektor yo'llar chizma emas — ular harflarning
    o'z konturi yoki fon to'rtburchagi. Chizma obyekti savol matni
    egallamagan bo'sh yo'lakda turadi.
    """
    matn = _savol_matni(bet, yolak)
    obyektlar = []
    for e in chizma._grafik_elementlar(bet):
        if not e.intersects(yolak):
            continue
        if e.width <= ENG_KICHIK_OBYEKT or e.height <= ENG_KICHIK_OBYEKT:
            continue
        # Matnga tegib turish yetarli emas: chizma qo'shni savol
        # qatoriga 0,1 pt tegib tursa ham rad etilar edi va QA
        # «manbada chizma yo'q» deb xato xabar berardi. Element
        # matnning ichida bo'lsagina — bu harf konturi.
        matnda = sum((e & m).get_area() for m in matn)
        if matnda > e.get_area() * 0.25:
            continue
        # Ustun chegarasidan tashqaridagi va yo'lakning kichik qismini
        # egallagan element chizma emas (bet bezagi, qo'shni savol).
        if e.x0 < yolak.x0 - 1 or e.x1 > yolak.x1 + 1:
            continue
        if (e & yolak).get_area() < e.get_area() * 0.6:
            continue
        obyektlar.append(e)
    # Bir xil qutilar takrorlanmasin (rasm va uning ramkasi).
    noyob: list[fitz.Rect] = []
    for e in obyektlar:
        if not any(abs(e.x0 - n.x0) < 1 and abs(e.y0 - n.y0) < 1
                   and abs(e.x1 - n.x1) < 1 and abs(e.y1 - n.y1) < 1
                   for n in noyob):
            noyob.append(e)
    return noyob


def _yorliqlar(bet: fitz.Page, hudud: fitz.Rect) -> list[tuple[str, fitz.Rect]]:
    """Chizma hududiga tegib turgan qisqa matn yorliqlari."""
    natija = []
    for blok in bet.get_text("dict")["blocks"]:
        if blok.get("type") != 0:
            continue
        for qator in blok["lines"]:
            matn = "".join(s["text"] for s in qator["spans"]).strip()
            quti = fitz.Rect(qator["bbox"])
            if not matn or quti.width > chizma.ENG_KENG_YORLIQ:
                continue
            if quti.intersects(hudud):
                natija.append((matn, quti))
    return natija


def savol_holati(hujjat: fitz.Document, savol: dict) -> dict:
    """Bitta savol uchun chizma to'liqligi holati."""
    holat = {
        "raqam": savol["raqam"],
        "source_has_diagram": False,
        "workbook_has_diagram": bool(savol.get("rasmlar")),
        "diagram_complete": None,
        "xatolar": [],
    }
    bolaklar = savol.get("manba_hududi") or []
    if not bolaklar:
        holat["xatolar"].append("manba hududi saqlanmagan")
        return holat

    # Savol ustun/bet oxirida uzilib, davomi keyingi ustunda bo'lishi
    # mumkin — chizma o'sha davomida turadi, shuning uchun barcha
    # bo'laklar tekshiriladi.
    manba_obyektlari: list[tuple[int, fitz.Rect]] = []
    for bolak in bolaklar:
        bet = hujjat[bolak["bet"] - 1]
        ustun = chizma.USTUNLAR[bolak["ustun"]]
        yolak = fitz.Rect(ustun[0], bolak["ydan"], ustun[1], bolak["ygacha"])
        manba_obyektlari += [(bolak["bet"], o) for o in _obyektlar(bet, yolak)]
    holat["source_has_diagram"] = bool(manba_obyektlari)

    if not holat["source_has_diagram"]:
        # Manbada chizma yo'q — model chizma to'qimaydi (12-band).
        if holat["workbook_has_diagram"]:
            holat["xatolar"].append("manbada chizma yo'q, workbookda bor")
        holat["diagram_complete"] = not holat["workbook_has_diagram"]
        return holat

    if not holat["workbook_has_diagram"]:
        holat["xatolar"].append("manbada chizma bor, workbookda yo'q")
        holat["diagram_complete"] = False
        return holat

    kesimlar = [(r["bet"], fitz.Rect(*r["bbox"])) for r in savol["rasmlar"]]

    # FULL_OBJECT — har bir grafik obyekt biror kesim ichida to'liq.
    for bet_raqam, obyekt in manba_obyektlari:
        moslar = [k for b, k in kesimlar if b == bet_raqam]
        if not any(k.contains(obyekt) for k in moslar):
            qisman = any(k.intersects(obyekt) for k in moslar)
            holat["xatolar"].append(
                f"{'kesilgan' if qisman else 'tushmagan'} obyekt "
                f"{bet_raqam}-betda {[round(v) for v in obyekt]}")

    # LABELS — chizma yorliqlari (`5`, `A`, `R`) to'liq kirganmi.
    for bet_raqam, kesim in kesimlar:
        for matn, quti in _yorliqlar(hujjat[bet_raqam - 1], kesim):
            if not kesim.contains(quti):
                holat["xatolar"].append(f"yorliq kesilgan: `{matn}`")

    # ASPECT_RATIO — chizma cho'zilmagan.
    for rasm in savol["rasmlar"]:
        piksel = rasm.get("piksel") or [0, 0]
        if piksel[0] and piksel[1] and rasm.get("bal"):
            asl = piksel[0] / piksel[1]
            joy = rasm["en"] / rasm["bal"]
            if abs(asl - joy) / max(asl, 0.01) > NISBAT_CHIDAM:
                holat["xatolar"].append(
                    f"{rasm['fayl']} nisbati buzilgan ({asl:.2f} -> {joy:.2f})")
        # READABILITY — manba zichligi past bo'lsa ekspert qarori kerak.
        if rasm.get("source_quality") == "LOW":
            holat["xatolar"].append(
                f"{rasm['fayl']} manba sifati past ({rasm.get('source_dpi')} DPI)")

    holat["diagram_complete"] = not holat["xatolar"]
    return holat


def matritsa(raqam: int) -> list[dict]:
    asl = json.loads(
        (FIZIKA / "asl" / f"{raqam:03d}" / "asl.json").read_text(encoding="utf-8"))
    hujjat = fitz.open(MANBA)
    return [savol_holati(hujjat, s) for s in asl["savollar"]]


def hisobot(raqam: int) -> str:
    qatorlar = matritsa(raqam)
    manbada = [q for q in qatorlar if q["source_has_diagram"]]
    workbookda = [q for q in qatorlar if q["workbook_has_diagram"]]
    toliq = [q for q in manbada if q["diagram_complete"]]
    yoq = [q for q in manbada if not q["workbook_has_diagram"]]
    kesilgan = [q for q in manbada if q["workbook_has_diagram"]
                and not q["diagram_complete"]]
    matn = [
        f"DIAGRAM MATRITSASI — {raqam}-mavzu",
        f"  Questions total:   {len(qatorlar)}",
        f"  Source diagrams:   {len(manbada)}",
        f"  Workbook diagrams: {len(workbookda)}",
        f"  Complete:          {len(toliq)}",
        f"  Missing:           {len(yoq)}",
        f"  Partial/cropped:   {len(kesilgan)}",
    ]
    for q in manbada:
        if q["xatolar"]:
            matn.append(f"  {q['raqam']:3}-savol:")
            matn += [f"       {x}" for x in q["xatolar"][:6]]
    return "\n".join(matn)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(hisobot(int(sys.argv[1])))
