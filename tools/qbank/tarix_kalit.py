# -*- coding: utf-8 -*-
"""Tarix «javobli» PDF laridan javob kalitini o'qiydi.

MUHIM TOPILMA (2026-08-22). Tarix to'plamlaridagi `...JAVOBLARI.pdf`
fayllari KALIT VARAQASI EMAS — ular o'sha testning to'g'ri javobi
BELGILANGAN nusxasi. Ikki xil belgilash uchraydi:

    qizil rang (0xFF0000)  — 2 fayl  (`MS № 25 JAVOBI`, `TARIX BMBA 2025`)
    qalin shrift (bold)    — qolganlari

Nega bu jiddiy. `pdf_extract.KALIT_JUFT` («raqam + harf» juftligi) bunday
faylga qo'llanganda savol matnidagi tasodifiy juftliklarni yig'adi:
`TMS.11-MART` da u 9 ta kalit «topdi», ularning hammasi YOLG'ON edi
(`Sulton Husayn`, `Taxmasp II` kabi matnlardan). Yolg'on kalit eng qimmat
xato turi: savol `qc_answer='pass'` belgisini oladi va noto'g'ri javob
bilan botga chiqadi.

Shuning uchun bu modul:
  * belgilangan (qizil YOKI qalin) va aynan variant harfiga o'xshagan
    span larni qidiradi;
  * har savolga BITTA belgi bo'lishini talab qiladi — ikkitasi bo'lsa
    savol nizoli deb tashlanadi;
  * qamrov yetarli bo'lmasa BUTUN faylni rad etadi (bo'sh lug'at), chunki
    chala kalit chala ishonchdan yomonroq.

    python tools/qbank/tarix_kalit.py "TMS.11-MART JAVOBLARI"
    python tools/qbank/tarix_kalit.py --hammasi
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fitz  # noqa: E402

import subject as S  # noqa: E402

PAPKA = S.pdf_manbalari(5)[0]

QORA = 0
OQ = 16777215
# Savol boshi: `12.` qator boshida.
SAVOL_BOSHI = re.compile(r"^\s*(\d{1,3})\s*[.)]\s")
# Variant harfi: `A)` yoki `A` yolg'iz.
VARIANT_HARFI = re.compile(r"^\s*([A-DA-D])\s*\)?\s*$")
# Belgilangan span variant BILAN BOSHLANSA ham qabul qilinadi
# (`B) Taxmasp II` butunlay qalin bo'lishi mumkin).
VARIANT_BOSHI = re.compile(r"^\s*([A-D])\s*\)")

KIRILL_LOTIN = {"А": "A", "В": "B", "С": "C", "Е": "E", "D": "D"}

# Kalit ishonchli deb qabul qilinishi uchun eng kam qamrov: topilgan
# kalitlar soni eng katta savol raqamining shu ulushidan kam bo'lmasin.
ENG_KAM_QAMROV = 0.5


def _belgilangan(span: dict) -> bool:
    """Span «javob belgisi»mi — qizil/rangli yoki qalin."""
    rang = span.get("color", QORA)
    rangli = rang not in (QORA, OQ)
    qalin = "bold" in (span.get("font") or "").lower()
    return rangli or qalin


def kalitlar(yol: Path | str, izoh: bool = False) -> dict[int, str]:
    """{savol raqami: harf}. Ishonchsiz bo'lsa bo'sh lug'at."""
    d = fitz.open(Path(yol))
    topilgan: dict[int, set[str]] = {}
    joriy = 0
    try:
        for bet in d:
            for blok in bet.get_text("dict")["blocks"]:
                for qator in blok.get("lines", []):
                    matn = "".join(s["text"] for s in qator["spans"])
                    m = SAVOL_BOSHI.match(matn)
                    if m:
                        joriy = int(m.group(1))
                    if not joriy:
                        continue
                    for s in qator["spans"]:
                        if not _belgilangan(s):
                            continue
                        t = s["text"]
                        h = VARIANT_HARFI.match(t) or VARIANT_BOSHI.match(t)
                        if not h:
                            continue
                        harf = KIRILL_LOTIN.get(h.group(1), h.group(1))
                        topilgan.setdefault(joriy, set()).add(harf)
    finally:
        d.close()

    nizoli = {n for n, hs in topilgan.items() if len(hs) != 1}
    toza = {n: next(iter(hs)) for n, hs in topilgan.items() if n not in nizoli}

    if izoh:
        print("   xom belgi: %d savol, nizoli: %d, toza: %d"
              % (len(topilgan), len(nizoli), len(toza)))

    if not toza:
        return {}
    # Qamrov tekshiruvi: belgilash tasodifiy qalin sarlavhalardan kelgan
    # bo'lsa, kalitlar siyrak va tarqoq bo'ladi.
    eng_katta = max(toza)
    if len(toza) < eng_katta * ENG_KAM_QAMROV:
        if izoh:
            print("   RAD ETILDI: qamrov %d/%d — yetarli emas"
                  % (len(toza), eng_katta))
        return {}
    return toza


