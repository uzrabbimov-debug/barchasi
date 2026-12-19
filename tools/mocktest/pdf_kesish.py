# -*- coding: utf-8 -*-
"""Skanerlangan mock PDF'ni savollarga kesadi (OCR'siz).

    venv/bin/python -m tools.mocktest.pdf_kesish "mocktestlar/matematika/X.pdf" --savol 30
    venv/bin/python -m tools.mocktest.pdf_kesish ... --kutilgan 45 --dpi 200

Nega OCR emas. Mock PDF'lari bitta ustunda, toza terilgan: savollar
orasidagi bo'sh joy savol ichidagi qatorlar orasidagidan ancha katta.
Shu farqning o'zi kesish uchun yetadi — OCR qo'shimcha kutubxona, sekinlik
va yangi xato manbai bo'lardi.

Ishlash tartibi:
  1. Har bet rasmga o'giriladi (PyMuPDF).
  2. Sarlavha va pastki lenta (to'q rangli polosalar) kesib tashlanadi.
  3. Qatorlar bo'yicha «siyoh» profili olinadi. Suv belgisi (juda och
     kulrang) hisobga olinmaydi — `SIYOH_CHEGARA` shuning uchun qat'iy.
  4. Ketma-ket bo'sh qatorlar `BOSHLIQ` dan uzun bo'lsa — savol chegarasi.
  5. Har bo'lak alohida PNG bo'lib saqlanadi.

Natija: `data/mock_rasm/<slug>/01.png`, `02.png`, …
Kesish noto'g'ri chiqsa — `--boshliq` qiymatini o'zgartiring; skript har
bo'lakning balandligini yozib beradi, shundan qaysi biri qo'shilib yoki
ikkiga bo'linib ketgani ko'rinadi.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import fitz
import numpy as np
from PIL import Image

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CHIQISH_ILDIZ = Path("data/mock_rasm")

# Piksel shundan qorong'i bo'lsa — «siyoh». Suv belgisi (och kulrang,
# ~230) va kulrang fon shu chegaradan o'tmaydi.
SIYOH_CHEGARA = 150

# Qatorda shuncha siyoh piksel bo'lsa — qator «to'la» hisoblanadi.
# Bitta-ikkita dog' savol chegarasini buzmasin.
QATOR_MIN_PIKSEL = 3

# Shuncha ketma-ket bo'sh qator — savollar orasidagi chegara.
# 200 dpi da savol ichidagi qatorlar orasi ~8-12 px, savollar orasi ~30+.
BOSHLIQ = 26

# Bo'lak shundan past bo'lsa — bu savol emas (chiziq, sahifa raqami)
MIN_BALANDLIK = 40

# Bo'lak atrofida qoldiriladigan bo'sh joy
HOSHIYA = 10


def tozala(rasm: Image.Image) -> Image.Image:
    """Bo'lakning ortiqcha bo'sh joyini va sahifa lentasini olib tashlaydi.

    Kesim savolning oxiridan bet oxirigacha cho'zilishi mumkin — u holda
    rasmning yarmi bo'sh oq maydon va pastida to'q rangli lenta bo'ladi.
    Telegramda bunday rasm kichrayib ketadi va savol o'qilmay qoladi.

    Lenta — butun kenglik bo'ylab to'q rangli qator; oddiy matn qatorida
    siyoh 50% dan kam bo'ladi, shuning uchun ularni ajratish oson.
    """
    kulrang = np.array(rasm.convert("L"))
    balandlik, kenglik = kulrang.shape
    siyoh = (kulrang < SIYOH_CHEGARA)
    qator_siyoh = siyoh.sum(axis=1)

    # Pastdagi lentani kesamiz
    past = balandlik
    for i in range(balandlik - 1, -1, -1):
        if qator_siyoh[i] / kenglik > 0.5:      # lenta
            past = i
        elif qator_siyoh[i] >= QATOR_MIN_PIKSEL:
            break

    tola = np.where(qator_siyoh[:past] >= QATOR_MIN_PIKSEL)[0]
    if tola.size == 0:
        return rasm
    yuqori = max(0, int(tola[0]) - HOSHIYA)
    quyi = min(past, int(tola[-1]) + HOSHIYA)

    # O'ng tomondagi bo'sh joy ham kesiladi (chizma tor bo'lsa)
    ustun_siyoh = siyoh[yuqori:quyi].sum(axis=0)
    tola_ustun = np.where(ustun_siyoh >= 1)[0]
    ong = min(kenglik, int(tola_ustun[-1]) + HOSHIYA) if tola_ustun.size else kenglik

    kesilgan = rasm.crop((0, yuqori, ong, quyi))
    # Doimiy oq hoshiya — matn chetga yopishmasin (Telegramda ham,
    # tekshiruvchi skriptda ham «kesilgan» ko'rinmasin).
    h = 14
    quti = Image.new("RGB", (kesilgan.width + 2 * h, kesilgan.height + 2 * h), "white")
    quti.paste(kesilgan, (h, h))
    return quti


def _lenta_kes(matritsa: np.ndarray) -> tuple[int, int]:
    """Sarlavha va pastki lentaning chegarasini topadi.

    Ular butun kenglik bo'ylab to'q rangli — oddiy matn qatoridan shu
    bilan farq qiladi (matn qatorida siyoh 30% dan kam bo'ladi).
    """
    balandlik, kenglik = matritsa.shape
    tolaligi = (matritsa < SIYOH_CHEGARA).sum(axis=1) / kenglik

    yuqori = 0
    for i in range(min(balandlik // 4, 400)):
        if tolaligi[i] > 0.5:
            yuqori = i + 1
    quyi = balandlik
    for i in range(balandlik - 1, max(balandlik - 400, balandlik * 3 // 4), -1):
        if tolaligi[i] > 0.5:
            quyi = i
    return yuqori, quyi


def _bolaklar(matritsa: np.ndarray, boshliq: int) -> list[tuple[int, int]]:
    """Bo'sh joylar bo'yicha (boshi, oxiri) juftliklari."""
    siyoh = (matritsa < SIYOH_CHEGARA).sum(axis=1)
    tola = siyoh >= QATOR_MIN_PIKSEL

    natija = []
    boshi = None
    bosh_sanoq = 0

    for i, bor in enumerate(tola):
        if bor:
            if boshi is None:
                boshi = i
            bosh_sanoq = 0
        else:
            if boshi is not None:
                bosh_sanoq += 1
                if bosh_sanoq >= boshliq:
                    natija.append((boshi, i - bosh_sanoq + 1))
                    boshi = None
                    bosh_sanoq = 0
    if boshi is not None:
        natija.append((boshi, len(tola)))

    return [(a, b) for a, b in natija if b - a >= MIN_BALANDLIK]


def _qatorlar(matritsa: np.ndarray, kichik_boshliq: int = 6) -> list[tuple[int, int, int]]:
    """Matn qatorlarini topadi: (boshi, oxiri, eng chap siyoh ustuni).

    Chap chekinish savol chegarasini aniqlashda ishlatiladi — pastga qarang.
    """
    siyoh_bor = matritsa < SIYOH_CHEGARA
    tola = siyoh_bor.sum(axis=1) >= QATOR_MIN_PIKSEL

    qatorlar = []
    boshi = None
    bosh_sanoq = 0
    for i, bor in enumerate(tola):
        if bor:
            if boshi is None:
                boshi = i
            bosh_sanoq = 0
        else:
            if boshi is not None:
                bosh_sanoq += 1
                if bosh_sanoq >= kichik_boshliq:
                    oxiri = i - bosh_sanoq + 1
                    ustunlar = np.where(siyoh_bor[boshi:oxiri].any(axis=0))[0]
                    if ustunlar.size:
                        qatorlar.append((boshi, oxiri, int(ustunlar[0])))
                    boshi = None
                    bosh_sanoq = 0
    if boshi is not None:
        ustunlar = np.where(siyoh_bor[boshi:].any(axis=0))[0]
        if ustunlar.size:
            qatorlar.append((boshi, len(tola), int(ustunlar[0])))
    return qatorlar


def _chekinish_boyicha(matritsa: np.ndarray, chekinish: int) -> list[tuple[int, int]]:
    """Chap chekinish bo'yicha savollarga bo'ladi.

    Ba'zi hujjatlarda javob variantlari chekintirib yoziladi:

        4.                          ← chap chetdan
        Gorizontga burchak ...      ← chap chetdan
            A) 30°                  ← chekinish bilan
            B) 90°

    Bunday hujjatda bo'sh joy usuli ishlamaydi: variantlar orasidagi
    oraliq savollar orasidagidan farq qilmaydi. Ammo tuzilma aniq —
    **chekintirilgan qatorlardan keyin chap chetga qaytish** yangi savol
    boshlangani demakdir. Shu qoida ishlatiladi.
    """
    qatorlar = _qatorlar(matritsa)
    if not qatorlar:
        return []

    chap_chet = min(q[2] for q in qatorlar)
    natija = []
    boshi = qatorlar[0][0]
    chekingan_bor = False

    for oldingi, (a, b, x) in zip([None] + qatorlar[:-1], qatorlar):
        chekingan = x > chap_chet + chekinish
        if chekingan:
            chekingan_bor = True
        elif chekingan_bor:
            # Chekinishdan keyin chap chetga qaytdik — yangi savol
            natija.append((boshi, oldingi[1] if oldingi else a))
            boshi = a
            chekingan_bor = False

    natija.append((boshi, qatorlar[-1][1]))
    return [(a, b) for a, b in natija if b - a >= MIN_BALANDLIK]


# ---------------------------------------------------------------------------
# Matn qatlamiga tayanadigan usul
# ---------------------------------------------------------------------------
# Ba'zi mock PDF'lari skaner emas — ichida matn qatlami bor. Bunday
# hujjatda taxmin qilishning hojati yo'q: savol raqamining aynan qayerda
# turgani ma'lum. Bu usul ikki ustunli joylashuvni ham to'g'ri oladi.
#
# Ishonchlilik uchun raqamlar KETMA-KET tekshiriladi: nomzod faqat
# kutilayotgan raqam bo'lsa qabul qilinadi. Shu sabab matn ichidagi
# "28.08.2026" yoki "1) ... 2) ..." kabi raqamlar chegara deb o'qilmaydi.

_SAVOL_RAQAM_RE = re.compile(r"^(\d{1,2})\.$|^(\d{1,2})\.\S")


def _savol_boshlari(bet, jami: int) -> list[tuple[float, float, float, int]]:
    """Bet ichidagi savol boshlarini topadi.

    Qaytaradi: (x0, x1, y, savol_raqami) — ustun chegarasi bilan.
    """
    sozlar = bet.get_text("words")          # (x0, y0, x1, y1, so'z, blok, qator, №)
    if not sozlar:
        return []

    kenglik = bet.rect.width
    orta = kenglik / 2

    # So'zlarni qatorlarga yig'amiz: (ustun, qator raqami) bo'yicha
    qatorlar: dict[tuple[int, int, int], list] = {}
    for x0, y0, x1, y1, soz, blok, qator, _n in sozlar:
        ustun = 0 if x0 < orta else 1
        qatorlar.setdefault((ustun, blok, qator), []).append((x0, y0, x1, y1, soz))

    nomzodlar = []
    for (ustun, _b, _q), soz_royxati in qatorlar.items():
        soz_royxati.sort(key=lambda t: t[0])
        birinchi = soz_royxati[0]
        mos = _SAVOL_RAQAM_RE.match(birinchi[4])
        if not mos:
            continue
        raqam = int(mos.group(1) or mos.group(2))
        if 1 <= raqam <= jami:
            nomzodlar.append((ustun, birinchi[1], raqam, kenglik, orta))

    # O'qish tartibi: avval chap ustun (y bo'yicha), keyin o'ng.
    #
    # ⚠️ Bu tartib hamma hujjatda ham to'g'ri emas. Ikki ustunli tarix
    # mockida savollar ustunlar bo'ylab qat'iy oqmaydi (32-savol o'ng
    # ustunda, 33–36 esa o'sha betning chap ustunida), shuning uchun
    # ketma-ketlik uziladi. Bunday hujjatlar uchun kesish emas, matndan
    # savol kartasini CHIZISH ishonchliroq — matn qatlami bor-ku.
    nomzodlar.sort(key=lambda t: (t[0], t[1]))
    return nomzodlar


def _matn_boyicha(hujjat, dpi: int, jami: int) -> list[Image.Image]:
    """Matn qatlami bo'yicha kesadi.

    Ustun kengligi HUJJATGA QARAB aniqlanadi: agar savol boshlari faqat
    chap yarimda bo'lsa, hujjat bitta ustunli va kesim butun kenglikda
    olinadi. Aks holda har savol o'z ustuni kengligida kesiladi.

    Nega muhim: fizika mocki bitta ustunli va savol yonida chizma bor.
    Sahifa yarmida kesilganda chizmaning o'ng qismi yo'qolgan edi.
    """
    olcham = dpi / 72.0                      # PDF nuqtasidan pikselga
    natija: list[Image.Image] = []
    kutilgan = 1

    for raqam in range(hujjat.page_count):
        bet = hujjat[raqam]
        piksel = bet.get_pixmap(dpi=dpi)
        rasm = Image.frombytes("RGB", (piksel.width, piksel.height), piksel.samples)

        boshlar = _savol_boshlari(bet, jami)
        # Ketma-ketlik tekshiruvi — sana yoki ichki ro'yxat raqami tushmasin
        tozalar = []
        for ustun, y, savol, kenglik, orta in boshlar:
            if savol == kutilgan:
                tozalar.append((ustun, y, savol, kenglik, orta))
                kutilgan += 1

        # Betda o'ng ustundan boshlanadigan savol bormi
        ikki_ustun = any(t[0] == 1 for t in tozalar)

        for i, (ustun, y, savol, kenglik, orta) in enumerate(tozalar):
            if ikki_ustun:
                x0 = 0 if ustun == 0 else orta
                x1 = orta if ustun == 0 else kenglik
            else:
                x0, x1 = 0, kenglik

            # Chegara: shu ustundagi keyingi savol yoki bet oxiri
            keyingi_y = None
            for j in range(i + 1, len(tozalar)):
                if not ikki_ustun or tozalar[j][0] == ustun:
                    keyingi_y = tozalar[j][1]
                    break
            past = keyingi_y if keyingi_y else bet.rect.height - 20

            quti = (int(x0 * olcham), max(0, int((y - 6) * olcham)),
                    int(x1 * olcham), min(piksel.height, int(past * olcham)))
            if quti[3] - quti[1] < MIN_BALANDLIK:
                continue
            natija.append(rasm.crop(quti))

    return natija


def kes(pdf: Path, dpi: int, boshliq: int, usul: str = "boshliq",
        chekinish: int = 30, kutilgan: int | None = None) -> list[Image.Image]:
    """PDF ni savol bo'laklariga ajratadi."""
    hujjat = fitz.open(pdf)

    if usul == "matn":
        natija = _matn_boyicha(hujjat, dpi, kutilgan or 100)
        hujjat.close()
        return natija

    topilgan: list[Image.Image] = []

    for raqam in range(hujjat.page_count):
        piksel = hujjat[raqam].get_pixmap(dpi=dpi)
        rasm = Image.frombytes("RGB", (piksel.width, piksel.height), piksel.samples)
        kulrang = np.array(rasm.convert("L"))

        yuqori, quyi = _lenta_kes(kulrang)
        kesim = kulrang[yuqori:quyi]
        if kesim.size == 0:
            continue

        bolaklar = (_chekinish_boyicha(kesim, chekinish)
                    if usul == "chekinish" else _bolaklar(kesim, boshliq))
        print(f"  {raqam + 1}-bet: {len(bolaklar)} bo'lak "
              f"(lenta: {yuqori}px yuqoridan, {piksel.height - quyi}px pastdan)")

        for a, b in bolaklar:
            ustki = max(0, yuqori + a - HOSHIYA)
            pastki = min(piksel.height, yuqori + b + HOSHIYA)
            topilgan.append(rasm.crop((0, ustki, piksel.width, pastki)))

    hujjat.close()
    return topilgan


