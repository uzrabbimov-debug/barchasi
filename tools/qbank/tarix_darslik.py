# -*- coding: utf-8 -*-
"""Yangi tarix darsliklaridan savol-topshiriqlarni ajratadi.

Manba: `mavzularboyicha/tarix/yangikitob/` — 11 ta 2022-2024 yilgi
darslik. Bu MODUL bazaga yozmaydi; u faqat xom savollarni qaytaradi.
Biriktirish, MCQ ga aylantirish va saqlash alohida qadamlar.

NEGA IKKI STRATEGIYA. Darsliklar bitta nashriyotdan emas va savol
bloki har birida boshqacha nomlangan (2026-08-26 da o'lchandi):

    6-sinf ............. "SAVOL VA TOPSHIRIQLAR"      Akrobat-ExtraBold 16.8
    7-Jahon ............ "SAVOL VA TOPSHIRIQLAR"      Arial-Black 12.0
    7-O'zbekiston ...... "Faollashtiruvchi savol ..." Akrobat-Black 20.0
    8-Jahon ............ "SAVOL VA TOPSHIRIQLAR"      Arial-BoldMT 11.5
    10-Jahon ........... uch xil sarlavha             Arial-Black/BoldMT 13.0
    10-O'zbekiston ..... "IJODIY FAOLIYAT" / "MULOHAZA UCHUN"
    8-uzb, 9-O'zbekiston  SARLAVHA UMUMAN YO'Q

Shuning uchun sarlavhaga tayanish yolg'iz o'zi yetmaydi. Ikkinchi
strategiya sarlavhani BUTUNLAY e'tiborsiz qoldiradi va savolning o'zini
qidiradi: `1.` `2.` `3.` ketma-ketligi + savol belgisi yoki buyruq
fe'li. Uchala "sarlavhasiz" kitobda aynan shu ishladi (116, 75, 162).

BO'G'IN KO'CHIRISH. Darslik sahifalovchisi so'zni qator oxirida
bo'ladi. Ikki shaklda keladi: yumshoq defis (U+00AD, ko'rinmaydi) va
oddiy defis. Ikkalasi ham qo'shilganda YO'QOTILADI, aks holda savol
matnida `mustahkam-lash`, `temuriyzoda-` qolib ketadi. Bu render
xatosi bermaydi va odam o'qimaguncha sezilmaydi.
"""
from __future__ import annotations

import glob
import re
import unicodedata
from dataclasses import dataclass, field

import fitz

ILDIZ_YOL = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")
PAPKA = "mavzularboyicha/tarix/yangikitob"

# ESKI darsliklar — yangi nashr BERMAGAN joyni to'ldirish uchun.
# `yangikitob/` dagi 11-sinf ikkala darsligi SKAN (matn qatlami yo'q,
# 0 savol berdi). Eski nashrida esa matn bor: 11-Jahon 1706 belgi/bet,
# 11-O'zbekiston 2160 belgi/bet — 80 va 77 savol beradi.
#
# Eski papkadan FAQAT shu ikkitasi olinadi. Qolgan kitoblar ikkala
# papkada ham bor va ikki marta ajratilsa savollar takrorlanardi
# (`store.find_duplicate` ushlardi, lekin bekorga ish bo'lardi).
ESKI_PAPKA = "mavzularboyicha/tarix/maktab darsliklari"
ESKI_TOLDIRUVCHI = ("11-sinf 11-Sinf Jahon tarixi.pdf",
                    "11-sinf 11-Sinf O‘zbekiston tarixi.pdf")

# ── savol qatorining boshi ──────────────────────────────────────
RAQAM = re.compile(r"^\s*(\d{1,2})\s*[\.\)]\s*(\S.*)$")

# Savol ekanini tasdiqlovchi belgi. Faqat `?` yetarli emas: o'zbek
# darsliklarida topshiriqlar ko'pincha buyruq fe'li bilan tugaydi
# ("Tosh davrlarini sanab bering.").
SAVOL_BELGISI = re.compile(
    r"\?|\b(ayting|bering|sanang|toping|yozing|tushuntiring|izohlang"
    r"|ko[’'`‘]rsating|aniqlang|solishtiring|taqqoslang|nima|qaysi"
    r"|qanday|qachon|kim|nechta|nechanchi|sabab)\b", re.IGNORECASE)