# ── ikkinchi usul: chizma bilan belgilangan javob ────────────────
# TMS to'plamining `...JAVOBLARI.pdf` fayllarida matn qatlami test bilan
# BAYT-BA-BAYT bir xil (tekshirildi: 1-bet 2401/2401 belgi). Farq faqat
# CHIZMADA: javobli faylda har betda ~5 ta ortiqcha chizma bor — to'g'ri
# variant harfi ustiga qo'yilgan aylana yoki tagchiziq.
#
# Shuning uchun matn qatlamiga tayangan har qanday usul (rang, qalinlik,
# `KALIT_JUFT`) bu fayllarda ishlamaydi va ishlagandek ko'ringani —
# yolg'on kalit.

def _savol_chegaralari(bet) -> list[tuple[float, int]]:
    """[(y koordinatasi, savol raqami)] — bet bo'yicha o'sish tartibida."""
    natija = []
    for blok in bet.get_text("dict")["blocks"]:
        for qator in blok.get("lines", []):
            matn = "".join(s["text"] for s in qator["spans"])
            m = SAVOL_BOSHI.match(matn)
            if m:
                natija.append((qator["bbox"][1], int(m.group(1))))
    natija.sort()
    return natija


def _savol_raqami(chegaralar: list[tuple[float, int]], y: float) -> int | None:
    """Berilgan y dan YUQORIDA turgan eng oxirgi savol raqami."""
    raqam = None
    for yy, n in chegaralar:
        if yy <= y + 2:
            raqam = n
        else:
            break
    return raqam