def _tuzat(topilgan: list[Image.Image], tashla: set[int],
           birlashtir: list[list[int]]) -> list[Image.Image]:
    """Operator ko'rsatgan tuzatishlarni qo'llaydi.

    Avtomatik kesish deyarli har doim to'g'ri ishlaydi, lekin ikki holat
    qoladi: sarlavha/ko'rsatma bo'lagi (savol emas) va chizmali savol —
    unda variantlar orasidagi bo'shliq savollar orasidagidek kattalashib,
    savol ikkiga bo'linadi. Ikkalasini ham bitta buyruq bilan tuzatish
    mumkin: `--tashla 1 --birlashtir 27+28`.
    """
    if birlashtir:
        yangi: list[Image.Image] = []
        qoshilgan: set[int] = set()
        guruhlar = {min(g): g for g in birlashtir}
        for i, bolak in enumerate(topilgan, 1):
            if i in qoshilgan:
                continue
            if i in guruhlar:
                bolaklari = [topilgan[j - 1] for j in sorted(guruhlar[i])]
                kenglik = max(b.width for b in bolaklari)
                balandlik = sum(b.height for b in bolaklari)
                birlashgan = Image.new("RGB", (kenglik, balandlik), "white")
                y = 0
                for b in bolaklari:
                    birlashgan.paste(b, (0, y))
                    y += b.height
                yangi.append(birlashgan)
                qoshilgan.update(guruhlar[i])
            else:
                yangi.append(bolak)
        topilgan = yangi

    if tashla:
        topilgan = [b for i, b in enumerate(topilgan, 1) if i not in tashla]
    return topilgan