# Sarlavha bo'lishi mumkin bo'lgan rubrikalar. Ro'yxat o'lchov bilan
# to'ldirilgan (`scratchpad/rubrika.py`), naqsh emas — noaniq so'zga
# tayanmaslik uchun.
RUBRIKALAR = re.compile(
    r"^\s*[–—-]?\s*("
    r"SAVOL\s*VA\s*TOPSHIRIQLAR"
    r"|FAOLLASHTIRUVCHI\s*SAVOL\s*VA\s*TOPSHIRIQLAR"
    r"|YO[’'`‘]NALTIRUVCHI\s*SAVOLLAR"
    r"|IJODIY\s*FAOLIYAT"
    r"|MULOHAZA\s*UCHUN"
    r"|DARSDAN\s*(IJOBIY\s*)?SABOQ\s*CHIQARIB"
    r"|BUGUN\s*DARSDA"
    r"|O[’'`‘]ZINGIZNI\s*SINANG"
    r"|QUYIDAGI\s*SAVOLLARGA\s*JAVOB\s*BERING"
    r")\s*[:.]?\s*$", re.IGNORECASE)

# Savol matniga yopishib qoladigan manba axlati. Kitob kolontituli,
# nashriyot vodiy belgisi va Telegram kanal imzosi. `gates.py` dagi
# `MATN_AXLATI` bank ICHIDA tekshiradi; bu esa ajratish PAYTIDA kesadi.
AXLAT = re.compile(
    r"@[A-Za-z_]\w{2,}"                       # @edurtm_uz, @Tarixchi_...
    r"|Respublika\s+ta[’'`‘]lim\s+markazi"
    r"|RESPUBLIKA\s+TA[’'`‘]LIM\s+MARKAZI"
    r"|O[’'`‘]zbekiston\s+tarixi\s+\d+-sinf"  # kolontitul
    r"|Jahon\s+tarixi\s+\d+-sinf",
    re.IGNORECASE)

# Bo'g'in ko'chirish: qator oxiridagi defis + keyingi qator kichik
# harfdan boshlansa — bitta so'z. `Ost-Indiya` kabi HAQIQIY qo'shma
# so'zlar bosh harf bilan davom etadi va tegilmaydi.
KOCHIRISH = re.compile(r"([\w’'`‘])[­-]\s*$")


@dataclass
class XomSavol:
    """Darslikdan ajratilgan, hali qayta ishlanmagan savol."""
    kitob: str
    bet: int          # 1 dan boshlanadi, PDF beti
    nom: int          # blokdagi tartib raqami
    matn: str
    rubrika: str = ""     # topilgan sarlavha (bo'lsa)
    usul: str = ""        # qaysi strategiya topdi: "sarlavha" | "raqam"
    rasmli: bool = False  # savol rasm/xaritaga tayanadimi
    izoh: list[str] = field(default_factory=list)


# ── matn yig'ish ────────────────────────────────────────────────

def _qatorlar(blok: dict) -> list[str]:
    """Blokning qatorlarini matn qilib qaytaradi.

    Span'lar BO'SHLIQSIZ qo'shiladi. Span matni o'z bo'shliqlarini
    olib yuradi (`' asr oxiriga kelib '`), shuning uchun ular orasiga
    bo'shliq qo'yish MATNGA YANGI BO'SHLIQ QO'SHADI.

    Bu jimgina buziladigan nuqson edi. Sahifalovchi so'zning bosh
    harfini biroz yirikroq qilib bersa (12.6 pt, qolgani 11.8 pt),
    u ALOHIDA span bo'lib chiqadi:

        span1 = 'M'   span2 = 'oldova iqtisodiy jihatdan …'

    `" ".join` bilan bu «M oldova» bo'lardi. Eski 11-sinf
    darsliklarida shu uslub keng ishlatilgan: «U krainada»,
    «B elarus R espublikasi», «G'  arb» (2026-08-26 da topildi).
    Render xatosi bermaydi — savolni o'qigandagina seziladi.
    """
    return ["".join(s["text"] for s in l["spans"])
            for l in blok.get("lines", [])]


def _birlashtir(qatorlar: list[str]) -> str:
    """Qatorlarni bitta matnga qo'shadi, bo'g'in ko'chirishni yo'qotadi."""
    natija = ""
    for q in qatorlar:
        q = q.rstrip()
        if not natija:
            natija = q
            continue
        m = KOCHIRISH.search(natija)
        if m and q[:1].islower():
            # `maj-` + `buriyatlari` -> `majburiyatlari`
            natija = natija[:m.end(1)] + q.lstrip()
        else:
            natija = natija + " " + q.lstrip()
    return natija


