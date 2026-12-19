"""INOVA kitobidagi chizmalarni audit qiladi: raster va vektor.

Savol chizmasiz workbookga tushib qolmasligi uchun avval manbada
chizma qaysi shaklda saqlanganini aniqlash kerak. PDF ichida uch xil
holat bor:

  1. embedded raster rasm  — hozirgi quvur shuni oladi
  2. vektor chizma         — chiziqlar to'plami, rasm sifatida yo'q
  3. jadval/kolontitul     — chizma emas, lekin u ham "drawing" bo'lib
                             ko'rinadi (javob kaliti panjarasi)

Skript vektor bo'laklarni klasterlab, jadvaldan ajratadi.

Ishlatish:  python tools/materials/fizika/inova_chizma_audit.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import fitz

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import inova_kochir as kochir  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[3]

# Klaster shu masofadan yaqin bo'lsa bitta chizma hisoblanadi (pt).
YAQINLIK = 14.0
# Chizma deb hisoblash uchun eng kichik o'lcham (pt).
ENG_KICHIK = 34.0
# Javob kaliti panjarasi: ko'p qatorli, keng va past kataklardan iborat.
JADVAL_NISBATI = 2.6


def klasterla(qutilar: list[fitz.Rect]) -> list[fitz.Rect]:
    """Yaqin turgan chiziqlarni bitta chizmaga birlashtiradi."""
    qolgan = list(qutilar)
    klasterlar: list[fitz.Rect] = []
    while qolgan:
        joriy = fitz.Rect(qolgan.pop())
        ozgardi = True
        while ozgardi:
            ozgardi = False
            kengaytirilgan = fitz.Rect(joriy)
            kengaytirilgan.x0 -= YAQINLIK
            kengaytirilgan.y0 -= YAQINLIK
            kengaytirilgan.x1 += YAQINLIK
            kengaytirilgan.y1 += YAQINLIK
            for quti in list(qolgan):
                if kengaytirilgan.intersects(quti):
                    joriy |= quti
                    qolgan.remove(quti)
                    ozgardi = True
        klasterlar.append(joriy)
    return klasterlar


def jadvalmi(klaster: fitz.Rect, qutilar: list[fitz.Rect]) -> bool:
    """Klaster javob kaliti jadvalimi yoki chizmami.

    Jadvalda ko'p sonli bir xil balandlikdagi keng katak bo'ladi va
    barcha bo'laklar to'g'ri chiziq — egri chiziq umuman yo'q.
    """
    ichkilar = [q for q in qutilar if klaster.contains(q)]
    if len(ichkilar) < 12:
        return False
    balandliklar = [round(q.height) for q in ichkilar if q.height > 1]
    if not balandliklar:
        return False
    ustunlik = max(set(balandliklar), key=balandliklar.count)
    bir_xil = balandliklar.count(ustunlik) / len(balandliklar)
    # En/bo'y nisbati shart emas: javob kaliti jadvali ham keng
    # (10 ustunli), ham tor (2 ustunli) bo'lishi mumkin. Belgisi —
    # bir xil balandlikdagi ko'p katak va faqat to'g'ri chiziqlar.
    return bir_xil > 0.6


def vektor_chizmalar(bet: fitz.Page) -> list[fitz.Rect]:
    """Betdagi vektor chizmalarni qaytaradi (jadval va kolontitulsiz)."""
    qutilar = []
    chegara = bet.rect
    for chizma in bet.get_drawings():
        quti = fitz.Rect(chizma["rect"])
        if quti.is_empty or quti.is_infinite:
            continue
        # Kolontitul chizig'i va sahifa ramkasi
        if quti.y0 < 40 or quti.y1 > chegara.y1 - 30:
            continue
        if quti.width > chegara.width * 0.8:
            continue
        qutilar.append(quti)
    natija = []
    for klaster in klasterla(qutilar):
        if klaster.width < ENG_KICHIK or klaster.height < ENG_KICHIK:
            continue
        if jadvalmi(klaster, qutilar):
            continue
        natija.append(klaster)
    return natija


def audit() -> None:
    hujjat = fitz.open(kochir.MANBA)
    faqat_vektor = []
    jami_vektor = 0
    jami_raster = 0
    for i in range(kochir.BIRINCHI_BET, hujjat.page_count):
        bet = hujjat[i]
        rasterlar = [r for x in bet.get_images(full=True)
                     for r in bet.get_image_rects(x[0])
                     if r.get_area() >= 1400 and max(r.width, r.height) >= 45]
        vektorlar = vektor_chizmalar(bet)
        # Raster ustiga tushgan vektor — o'sha rasmning ramkasi.
        yolgiz = [v for v in vektorlar
                  if not any(v.intersects(r) and (v & r).get_area() > v.get_area() * 0.4
                             for r in rasterlar)]
        jami_raster += len(rasterlar)
        jami_vektor += len(yolgiz)
        if yolgiz:
            faqat_vektor.append((i + 1, len(yolgiz), len(rasterlar)))

    print(f"Raster chizma: {jami_raster}")
    print(f"Faqat vektor chizma: {jami_vektor}  ({len(faqat_vektor)} betda)")
    if faqat_vektor:
        print("\nEng ko'p vektor chizmali betlar:")
        for bet, v, r in sorted(faqat_vektor, key=lambda x: -x[1])[:15]:
            print(f"  bet {bet:3}: {v:2} vektor chizma, {r} raster")


if __name__ == "__main__":
    audit()