def saqla(topilgan: list[Image.Image], slug: str,
          kutilgan: int | None) -> list[Path]:
    chiqish = CHIQISH_ILDIZ / slug
    chiqish.mkdir(parents=True, exist_ok=True)
    for eski in chiqish.glob("*.png"):
        eski.unlink()

    yollar = []
    for i, bolak in enumerate(topilgan, 1):
        yol = chiqish / f"{i:02d}.png"
        tozala(bolak).save(yol, optimize=True)
        yollar.append(yol)

    print(f"\n✅ {len(yollar)} ta bo'lak: {chiqish}")
    if kutilgan and len(yollar) != kutilgan:
        print(f"⚠️ Kutilgani {kutilgan} ta edi. Bo'laklar balandligi:")
        for i, b in enumerate(topilgan, 1):
            print(f"   {i:02d}: {b.height}px")
        print("   Juda past bo'lak — savol ikkiga bo'lingan; juda baland — "
              "ikki savol qo'shilib ketgan.")
        print("   Tuzatish: --tashla 1  yoki  --birlashtir 27+28")
    return yollar


def _guruhlarni_oqi(xom: str | None) -> list[list[int]]:
    """`27+28,31+32` -> [[27, 28], [31, 32]]"""
    if not xom:
        return []
    guruhlar = []
    for bolak in xom.split(","):
        raqamlar = [int(x) for x in bolak.replace("-", "+").split("+") if x.strip()]
        if len(raqamlar) > 1:
            guruhlar.append(raqamlar)
    return guruhlar