def _tozala(s: str) -> str:
    """Ko'rinmas belgilar, axlat va ortiqcha bo'shliqni olib tashlaydi."""
    s = s.replace("­", "").replace(" ", " ")
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Cf")
    s = AXLAT.sub(" ", s)
    s = re.sub(r"\s+", " ", s)
    # Takroriy tinish belgisi: «… iborat? ?» -> «… iborat?». Manbada
    # savol belgisi ikki span'ga bo'lingan bo'lsa paydo bo'ladi.
    s = re.sub(r"([?!.])\s*\1+", r"\1", s)
    return s.strip(" .;:")


# ── strategiya 1: rubrika sarlavhasi ────────────────────────────

# Boshqa rubrika sarlavhasi — savol bloki shu yerda tugaydi.
# «ATAMALAR IZOHI», «BILAG'ONLAR UCHUN!», «ESLAB QOLING!» kabi.
BOSHQA_RUBRIKA = re.compile(r"^[A-Z‘ʻʼ'’ !?.,:-]{8,44}$")


def _sarlavhali(bloklar: list[dict]) -> list[tuple[str, list[str]]]:
    """Rubrika sarlavhasi + undan KEYIN keladigan bloklar.

    Bloklar `sort=True` bilan o'qish tartibida keladi. `x0` ga TAYANMAYDI:
    7-Jahon va 8-Jahon darsliklarida sarlavha markazlangan (x0=144.6),
    savollar esa chap chetdan boshlanadi (x0=74.1) — dx=-70. Ilgari
    `abs(dx) > 12` sharti shu ikki kitobni butunlay bo'sh qoldirgan edi
    (0 va 4 savol; aslida 22 va 25 blok bor).

    Endi to'xtash sharti mazmuniy: keyingi rubrika sarlavhasi. Savol
    ekanini raqamlash tasdiqlaydi, shuning uchun ortiqcha blok yig'ilsa
    ham `_savollarga_boI` uni tashlab yuboradi.
    """
    topilgan = []
    for j, b in enumerate(bloklar):
        bosh = _tozala(_birlashtir(_qatorlar(b)))
        if not bosh or len(bosh) > 60 or not RUBRIKALAR.match(bosh):
            continue
        y0 = b["bbox"][1]
        yigilgan: list[str] = []
        ustun: float | None = None       # savol ustunining `x0` si
        for keyingi in bloklar[j + 1:]:
            if not keyingi.get("lines") or keyingi["bbox"][1] < y0 - 2:
                continue
            qatorlar = _qatorlar(keyingi)
            matn = _tozala(_birlashtir(qatorlar))
            if RUBRIKALAR.match(matn) or BOSHQA_RUBRIKA.match(matn):
                break
            # Ustunni SARLAVHA emas, birinchi RAQAMLI blok belgilaydi.
            # Sarlavha ko'pincha markazlangan (7-Jahon: x0=144.6), savol
            # esa chap chetdan (x0=74.1) — sarlavhaga tayanish shu ikki
            # kitobni bo'sh qoldirardi. Lekin ustunni butunlay e'tiborsiz
            # qoldirish ham xato: yonidagi rasm izohi savol oxiriga
            # yopishib qolardi (7-O'zbekistonda 16% savol shunday edi).
            if ustun is None:
                if not any(RAQAM.match(q) for q in qatorlar):
                    continue
                ustun = keyingi["bbox"][0]
            elif abs(keyingi["bbox"][0] - ustun) > 14:
                continue
            yigilgan.extend(qatorlar)
        if yigilgan:
            topilgan.append((bosh, yigilgan))
    return topilgan


# ── strategiya 2: sarlavhasiz, raqamlar ketma-ketligi ───────────

def _raqamli(bloklar: list[dict]) -> list[list[str]]:
    """`1.` `2.` `3.` ketma-ketligi bo'lgan bloklar."""
    topilgan = []
    for b in bloklar:
        qatorlar = _qatorlar(b)
        nomerlar = [int(m.group(1)) for q in qatorlar
                    if (m := RAQAM.match(q))]
        if len(nomerlar) < 2 or nomerlar != list(range(1, len(nomerlar) + 1)):
            continue
        matnlar = [m.group(2) for q in qatorlar if (m := RAQAM.match(q))]
        if sum(1 for t in matnlar if SAVOL_BELGISI.search(t)) < 2:
            continue
        topilgan.append(qatorlar)
    return topilgan


