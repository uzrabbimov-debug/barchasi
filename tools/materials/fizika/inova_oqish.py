"""READABILITY QA — chizma student PDFda haqiqatan o'qiladimi.

DPI raqami o'zi yetarli emas (9- va 32-bandlar): chizma yakuniy
PDFda qanday o'lchamda turgani, yorlig'i necha millimetr chiqqani va
chiziq chetlari qanchalik yoyilgani birga baholanadi.

Qaror (8- va 43-bandlar):
    SOURCE_CLEAR       -> to'liq xavfsiz crop
    SOURCE_SOFT        -> crop + ko'z bilan tekshirish
    SOURCE_UNREADABLE  -> toza qayta chizish

Ishlatish:  python tools/materials/fizika/inova_oqish.py 9
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import fitz
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))

ILDIZ = Path(__file__).resolve().parents[3]
FIZIKA = ILDIZ / "fanlar" / "fizika"
MANBA = FIZIKA / "INOVA" / "Innova to'plam 2023.pdf"

# Yakuniy PDFdagi eng kichik yorliq balandligi (mm). 1,6 mm ~ 4,5 pt:
# bundan kichigi bosmada ham, telefonda ham o'qilmaydi.
YORLIQ_YAXSHI = 1.9
YORLIQ_CHEGARA = 1.6
# Joylashgan chizmaning haqiqiy zichligi.
DPI_YAXSHI = 200.0
DPI_CHEGARA = 150.0
# Chiziq chetining yoyilishi: qora piksel atrofidagi kul rang ulushi.
YUMSHOQ_YAXSHI = 1.15
YUMSHOQ_CHEGARA = 1.6


def _yoyilish(yol: Path) -> float:
    """Chiziq chetidagi oraliq halqa qalinligi (1 ~ keskin).

    Faqat qora pikselga TEGIB turgan oraliq piksellar sanaladi:
    shunda manbadagi kulrang to'ldirish (yo'l, aylana ichi) loyqalik
    deb hisoblanmaydi. Loyqa skanda qora chiziq atrofida bir emas,
    bir necha oraliq halqa bo'ladi va nisbat ortadi.
    """
    kul = np.asarray(Image.open(yol).convert("L"), dtype=np.uint8)
    qora = kul < 110
    if not qora.any():
        return 9.9
    oraliq = (kul >= 110) & (kul < 210)

    def qoshni(mask: np.ndarray) -> np.ndarray:
        chet = np.zeros_like(mask)
        chet[1:, :] |= mask[:-1, :]
        chet[:-1, :] |= mask[1:, :]
        chet[:, 1:] |= mask[:, :-1]
        chet[:, :-1] |= mask[:, 1:]
        return chet

    qora_qoshni = qoshni(qora)
    perimetr = int((qora & qoshni(~qora)).sum())
    if perimetr == 0:
        return 9.9
    return float((oraliq & qora_qoshni).sum() / perimetr)


def _joylashgan(pdf: Path) -> dict[tuple[int, int], fitz.Rect]:
    """Yakuniy PDFdagi rasmlar: piksel o'lchami -> ko'rsatilgan quti."""
    natija: dict[tuple[int, int], fitz.Rect] = {}
    hujjat = fitz.open(pdf)
    for bet in hujjat:
        for tasvir in bet.get_images(full=True):
            kalit = (tasvir[2], tasvir[3])
            for quti in bet.get_image_rects(tasvir[0]):
                natija.setdefault(kalit, quti)
    return natija


def _piksel(yol: Path) -> tuple[int, int]:
    """PNG faylining haqiqiy piksel o'lchami."""
    with Image.open(yol) as im:
        return im.size


def _eng_kichik_yorliq(bet: fitz.Page, quti: fitz.Rect) -> float:
    """Chizma ichidagi eng kichik matn balandligi (pt)."""
    balandliklar = []
    for blok in bet.get_text("dict")["blocks"]:
        if blok.get("type") != 0:
            continue
        for qator in blok["lines"]:
            for span in qator["spans"]:
                span_quti = fitz.Rect(span["bbox"])
                if not span["text"].strip():
                    continue
                if (span_quti & quti).get_area() > span_quti.get_area() * 0.8:
                    balandliklar.append(span_quti.height)
    return min(balandliklar) if balandliklar else 0.0


def baho(raqam: int) -> list[dict]:
    """Mavzudagi har chizma uchun o'qilish bahosi."""
    papka = FIZIKA / "asl" / f"{raqam:03d}"
    asl = json.loads((papka / "asl.json").read_text(encoding="utf-8"))
    pdf = FIZIKA / "workbook" / f"{raqam:03d}" / f"{raqam:03d}_workbook.pdf"
    joylar = _joylashgan(pdf) if pdf.exists() else {}
    manba = fitz.open(MANBA)

    natija = []
    for savol in asl["savollar"]:
        for rasm in savol.get("rasmlar", []):
            piksel = _piksel(papka / "rasm" / rasm["fayl"])
            quti = joylar.get(piksel)
            en_mm = quti.width / 72 * 25.4 if quti else 0.0
            dpi = (piksel[0] / (quti.width / 72)) if quti and quti.width else 0.0
            yorliq_pt = _eng_kichik_yorliq(manba[rasm["bet"] - 1],
                                           fitz.Rect(*rasm["bbox"]))
            nisbat = (quti.width / rasm["en"]) if quti and rasm["en"] else 0.0
            yorliq_mm = yorliq_pt * nisbat / 72 * 25.4
            yumshoq = _yoyilish(papka / "rasm" / rasm["fayl"])

            if (dpi and dpi < DPI_CHEGARA) or (yorliq_mm and
                                               yorliq_mm < YORLIQ_CHEGARA) \
                    or yumshoq > YUMSHOQ_CHEGARA:
                qaror = "SOURCE_UNREADABLE"
            elif (dpi < DPI_YAXSHI or (yorliq_mm and yorliq_mm < YORLIQ_YAXSHI)
                  or yumshoq > YUMSHOQ_YAXSHI):
                qaror = "SOURCE_SOFT"
            else:
                qaror = "SOURCE_CLEAR"

            natija.append({
                "savol": savol["raqam"], "fayl": rasm["fayl"],
                "joylashgan_mm": round(en_mm, 1),
                "joylashgan_dpi": round(dpi, 1),
                "yorliq_mm": round(yorliq_mm, 2),
                "chet_yoyilishi": round(yumshoq, 3),
                "qaror": qaror,
            })
    return natija


def hisobot(raqam: int) -> str:
    qatorlar = baho(raqam)
    sanoq = {"SOURCE_CLEAR": 0, "SOURCE_SOFT": 0, "SOURCE_UNREADABLE": 0}
    for q in qatorlar:
        sanoq[q["qaror"]] += 1
    matn = [f"READABILITY — {raqam}-mavzu ({len(qatorlar)} ta chizma)",
            f"  SOURCE_CLEAR       {sanoq['SOURCE_CLEAR']}",
            f"  SOURCE_SOFT        {sanoq['SOURCE_SOFT']}",
            f"  SOURCE_UNREADABLE  {sanoq['SOURCE_UNREADABLE']}"]
    for q in qatorlar:
        if q["qaror"] != "SOURCE_CLEAR":
            matn.append(f"    {q['savol']}-savol {q['fayl']}: {q['qaror']} "
                        f"({q['joylashgan_mm']} mm, {q['joylashgan_dpi']} DPI, "
                        f"yorliq {q['yorliq_mm']} mm, "
                        f"chet {q['chet_yoyilishi']})")
    return "\n".join(matn)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(hisobot(int(sys.argv[1])))
