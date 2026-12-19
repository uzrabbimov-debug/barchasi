# -*- coding: utf-8 -*-
"""Sariq bilan belgilangan kalitli tarix manbalarini savolga ajratadi.

MUAMMO. Tarix savol banki tanqis, chunki KALITI BOR manba oz. Savol
to'qish taqiqlangan (bir marta shu qoida buzilgani uchun 1900 savol
bankdan chiqarilgan). Lekin loyihadagi bir qancha PDF'da to'g'ri javob
SARIQ bilan bo'yalgan — ya'ni kalit bor, uni faqat o'qib olish kerak.

NIMA UCHUN KOORDINATA. `page.get_text()` variantlarni buzadi: manbada
ular ko'pincha IKKI USTUNDA turadi va bitta qatorga tushadi:

    A) 1-b, 2-c, 3-a            C)  1-a, 2-d, 3-b
    B) 1-b, 2-a, 3-c            D)  1-a, 2-c, 3-d

Oddiy matnda bu «A) ... C) ...» bo'lib qoladi va A variantiga C ning
matni yopishadi. Shuning uchun har so'z KOORDINATASI bilan olinadi,
variant belgisi (A–D) topiladi va uning hududi keyingi belgigacha
(o'ngdagi ustun) yoki qator oxirigacha cho'ziladi.

SARIQ IKKI XIL BO'LADI:
  * highlight annotatsiyasi — PDF'ning o'z belgilash vositasi;
  * sariq to'rtburchak — Word'dan eksportda shunday chiqadi.
Ikkalasi ham hisobga olinadi.

DARSLIKLAR BU YERGA KIRMAYDI: ularda sariq to'rtburchak bezak
(sarlavha foni), kalit emas.

Chiqish: JSON — har savol uchun matn, variantlar, kalit harfi va
manba (fayl, bet). Bazaga HECH NARSA yozilmaydi.

Ishlatish:
    python tools/qbank/tarix_sariq_ajrat.py <pdf> [--json chiqish.json]
    python tools/qbank/tarix_sariq_ajrat.py --papka mavzularboyicha/tarix
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path

import fitz

ILDIZ = Path(__file__).resolve().parents[2]

# Sariq to'rtburchak bezak bo'lgan manbalar — kalit emas.
DARSLIK_BELGISI = ("yangikitob", "maktab darsliklari", "darslik")

SAVOL_BOSHI = re.compile(r"^(\d{1,3})[.)]$")
VARIANT_BELGISI = re.compile(r"^([A-D])\)$")
# «A)matn» — belgidan keyin bo'sh joysiz yozilgan hol.
VARIANT_YOPISHGAN = re.compile(r"^([A-D])\)(\S.*)$")

HARFLAR = ("A", "B", "C", "D")


def sariqmi(rang) -> bool:
    """RGB (0..1) sariqqa o'xshaydimi.

    Chegara keng olingan: manbalarda sof sariqdan tortib xira
    zarg'aldoqgacha uchraydi. Ko'k komponentining pastligi asosiy
    belgi — yashil va pushti belgilashlar tushib qolsin.
    """
    if not rang or len(rang) < 3:
        return False
    q, y, k = rang[0], rang[1], rang[2]
    return q > 0.75 and y > 0.65 and k < 0.55 and abs(q - y) < 0.35


@dataclass
class Variant:
    harf: str
    matn: str
    x0: float
    x1: float
    y0: float
    y1: float
    sariq: bool = False
    bet: int = 0
    ustun: int = 0


@dataclass
class Savol:
    nomer: int
    matn: str = ""
    variantlar: list = field(default_factory=list)
    kalit: str = ""
    bet: int = 0
    manba: str = ""
    nuqson: str = ""          # bo'sh bo'lsa savol yaroqli
    # Savol MATNI qayerda tugagan — moslik darvozasi shunga qaraydi.
    matn_bet: int = 0
    matn_ustun: int = 0
    matn_y: float = 0.0


# ── betdan qatorlar ───────────────────────────────────────────────

def _ustun_chegarasi(sozlar, bet) -> float | None:
    """Bet ikki ustunli bo'lsa — ustunlar orasidagi bo'sh yo'lak x'i.

    NEGA KERAK. Manbalarning ko'pi ikki ustunli: chapda 1–7 savol,
    o'ngda 8–14. So'zlarni faqat y bo'yicha qatorga yig'sak, chap
    ustunning 1-qatori bilan o'ng ustunning 1-qatori BITTA qatorga
    tushadi va savol matni aralashib ketadi:

        'Quyidagi voqealardan qaysi biri miloddan 3. Nuqtalar o‘rniga…'

    Shuning uchun avval yo'lak topiladi. Yo'lak — betning o'rta
    uchdan birida hech bir so'z kesib o'tmaydigan eng keng bo'sh
    tasma. Tor bo'lsa (so'zlar orasidagi oddiy bo'shliq) ustun deb
    hisoblanmaydi.
    """
    bloklar = [b["bbox"] for b in bet.get_text("dict").get("blocks", [])
               if b.get("type") == 0 and b.get("lines")]
    if len(bloklar) < 4:
        return None
    chap = min(b[0] for b in bloklar)
    ong = max(b[2] for b in bloklar)
    eni = ong - chap
    if eni <= 0:
        return None

    # SO'Z EMAS, BLOK. Betda kolontitul yoki butun enni egallagan
    # sarlavha bo'lsa, so'zlar bo'yicha qaralganda yo'lak «band»
    # ko'rinadi va ustun umuman topilmaydi. Blok darajasida esa
    # bunday keng blokni chiqarib tashlash oson.
    tor = [b for b in bloklar if (b[2] - b[0]) <= eni * 0.65]
    if len(tor) < 4:
        return None

    markazlar = sorted((b[0] + b[2]) / 2 for b in tor)
    # Eng katta bo'shliq — ustunlar orasidagi yo'lak. U betning o'rta
    # qismida bo'lishi shart, aks holda bu shunchaki chetdagi bezak.
    eng_gap, chegara = 0.0, None
    for oldingi, keyingi in zip(markazlar, markazlar[1:]):
        gap = keyingi - oldingi
        orta = (oldingi + keyingi) / 2
        if gap > eng_gap and chap + eni * 0.3 < orta < chap + eni * 0.7:
            eng_gap, chegara = gap, orta
    if chegara is None or eng_gap < eni * 0.15:
        return None

    # Ikkala tomonda ham yetarlicha blok bo'lsin — bitta chekka blok
    # butun betni «ikki ustunli» deb ko'rsatib qo'ymasin.
    chapda = sum(1 for m in markazlar if m < chegara)
    return chegara if 2 <= chapda <= len(markazlar) - 2 else None


def _qatorlar(bet) -> list:
    """Betdagi qatorlar — ustunni hisobga olib, o'qish tartibida.

    Qatorni O'ZIMIZ yig'maymiz. `get_text("words")` har so'z bilan
    birga uning BLOK va QATOR raqamini ham beradi; PyMuPDF'ning bu
    guruhlashi shrift balandligi va oraliqni hisobga oladi va qo'lda
    y bo'yicha klasterlashdan aniqroq. Bizga faqat bloklarni to'g'ri
    TARTIBGA solish qoladi: chap ustun to'liq, keyin o'ng ustun.
    """
    sozlar = bet.get_text("words")
    if not sozlar:
        return []
    chegara = _ustun_chegarasi(sozlar, bet)

    # (blok, qator) bo'yicha guruh
    guruh: dict = {}
    for w in sozlar:
        guruh.setdefault((w[5], w[6]), []).append(w)

    def tartib(kalit):
        bolak = guruh[kalit]
        y = min(s[1] for s in bolak)
        if chegara is None:
            return (0, y, min(s[0] for s in bolak))
        markaz = (min(s[0] for s in bolak) + max(s[2] for s in bolak)) / 2
        return (0 if markaz < chegara else 1, y, min(s[0] for s in bolak))

    def ustun_raqami(kalit):
        if chegara is None:
            return 0
        bolak = guruh[kalit]
        markaz = (min(s[0] for s in bolak) + max(s[2] for s in bolak)) / 2
        return 0 if markaz < chegara else 1

    return [(ustun_raqami(k), sorted(guruh[k], key=lambda s: s[0]))
            for k in sorted(guruh, key=tartib)]


def _doglar(bet) -> list:
    """Betdagi sariq hududlar."""
    r = []
    for a in bet.annots() or []:
        if a.type[0] == 8:          # Highlight
            r.append(a.rect)
    for ch in bet.get_drawings():
        if sariqmi(ch.get("fill")):
            r.append(ch["rect"])
    return r


def _sariq_ustidami(dog_lar, x0, y0, x1, y1) -> bool:
    """Variant hududining kamida yarmi sariq ostida qolganmi.

    To'liq qoplanish talab qilinmaydi: manbalarda belgilash ko'pincha
    variant matnining bir qismini (yoki faqat «C)» belgisini) qoplaydi.
    """
    hudud = fitz.Rect(x0, y0, x1, y1)
    if hudud.is_empty:
        return False
    for d in dog_lar:
        kesishma = hudud & d
        if kesishma.is_empty:
            continue
        # Balandlik bo'yicha mos kelsa yetarli — sariq odatda butun
        # qator balandligida chiziladi, eni esa matnga qarab o'zgaradi.
        if kesishma.height >= hudud.height * 0.5 and kesishma.width >= 3:
            return True
    return False


# ── savollarni yig'ish ────────────────────────────────────────────

def _hujjat_savollari(hj, manba: str) -> list:
    """Butun hujjatni BITTA oqim sifatida o'qiydi.

    NEGA BITTA OQIM. Savol ko'pincha ustun yoki bet chegarasida
    bo'linadi: matni chapda, variantlari o'ngda yoki keyingi betda
    qoladi. Har betni alohida o'qisak, bunday savol «variantlari
    yo'q» bo'lib chiqindiga ketardi — sinovda 52 savoldan 27 tasi
    aynan shu sababdan yo'qolgan edi.

    Savol faqat KEYINGI RAQAM ko'ringanda yopiladi.
    """
    savollar: list[Savol] = []
    joriy: Savol | None = None
    ochiq: Variant | None = None      # oxirgi variant (davomi kelishi mumkin)
    matn: list[str] = []

    betlar = [(n, _doglar(b), _qatorlar(b)) for n, b in enumerate(hj, 1)]
    bosh_naqsh = _savol_naqshi(betlar)

    for bet_nomer, dog_lar, qatorlar in betlar:
        for ustun, qator in qatorlar:
            belgilar = _variant_belgilari(qator)
            bosh = bosh_naqsh.match(qator[0][4])

            # YANGI SAVOL faqat oldingisi TO'LGANDA boshlanadi.
            #
            # Savol ichida ham raqamli ro'yxat bo'ladi («1) Kudzula
            # Kadfiz», «2) Vima Kadfiz»). Raqam ketma-ketligiga tayansak
            # ulardan biri albatta kutilgan raqamga to'g'ri kelib
            # qoladi va savolni ikkiga bo'lib yuboradi — sinovda 45
            # savoldan 4 tasi qolgan edi. To'rttala variant (A–D)
            # yig'ilgani esa savol tugaganining ishonchli belgisi:
            # ro'yxat bandlari variantlardan OLDIN keladi.
            if bosh and not belgilar:
                nomer = int(bosh.group(1))
                tolgan = (joriy is not None
                          and {v.harf for v in joriy.variantlar} == set(HARFLAR))
                # ZAXIRA YO'L. Bitta savolning variantlari o'qilmay
                # qolsa, «to'lganlik» qoidasi undan KEYINGI hamma
                # savolni ham yutib yuborardi (sinovda 34–45 shu
                # sababdan yo'qolgan). Shuning uchun kamida bitta
                # variant ko'rilgan bo'lsa, ketma-ket raqam ham yangi
                # savolni ochadi.
                ketma_ket = (joriy is not None and joriy.variantlar
                             and nomer == joriy.nomer + 1)
                if joriy is None or tolgan or ketma_ket:
                    if joriy is not None:
                        joriy.matn = " ".join(matn).strip()
                        savollar.append(joriy)
                    joriy = Savol(nomer=nomer, bet=bet_nomer, manba=manba)
                    matn = [w[4] for w in qator[1:]]
                    _matn_joyi(joriy, bet_nomer, ustun, qator)
                    ochiq = None
                    continue

            if joriy is None:
                continue

            if not belgilar:
                if ochiq is not None:
                    # Variant matnining davomi (keyingi qatorga o'tgan)
                    ochiq.matn += " " + " ".join(w[4] for w in qator)
                    if not ochiq.sariq:
                        ochiq.sariq = _sariq_ustidami(
                            dog_lar,
                            min(w[0] for w in qator), min(w[1] for w in qator),
                            max(w[2] for w in qator), max(w[3] for w in qator))
                else:
                    matn += [w[4] for w in qator]
                    _matn_joyi(joriy, bet_nomer, ustun, qator)
                continue

            for nechanchi, (idx, harf) in enumerate(belgilar):
                oxir = (belgilar[nechanchi + 1][0]
                        if nechanchi + 1 < len(belgilar) else len(qator))
                bolak = qator[idx:oxir]
                yozuv = re.sub(r"^[A-D]\)\s*", "",
                               " ".join(w[4] for w in bolak)).strip()
                v = Variant(harf=harf, matn=yozuv,
                            x0=min(w[0] for w in bolak),
                            y0=min(w[1] for w in bolak),
                            x1=max(w[2] for w in bolak),
                            y1=max(w[3] for w in bolak),
                            bet=bet_nomer, ustun=ustun)
                v.sariq = _sariq_ustidami(dog_lar, v.x0, v.y0, v.x1, v.y1)
                joriy.variantlar.append(v)
                ochiq = v

    if joriy is not None:
        joriy.matn = " ".join(matn).strip()
        savollar.append(joriy)
    return savollar


def _matn_joyi(savol: "Savol", bet: int, ustun: int, qator) -> None:
    """Savol matnining OXIRGI qatori qayerda — moslik darvozasi uchun."""
    savol.matn_bet = bet
    savol.matn_ustun = ustun
    savol.matn_y = max(w[3] for w in qator)


def _savol_naqshi(betlar) -> "re.Pattern":
    """Savol raqami «1.» bilan yoziladimi yoki «1)» bilanmi.

    Manbalarning ko'pida savol NUQTA bilan («1. Quyidagi voqea…»),
    savol ichidagi ro'yxat esa QAVS bilan («1) Kudzula Kadfiz»)
    yoziladi. Ikkalasini birdek qabul qilsak, ro'yxat bandi yangi
    savol bo'lib ko'rinadi va savol ikkiga bo'linadi.

    Shuning uchun uslub hujjatning o'zidan aniqlanadi: nuqtali
    boshlanish yetarlicha ko'p bo'lsa, faqat nuqta qabul qilinadi.
    """
    nuqta = qavs = 0
    for _, _, qatorlar in betlar:
        for _ustun, qator in qatorlar:
            soz = qator[0][4]
            if re.fullmatch(r"\d{1,3}\.", soz):
                nuqta += 1
            elif re.fullmatch(r"\d{1,3}\)", soz):
                qavs += 1
    if nuqta >= 10 and nuqta >= qavs * 0.5:
        return re.compile(r"^(\d{1,3})\.$")
    return SAVOL_BOSHI


def _variant_belgilari(qator) -> list:
    """Qatordagi A)–D) belgilarining o'rni va harfi."""
    belgilar = []
    for i, w in enumerate(qator):
        m = VARIANT_BELGISI.match(w[4]) or VARIANT_YOPISHGAN.match(w[4])
        if m:
            belgilar.append((i, m.group(1)))
    return belgilar


