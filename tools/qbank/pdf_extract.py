# -*- coding: utf-8 -*-
"""Fizika mock PDF fayllaridan savol, variant va javob kalitini ajratadi.

DOCX dan farqi (`docx_extract.py` bilan solishtiring):

* Formula OMML emas — matn qatorida oddiy belgi yoki RASM sifatida keladi.
  Ya'ni `3·10^{-19}` o'rniga `3·10-19` bo'lishi mumkin: daraja belgisi
  yo'qoladi. Bu **tuzatib bo'lmaydigan manba cheklovi** — savol ma'nosi
  ko'pincha kontekstdan tiklanadi, shuning uchun agent yechganda ehtiyot
  bo'lishi kerak.
* Bir fayl bir necha testni saqlashi mumkin (`1-5 (j.b).pdf` — 5 ta test).
* Javob kaliti hamma faylda ham yo'q (16, 18, 20, 21, 22 da umuman yo'q).
* Ikki fayl aynan bir xil: `14 (j.b)` = `6 (j.b)`, `17` = `19`.

Shuning uchun bu modul DOCX dagidek «45 savol kafolatlangan» deb hisoblamaydi:
u nimani topa olsa shuni qaytaradi va sonni CHAQIRUVCHI tekshiradi.

Buyruqlar:
    python tools/qbank/pdf_extract.py royxat
    python tools/qbank/pdf_extract.py savollar "<fayl nomi qismi>"
    python tools/qbank/pdf_extract.py kalitlar "<fayl nomi qismi>"
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))

import subject as S  # noqa: E402

# Manbalar `subject.py` da ta'riflanadi (bitta manba — bitta joy).
# `PAPKA` birinchi manbani bildiradi va eski chaqiruvlar uchun saqlanadi.
PAPKALAR = S.pdf_manbalari(4)
PAPKA = PAPKALAR[0]


APOSTROFLAR = str.maketrans({"’": "'", "‘": "'", "ʻ": "'", "ʼ": "'",
                             "`": "'", "´": "'"})


def _tekis(s: str) -> str:
    """Qidiruv uchun bir xillashtirilgan yozuv."""
    return s.lower().replace("\\", "/").translate(APOSTROFLAR)


def _pdflar() -> list[Path]:
    """Barcha manba papkalaridagi PDF fayllar."""
    natija: list[Path] = []
    for papka in PAPKALAR:
        if papka.is_dir():
            natija.extend(sorted(papka.rglob("*.pdf")))
    return natija

# Aynan bir xil nusxalar — ikkinchisi o'tkazib yuboriladi (matn sha256 bilan
# tekshirilgan). Ular bazaga ikki marta kirsa dedup ushlaydi, lekin ish
# behuda ketadi.
NUSXALAR = {
    "Milliy sertifikat 14 (j.b).pdf": "Milliy sertifikat 6 (j.b).pdf",
    "Milliy sertifikat 19.pdf": "Milliy sertifikat 17.pdf",
}
# Matn qatlami yo'q (skan) — vision kerak, bu modul ishlamaydi
SKANLAR = {"Milliy sertifikat 17.pdf", "Milliy sertifikat 19.pdf",
           "Milliy sertifikat 07.04.2024.pdf"}

# Savol boshi: satr boshida «12.» yoki «12 .»
# `\d{1,4}` — 99 dan katta raqamlar ham. Ilgari `\d{1,2}` edi va bu
# KITOB ko'rinishidagi to'plamlarni deyarli butunlay yeb qo'ygan:
# `Fizika baza 1200` dan 98 savol chiqardi (aslida 948), `baza 800` dan
# 98 (aslida 794). 100-savoldan keyingisi umuman tanilmay, oldingi
# savolning oxirgi variantiga yopishib ketardi. Jami 7 faylda 2070 savol.
# Tasodifiy sonlarni savol deb olish xavfi yo'q: quyidagi tanlash siklida
# raqamlar ketma-ketligi va variantlar mavjudligi baribir tekshiriladi.
# `\*?` — YULDUZLI savol (`12*.`). Innova to'plamlarida har bo'lim
# oxirida qo'shimcha/qiyin savollar shunday raqamlanadi. Usiz ular
# umuman tanilmay oldingi savolning oxirgi variantiga yopishardi —
# bitta kitobda 310 savol.
SAVOL_BOSHI = re.compile(r"(?m)^\s*(\d{1,4})\*?\s*\.\s*")
# Variant: «A)» / «A )» — satr boshida yoki bo'shliqdan keyin
VARIANT = re.compile(r"(?<![\(\w])([ABCDEF])\s*\)")
# Ball belgisi: «[1,3 ball]» yoki «( 1.3 ball)»
BALL = re.compile(r"[\[\(]\s*\d+[,.]\d+\s*ball\s*[\]\)]",
                  re.IGNORECASE)   # `[2,2 Ball]` bosh harf bilan ham
# Kolontitul va reklama
AXLAT = re.compile(
    # Sarlavha qatori har manbada biroz boshqacha yozilgan: qo'shtirnoq,
    # `na'munaviy` (apostrof bilan), oxirida `@kanal` dumi, hatto terish
    # xatosi (`topshirilari`). Qat'iy matn o'rniga bo'shashgan naqsh —
    # aks holda u variant va savol MATNI ichiga tushib bankka kirardi
    # (`fizika_18`, `Fizika A+`, `Mock_fizika_kanal` da 6-11 tadan savol).
    r"(?m)^\s*(?:Fizika fanidan[^\n]{0,40}test\s+topshiri\w*[^\n]*|"
    r"INNOVA education[^\n]*|"
    # Muallif kolontituli, bet raqami bilan tugaydi:
    # «Lazizbek Norxo'rozov Milliy serfikat kitobi 172».
    # Takrorlanuvchi-qator kesuvchisi buni USHLAMAYDI, chunki bet raqami
    # har betda boshqa — qator aynan takrorlanmaydi. Raqamni niqoblab
    # solishtirish sinab ko'rildi va MOCK KORPUSIDAN HAMMA SAVOLNI
    # yo'qotdi (qonuniy `1. Savol` qatorlari ham niqob ostida bir xil
    # bo'lib qoladi), shuning uchun aniq naqsh ishlatiladi.
    r"[^\n]*Milliy\s+serfikat\s+kitobi\s*\d*|"
    r"Imperator o.?quv markazi|Super fizika telegram kanali[^\n]*|"
    # DIQQAT — bu yerda `\d{1,3}` (bet raqami) YO'Q va bu ATAYLAB.
    # PDF matn qatlami jumlani qator-qator uzadi, shuning uchun savol
    # MATNI ichidagi yolg'iz son ham o'z qatorida qoladi:
    #     «temperaturasi \nesa \n300 \nK \nga \nteng.»
    # Naqsh uni bet raqami deb o'chirar va `300` JIMGINA yo'qolardi.
    # Bir faylda 253 yolg'iz sondan faqat 76 tasi haqiqiy bet raqami edi;
    # qolgani shart soni yoki variant qiymati (`B) 3 h` -> `B) h`, uchta
    # variant bir xil bo'lib qolardi). Bet raqami endi `xom_matn` da
    # kesiladi — faqat betning BIRINCHI yoki OXIRGI qatori bo'lsa.
    r"Milliy Sertifikat diagnostik imtihon[^\n]*|Tel:\s*\+?\d[\d\s]*)\s*$")
# Imtihon VARAQASI ko'rsatmasi — savolning mazmuniga kirmaydi, lekin
# ochiq savollarning (36-45) oxiriga yopishib bankka tushardi:
#   «… Diqqat! Javoblaringizni javoblar varaqasiga ko'chirib yozing.
#    Y-1–bitta to'g'ri javob …»
# Bu matn savol bilan birga renderlanib, o'quvchiga ma'nosiz ko'rsatma
# bo'lib chiqardi. Ko'rsatmadan KEYINGI hamma narsa ham kesiladi, chunki
# u qog'oz varaqasiga tegishli izohlar.
VARAQA_KORSATMASI = re.compile(
    r"\s*Diqqat\s*!?\s*Javob(?:laringizni|ingizni)[\s\S]*$", re.IGNORECASE)
# JAVOB SAVOL MATNIDA. Innova to'plamlarida javob savol ostida `J: 4 Ω`
# yoki `J: 1) 2 Ω 2) 20/9 Ω` ko'rinishida beriladi. Kesilmasa bankka
# JAVOBI KO'RINIB TURGAN savol tushardi — o'quvchi uchun ma'nosiz.
# `J` yolg'iz harf sifatida (joul belgisi `4 J` bunga tushmaydi) va
# undan keyin darhol son yoki `1)` band raqami kelishi shart.
JAVOB_MATNDA = re.compile(r"\s*\bJ\s*:\s*(?=[\d(]|\d\))[\s\S]*$")
# Telegram kanal dastagi: `@FizikaMathUZ`, `@tvfizika`, `@Fizika_Pro`.
KANAL_DASTAGI = re.compile(r"\s*@[A-Za-z][A-Za-z0-9_]{3,}")
BET_BELGISI = re.compile(r"\s*~\s*\d{1,4}\s*~\s*")
# Javob chizig'i (DOCX dagidek)
JAVOB_CHIZIGI = re.compile(r"\s*Javob\s*[;:]\s*[a-d]?\s*\)?\s*_{3,}\s*")
UZUN_CHIZIQ = re.compile(r"\s*_{6,}\s*")
# Kalit jadvali: «1  C  17  C»
KALIT_JUFT = re.compile(r"\b(\d{1,2})\s+([A-F])\b")

# Kalit bo'limi sarlavhasi. IGNORECASE ISHLATILMAYDI va bu ATAYLAB:
# o'zbekcha «kalit» — elektr zanjiridagi vyklyuchatel, u fizika savollarida
# tez-tez uchraydi («P kalit ochiq bo'lganida...»). IGNORECASE bilan
# ajratuvchi hujjatni O'SHA SAVOLDA kesib tashlardi va undan keyingi
# barcha savollar yo'qolardi (15-faylda 28 ta, 16-faylda 24 ta).
#
# Yana xavflirog'i: `kalitlar()` ham o'sha joydan variant harflarini
# (`A) 2  B) 3` -> `2:B`) yig'ib SOXTA javob kaliti yasardi va import
# uni haqiqiy deb solishtirib noto'g'ri `qc_answer='fail'` qo'yardi.
KALIT_BOSHI = re.compile(r"KALIT|Y-1\s*[–-]\s*bitta")
# Sarlavhadan keyin haqiqatan jadval borligini tasdiqlaydigan chegara:
# kalit jadvalida kamida shuncha «raqam + harf» juftligi bo'lishi kerak.
KALIT_ENG_KAM = 10


def _kalit_joyi(matn: str) -> int | None:
    """Haqiqiy kalit jadvali boshlanadigan o'rin. Topilmasa `None`.

    Sarlavhaning o'zi yetarli emas — undan keyin CHINDAN jadval kelishi
    tekshiriladi. Aks holda savol matnidagi tasodifiy so'z hujjatni
    kesib tashlaydi.
    """
    for m in KALIT_BOSHI.finditer(matn):
        oyna = matn[m.start():m.start() + 1500]
        if len(KALIT_JUFT.findall(oyna)) >= KALIT_ENG_KAM:
            return m.start()
    return None


def fayllar(skanlarsiz: bool = True, nusxasiz: bool = True) -> list[Path]:
    natija = []
    for p in _pdflar():
        if skanlarsiz and p.name in SKANLAR:
            continue
        if nusxasiz and p.name in NUSXALAR:
            continue
        natija.append(p)
    return natija


def topish(nom_qismi: str) -> Path:
    # Egri apostrof (`Do'stov` ~ `Do’stov`) va yo'l bo'yicha qidiruv —
    # `docx_import._topish` bilan bir xil qoida. Telegram korpusida fayl
    # nomlari turli apostrof va qavslar bilan yozilgan.
    kalit = _tekis(nom_qismi)
    if "/" in kalit:
        mos = [p for p in _pdflar() if kalit in _tekis(str(p))]
    else:
        mos = [p for p in _pdflar() if kalit in _tekis(p.name)]
    if not mos:
        raise SystemExit(f"PDF topilmadi: {nom_qismi}")
    if len(mos) > 1:
        raise SystemExit("Bir nechta fayl mos keldi:\n  " +
                         "\n  ".join(p.name for p in mos))
    return mos[0]


def _takrorlanuvchi_qatorlar(betlar: list[str]) -> set[str]:
    """Ko'p betda takrorlanadigan qisqa qatorlar — kolontitul.

    Har manba o'z kolontitulini o'z uslubida yozadi (`FIZIKA Umar Rasulov`,
    `1. Kinematika · 10`, kanal nomi), shuning uchun ularni ro'yxat bilan
    sanab bo'lmaydi. Ammo ularning umumiy xossasi bor: DEYARLI HAR BETDA
    aynan takrorlanadi. Savol matni esa takrorlanmaydi.

    Shart qat'iy: qator qisqa bo'lishi (kolontitul uzun bo'lmaydi) va
    betlarning kamida yarmida uchrashi kerak. Aks holda haqiqiy savol
    matni o'chib ketishi mumkin.
    """
    if len(betlar) < 4:
        return set()
    sanoq: dict[str, int] = {}
    for bet in betlar:
        korilgan = set()
        for q in bet.splitlines():
            q = q.strip()
            if not q or len(q) > 60 or q in korilgan:
                continue
            korilgan.add(q)
            sanoq[q] = sanoq.get(q, 0) + 1
    chek = max(3, len(betlar) // 2)
    # Faqat SON bo'lgan qatorlar (bet raqami) `AXLAT` da allaqachon bor.
    return {q for q, n in sanoq.items()
            if n >= chek and not q.replace(" ", "").isdigit()}


def xom_matn(yol: Path) -> str:
    d = fitz.open(yol)
    try:
        betlar = [d[i].get_text() for i in range(len(d))]
    finally:
        d.close()
    kolontitul = _takrorlanuvchi_qatorlar(betlar)
    tozalangan = []
    for bet in betlar:
        qatorlar = [q for q in bet.splitlines()
                    if q.strip() not in kolontitul]
        # BET RAQAMI: yolg'iz son, faqat betning birinchi yoki oxirgi
        # mazmunli qatori bo'lsa. Matn ichidagi yolg'iz songa tegilmaydi —
        # u savolning sharti yoki variant qiymati bo'lishi mumkin.
        mazmunli = [i for i, q in enumerate(qatorlar) if q.strip()]
        for i in (mazmunli[:1] + mazmunli[-1:]) if mazmunli else []:
            if qatorlar[i].strip().isdigit() and len(qatorlar[i].strip()) <= 3:
                qatorlar[i] = ""
        tozalangan.append("\n".join(qatorlar))
    return "\n".join(tozalangan)


def _tozala(s: str) -> str:
    # Unicode matematik-kursiv (𝛼, 𝑡, 𝜌 …), Symbol shrift glifi (U+F0xx) va
    # apostrof normallashtirish DOCX bilan BIR XIL bo'lishi shart.
    # Ilgari bu faqat `docx_extract` da bor edi va PDF yo'li tekislanmagan
    # belgilarni LaTeX ga o'tkazib yuborardi («Undefined control sequence»).
    # Bitta manba — bitta qoida: `docx_extract.normalize()` shu yerda ham.
    import docx_extract as _D
    s = _D.normalize(s)
    s = AXLAT.sub("", s)
    # Kanal dastagi VARIANT MATNI ichiga yopishib keladi: `A) 1000 @FizikaMathUZ`,
    # `A) k @FizikaMathUZ`. `AXLAT` qatorga bog'langan, shuning uchun uni
    # ushlamaydi (`BAZA 2024` da 52, `Fizika 31` da 11 savol). Dastak
    # savolning mazmuniga hech qachon kirmaydi — istalgan joydan kesiladi.
    s = KANAL_DASTAGI.sub(" ", s)
    # Bet belgisi `~ 7 ~` — ba'zi manbalarda bet raqami shu shaklda
    # yoziladi va savol yoki variant ichiga tushib qoladi
    # (`E) 36. ~ 7 ~`). Bitta kitobda 105 savol.
    # QATOR UZILISHI saqlanadi: naqsh atrofdagi qator uzilishini ham
    # yutadi va bo'shliq bilan almashtirilsa keyingi savolning raqami
    # qator boshida qolmaydi -> `SAVOL_BOSHI` uni ko'rmaydi. Sinovda
    # bu `Innova to'plam` dan 120 savolni yo'qotgan.
    s = BET_BELGISI.sub(chr(10), s)
    s = BALL.sub(" ", s)
    s = JAVOB_CHIZIGI.sub(" ", s)
    s = UZUN_CHIZIQ.sub(" ", s)
    # PDF ajratish so'zlarni bo'lib yuboradi: «gat eng» -> qoldiriladi,
    # lekin ortiqcha bo'shliq va qator uzilishi yig'ishtiriladi.
    s = re.sub(r"[ \t ]+", " ", s)
    s = re.sub(r"\n{2,}", "\n", s)
    return s.strip()


def _variantlarni_ajrat(matn: str) -> tuple[str, dict[str, str]]:
    joylar = [(m.group(1), m.start(), m.end()) for m in VARIANT.finditer(matn)]
    boshi = next((i for i, (h, _, _) in enumerate(joylar) if h == "A"), None)
    if boshi is None:
        return matn.strip(), {}
    kerak, tanlangan = ["A", "B", "C", "D", "E", "F"], []
    for harf, bosh, tugash in joylar[boshi:]:
        if kerak and harf == kerak[0]:
            kerak.pop(0)
            tanlangan.append((harf, bosh, tugash))
    import docx_extract as _D
    variantlar = {}
    for i, (harf, bosh, tugash) in enumerate(tanlangan):
        chek = tanlangan[i + 1][1] if i + 1 < len(tanlangan) else len(matn)
        qiymat = matn[tugash:chek]
        # OXIRGI variant blok oxirigacha cho'ziladi va undan keyingi bo'lim
        # matnini butunlay yutadi. `Mock 15 #32` da D varianti «0,2» o'rniga
        # «0,2 Topshiriqlar (33-35) va javob variant … grafiklari ko'rsatilgan.
        # Har bir modda porshen ostidagi idishda joylashgan…» bo'lib qolgan
        # edi. DOCX yo'lida bu chegara bor edi, PDF yo'lida yo'q edi.
        kesim = _D.VARIANT_CHEK.search(qiymat)
        if kesim:
            qiymat = qiymat[:kesim.start()]
        variantlar[harf] = re.sub(r"\s+", " ", qiymat).strip(" .;")
    return matn[:tanlangan[0][1]].strip(), variantlar


def savollar(yol: Path | str, eng_kam_test: int = 20) -> list[dict]:
    """Topilgan savollar. Son KAFOLATLANMAYDI — chaqiruvchi tekshiradi.

    `eng_kam_test` — yangi testning boshlanishini tan olish uchun oldingi
    testda kamida shuncha savol bo'lishi kerak. Qo'riqchi soxta
    «1.» dan himoya qiladi, lekin KICHIK bo'limli manbalarda zarar
    keltiradi: `Innova to'plam` da 20 dan kam savolli bo'limdan keyingi
    bo'limning 1..N savollari BUTUNLAY tashlanardi va xato berilmasdi
    (`tg-42` topdi — 46 savolni qo'lda tiklashga to'g'ri keldi).

    Sukut 20 ATAYLAB o'zgartirilmadi: butun korpusda o'lchanganda 15 ga
    tushirish `Innova to'plam` ga +234, `Innova AzerUz` ga +82 beradi,
    LEKIN `Milliy sertifikat 12 (j.b).pdf` ni 45 dan 19 ga tushiradi;
    12 ga tushirish esa `fiz_16.pdf` va `Fizika A+.pdf` ni 45 dan 13 ga
    tushiradi. Ya'ni yagona qiymat hamma manbaga to'g'ri kelmaydi —
    chaqiruvchi O'Z faylini bilgan holda beradi.
    """
    yol = Path(yol)
    matn = _tozala(xom_matn(yol))

    # Kalit bo'limini kesib tashlaymiz — u savol matniga aralashmasin.
    # `_kalit_joyi` faqat HAQIQIY jadvalni topadi (quyidagi izohga qara).
    k = _kalit_joyi(matn)
    if k is not None:
        matn = matn[:k]

    joylar = [(int(m.group(1)), m.start(), m.end())
              for m in SAVOL_BOSHI.finditer(matn)]
    # Matn ichidagi «10.» kabi sonlar tasodifan savol deb olinmasin, lekin
    # qat'iy ketma-ketlik ham yaramaydi:
    #   * PDF ajratish ba'zi raqamni yutib yuboradi (tirqish paydo bo'ladi),
    #   * bitta faylda bir necha test bo'lishi mumkin (`1-5 (j.b).pdf` — 5 ta),
    #     ya'ni raqamlash 1 dan qayta boshlanadi.
    # Shuning uchun: oldinga kichik sakrash (<=3) va 1 ga qaytish qabul qilinadi.
    tanlangan, oxirgi = [], 0
    for i, (raqam, bosh, tugash) in enumerate(joylar):
        # «Yangi test» faqat HAQIQIY savol bo'lsa. Telegram korpusidagi
        # `NN-qism` fayllarida har sahifaning kolontitulida bo'lim nomi
        # turadi — «1. Kinematika · 3». U `SAVOL_BOSHI` ga tushadi va
        # `raqam == 1` bo'lgani uchun yangi test deb qabul qilinardi:
        # hisoblagich 1 ga tushib, undan keyingi HAMMA savol rad etilardi
        # (`05-qism` da 42 savoldan 20 tasi qolgan, `04-qism` da 28 dan 20).
        # Ajratuvchi belgi — kolontituldan keyin variantlar yo'q.
        keyingi = joylar[i + 1][1] if i + 1 < len(joylar) else len(matn)
        variantli = len(VARIANT.findall(matn[tugash:keyingi])) >= 3
        # Yangi test 1 dan HAM, 31 dan HAM boshlanishi mumkin: bu korpusda
        # to'plamlar 1-30 / 31-60 juftligi bilan yoziladi va oldingi shart
        # (faqat `raqam == 1`) 31 dan boshlangan testlarni rad etardi —
        # `Testlar to'plami` da 25 testdan 12 tasi, ~356 savol yo'qolgan.
        # Ixtiyoriy orqaga sakrash ATAYLAB qabul qilinmaydi: sinovda u mock
        # korpusidagi bir fayldan 14 savolni yo'qotdi.
        yangi_test = raqam in (1, 31) and raqam < oxirgi and variantli
        if oxirgi < eng_kam_test:
            yangi_test = False
        # BIRINCHI savol ham shu shartga bo'ysunadi. Bu manbalarda hujjat
        # «1. Kinematika» bo'lim sarlavhasi bilan boshlanadi va u 1-savol
        # deb qabul qilinardi — natijada butun nazariya bobi (~3000 belgi)
        # 1-savolning matniga tushib qolardi.
        if oxirgi == 0 and not variantli:
            continue
        if raqam == oxirgi + 1 or (oxirgi < raqam <= oxirgi + 3) or yangi_test:
            tanlangan.append((raqam, bosh, tugash))
            oxirgi = raqam
    natija = []
    for i, (raqam, bosh, tugash) in enumerate(tanlangan):
        chek = tanlangan[i + 1][1] if i + 1 < len(tanlangan) else len(matn)
        savol, variantlar = _variantlarni_ajrat(matn[tugash:chek])
        # Varaqa ko'rsatmasi HAR SAVOL matnidan alohida kesiladi. Butun
        # hujjatga qo'llab bo'lmaydi: naqsh qator oxirigacha emas, matn
        # oxirigacha yetadi va birinchi uchrashdan keyingi hamma savolni
        # o'chirib yuborardi.
        savol = VARAQA_KORSATMASI.sub("", savol)
        savol = JAVOB_MATNDA.sub("", savol)
        natija.append({
            "raqam": raqam,
            "matn": re.sub(r"\s+", " ", savol).strip(),
            "variantlar": variantlar,
            "rasm_bor": False,      # PDF da rasm sahifa darajasida — agent qaraydi
            "rasm_fayllari": [],
            # Savolning tozalangan matndagi o'rni — `bolimlarga_ajrat`
            # savollarni kalit jadvallari orasiga taqsimlash uchun ishlatadi.
            "ofset": bosh,
        })
    return natija


# Bo'lim oxiridagi kalit jadvali: «1e 2a 3d 4b …» qatorlari. Kitob
# ko'rinishidagi to'plamlarda (masalan `Innova AzerUz`) har bo'lim o'z
# 1..N raqamlashi bilan tugaydi va kalit jadvali chegara vazifasini
# bajaradi. `testlarga_ajrat` raqam kamayishiga tayanadi, lekin kichik
# bo'limlarda (8-18 savol) u ishonchsiz — «yangi test» sharti
# `oxirgi >= 20` ga bog'liq.
KALIT_JADVALI = re.compile(r"(?m)^\s*(?:\d{1,3}\s*[a-eA-E]\s*){3,}$")


# PDF da qizil matn. `get_text()` rangni tashlab yuboradi, shuning uchun
# kalit ko'rinmay qolardi: `optika. Qaytish qonuni` faylida 73 savoldan
# 63 tasining javobi aynan shu yo'l bilan topildi (`tg-08` aniqladi).
QIZIL_RANGLAR = {0xFF0000, 0xEE0000, 0xC00000, 0xDD0000, 0xE00000}
_QIZIL_HARF = re.compile(r"\b([A-FА-Е])\s*\)?")


def kalitlar_rangdan(yol: Path | str) -> dict[int, str]:
    """Qizil bo'yalgan variant harflaridan kalit yig'adi.

    DOCX yo'lidagi `docx_extract.kalitlar_rangdan` ning PDF ekvivalenti.
    Ishonchsiz bo'lsa BO'SH lug'at qaytaradi — chala kalit soxta «javob
    nizosi» yasab, agentning to'g'ri javobini xato deb belgilardi.

    DIQQAT: ikki ustunli sahifada ustun boshidagi qizil belgi oldingi
    savolga tegishli bo'lib ko'rinishi mumkin. Natijani savol matni bilan
    solishtirib tekshiring.
    """
    d = fitz.open(Path(yol))
    try:
        kalit: dict[int, str] = {}
        nizoli: set[int] = set()
        joriy = 0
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
                        if s["color"] not in QIZIL_RANGLAR:
                            continue
                        h = _QIZIL_HARF.match(s["text"].strip())
                        if not h:
                            continue
                        harf = h.group(1)
                        harf = {"А": "A", "В": "B", "С": "C",
                                "Е": "E"}.get(harf, harf)
                        if kalit.get(joriy, harf) != harf:
                            nizoli.add(joriy)
                        kalit[joriy] = harf
    finally:
        d.close()
    for n in nizoli:
        kalit.pop(n, None)
    if not kalit or len(kalit) < max(kalit) / 2:
        return {}
    return kalit


def betdan_matn(yol: Path | str, bet: int) -> str:
    """Bir betning matnini DARAJA/INDEKSNI tiklab qaytaradi.

    `xom_matn()` PyMuPDF ning oddiy chiqishini oladi va u kichik shriftli
    yuqori/quyi indeksni ALOHIDA QATOR qilib, matnning oldiga tashlaydi:
        `(m/s²)`  ->  `2 (m/s )`
        `−4 m/s²` ->  `2 -4 m/s `
        `45°`     ->  `0 45`
    Savol jimgina noto'g'ri bo'ladi — xato chiqmaydi, `qc_passed` bo'ladi.
    Bir kitobda 1232 ta shunday «yetim» qator topilgan (`tg-20` aniqladi).

    Bu funksiya spanlarni KOORDINATA bo'yicha joylashtiradi: kichik
    shriftli span asosiy qatorga `^{...}` yoki `_{...}` bo'lib, x o'rniga
    qarab qo'shiladi.

    `savollar()` ga TA'SIR QILMAYDI — u alohida yo'l. Agent savol matnini
    tekshirish yoki `"qolgan"` maydoni uchun tiklashda ishlatadi.

    DIQQAT: bu `√` muammosini HAL QILMAYDI. Radikal ba'zi manbalarda matn
    emas, VEKTOR CHIZMA (`page.get_drawings()`) — `5√3` matn qatlamida
    `5 3` bo'lib turadi. Bunday savolni import qilmang.
    """
    d = fitz.open(Path(yol))
    try:
        bet_obj = d[bet]
        qatorlar = []
        for blok in bet_obj.get_text("dict")["blocks"]:
            for q in blok.get("lines", []):
                spanlar = [s for s in q["spans"] if s["text"].strip()]
                if spanlar:
                    qatorlar.append(spanlar)
    finally:
        d.close()
    if not qatorlar:
        return ""

    # Asosiy shrift o'lchami — eng ko'p uchraydigani.
    olchamlar: dict[float, int] = {}
    for spanlar in qatorlar:
        for s in spanlar:
            k = round(s["size"], 1)
            olchamlar[k] = olchamlar.get(k, 0) + len(s["text"])
    asosiy = max(olchamlar, key=olchamlar.get)

    kichik, katta = [], []
    for spanlar in qatorlar:
        o = round(sum(s["size"] for s in spanlar) / len(spanlar), 1)
        (kichik if o < asosiy * 0.8 else katta).append(spanlar)

    # Har kichik span FAQAT BITTA katta qatorga biriktiriladi — eng
    # yaqiniga. Ilgari «vertikal jihatdan yaqin» shartiga tushgan HAR
    # qatorga qo'shilardi va daraja ikki-uch marta paydo bo'lardi
    # (`Markazga intilma tezlanishni _{2} toping ^{2} (m/s^{2})`).
    biriktirma: dict[int, list] = {}
    for kspan in kichik:
        ky = kspan[0]["bbox"][1]
        eng, masofa = None, None
        for i, spanlar in enumerate(katta):
            d = abs(spanlar[0]["bbox"][1] - ky)
            if d <= asosiy * 1.2 and (masofa is None or d < masofa):
                eng, masofa = i, d
        if eng is not None:
            biriktirma.setdefault(eng, []).append(kspan)

    natija = []
    for i, spanlar in enumerate(katta):
        y = spanlar[0]["bbox"][1]
        # Daraja QATOR ICHIDA ham keladi — alohida qator bo'lib
        # tashlanmaydi, o'sha qatorning kichik shriftli spani bo'lib
        # turadi (`Innova to'plam` 144-bet):
        #     `6,02∙10` (10.56pt) + `23` (6.96pt) + ` mol` + `-1`
        # Ilgari bu yerda qatorning O'RTACHA o'lchami qaralardi; aralash
        # qatorda o'rtacha kattaga yaqin chiqib, qator butunlay «asosiy»
        # deb hisoblanardi va daraja oddiy raqam bo'lib qo'shilib ketardi:
        # `6,02∙1023`. Savol `qc_passed` bo'lardi, lekin SONI boshqa
        # (`tg-33` topdi, ~1550 savolga taalluqli).
        qator_asosiy = max(round(s["size"], 1) for s in spanlar)
        # `^` yoki `_` — qaror TAYANCH CHIZIG'I (bbox PASTI) bo'yicha
        # chiqariladi, bbox tepasi bo'yicha EMAS. Kichik shriftning
        # tepasi katta shriftnikidan pastda ham bo'lishi mumkin va
        # o'sha holda tepa bo'yicha qaror HAQIQIY yuqori indeksni
        # `_{...}` qilib qo'yardi (`daraja-1` topdi):
        #     `e/m=96·10` tepa 685.73 past 696.76
        #     `6`         tepa 686.29 past 693.25  -> tepa bo'yicha `_`
        # Past bo'yicha esa 693.25 < 696.76, ya'ni to'g'ri `^`.
        tayanch = max(s["bbox"][3] for s in spanlar
                      if round(s["size"], 1) >= qator_asosiy * 0.8)
        bolaklar = []
        for s in spanlar:
            if (round(s["size"], 1) < qator_asosiy * 0.8
                    and s["text"].strip()):
                belgi = "^" if s["bbox"][3] < tayanch - 0.5 else "_"
                bolaklar.append(
                    (s["bbox"][0], "%s{%s}" % (belgi, s["text"].strip())))
            else:
                bolaklar.append((s["bbox"][0], s["text"]))
        for kspan in biriktirma.get(i, ()):
            belgi = "^" if kspan[0]["bbox"][3] < tayanch - 0.5 else "_"
            for s in kspan:
                bolaklar.append(
                    (s["bbox"][0], "%s{%s}" % (belgi, s["text"].strip())))
        bolaklar.sort(key=lambda x: x[0])
        natija.append("".join(t for _, t in bolaklar))
    return "\n".join(natija)


def bolim_chegaralari(yol: Path | str) -> list[int]:
    """Kalit jadvallari joylashgan belgi o'rinlari (bo'lim oxirlari).

    `testlarga_ajrat` dan farqi: bu raqamlashga emas, hujjat TUZILISHIGA
    tayanadi, shuning uchun kichik bo'limlarni ham to'g'ri ajratadi.
    Chaqiruvchi savollarni shu chegaralar bo'yicha bo'laklaydi.
    """
    matn = _tozala(xom_matn(Path(yol)))
    return [m.start() for m in KALIT_JADVALI.finditer(matn)]


def bolimlarga_ajrat(yol: Path | str,
                     savollar_royxati: list[dict]) -> list[list[dict]]:
    """Savollarni kalit jadvallari bo'yicha bo'limlarga taqsimlaydi.

    `testlarga_ajrat` raqam KAMAYISHIGA tayanadi va kichik bo'limlarni
    (8-18 savol) oldingisiga yopishtirib yuboradi. Bu esa hujjat
    TUZILISHIGA tayanadi, shuning uchun bo'lim soni manba bilan aynan
    mos tushadi (`Innova AzerUz` — 17 bo'lim).
    """
    chegaralar = bolim_chegaralari(yol)
    if not chegaralar:
        return testlarga_ajrat(savollar_royxati)
    bloklar: list[list[dict]] = [[] for _ in range(len(chegaralar) + 1)]
    for q in savollar_royxati:
        ofset = q.get("ofset")
        if ofset is None:                    # eski chaqiruvlar bilan mos
            bloklar[0].append(q)
            continue
        i = sum(1 for c in chegaralar if c < ofset)
        bloklar[i].append(q)
    return [b for b in bloklar if b]


def testlarga_ajrat(savollar_royxati: list[dict]) -> list[list[dict]]:
    """Savollarni testlar bo'yicha bo'laklarga ajratadi.

    `1-5 (j.b).pdf` da 5 ta test bor va har birining raqamlashi 1 dan
    boshlanadi. Bo'lak chegarasi — raqamning kamayishi (yoki takrorlanishi).
    """
    bloklar: list[list[dict]] = []
    joriy: list[dict] = []
    for q in savollar_royxati:
        if joriy and q["raqam"] <= joriy[-1]["raqam"]:
            bloklar.append(joriy)
            joriy = []
        joriy.append(q)
    if joriy:
        bloklar.append(joriy)
    return bloklar


def kalitlar(yol: Path | str) -> dict[int, str]:
    """Oxirgi betlardagi kalit jadvali. Topilmasa bo'sh lug'at."""
    matn = xom_matn(Path(yol))
    k = _kalit_joyi(matn)
    if k is None:
        return {}
    dum = matn[k:]
    natija: dict[int, str] = {}
    for raqam, harf in KALIT_JUFT.findall(dum):
        n = int(raqam)
        if 1 <= n <= 45 and n not in natija:
            natija[n] = harf
    return natija


def main(argv: list[str]) -> int:
    for oqim in (sys.stdout, sys.stderr):
        try:
            oqim.reconfigure(encoding="utf-8")
        except (AttributeError, OSError):
            pass
    if not argv:
        print(__doc__)
        return 1
    cmd = argv[0]
    if cmd == "royxat":
        print(f"{'FAYL':40}{'SAVOL':>7}{'KALIT':>7}")
        for p in fayllar():
            s = savollar(p)
            k = kalitlar(p)
            print(f"{p.name[:38]:40}{len(s):>7}{len(k):>7}")
        return 0
    if cmd == "savollar":
        yol = topish(argv[1])
        s = savollar(yol)
        k = kalitlar(yol)
        print(f"{yol.name}: {len(s)} savol, {len(k)} kalit\n")
        for q in s[:int(argv[2]) if len(argv) > 2 else 8]:
            print(f"{q['raqam']:2}. {q['matn'][:150]}")
            for h, t in q["variantlar"].items():
                print(f"     {h}) {t[:60]}")
            print(f"     KALIT: {k.get(q['raqam'], '—')}\n")
        return 0
    if cmd == "kalitlar":
        yol = topish(argv[1])
        k = kalitlar(yol)
        print(f"{yol.name}: {len(k)} kalit")
        print("  " + " ".join(f"{n}{v}" for n, v in sorted(k.items())))
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
