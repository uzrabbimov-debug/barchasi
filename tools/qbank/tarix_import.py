# -*- coding: utf-8 -*-
"""Tarix PDF -> nomzod savollar partiyasi (JSON). Bazaga YOZMAYDI.

Nega alohida modul. Ajratishning o'zi `pdf_extract.py` da bor va u tarix
fayllarida ham ishlaydi (sinovda 45 savoldan 23-32 tasi to'liq variantli
chiqdi). Bu yerda ustiga TARIXGA XOS uch ish qo'shiladi:

  1. Qator oxiridagi defis birlashtiriladi:
     `qo'llab- quvvatlashi` -> `qo'llab-quvvatlashi`
     Fizikada bu kam uchraydi (formulalar qisqa), tarixda esa uzun
     so'zlar tez-tez bo'linadi va `defis_birlashgan` darvozasi buziladi.

  2. Matn ichidagi javob ajratiladi:
     `D) periyeklar JAVOB: A) Kolonlar` -> variant `periyeklar`, kalit `A`
     Ba'zi tarix fayllarida javob alohida faylda emas, savol ostida
     turadi. Uni tashlab yuborish kalitni yo'qotish demakdir.

  3. Har savolga usul turi va qism mavzu NOMZODLARI qo'shiladi
     (`tarix_usul.py`). Yakuniy tanlov odam/agent zimmasida.

Chiqish — `partiya-*.json`. Uni odam/agent ko'rib chiqib, qism mavzuni
tasdiqlab, `store.py save` bilan bazaga yozadi. Bu modul BAZAGA YOZMAYDI:
ajratish va biriktirish bir qadamda birlashsa, xato biriktirish jimgina
minglab qatorga tarqalardi.

    python tools/qbank/tarix_import.py royxat
    python tools/qbank/tarix_import.py partiya "TMS.11-MART" --chiqish partiya-tarix-1.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pdf_extract as PE  # noqa: E402
import subject as S  # noqa: E402
import tarix_kalit as TK  # noqa: E402
import tarix_latex as TL  # noqa: E402
import tarix_usul as TU  # noqa: E402

FAN_ID = 5
PAPKA = S.pdf_manbalari(FAN_ID)[0]

KALIT_SOZLARI = ("javob", "kalit", "j.b", "tahlil")

# Qator oxirida uzilgan so'z: `qo'llab- quvvatlashi`. Defisdan keyin
# bo'shliq va kichik harf kelsa — bu bo'linish, qo'shma so'z emas.
# `Buxoro - Samarqand` kabi holatlar tegilmaydi (ikkinchi so'z BOSH harf).
UZILGAN_SOZ = re.compile(r"(\w)-\s+([a-zo'g'ʻ]\w)")

# Savol yoki variant ichida qolgan javob ko'rsatkichi.
# `JAVOB: A) Kolonlar`, `Javob: A`, `J: B`
ICHKI_JAVOB = re.compile(
    r"\s*\b(?:JAVOB|Javob|javob|J)\s*[:.]\s*([A-FA-F])\s*\)?[^\n]*$")


# ── ikki ustunli sahifani to'g'ri o'qish ─────────────────────────
# TMS to'plamlari IKKI USTUNDA teriladi. `page.get_text()` matnni QATOR
# bo'yicha o'qiydi va ikki ustunni bir-biriga qo'shib yuboradi:
#
#     A) O'qtoy      C) Jo'ji        ->   "A) O'qtoy C) Jo'ji"
#     B) Tulu        D) Chig'atoy         "B) Tulu D) Chig'atoy"
#
# Natijada `A` varianti `C` ni yutadi va savol chala bo'lib qoladi
# (sinovda 45 savoldan 22 tasi shu sababli to'liq emas edi). Yechim —
# so'zlarni KOORDINATASI bo'yicha ustunlarga ajratib, ustunni ustundan
# keyin o'qish.

GUTTER_ENG_KAM = 18       # px — bo'sh vertikal yo'lakning eng kichik eni
GUTTER_ORTA_ZONA = (0.35, 0.65)   # yo'lak bet o'rtasida bo'lishi kerak


def gutter_topilsin(sozlar, bet_rect) -> float | None:
    """Ikki ustun orasidagi BO'SH vertikal yo'lakni topadi.

    Ustunni «bet o'rtasidan bo'lamiz» deb taxmin qilish xavfli: shu
    usul jadvalli betni (savol #6 — atamalarni moslashtirish) ustunga
    bo'lib matnni butunlay chalkashtirdi. Jadvalda ham ikki tomonda
    matn bor, lekin ular BIR qatorga tegishli.

    Haqiqiy ikki ustunli betda esa ustunlar orasida hech bir so'z
    tegmaydigan tik yo'lak bo'ladi. Shu yo'lak o'lchanadi; topilmasa
    bet bir ustunli deb qabul qilinadi va matn odatdagidek o'qiladi.
    """
    if not sozlar:
        return None
    x0, x1 = bet_rect.x0, bet_rect.x1
    band = [0] * (int(x1 - x0) + 2)
    for w in sozlar:
        bosh = max(0, int(w[0] - x0))
        oxir = min(len(band) - 1, int(w[2] - x0))
        for i in range(bosh, oxir + 1):
            band[i] = 1

    eng_yaxshi, uzunlik, joriy_bosh = None, 0, None
    for i, band_qiymati in enumerate(band + [1]):
        if band_qiymati == 0:
            if joriy_bosh is None:
                joriy_bosh = i
        elif joriy_bosh is not None:
            en = i - joriy_bosh
            markaz = (joriy_bosh + i) / 2 / len(band)
            if (en >= GUTTER_ENG_KAM
                    and GUTTER_ORTA_ZONA[0] <= markaz <= GUTTER_ORTA_ZONA[1]
                    and en > uzunlik):
                uzunlik, eng_yaxshi = en, x0 + (joriy_bosh + i) / 2
            joriy_bosh = None
    return eng_yaxshi


def bet_ustunlari(bet) -> str:
    """Betni ustun tartibida o'qiydi: avval chap ustun, keyin o'ng.

    Ikki ustun ANIQLANMASA — matn odatdagidek qaytariladi. Noto'g'ri
    ajratish matnni yo'q qilishdan yomonroq: chala savol ko'rinib
    turadi, chalkashtirilgan savol esa to'g'ridek ko'rinadi.
    """
    sozlar = bet.get_text("words")   # (x0, y0, x1, y1, matn, blok, qator, so'z)
    if not sozlar:
        return ""

    chegara = gutter_topilsin(sozlar, bet.rect)
    if chegara is None:
        return bet.get_text()

    chap = [w for w in sozlar if w[2] <= chegara]
    ong = [w for w in sozlar if w[0] >= chegara]
    if len(ong) < len(sozlar) * 0.15 or len(chap) < len(sozlar) * 0.15:
        return bet.get_text()

    qismlar = []
    for ustun in (chap, ong):
        ustun.sort(key=lambda w: (round(w[1], 1), w[0]))
        qator_y = None
        joriy: list[str] = []
        for w in ustun:
            if qator_y is None or abs(w[1] - qator_y) > 3:
                if joriy:
                    qismlar.append(" ".join(joriy))
                joriy = []
                qator_y = w[1]
            joriy.append(w[4])
        if joriy:
            qismlar.append(" ".join(joriy))
    return "\n".join(qismlar)


# Variant ichiga BOSHQA variantning belgisi tushib qolgan:
#     D) Rustam Tohirov C) I-e, II-d, III-f, IV-a D) I-c, II-b, ...
# Bu ikki ustunli sahifada keyingi savolning variantlari oldingisining
# oxirgi variantiga yopishganini bildiradi. Savol «to'liq» ko'rinadi
# (4 variant bor), lekin oxirgi variantning matni AXLAT.
#
# Aynan shu holat bet rasmini ko'z bilan solishtirganda topildi
# (TMS.19-MART, #8 va #10). Struktura tekshiruvisiz bunday savol bankka
# «tekshirilgan» bo'lib kirardi.
VARIANT_QOSHILGAN = re.compile(r"[A-D]\s*\)\s*\S")

# Ro'yxatli savol chala kelgan: matnda `1)` bor, lekin ro'yxat oxirgi
# bandi yo'q (`5)` gacha yetmagan) yoki matn yarmida uzilgan.
ROYXAT_BOSHI = re.compile(r"\b1\s*\)")


def variant_qoshilganmi(variantlar: dict[str, str]) -> bool:
    """Biror variant ichida boshqa variantning belgisi bormi."""
    return any(VARIANT_QOSHILGAN.search(v or "") for v in variantlar.values())


VARIANT_ICHIDA = re.compile(r"\s([A-D])\s*\)\s*")


def variantlarni_qutqar(variantlar: dict[str, str]) -> tuple[dict[str, str], bool]:
    """Bir qatorga tushib qolgan variantlarni ajratib oladi.

    Ikki ustunli sahifada variantlar `A) … C) …` shaklida BIR qatorda
    teriladi va ajratuvchi ularni bitta variant deb oladi:

        A: "a-2, b-4 C) a-1, b-5"
        B: "a-1, b-3 D) a-2, b-5"

    Savol chala ko'rinadi (2 variant), aslida esa to'rttasi ham bor —
    faqat noto'g'ri joyda. Bu funksiya ularni o'z harfiga qaytaradi.

    Qaytaradi: (variantlar, ziddiyat_bormi). Ziddiyat — ichkaridan
    chiqqan harf ALLAQACHON boshqa qiymat bilan band. Bu holat boshqa
    narsani bildiradi: keyingi SAVOLNING variantlari yopishib kelgan
    (TMS.19-MART #8) va savolni tiklab bo'lmaydi.
    """
    natija = dict(variantlar)
    ziddiyat = False
    for harf in list(natija):
        matn = natija[harf] or ""
        m = VARIANT_ICHIDA.search(matn)
        if not m:
            continue
        natija[harf] = matn[:m.start()].strip()
        qoldiq = matn[m.end():].strip()
        yangi_harf = m.group(1)
        if natija.get(yangi_harf):
            ziddiyat = True
            continue
        # Qoldiqda yana variant bo'lishi mumkin — rekursiv emas, ketma-ket.
        ichki = VARIANT_ICHIDA.search(qoldiq)
        if ichki:
            natija[yangi_harf] = qoldiq[:ichki.start()].strip()
            keyingi = ichki.group(1)
            if natija.get(keyingi):
                ziddiyat = True
            else:
                natija[keyingi] = qoldiq[ichki.end():].strip()
        else:
            natija[yangi_harf] = qoldiq
    # `if v` YETARLI EMAS: faqat bo'shliqdan iborat qiymat ham «rost»
    # bo'ladi va bo'sh variant bankka kirib ketardi.
    return {h: v for h, v in natija.items() if (v or "").strip()}, ziddiyat


def defis_birlashtir(s: str) -> str:
    return UZILGAN_SOZ.sub(r"\1-\2", s or "")


def ichki_javobni_ajrat(s: str) -> tuple[str, str | None]:
    """(tozalangan matn, kalit harfi yoki None)."""
    m = ICHKI_JAVOB.search(s or "")
    if not m:
        return (s or "").strip(), None
    return (s[:m.start()].strip(), m.group(1).upper())


def _kalitmi(nom: str) -> bool:
    past = nom.lower()
    return any(w in past for w in KALIT_SOZLARI)


def _ozak(nom: str) -> str:
    s = nom.lower()
    s = re.sub(r"\.(pdf|docx)$", "", s)
    s = re.sub(r"@[a-z0-9_]+", "", s)
    s = re.sub(r"\([^)]*\)", "", s)
    for w in ("javoblari", "javobi", "javob", "kalitlari", "kalit",
              "tahlil", r"j\.b", r"j\.siz"):
        s = re.sub(w, "", s)
    return re.sub(r"[^a-z0-9]+", "", s)


# Darsliklar savol MANBASI emas — ular faktni tasdiqlash uchun.
# Ro'yxatga tushsa, 11 ta kitob (har biri 200+ bet) test fayli deb
# ajratilishga urinilardi va natija axlat bo'lardi.
CHETLANADIGAN = ("maktab darsliklari",)

# Savol EMAS — hujjat. `Tarix-spets.pdf` spetsifikatsiya matni; undan
# «savol» ajratishga urinish faqat shovqin beradi (taksonomiya undan
# `seed_tarix_taksonomiya.py` orqali allaqachon olingan).
CHETLANADIGAN_FAYL = ("Tarix-spets.pdf",)


def fayllar() -> tuple[list[Path], dict[str, Path]]:
    """(test fayllari, o'zak -> kalit fayli).

    `rglob` — ichki papkalar ham qamraladi (`Milliy sertifikat
    testlari/`, kelajakdagi boshqalari). Darsliklar chetlab o'tiladi.
    """
    hammasi = sorted(
        p for p in list(PAPKA.rglob("*.pdf")) + list(PAPKA.rglob("*.docx"))
        if not any(x in p.parts for x in CHETLANADIGAN)
        and p.name not in CHETLANADIGAN_FAYL
        and not p.name.startswith("~$"))
    testlar = [f for f in hammasi if not _kalitmi(f.name)]
    kalitlar = {}
    for f in hammasi:
        if _kalitmi(f.name):
            kalitlar.setdefault(_ozak(f.name), f)
    return testlar, kalitlar


# Yil raqami fayl nomiga bir tomonda qo'shilib, ikkinchisida qo'shilmay
# qolgan: `TMS.YANVAR-7.2026.pdf` <-> `TMS.YANVAR-7.JAVOBLARI.pdf`. Shu
# sababli 2026-09-05 gacha bu testning 18 ta kaliti topilmay yotgan edi.
YIL = re.compile(r"(19|20)\d\d")


# NOMI MOS KELMAYDIGAN JUFTLIKLAR — qo'lda.
# `_ozak()` fayl nomiga tayanadi, lekin ba'zi to'plamlarda kalit fayli
# butunlay boshqacha nomlangan. Tekshirildi (2026-09-05): «Ehtimoliy
# mart test.pdf» va «Mart ehtimoliy kalitlari.pdf» ning savol matnlari
# BIR XIL (1-savol: «Quyidagi urushlardan qaysi biri qadimgi dunyo
# tarixida yuz bergan?»), ya'ni ikkinchisi birinchisining javob
# belgilangan nusxasi. Bunday juftlikni faqat qo'lda bog'lash mumkin —
# taxminiy moslashtirish noto'g'ri kalit berish xavfini tug'diradi.
QOLDA_JUFT = {
    "ehtimoliymarttest": "Mart ehtimoliy kalitlari.pdf",
    # Nomlari mos, lekin o'zak solishtiruvi ushlamaydi: testda
    # «… 2 2025 Shahzod Sattorqulov», kalitda «… TESTLARI 2 2025 JAVOB».
    # Kalit 35 ta savolniki va test ham 30+ savolli (tekshirildi).
    "tarixmilliysertifikat22025shahzodsattorqulov":
        "TARIX MILLIY SERTIFIKAT TESTLARI 2 2025 JAVOB.docx",
}


def kalit_fayli(test: Path) -> Path | None:
    _, kalitlar = fayllar()
    ozak = _ozak(test.name)
    qolda = QOLDA_JUFT.get(ozak)
    if qolda:
        for f in kalitlar.values():
            if f.name == qolda:
                return f
    topildi = kalitlar.get(ozak)
    if topildi is not None:
        return topildi
    # Yilni olib tashlab QAYTA urinamiz — lekin faqat natija YAGONA
    # bo'lsa. `Milliy sertifikat - 2025` va `- 2026` yilsiz bir xil
    # o'zakka aylanadi; noto'g'ri kalit biriktirish savolni noto'g'ri
    # javob bilan botga chiqaradi, shuning uchun ko'p nomzodda rad etamiz.
    yilsiz = YIL.sub("", ozak)
    nomzod = [f for o, f in kalitlar.items() if YIL.sub("", o) == yilsiz]
    if len(nomzod) != 1:
        return None

    # BIR KALIT FAYLI IKKI TESTGA TEGISHLI BO'LA OLMAYDI.
    #
    # Yilsiz solishtiruv `Milliy sertifikat - 2025` va `- 2026` ni bir
    # xil o'zakka aylantiradi va ikkalasi ham `MILLIY SERTIFIKAT
    # JAVOBLARI.docx` ni oldi (o'lchandi 06.09.2026: 22 + 9 ta kalit).
    # Ikki xil testning javobi bitta varaqda bo'lmaydi — demak,
    # kamida bittasiga YOLG'ON javob yozilardi. Yolg'on kalit eng
    # qimmat xato: savol tekshiruvdan o'tadi va botga noto'g'ri javob
    # bilan chiqadi.
    testlar_royxati, _ = fayllar()
    davogar = [t for t in testlar_royxati
               if YIL.sub("", _ozak(t.name)) == yilsiz]
    if len({t.name for t in davogar}) > 1:
        return None
    return nomzod[0]


def kalitlar_oqi(yol: Path) -> dict[int, str]:
    """«Javobli» fayldan {savol raqami: harf}. Topa olmasa bo'sh lug'at.

    `pdf_extract.KALIT_JUFT` ATAYLAB ishlatilmaydi. Tarixdagi
    `...JAVOBLARI.pdf` fayllari kalit varaqasi EMAS — ular testning
    javobi belgilangan nusxasi va matni test bilan bayt-ba-bayt bir xil.
    «raqam + harf» naqshi bunday matndan tasodifiy juftliklarni yig'adi:
    `TMS.11-MART` da u 9 ta «kalit» bergan va ularning HAMMASI yolg'on
    edi (`3 B` — aslida «3. ... B) Taxmasp II» matnidan).

    Yolg'on kalit eng qimmat xato: savol `qc_answer='pass'` oladi va
    noto'g'ri javob bilan botga chiqadi. Shuning uchun `tarix_kalit`
    ishlatiladi — u ishonchsiz bo'lsa BO'SH qaytaradi.
    """
    if yol.suffix.lower() == ".docx":
        return kalitlar_docxdan(yol)
    if yol.suffix.lower() != ".pdf":
        return {}
    kalitlar, _usul = TK.kalitlar_toliq(yol)
    return kalitlar


# `.docx` kalit varaqasidagi ikki shakl (06.09.2026 da o'lchandi):
#   «1-c 2-a 3-d …»        — 9 jahon BMBA, TARIX MS TESTLARI 2 2025
#   «1 D 11 B 21 A 31 B …» — MILLIY SERTIFIKAT JAVOBLARI (ustunli jadval)
DOCX_TIRELI = re.compile(r"(\d{1,3})\s*[-–—]\s*([A-Fa-f])")
DOCX_BOSHLIQ = re.compile(r"(\d{1,3})\s+([A-F])")


def kalitlar_docxdan(yol: Path) -> dict[int, str]:
    """`.docx` kalit varaqasi -> {savol raqami: harf}.

    NEGA KERAK. `kalitlar_oqi` faqat PDF ni bilardi va to'rtta `.docx`
    kalit fayli e'tiborsiz qolgan edi — ular esa PDF da javobi umuman
    belgilanmagan testlarning YAGONA kaliti (`9-jahon BMBA` 30 kalit,
    `TARIX MS TESTLARI 2 2025` 35 kalit).

    PDF matnidagi «raqam + harf» naqshi yolg'on kalit beradi (yuqoridagi
    izoh), lekin bu fayllarda BOSHQA matn deyarli yo'q: hujjat butunlay
    kalit ro'yxatidan iborat. Shuning uchun naqsh xavfsiz — ustiga
    ketma-ketlik tekshiruvi ham qo'yiladi: 1 dan boshlanib, uzilishsiz
    bormasa, rad etiladi.
    """
    import zipfile

    try:
        with zipfile.ZipFile(yol) as z:
            xml = z.read("word/document.xml").decode("utf-8", "replace")
    except (zipfile.BadZipFile, KeyError, OSError):
        return {}      # eski `.doc` — ochilmaydi
    matn = " ".join(re.sub(r"<[^>]+>", " ", xml).split())

    for naqsh in (DOCX_TIRELI, DOCX_BOSHLIQ):
        juft = naqsh.findall(matn)
        topilgan: dict[int, str] = {}
        nizoli = False
        for n, h in juft:
            n = int(n)
            h = h.upper()
            if topilgan.get(n, h) != h:
                nizoli = True
                break
            topilgan[n] = h
        if nizoli or len(topilgan) < 10:
            continue
        # 1 dan boshlanadigan uzluksiz bo'lak — undan keyingisi shubhali.
        toza = {}
        for i in range(1, max(topilgan) + 1):
            if i not in topilgan:
                break
            toza[i] = topilgan[i]
        if len(toza) >= 10:
            return toza
    return {}


def savollar_betlardan(test: Path) -> list[dict]:
    """Betma-bet, ustunni hisobga olib ajratadi.

    `pdf_extract.savollar()` butun hujjat matni ustida ishlaydi va bet
    raqamini qaytarmaydi. Tarixda bet raqami MAJBURIY: `qc_visual` da
    render qilingan rasm aynan o'sha bet bilan solishtiriladi, bet
    noma'lum bo'lsa tekshirib bo'lmaydi.
    """
    import fitz

    d = fitz.open(test)
    natija = []
    try:
        for bno, bet in enumerate(d, 1):
            matn = bet_ustunlari(bet)
            if not matn.strip():
                continue
            for s in PE.savollar_matndan(matn) if hasattr(PE, "savollar_matndan") \
                    else _savollar_matndan(matn):
                s["bet"] = bno
                natija.append(s)
    finally:
        d.close()
    return natija


def _savollar_matndan(matn: str) -> list[dict]:
    """`pdf_extract` ning ichki mantig'i — bitta bet matni uchun.

    `pdf_extract.savollar()` fayl yo'lini oladi va butun hujjatni
    o'qiydi; bu yerda esa allaqachon ustunlarga ajratilgan BET matni
    bor. Shuning uchun tozalash va ajratish qadamlari qo'lda takrorlanadi
    — mantiq bir xil, manba boshqa.
    """
    toza = PE._tozala(matn)
    joylar = [(int(m.group(1)), m.start(), m.end())
              for m in PE.SAVOL_BOSHI.finditer(toza)]
    natija = []
    for i, (raqam, bosh, tugash) in enumerate(joylar):
        chek = joylar[i + 1][1] if i + 1 < len(joylar) else len(toza)
        savol, variantlar = PE._variantlarni_ajrat(toza[tugash:chek])
        savol = PE.VARAQA_KORSATMASI.sub("", savol)
        savol = PE.JAVOB_MATNDA.sub("", savol)
        natija.append({"raqam": raqam,
                       "matn": re.sub(r"\s+", " ", savol).strip(),
                       "variantlar": variantlar})
    return natija


def manba_sifati(test: Path) -> float:
    """Faylning matn qatlami qanchalik buzuq (1000 so'zga `o' ` soni).

    Fayl darajasida o'lchanadi, savol darajasida emas: bitta savolda
    ikki-uch belgi bo'lsa bu qator uzilishi bo'lishi mumkin, butun fayl
    bo'ylab yuqori ko'rsatkich esa OCR ekanini aniq bildiradi.

    O'lchov: `Majburiy Fanlar 600 ta TEST.pdf` = 4.18 (skanerdan OCR),
    toza TMS fayllari = 0.00-0.68.
    """
    import fitz

    d = fitz.open(test)
    try:
        matn = "".join(bet.get_text() for bet in d)
    finally:
        d.close()
    return TL.apostrof_buzuqligi(matn)


def partiya(test: Path, cheklov: int | None = None) -> dict:
    kalit_yoli = kalit_fayli(test)
    kalitlar = kalitlar_oqi(kalit_yoli) if kalit_yoli else {}

    # JAVOB FAYLNING O'ZIDA BO'LISHI MUMKIN.
    #
    # `TMS.MART-8.2026.(@tarixtestmaster).pdf` — javoblari belgilangan
    # nusxa, `... j.siz.pdf` esa javobsizi. Ikkalasining ham nomida
    # «javob» so'zi yo'q, shuning uchun juftlik topilmasdi va 24 ta
    # tayyor kalit e'tiborsiz qolib ketardi (o'lchandi 06.09.2026).
    if not kalitlar:
        oz, _usul = TK.kalitlar_toliq(test)
        if oz:
            kalitlar = oz
            kalit_yoli = test

    xom = savollar_betlardan(test)
    savollar = []
    for s in xom:
        matn = defis_birlashtir(s.get("matn") or "")
        matn, ichki = ichki_javobni_ajrat(matn)

        variantlar = {}
        ichki_variantdan = None
        for h, v in (s.get("variantlar") or {}).items():
            v = defis_birlashtir(v)
            v, topilgan = ichki_javobni_ajrat(v)
            if topilgan and not ichki_variantdan:
                ichki_variantdan = topilgan
            if v:
                variantlar[h] = v

        # Bir qatorga tushib qolgan variantlarni o'z harfiga qaytarish.
        oldingi_soni = len(variantlar)
        variantlar, ziddiyat = variantlarni_qutqar(variantlar)
        qutqarildi = len(variantlar) > oldingi_soni

        raqam = s.get("raqam")
        kalit = (kalitlar.get(int(raqam)) if str(raqam).isdigit() else None)
        manba_kalit = "kalit fayli"
        if not kalit:
            kalit = ichki or ichki_variantdan
            manba_kalit = "savol matnidan" if kalit else "yo'q"

        latex = TL.savol_latex(matn, variantlar)
        ogohlantirish = [k for k, _ in TL.tekshir(latex)]
        tur, tur_sabab = TU.tur_aniqla(matn)
        nomzodlar = TU.qism_nomzodlar(matn, limit=5)

        savollar.append({
            "source_pdf": test.name,
            "source_page": s.get("bet"),
            "source_number": raqam,
            "source_kind": "tarix_ms",
            "matn": matn,
            "variantlar": variantlar,
            "latex_body": latex,
            "stem_text": TL.stem_text(matn),
            "answer_key": kalit,
            "kalit_manbasi": manba_kalit,
            "ogohlantirish": ogohlantirish,
            "usul_turi": tur,
            "usul_sababi": tur_sabab,
            "qism_nomzodlar": [
                {"qism_id": n["qism_id"], "qism": n["qism"],
                 "mavzu": n["mavzu"], "ball": n["ball"],
                 "method_type_id": TU.usul_id(n["qism_id"], tur)}
                for n in nomzodlar],
            "variant_qutqarildi": qutqarildi,
            "variant_ziddiyat": ziddiyat,
            # «To'liq» bo'lish uchun variantlar soni YETARLI EMAS: ular
            # bir-biriga qo'shilib ketmagan ham bo'lishi kerak.
            "toliq": (len(variantlar) >= 4 and bool(matn) and not ziddiyat
                      and not variant_qoshilganmi(variantlar)),
        })
        if cheklov and len(savollar) >= cheklov:
            break

    sifat = manba_sifati(test)
    return {
        "test_fayli": test.name,
        "kalit_fayli": kalit_yoli.name if kalit_yoli else None,
        "kalitlar_soni": len(kalitlar),
        "manba_buzuqligi": round(sifat, 2),
        "manba_ishonchli": sifat <= TL.MANBA_CHEGARA,
        "savollar": savollar,
    }


def cmd_royxat() -> int:
    testlar, kalitlar = fayllar()
    print("%-52s %-6s %s" % ("TEST FAYLI", "KALIT", "IZOH"))
    print("-" * 78)
    for t in testlar:
        k = kalitlar.get(_ozak(t.name))
        print("%-52s %-6s %s" % (t.name[:52], "bor" if k else "yo'q",
                                 (k.name[:24] if k else "")))
    print("\nJami: %d test, %d kalit fayli" % (len(testlar), len(kalitlar)))
    return 0


def cmd_partiya(nom_qismi: str, chiqish: str | None, cheklov: int | None) -> int:
    testlar, _ = fayllar()
    mos = [t for t in testlar if nom_qismi.lower() in t.name.lower()]
    if not mos:
        print("Topilmadi:", nom_qismi)
        return 1

    # BIR XIL FAYLNING NUSXASI IKKI MARTA SANALMASIN.
    #
    # `Milliy sertifikat testlari/` papkasining ichida yana o'zi bilan
    # bir xil nomli papka bor va undagi 40 ta fayl tashqaridagining
    # aynan nusxasi. Shu sababli har qidiruv «bir nechta fayl mos keldi»
    # deb to'xtardi va 06.09.2026 gacha 29 ta test faylining birortasi
    # ham partiyaga chiqmadi. Nom va hajmi bir xil bo'lsa — bitta fayl.
    korilgan: dict[tuple[str, int], Path] = {}
    for t in mos:
        korilgan.setdefault((t.name, t.stat().st_size), t)
    mos = list(korilgan.values())

    if len(mos) > 1:
        print("Bir nechta fayl mos keldi:")
        for t in mos:
            print("  ", t.name)
        return 1

    natija = partiya(mos[0], cheklov)
    s = natija["savollar"]
    toliq = [q for q in s if q["toliq"]]
    kalitli = [q for q in toliq if q["answer_key"]]
    ogoh = [q for q in toliq if q["ogohlantirish"]]

    print("Test: %s" % natija["test_fayli"])
    print("Kalit fayli: %s (%d kalit)"
          % (natija["kalit_fayli"], natija["kalitlar_soni"]))
    print("Manba buzuqligi: %.2f  (chegara %.1f) -> %s"
          % (natija["manba_buzuqligi"], TL.MANBA_CHEGARA,
             "ISHONCHLI" if natija["manba_ishonchli"]
             else "BUZUQ — matn qatlami ishlatilmasin, bet rasmi o'qilsin"))
    print("Ajratildi: %d savol, to'liq variantli: %d, kaliti bor: %d, "
          "ogohlantirishli: %d" % (len(s), len(toliq), len(kalitli), len(ogoh)))
    if ogoh:
        from collections import Counter
        print("Ogohlantirishlar:",
              dict(Counter(k for q in ogoh for k in q["ogohlantirish"])))

    if chiqish:
        Path(chiqish).write_text(
            json.dumps(natija, ensure_ascii=False, indent=1), encoding="utf-8")
        print("Yozildi:", chiqish)
    return 0


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("buyruq", choices=["royxat", "partiya"])
    p.add_argument("nom", nargs="?")
    p.add_argument("--chiqish")
    p.add_argument("--cheklov", type=int)
    a = p.parse_args()

    if a.buyruq == "royxat":
        return cmd_royxat()
    if not a.nom:
        print("Fayl nomi qismini bering.")
        return 1
    return cmd_partiya(a.nom, a.chiqish, a.cheklov)


if __name__ == "__main__":
    sys.exit(main())