# Kolontituldagi ism-sharif: ketma-ket kelgan BOSH HARFLI so'zlar.
# Manbalarda bet ostida mualliflar ro'yxati turadi va u oxirgi
# variantning matniga yopishib keladi: «U-Di JASURBEK SALIMOV».
KOLONTITUL = re.compile(
    r"\s+((?:[A-ZOʻʼ‘’`]{3,}\s+){1,}[A-ZOʻʼ‘’`]{3,})\s*$")


# Telegram kanal nomi va yolg'iz «@» — manba reklamasi, savolga tegishli emas.
KANAL = re.compile(r"\s*@[\w.]*")


def _kolontitulsiz(matn: str) -> str:
    """Variant oxiridagi kolontitul ismlarini olib tashlaydi.

    Faqat UCH va undan uzun BOSH HARFLI so'zlar ketma-ketligi
    olinadi — «AQSH», «BMT» kabi qisqartmalar yakka holda qolsin.
    Kanal nomlari («@tarix_sintezi») qayerda bo'lsa ham olinadi —
    brendga o'tkazishda begona kanal nomi qolmasligi shart.
    """
    matn = KANAL.sub("", matn).strip()
    oldingi = None
    while oldingi != matn:
        oldingi = matn
        matn = KOLONTITUL.sub("", matn).strip()
    return matn