def kalitlar_chizmadan(yol: Path | str, izoh: bool = False) -> dict[int, str]:
    """Variant harfi ustidagi chizma belgisidan kalit yig'adi."""
    d = fitz.open(Path(yol))
    topilgan: dict[int, set[str]] = {}
    try:
        for bet in d:
            chizmalar = bet.get_drawings()
            if not chizmalar:
                continue
            chegaralar = _savol_chegaralari(bet)
            if not chegaralar:
                continue

            # Variant harflarining joylashuvi: `A)` shaklidagi so'zlar.
            harflar = []
            for w in bet.get_text("words"):
                x0, y0, x1, y1, matn = w[0], w[1], w[2], w[3], w[4]
                m = VARIANT_HARFI.match(matn) or VARIANT_BOSHI.match(matn)
                if m:
                    harflar.append((fitz.Rect(x0, y0, x1, y1),
                                    KIRILL_LOTIN.get(m.group(1), m.group(1))))
            if not harflar:
                continue

            for c in chizmalar:
                r = c.get("rect")
                if r is None:
                    continue
                # BEZAK EMAS, AJRATGICH BO'LSIN.
                #
                # Rang qoidasi kengaytirilgach (sariqdan tashqari yashil,
                # zaytun ham qabul qilinadi) fayldagi BEZAK shakllari ham
                # tushib qoldi: `MS № 25 JAVOBI` da 60x60 nuqtali zaytun
                # to'rtburchaklar bor va ular bir savolga bir necha harf
                # bergani uchun kalit «nizoli» deb tashlanardi —
                # o'lchandi 06.09.2026: `6-sinf. TMS testi` 21 -> 8,
                # `TMS.28-MART` 27 -> 18 kalitga tushdi.
                #
                # Ajratgich matn qatorining ustiga chiziladi: bo'yi bir
                # necha qatordan oshmaydi va eni bo'yidan katta.
                if r.height > 46 or r.width < r.height:
                    continue
                # Jadval chegarasi va sahifa ramkasi katta bo'ladi —
                # javob belgisi variant harfi atrofidagi kichik shakl.
                if r.width > 90 or r.height > 40:
                    continue
                for harf_rect, harf in harflar:
                    if r.intersects(harf_rect) or harf_rect.intersects(r):
                        raqam = _savol_raqami(chegaralar, harf_rect.y0)
                        if raqam:
                            topilgan.setdefault(raqam, set()).add(harf)
                        break
    finally:
        d.close()

    nizoli = {n for n, hs in topilgan.items() if len(hs) != 1}
    toza = {n: next(iter(hs)) for n, hs in topilgan.items() if n not in nizoli}
    if izoh:
        print("   chizmadan: %d savol, nizoli: %d, toza: %d"
              % (len(topilgan), len(nizoli), len(toza)))
    if not toza:
        return {}
    if len(toza) < max(toza) * ENG_KAM_QAMROV:
        if izoh:
            print("   chizma RAD ETILDI: qamrov %d/%d" % (len(toza), max(toza)))
        return {}
    return toza


# ── OCHIQ savollarning javoblari ─────────────────────────────────
# TOPILMA (2026-08-22): `...JAVOBLARI.pdf` fayllari MCQ kalitini matn
# qatlamida bermaydi, LEKIN ochiq turdagi (36-45) topshiriqlarning
# javoblari ularda TO'LDIRILGAN holda turadi:
#
#     Javob: a)____________MURG'OB_____________________
#     Javob: b)____________MUG'ON______________________
#
# Bu ishonchli, manbaning O'ZI bergan javob. Uni qo'lda yechishga
# urinish xato keltirib chiqaradi: TMS.19-MART №36 da mustaqil
# yechilgan javob («Valid I») manba kaliti («Abdumalik ibn Marvon»)
# bilan mos kelmadi va tuzatishga to'g'ri keldi.
OCHIQ_JAVOB = re.compile(r"Javob:\s*([ab])\)\s*_*([^_\n]{2,80}?)_+")
SAVOL_RAQAMI = re.compile(r"(?m)^\s*(\d{1,3})\.\s")


def ochiq_javoblar(yol: Path | str) -> dict[int, dict[str, str]]:
    """{savol raqami: {'a': javob, 'b': javob}} — to'ldirilgan bandlar.

    Javob bandi qaysi savolga tegishli ekani MATN TARTIBI bo'yicha
    aniqlanadi: har `NN.` raqamidan keyin kelgan `Javob: a)` va
    `Javob: b)` o'sha savolniki.
    """
    d = fitz.open(Path(yol))
    try:
        matn = "".join(bet.get_text() for bet in d)
    finally:
        d.close()

    chegaralar = [(m.start(), int(m.group(1))) for m in SAVOL_RAQAMI.finditer(matn)]
    natija: dict[int, dict[str, str]] = {}
    for m in OCHIQ_JAVOB.finditer(matn):
        raqam = None
        for joy, n in chegaralar:
            if joy < m.start():
                raqam = n
            else:
                break
        if raqam is None:
            continue
        javob = m.group(2).strip()
        # Manba apostrofi buzuq keladi (`FARG‗ONA`) — normallashtiriladi.
        javob = javob.replace("‗", "'").replace("‘", "'").replace("’", "'")
        natija.setdefault(raqam, {})[m.group(1)] = javob
    return natija


