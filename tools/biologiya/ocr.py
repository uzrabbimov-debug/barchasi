# -*- coding: utf-8 -*-
"""Skanerlangan darsliklar uchun OCR — natija faqat OCR_DRAFT.

QOIDA
OCR natijasi HECH QACHON kanonik matn emas. Quvur:

    SCAN PAGE -> OCR -> NORMALIZATSIYA -> MANBA RASM BILAN SOLISHTIRISH
    -> BIOLOGIK QA -> EKSPERT KO'RIGI -> VERIFIED_TEXT

Bu skript quvurning faqat birinchi ikki bosqichini bajaradi va
`ocr_status = OCR_DRAFT` qo'yadi. `verified_text` bo'sh qoladi.

O'ZBEK MATNIDAGI TUZOQLAR (haqiqiy natijada ko'rilgan)
  «yeryong^oq»   G' o'rniga ^
  «urug′»        tutuq belgisi o'rniga prime (U+2032)
  «ko’tarilib»   o' o'rniga o + o'ng qo'shtirnoq
  «7-rasm.Ikki»  nuqtadan keyin probel yo'qolgan
Normalizatsiya shu belgilarni bir xilga keltiradi, LEKIN har
o'zgarish sanab boriladi va sahifa yozuviga tushadi — jimgina
tuzatish yo'q.

BIOLOGIK XAVFLI BELGILAR alohida belgilanadi: lotincha nomlar,
son + birlik, foiz, ×, indeks, l/I/1 va O/0 chalkashligi.

    venv/Scripts/python.exe tools/biologiya/ocr.py drs06a 138-144
    venv/Scripts/python.exe tools/biologiya/ocr.py drs06a 40 --qayta
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
KITOB_PAPKA = FAN / "01_pdf"
OCR_PAPKA = FAN / "06_ocr"

DPI = 200

# Tutuq belgisi (o‘, g‘) va apostrof (ma’lum) uchun bir xil yozuv
TUTUQ = "‘"        # U+2018
APOSTROF = "’"     # U+2019
# OCR chiqaradigan barcha variantlar
BELGILAR = "'`´ʻʼ′‵‛^*°“”\""

# Lotincha ikki so'zli nom: «Chlamydomonas reinhardtii»
# Gap o'rtasidagi bosh harfli so'z — organizm nomi, olim familiyasi
# yoki joy nomi. Aynan shular OCR da buziladi va aynan shular
# tekshirilishi kerak. Lotincha binomial nomni matndan ishonchli
# ajratib bo'lmaydi (kursiv ma'lumoti OCR da yo'q), shuning uchun
# «lotincha nom» taxmini o'rniga shu aniq qoida ishlatiladi.
BOSH_HARF = re.compile(r"(?<=[a-z,] )([A-ZА-Я][a-zа-я‘’]{3,})")
# Son va birlik: «5-20 sm», «1 m», «30 %»
BIRLIK = re.compile(r"\d[\d,.\-–]*\s*(?:%|sm|mm|km|kg|mg|ml|m|g|s|C|°)")
# So'z ICHIDA raqam (0/1) yoki kichik harflar orasida bosh harf
# I/O turishi — OCR chalkashligining haqiqiy alomati. Oddiy «l»
# harfini «1» dan farqlab bo'lmaydi, shuning uchun u belgilanmaydi:
# aks holda «ildiz» kabi har bir so'z bayroq olardi.
SHUBHA = re.compile(r"[a-zа-я][01][a-zа-я]|[a-zа-я][IO][a-zа-я]")
# «bo limi», «urug larning» — tutuq belgisi butunlay tushib qolgan
TUSHGAN = re.compile(r"\w*[oOgG] [a-z]{2,}")


def _kitob(kod: str) -> Path:
    yol = KITOB_PAPKA / f"{kod}.pdf"
    if not yol.exists():
        raise SystemExit(f"topilmadi: {yol}")
    return yol


def normalizatsiya(matn: str) -> tuple[str, list[str]]:
    """Apostrof variantlarini bir xilga keltiradi.

    O'zbek imlosida ikki xil belgi bor va ular ma'no ajratadi:
      tutuq belgisi   o‘, g‘   (harfning bir qismi)
      apostrof        ma’lum   (tovush ajratadi)
    OCR ikkalasini ham tasodifiy belgilar bilan chiqaradi. Qoida:
    o/g dan keyin kelgani — tutuq, qolgani — apostrof.
    """
    ozgarish: list[str] = []
    natija = []
    for i, ch in enumerate(matn):
        if ch in BELGILAR:
            oldingi = matn[i - 1] if i else ""
            yangi = TUTUQ if oldingi in "oOgG" else APOSTROF
            if ch != yangi:
                ozgarish.append(f"{oldingi}{ch}->{oldingi}{yangi}")
            natija.append(yangi)
        else:
            natija.append(ch)
    matn = "".join(natija)
    # «7-rasm.Ikki» -> «7-rasm. Ikki» (nuqtadan keyin bosh harf)
    matn, n = re.subn(r"(?<=[a-z])\.(?=[A-Z])", ". ", matn)
    if n:
        ozgarish.append(f"nuqtadan keyin probel qo'shildi x{n}")
    return matn, ozgarish


def _tushgan_tutuq(matn: str) -> list[str]:
    """Tutuq belgisi butunlay tushib qolgan o'rinlar.

    «bo limi», «urug larning» — OCR belgini umuman ko'rmagan.
    Buni AVTOMATIK tuzatib bo'lmaydi: «bo limi» ham «bo‘limi», ham
    haqiqiy ikki so'z bo'lishi mumkin. Shuning uchun faqat
    belgilanadi va ekspert ko'rigiga qoldiriladi.
    """
    return [m.group(0) for m in TUSHGAN.finditer(matn)][:5]


def xavflar(matn: str) -> list[str]:
    """Biologik jihatdan xavfli o'rinlar ro'yxati."""
    x = []
    nomlar = BOSH_HARF.findall(matn)
    if nomlar:
        x.append(f"bosh harfli atama (nom): {nomlar[:4]}")
    if BIRLIK.search(matn):
        x.append("son va birlik")
    if "×" in matn or re.search(r"\d\s*[xX]\s*\d", matn):
        x.append("ko'paytirish belgisi (x / ×)")
    if re.search(r"\b[A-Za-z]{1,2}\d\b", matn):
        x.append("indeks bo'lishi mumkin (H2O, F1)")
    if SHUBHA.search(matn):
        x.append("so'z ichida 0/1 yoki I/O — OCR chalkashligi")
    tushgan = _tushgan_tutuq(matn)
    if tushgan:
        x.append(f"tutuq belgisi tushib qolgan bo'lishi mumkin: {tushgan}")
    return x


def _dvigatel():
    from rapidocr_onnxruntime import RapidOCR
    return RapidOCR()


def bet_ocr(kod: str, bet: int, dvigatel, dpi: int = DPI) -> dict:
    """Bitta betni OCR qiladi (natija keshlanadi)."""
    import fitz

    papka = OCR_PAPKA / kod
    papka.mkdir(parents=True, exist_ok=True)
    kesh = papka / f"p{bet:03d}.json"
    if kesh.exists():
        return json.loads(kesh.read_text(encoding="utf-8"))

    d = fitz.open(_kitob(kod))
    sahifa = d[bet - 1]
    rasm = papka / f"p{bet:03d}.png"
    sahifa.get_pixmap(dpi=dpi).save(rasm)
    # Sahifadagi rasm va sxemalar alohida hisobga olinadi: ular
    # OCR matniga qo'shilmaydi, faqat ro'yxatga tushadi
    chizma = len(sahifa.get_drawings())
    rasmlar = len(sahifa.get_image_info())
    d.close()

    natija, _ = dvigatel(str(rasm))
    bloklar = []
    for i, r in enumerate(natija or []):
        quti, matn, ishonch = r[0], r[1], float(r[2])
        toza, ozgarish = normalizatsiya(matn)
        bloklar.append({
            "no": i + 1,
            "quti": [[round(float(x), 1) for x in nuqta] for nuqta in quti],
            "ocr_text": matn,
            "normal_text": toza,
            "verified_text": None,
            "ishonch": round(ishonch, 3),
            "sifat": ("HIGH" if ishonch >= 0.95
                      else "MEDIUM" if ishonch >= 0.85 else "LOW"),
            "ozgarish": ozgarish,
            "xavf": xavflar(toza),
        })

    yozuv = {
        "kitob": kod, "pdf_bet": bet, "dpi": dpi,
        "ocr_status": "OCR_DRAFT",
        "ocr_reviewed_by": None, "ocr_reviewed_at": None, "ocr_note": None,
        "rasm_fayl": str(rasm.relative_to(ILDIZ)),
        "sahifadagi_chizma": chizma, "sahifadagi_rasm": rasmlar,
        "bloklar": bloklar,
    }
    kesh.write_text(json.dumps(yozuv, ensure_ascii=False, indent=2),
                    encoding="utf-8")
    return yozuv


def matn(yozuv: dict) -> str:
    return "\n".join(b["normal_text"] for b in yozuv["bloklar"])


def _oraliq(s: str) -> list[int]:
    natija: list[int] = []
    for qism in s.split(","):
        if "-" in qism:
            a, b = qism.split("-", 1)
            natija += list(range(int(a), int(b) + 1))
        else:
            natija.append(int(qism))
    return natija


def _qayta_normalla(kod: str, betlar: list[int]) -> int:
    """Keshdagi `ocr_text` dan `normal_text` ni qaytadan hisoblaydi.

    Normalizatsiya qoidasi yangilanganda OCRni qayta ishga tushirish
    shart emas — xom matn keshda saqlangan.
    """
    ozgargan = 0
    for bet in betlar:
        yol = OCR_PAPKA / kod / f"p{bet:03d}.json"
        if not yol.exists():
            continue
        y = json.loads(yol.read_text(encoding="utf-8"))
        for b in y["bloklar"]:
            toza, ozg = normalizatsiya(b["ocr_text"])
            if toza != b["normal_text"]:
                ozgargan += 1
            b["normal_text"] = toza
            b["ozgarish"] = ozg
            b["xavf"] = xavflar(toza)
        yol.write_text(json.dumps(y, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    print(f"{kod}: {len(betlar)} bet qayta normallashtirildi, "
          f"{ozgargan} blok o'zgardi")
    return 0


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("kitob")
    p.add_argument("betlar", help="masalan 40 yoki 100-144 yoki 3,7,9")
    p.add_argument("--dpi", type=int, default=DPI)
    p.add_argument("--qayta", action="store_true", help="keshni yangilash")
    p.add_argument("--matn", action="store_true", help="matnni chop etish")
    p.add_argument("--normalla", action="store_true",
                   help="OCRsiz: keshdagi matnni qayta normallashtirish")
    a = p.parse_args()

    betlar = _oraliq(a.betlar)
    if a.qayta:
        for b in betlar:
            (OCR_PAPKA / a.kitob / f"p{b:03d}.json").unlink(missing_ok=True)

    if a.normalla:
        return _qayta_normalla(a.kitob, betlar)

    dvigatel = _dvigatel()
    past = xavfli = 0
    for b in betlar:
        y = bet_ocr(a.kitob, b, dvigatel, a.dpi)
        n_past = sum(1 for x in y["bloklar"] if x["sifat"] == "LOW")
        n_xavf = sum(1 for x in y["bloklar"] if x["xavf"])
        past += n_past
        xavfli += n_xavf
        print(f"{a.kitob} bet {b:3d}: {len(y['bloklar']):3d} blok, "
              f"LOW {n_past}, xavfli {n_xavf}, "
              f"chizma {y['sahifadagi_chizma']}")
        if a.matn:
            print(matn(y))
            print("-" * 60)
    print(f"\nJami {len(betlar)} bet · LOW blok {past} · xavfli blok {xavfli}")
    print("Holat: OCR_DRAFT — kanonik matn EMAS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