# ── umumiy ajratish ─────────────────────────────────────────────

RASMGA_TAYANADI = re.compile(
    r"\b(xarita|rasm|surat|sxema|jadval|diagramma|infografika|tasvir)\w*"
    r"(dan|dagi|da|ga|ni|i)\b", re.IGNORECASE)


def _savollarga_boI(qatorlar: list[str]) -> list[tuple[int, str]]:
    """Qatorlar ro'yxatini raqamlangan savollarga bo'ladi."""
    guruh: list[tuple[int, list[str]]] = []
    for q in qatorlar:
        m = RAQAM.match(q)
        if m:
            guruh.append((int(m.group(1)), [m.group(2)]))
        elif guruh:
            guruh[-1][1].append(q)
    return [(n, _birlashtir(qs)) for n, qs in guruh]


def savollar(pdf_yoli: str) -> list[XomSavol]:
    """Bitta darslikdan barcha xom savollarni ajratadi."""
    kitob = pdf_yoli.replace("\\", "/").rsplit("/", 1)[-1]
    hujjat = fitz.open(pdf_yoli)
    natija: list[XomSavol] = []
    korilgan: set[tuple[int, str]] = set()

    for i, bet in enumerate(hujjat):
        # `sort=True` MAJBURIY: sukut bo'yicha bloklar PDF ichidagi
        # tartibda keladi va u o'qish tartibi EMAS. 7-Jahon darsligida
        # sarlavhadan keyingi blok betning boshqa joyida turardi.
        bloklar = [b for b in bet.get_text("dict", sort=True)["blocks"]
                   if b["type"] == 0 and b.get("lines")]

        manbalar: list[tuple[str, str, list[str]]] = []
        for rubrika, qatorlar in _sarlavhali(bloklar):
            manbalar.append(("sarlavha", rubrika, qatorlar))
        for qatorlar in _raqamli(bloklar):
            manbalar.append(("raqam", "", qatorlar))

        for usul, rubrika, qatorlar in manbalar:
            for nom, xom in _savollarga_boI(qatorlar):
                matn = _tozala(xom)
                if len(matn) < 15 or not SAVOL_BELGISI.search(matn):
                    continue
                kalit = (i + 1, matn[:60])
                if kalit in korilgan:      # ikki strategiya bir savolni topdi
                    continue
                korilgan.add(kalit)
                natija.append(XomSavol(
                    kitob=kitob, bet=i + 1, nom=nom, matn=matn,
                    rubrika=rubrika, usul=usul,
                    rasmli=bool(RASMGA_TAYANADI.search(matn))))
    hujjat.close()
    return natija


def pdf_yoli(kitob: str) -> str | None:
    """Fayl nomi -> to'liq yo'l. Ikkala papka ham qidiriladi.

    Savollar ikki manbadan keladi (yangi nashr + eski 11-sinf), shuning
    uchun kitobni faqat `PAPKA` dan qidirish 11-sinf savollarini
    «kitob topilmadi» holatiga tushirardi.
    """
    for papka in (PAPKA, ESKI_PAPKA):
        nomzod = ILDIZ_YOL + "/" + papka + "/" + kitob
        if glob.glob(glob.escape(nomzod)):
            return nomzod
    return None


def manbalar() -> list[str]:
    """Ajratiladigan PDF yo'llari: yangi papka + eski to'ldiruvchilar."""
    yollar = sorted(glob.glob(PAPKA + "/*.pdf"))
    for nom in ESKI_TOLDIRUVCHI:
        yol = ESKI_PAPKA + "/" + nom
        if glob.glob(yol):
            yollar.append(yol)
    return yollar


def barchasi(papka: str | None = None) -> list[XomSavol]:
    """Barcha manbadan savollarni ajratadi."""
    yollar = (sorted(glob.glob(papka + "/*.pdf")) if papka else manbalar())
    natija: list[XomSavol] = []
    for yol in yollar:
        natija.extend(savollar(yol))
    return natija


def main() -> int:
    import collections
    hammasi = barchasi()
    hisob = collections.Counter(s.kitob for s in hammasi)
    for kitob, son in sorted(hisob.items()):
        print("%-46s %4d" % (kitob[:44], son))
    print("-" * 52)
    print("%-46s %4d" % ("JAMI", len(hammasi)))
    print("  rasmga tayanadi:", sum(1 for s in hammasi if s.rasmli))
    usul = collections.Counter(s.usul for s in hammasi)
    print("  strategiya:", dict(usul))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