# ── moslik darvozasi ──────────────────────────────────────────────
#
# Parser savol matni bilan variantlarni NOTO'G'RI juftlashi mumkin:
# matn bir savoldan, variantlar boshqasidan. Bunday savol bankka
# tushsa KALITI XATO bo'ladi — yo'q savoldan yomonroq.
#
# Faqat joylashuvga qaraydigan darvoza yetmaydi. Sinovdagi haqiqiy
# nuqson (`6-sinf. TMS testi`, #6) joylashuv jihatidan mutlaqo toza
# edi: matn 459 da tugaydi, variantlar 462 da, bir ustunda, bir betda.
# Uni MAZMUN ushlaydi: savol «moslashtiring» deydi, variantlar esa
# oddiy ismlar (Brut, Antiox, Apama, Bess). Shuning uchun ikki qavat.

# Moslashtirish kodi: «1-b», «I-e», «1–a», «a-2»
MOS_KOD = re.compile(
    r"(?:\b(?:\d{1,2}|I{1,3}|IV|VI{0,3}|IX|X)\s*[-–—]\s*[a-zA-Z]\b"
    r"|\b[a-zA-Z]\s*[-–—]\s*\d{1,2}\b)")
# Ketma-ketlik kodi: «4,2,3,1», «2-4-1-3», «B,A,D,C»
KETMA_KET_KOD = re.compile(r"^\s*(?:[\dA-Za-z]{1,3}\s*[,;–\-]\s*){2,}[\dA-Za-z]{1,3}\s*\.?$")