def main() -> None:
    p = argparse.ArgumentParser(description="Mock PDF'ni savollarga kesadi")
    p.add_argument("pdf", type=Path)
    p.add_argument("--slug", help="chiqish papkasi nomi (standart: fayl nomi)")
    p.add_argument("--dpi", type=int, default=200)
    p.add_argument("--boshliq", type=int, default=BOSHLIQ)
    p.add_argument("--kutilgan", type=int, help="kutilayotgan savollar soni")
    p.add_argument("--tashla", help="savol emas bo'laklar: 1,33")
    p.add_argument("--birlashtir", help="ikkiga bo'lingan savollar: 27+28,31+32")
    p.add_argument("--usul", choices=("boshliq", "chekinish", "matn"),
                   default="boshliq",
                   help="chekinish — variantlar chekintirilgan hujjatlar uchun")
    p.add_argument("--chekinish", type=int, default=30,
                   help="chekinish deb hisoblanadigan piksel (chekinish usulida)")
    a = p.parse_args()

    if not a.pdf.exists():
        raise SystemExit(f"✗ Fayl topilmadi: {a.pdf}")

    slug = a.slug or "".join(
        ch if ch.isalnum() or ch in "-_" else "-" for ch in a.pdf.stem).strip("-").lower()
    print(f"PDF: {a.pdf}\nSlug: {slug}\nDPI: {a.dpi} · bo'shliq: {a.boshliq}\n")

    bolaklar = kes(a.pdf, a.dpi, a.boshliq, a.usul, a.chekinish, a.kutilgan)
    print(f"\nXom bo'laklar: {len(bolaklar)} ta")

    tashla = {int(x) for x in (a.tashla or "").replace(" ", "").split(",") if x}
    birlashtir = _guruhlarni_oqi(a.birlashtir)
    if tashla or birlashtir:
        bolaklar = _tuzat(bolaklar, tashla, birlashtir)
        print(f"Tuzatishdan keyin: {len(bolaklar)} ta "
              f"(tashlandi: {sorted(tashla) or '—'}, "
              f"birlashtirildi: {birlashtir or '—'})")

    saqla(bolaklar, slug, a.kutilgan)


if __name__ == "__main__":
    main()