# ── uchinchi usul: SARIQ AJRATGICH ───────────────────────────────
# TOPILMA (2026-09-05). TMS to'plamining `...JAVOBLARI.pdf` fayllarida
# to'g'ri javob SARIQ MARKER bilan bo'yalgan (chizma `fill=(1,1,0)` yoki
# `(1,0.93,0)`). Yuqoridagi `kalitlar_chizmadan` buni ko'rmagan, chunki u
# `r.width > 90` bo'lgan chizmani tashlab yuborardi — ajratgich esa
# variantning BUTUN matnini qoplaydi va ko'pincha 90 nuqtadan keng.
#
# Ikki nozik joy bor, ikkalasi ham o'lchab topilgan:
#
#   1. IKKI USTUN. Savollar ikki ustunda joylashadi: 7-savol chapda,
#      9-savol o'ngda — ikkalasi ham BIR XIL `y` da. Faqat `y` bo'yicha
#      qidirilsa 9-savolning javobi 8-savolga yozilib qoladi. Shuning
#      uchun savol raqami ham, ajratgich ham ustunga ajratiladi.
#
#   2. AJRATGICH HARFNI QOPLAMASLIGI. Ba'zan `B) Qarluqlar davlati` da
#      faqat `Qarluqlar davlati` bo'yalgan. Kesishma topilmasa, SHU
#      QATORDAGI chapdagi eng yaqin variant harfi olinadi.
#
# Nizoli (bir savolda ikki xil harf) savollar tashlanadi. Bunday nizo
# asosan 1-12 savollarda — «moslashtirish» turidagi topshiriqlarda
# uchraydi: ularda `a) b) c)` qutilari ham variant harfiga o'xshaydi.

def _sariq(fill) -> bool:
    """Qat'iy qoida — SARIQ ajratgich. TMS to'plamining asosiy shakli."""
    if not fill or len(fill) < 3:
        return False
    r, g, b = fill[0], fill[1], fill[2]
    return r > 0.75 and g > 0.75 and b < 0.45


def _marker(fill) -> bool:
    """Keng qoida — HAR QANDAY marker rangi.

    06.09.2026 da o'lchandi: har muallif o'z rangini ishlatadi va faqat
    sariqni qabul qilgani uchun bir necha javob faylidan kalit umuman
    chiqmasdi —

        TMS.19-MART.JAVOBLARI    sariq   (1.00, 1.00, 0.00)   ishlardi
        TMS.11-MART JAVOBLARI    yashil  (0.43, 1.00, 0.16)   0 kalit
        TMS.MART-8.2026          yashil                       0 kalit

    Qoida rangning o'zidan emas, MARKERLIK xossasidan olinadi: matn
    ustiga bo'yalgani uchun u oq ham, qora ham, kulrang ham emas.

    LEKIN bu qoida bezak shakllarini ham tutadi, shuning uchun u
    ASOSIY EMAS: `kalitlar_toliq` avval sariqni sinaydi va faqat u
    hech narsa bermasa shu keng qoidaga o'tadi (sariq ishlagan
    fayllarda keng qoida kalit sonini kamaytirardi: `6-sinf. TMS
    testi` 21 -> 8, `TMS.28-MART` 27 -> 18).
    """
    if not fill or len(fill) < 3:
        return False
    r, g, b = fill[0], fill[1], fill[2]
    yorug, qorong = max(r, g, b), min(r, g, b)
    if yorug < 0.30 or (yorug > 0.97 and qorong > 0.97):
        return False
    return (yorug - qorong) >= 0.18