MOSLASHTIR = re.compile(r"moslashtir|moslang|mos\s+keltir|juftlang|bog['‘’ʻ]?lang",
                        re.IGNORECASE)
KETMA_KET = re.compile(r"xronologik|ketma[-\s]?ketlig|tartib(?:da|ini)\s+(?:joylashtir|aniqlang)",
                       re.IGNORECASE)

RASMLI = re.compile(r"xarita|rasm|jadval|sxema|surat|diagramma|chizma",
                    re.IGNORECASE)

# Matn tugagan joy bilan birinchi variant orasidagi eng katta masofa
# (punkt). Oddiy savolda variantlar matndan darhol keyin turadi.
ENG_KATTA_ORALIQ = 140.0


def _joylashuv_nuqsoni(s: Savol) -> str:
    """Variantlar savol matni bilan BIR joydami."""
    if not s.variantlar or not s.matn_bet:
        return ""
    betlar = {v.bet for v in s.variantlar}
    if len(betlar) > 1:
        return "variantlar turli betda"
    ustunlar = {v.ustun for v in s.variantlar}
    if len(ustunlar) > 1:
        return "variantlar turli ustunda"
    birinchi = min(s.variantlar, key=lambda v: v.y0)
    # Savol matni bilan variantlar BIR bet va BIR ustunda bo'lishi shart.
    # Istisno: matn betning oxirida tugab, variantlar keyingi betning
    # boshida davom etsa — bu tabiiy bo'linish.
    if birinchi.bet != s.matn_bet:
        if not (birinchi.bet == s.matn_bet + 1 and birinchi.y0 < 150):
            return "matn va variantlar turli betda"
        return ""
    if birinchi.ustun != s.matn_ustun:
        # Chap ustun oxiridan o'ng ustun boshiga o'tish — tabiiy.
        if not (birinchi.ustun == s.matn_ustun + 1 and birinchi.y0 < 150):
            return "matn va variantlar turli ustunda"
        return ""
    if birinchi.y0 + 2 < s.matn_y - 40:
        return "variantlar matndan yuqorida"
    if birinchi.y0 - s.matn_y > ENG_KATTA_ORALIQ:
        # Oraliqda odatda RASM turadi: xarita, jadval yoki sxema.
        # Variantlar esa unga ishora qiladi («1,2», «2,5» — xaritadagi
        # raqamlar). Rasmsiz bunday savolni yechib bo'lmaydi, shuning
        # uchun matnli bankka kirmaydi — alohida rasmli guruhga.
        if RASMLI.search(s.matn):
            return "rasmli savol (xarita/jadval matnda yo'q)"
        return "matn va variantlar orasi juda uzoq"
    return ""


def _tur_nuqsoni(s: Savol) -> str:
    """Savol turi bilan variant shakli mos keladimi."""
    matnlar = [v.matn for v in s.variantlar]
    if MOSLASHTIR.search(s.matn):
        mos = sum(1 for m in matnlar if MOS_KOD.search(m))
        if mos < 3:
            return f"moslashtirish savoli, variantlar kod emas ({mos}/4)"
    elif KETMA_KET.search(s.matn):
        mos = sum(1 for m in matnlar if KETMA_KET_KOD.match(m))
        if mos < 3:
            return f"ketma-ketlik savoli, variantlar tartib emas ({mos}/4)"
    if any(not m.strip() for m in matnlar):
        return "bo'sh variant"
    return ""


def _yakunla(s: Savol) -> Savol:
    """Kalitni aniqlaydi va nuqsonini belgilaydi."""
    for v in s.variantlar:
        v.matn = _kolontitulsiz(v.matn)
    s.matn = _kolontitulsiz(s.matn)
    harflar = [v.harf for v in s.variantlar]
    if sorted(set(harflar)) != list(HARFLAR):
        s.nuqson = f"variantlar to'liq emas: {''.join(harflar) or '—'}"
        return s
    if len(harflar) != 4:
        s.nuqson = f"variant takrorlangan: {''.join(harflar)}"
        return s
    sariqlar = [v.harf for v in s.variantlar if v.sariq]
    if len(sariqlar) == 1:
        s.kalit = sariqlar[0]
    elif not sariqlar:
        s.nuqson = "sariq belgi yo'q"
    else:
        s.nuqson = f"bir nechta sariq: {''.join(sariqlar)}"
    if not s.matn.strip():
        s.nuqson = (s.nuqson + "; " if s.nuqson else "") + "savol matni bo'sh"
    if s.nuqson:
        return s

    # Kalit topildi — endi juftlash TO'G'RIMI. Kalit bor-u savol
    # boshqaniki bo'lsa, u kalitsiz savoldan xavfliroq.
    nuqson = _joylashuv_nuqsoni(s) or _tur_nuqsoni(s)
    if nuqson:
        s.nuqson = f"moslik: {nuqson}"
        s.kalit = ""
    return s