def _savol_chegaralari_ustunli(bet, holat: dict | None = None
                               ) -> list[tuple[int, float, int]]:
    """[(ustun, y, savol raqami)] — ustun: 0 chap, 1 o'ng.

    `holat` berilsa savol raqamlari HUJJAT BO'YLAB O'SIB borishi talab
    qilinadi va sanoq betdan-betga davom etadi.

    NEGA. `SAVOL_BOSHI` («1.», «2)») savolning boshini ham, savol
    ICHIDAGI ro'yxatni ham bir xil ko'radi. O'lchandi (2026-09-05,
    `6-sinf. TMS testi. Javobi.pdf`): 5-betda haqiqiy raqamlar 14,15,16
    bo'lsa, orada 1,2,3,4,5,6,7 lar — bular savol matnidagi
    «1) … 2) …» ro'yxati. Ular chegara deb qabul qilinsa, keyingi sariq
    ajratgich 15-savol o'rniga 7-savolga yoziladi va 7-savolda ikki xil
    harf to'planib «nizoli» bo'lib tashlanadi. Shu sababli 45 savolli
    faylda atigi 15 ta kalit chiqardi.

    Filtr: raqam oldingisidan katta va undan 3 tadan ortiq uzoqda
    bo'lmasin. «Katta» — ro'yxat raqamlari (1,2,3…) qайta boshlangani
    uchun; «3 tadan ortiq emas» — ajratgich topilmagan savol tufayli
    sanoq sakrab ketmasligi uchun, lekin 45 kabi tasodifiy katta raqam
    ham o'tib ketmasin.
    """
    orta = bet.rect.width / 2
    natija = []
    for blok in bet.get_text("dict")["blocks"]:
        for qator in blok.get("lines", []):
            matn = "".join(s["text"] for s in qator["spans"])
            m = SAVOL_BOSHI.match(matn)
            if m:
                natija.append((0 if qator["bbox"][0] < orta else 1,
                               qator["bbox"][1], int(m.group(1))))
    natija.sort(key=lambda t: (t[0], t[1]))
    if holat is None:
        return natija

    toza = []
    for ustun, y, n in natija:
        oxirgi = holat.get("oxirgi", 0)
        if oxirgi < n <= oxirgi + 3:
            holat["oxirgi"] = n
            toza.append((ustun, y, n))
    return toza


def _raqam_ustundan(cheg, ustun: int, y: float) -> int | None:
    eng = None
    for u, yy, n in cheg:
        if u == ustun and yy <= y + 2:
            eng = n
    if eng is None:
        # Sahifa kengligida yozilgan savol (ustunga tushmagan) —
        # umumiy y tartibiga qaytamiz.
        for _, yy, n in sorted(cheg, key=lambda t: t[1]):
            if yy <= y + 2:
                eng = n
    return eng