def ajrat(yol: Path) -> list:
    """PDF → savollar ro'yxati (nuqsonlilari ham, belgisi bilan)."""
    hj = fitz.open(yol)
    manba = str(yol.relative_to(ILDIZ)) if ILDIZ in yol.parents else yol.name
    natija = [_yakunla(s) for s in _hujjat_savollari(hj, manba)]
    hj.close()
    return natija


# ── hisobot ───────────────────────────────────────────────────────

def hisobot(savollar: list) -> dict:
    yaroqli = [s for s in savollar if not s.nuqson]
    nuqsonlar: dict[str, int] = {}
    for s in savollar:
        if s.nuqson:
            kalit = re.sub(r":.*", "", s.nuqson)
            nuqsonlar[kalit] = nuqsonlar.get(kalit, 0) + 1
    return {"jami": len(savollar), "yaroqli": len(yaroqli),
            "nuqson": nuqsonlar}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", nargs="?", help="bitta PDF")
    p.add_argument("--papka", help="papka ichidagi hamma PDF")
    p.add_argument("--json", help="natijani shu faylga yozish")
    a = p.parse_args()

    yollar = []
    if a.pdf:
        yollar = [Path(a.pdf)]
    elif a.papka:
        for y in sorted(Path(a.papka).rglob("*.pdf")):
            if any(d in str(y).lower() for d in DARSLIK_BELGISI):
                continue
            yollar.append(y)
    else:
        p.error("pdf yoki --papka kerak")

    hammasi = []
    for y in yollar:
        try:
            savollar = ajrat(y)
        except Exception as e:
            print(f"  ! {y.name}: {type(e).__name__}: {e}")
            continue
        h = hisobot(savollar)
        if not h["jami"]:
            continue
        print(f"{h['yaroqli']:4}/{h['jami']:<4} {y.name[:64]}")
        if h["nuqson"]:
            print(f"        nuqson: {h['nuqson']}")
        hammasi += savollar

    h = hisobot(hammasi)
    print(f"\nJAMI: {h['yaroqli']} yaroqli / {h['jami']} savol")
    print(f"Nuqsonlar: {h['nuqson']}")

    if a.json:
        chiq = [asdict(s) for s in hammasi]
        for s in chiq:
            s["variantlar"] = [{"harf": v["harf"], "matn": v["matn"],
                                "sariq": v["sariq"]} for v in s["variantlar"]]
        Path(a.json).write_text(
            json.dumps(chiq, ensure_ascii=False, indent=1), encoding="utf-8")
        print("Yozildi:", a.json)
    return 0


if __name__ == "__main__":
    sys.exit(main())