def kalitlar_ajratgichdan(yol: Path | str, izoh: bool = False,
                          keng: bool = False) -> dict[int, str]:
    """Sariq marker bilan bo'yalgan variantdan kalit yig'adi."""
    d = fitz.open(Path(yol))
    topilgan: dict[int, set[str]] = {}
    holat: dict = {"oxirgi": 0}
    try:
        for bet in d:
            cheg = _savol_chegaralari_ustunli(bet, holat)
            if not cheg:
                continue
            orta = bet.rect.width / 2
            harflar = []
            for w in bet.get_text("words"):
                m = VARIANT_HARFI.match(w[4]) or VARIANT_BOSHI.match(w[4])
                if m:
                    harflar.append((fitz.Rect(w[0], w[1], w[2], w[3]),
                                    KIRILL_LOTIN.get(m.group(1), m.group(1))))
            if not harflar:
                continue
            for c in bet.get_drawings():
                if not (_marker if keng else _sariq)(c.get("fill")):
                    continue
                r = c.get("rect")
                if r is None:
                    continue
                # BIR NECHA QATORLI BO'YOQ TASHLANMAYDI va harf
                # ENG YUQORIDAGISI olinadi. Ajratgich javobning
                # ustidan chiziladi, ya'ni u qamragan birinchi variant
                # harfi javobning o'zi, qolgani o'sha javobning davomi.
                # Ilgari `r.height > 30` bilan chetlatilardi va tartib
                # `get_text("words")` ketma-ketligiga bog'liq edi.
                #
                # DIQQAT: bu qamrovni ko'paytirmadi. O'lchandi
                # (TMS.MART-2.JAVOBLARI, 2026-09-05): 59 sariq
                # to'rtburchakdan 34 tasi variant harfiga tushadi,
                # 25 tasi javobning DAVOMI ustida turadi (o'sha
                # qatorda harf yo'q). Qamrovning past bo'lish sababi
                # boshqa — kalit faylida savol raqamlari QAYTA
                # boshlanadi (bitta faylda bir necha variant bor), va
                # bir xil raqamga ikki xil harf tushgani uchun
                # «nizoli» deb tashlanadi.
                tanlov = None
                for hr, h in sorted(harflar, key=lambda x: (x[0].y0, x[0].x0)):
                    if r.intersects(hr):
                        tanlov = (hr, h)
                        break
                if tanlov is None:
                    oy = (r.y0 + r.y1) / 2
                    for hr, h in harflar:
                        if hr.y0 - 3 <= oy <= hr.y1 + 3 and hr.x1 <= r.x0 + 4:
                            if tanlov is None or hr.x1 > tanlov[0].x1:
                                tanlov = (hr, h)
                if tanlov is None:
                    continue
                hr, harf = tanlov
                n = _raqam_ustundan(cheg, 0 if hr.x0 < orta else 1, hr.y0)
                if n:
                    topilgan.setdefault(n, set()).add(harf)
    finally:
        d.close()

    nizoli = {n for n, hs in topilgan.items() if len(hs) != 1}
    toza = {n: next(iter(hs)) for n, hs in topilgan.items() if n not in nizoli}
    if izoh:
        print("   ajratgichdan: %d savol, nizoli: %d, toza: %d"
              % (len(topilgan), len(nizoli), len(toza)))
    # QAMROV TALABI YO'Q. Boshqa usullarda chala kalit yolg'on kalit
    # alomati edi; bu yerda esa ajratgich faqat javobning ustida turadi
    # va nizolilar allaqachon tashlangan. Faqat KALITI BOR savollar
    # import qilinadi, shuning uchun 50% qamrov ham foydali.
    return toza if len(toza) >= 5 else {}


def kalitlar_toliq(yol: Path | str, izoh: bool = False) -> tuple[dict[int, str], str]:
    """Ikkala usulni ketma-ket sinaydi. (kalitlar, usul nomi)."""
    k = kalitlar(yol, izoh=izoh)
    if k:
        return k, "belgilangan matn (rang/qalin)"
    k = kalitlar_chizmadan(yol, izoh=izoh)
    if k:
        return k, "chizma belgisi"
    k = kalitlar_ajratgichdan(yol, izoh=izoh)
    if not k:
        k = kalitlar_ajratgichdan(yol, izoh=izoh, keng=True)
        if k:
            return k, "rangli ajratgich"
    if k:
        return k, "sariq ajratgich"
    return {}, "topilmadi"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("nom", nargs="?")
    p.add_argument("--hammasi", action="store_true")
    a = p.parse_args()

    if a.hammasi:
        # `rglob` — kalit fayllari ichki papkada («Milliy sertifikat
        # testlari»). `glob` bilan 2026-09-05 da ro'yxat BO'SH chiqdi va
        # «Jami ishonchli kalit: 0» degan yolg'on xulosa berdi.
        fayllar = sorted(PAPKA.rglob("*.pdf"))
        fayllar = [f for f in fayllar
                   if any(w in f.name.lower()
                          for w in ("javob", "kalit", "tahlil"))]
    elif a.nom:
        fayllar = [f for f in PAPKA.rglob("*.pdf")
                   if a.nom.lower() in f.name.lower()]
    else:
        print("Fayl nomini yoki --hammasi ni bering.")
        return 1

    jami = 0
    for f in fayllar:
        print("\n%s" % f.name[:60])
        k, usul = kalitlar_toliq(f, izoh=True)
        jami += len(k)
        if k:
            print("   KALIT (%s): %d ta -> %s ..."
                  % (usul, len(k), sorted(k.items())[:10]))
        else:
            print("   kalit topilmadi")
    print("\nJami ishonchli kalit: %d" % jami)
    return 0


if __name__ == "__main__":
    sys.exit(main())
