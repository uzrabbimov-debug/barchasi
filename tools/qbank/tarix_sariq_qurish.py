# -*- coding: utf-8 -*-
"""Sariq/ochiq nomzodlarni UZZEHN brendiga o'tkazib, import shakliga keltiradi.

Kirish:
    data/tarix_sariq/nomzod.json        — test (A–D), `tarix_sariq_ajrat.py`
    data/tarix_sariq/ochiq_nomzod.json  — ochiq javobli, `tarix_ochiq_ajrat.py`
Chiqish:
    data/tarix_sariq/brend.json         — import uchun tayyor yozuvlar
    data/tarix_sariq/brend_rad.json     — brend darvozasidan o'tmaganlar

BREND QOIDALARI QAYTA YOZILMAYDI — `tarix_5d_qa.brendla()` ishlatiladi
(`data/tarix_5d/HISOBOT_TARIX_5D.md` §1). Bu yerda faqat shu manbalarga
xos tuzoq tuzatiladi.

TUZOQ: «„» TUTUQ BELGISI SIFATIDA. Bu manbalar Word'dan chiqqan va
o'zbekcha tutuq o'rniga «„» (U+201E) va «‟» (U+201F) yozilgan:
«to„g„ri», «ma‟lumot». `brendla()` esa «„» ni ochuvchi qo'shtirnoq deb
«« » ga aylantiradi:

    'to„g„ri moslashtiring' → 'To«g«ri moslashtiring'   (buzilgan)
    'ma‟lumotlarni'         → 'Ma‟lumotlarni'           (tuzatilmagan)

Shuning uchun HARF ORASIDAGI «„ ‟ ‚» avval oddiy tutuqqa almashtiriladi;
qo'shtirnoq vazifasidagisi (so'z boshida/oxirida) tegilmaydi.

BREND DARVOZASI. Manbaga ishora qolgan savol (kanal nomi, «darslik»,
«N-bet», «manbaga ko'ra») rad etiladi — begona brend o'quvchiga
ko'rinmasin.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))

from tools.qbank.tarix_5d_qa import brendla  # noqa: E402

PAPKA = ILDIZ / "data" / "tarix_sariq"

# MANBAGA ISHORA. `tarix_5d_qa.QOLDIQ` dan olingan, bitta farq bilan:
# u yerda «karimov» — manba MUALLIFI edi va rad etilardi. Tarix
# savolida esa «Islom Karimov» — tarixiy shaxs; birinchi yig'ishda 4
# ta to'g'ri savol aynan shu sabab bilan noto'g'ri rad etilgan.
QOLDIQ = re.compile(
    r"darslik|qo.llanma|@\w{3,}|\d+\s*[-‑]\s*bet\b|manba\s*:"
    r"|manba(ga|dagi|ning)?\s+(ko.ra|ma.lumot|fakt)"
    r"|\byuklandi\b",                     # «… kanalidan yuklandi» bannerlari
    re.IGNORECASE)

# Savol ichida BOSHQA savolning raqami: «…aniqlang? 34. Quyidagi…».
# Parser ikki savolni qo'shib yuborgan — variantlar qaysinikiligi noma'lum.
ICHKI_SAVOL = re.compile(
    r"[?.!]\s+\d{1,2}\.\s+(?:Quyida|Qaysi|Kim|Nima|Qachon|Qayer|Tarixiy|"
    r"Berilgan|Mos|To.g.ri|Noto.g.ri|Xronologik|Jadval|Xarita)"
    # «36-savol:» — ochiq bo'limning boshqa yozuv uslubi
    r"|\b\d{1,2}\s*-\s*savol\b"
    # Javob savol matniga oqib tushgan: «… JAVOB: Genrix II»
    r"|\bjavob\s*:",
    re.IGNORECASE)

# Oddiy test savoli bu uzunlikdan oshmaydi. Sinovda bitta «savol» 36–45
# ochiq savollarni javoblari bilan birga YUTIB yuborgan edi (4000+
# belgi) va boshqa hech bir darvozadan o'tib ketgan. Uzunlik — oxirgi
# chiziq: sababini bilmasak ham, bunday matn bitta savol emas.
ENG_UZUN_SAVOL = 900

# Jadval yoki rasmga tayanadigan savol. Matnga ajratilganda jadval
# kataklari bir qatorga yassilanadi («… b d U-Di hukmro…») va savolni
# yechib bo'lmaydi. Xaritali savollar ajratish bosqichida allaqachon
# chiqariladi; bu yerda jadvallilar ushlanadi.
JADVALLI = re.compile(r"jadval\w*\s.{0,60}katak|katak\w*ga\s|quyidagi\s+jadval",
                      re.IGNORECASE)

# Harf orasidagi tutuq vazifasidagi past/teskari qo'shtirnoqlar
TUTUQ_QOSHTIRNOQ = re.compile(r"(?<=[^\W\d_])[„‟‚](?=[^\W\d_])")

# BUZUQ SHRIFT KODLASHI. Manbalarning bir qismi kirill shriftli Word
# hujjatdan chiqqan va belgilar boshqa kod nuqtalariga tushib qolgan.
# Naqsh barqaror (336 savolda tekshirilgan):
#
#     ―Harbiy kommunizm‖   → «Harbiy kommunizm»
#     O‗zbekiston          → O'zbekiston  (keyin brendla → O‘zbekiston)
#
# Faqat ‗ ning o'zi 416 marta uchradi — tuzatilmasa o'quvchi har
# ikkinchi savolda «O‗zbekiston» ko'rardi.
BUZUQ_KOD = {
    "―": "«",   # ― HORIZONTAL BAR       → ochuvchi qo'shtirnoq
    "‖": "»",   # ‖ DOUBLE VERTICAL LINE → yopuvchi qo'shtirnoq
    "‗": "'",   # ‗ DOUBLE LOW LINE      → tutuq
}


def tutuqni_tuzat(s: str) -> str:
    """Buzuq kodlash va «to„g„ri» → to'g'ri — `brendla()` dan OLDIN."""
    s = s or ""
    for eski, yangi in BUZUQ_KOD.items():
        s = s.replace(eski, yangi)
    return TUTUQ_QOSHTIRNOQ.sub("'", s)


def brend(s: str) -> str:
    return brendla(tutuqni_tuzat(s))


def _qoldiq(*matnlar: str) -> str:
    """Manbaga ishora qolganmi — qolgan bo'lsa topilgan bo'lak."""
    for m in matnlar:
        t = QOLDIQ.search(m or "")
        if t:
            return t.group(0)
    return ""


def test_yozuvi(q: dict) -> dict:
    variantlar = [brend(v["matn"]) for v in sorted(q["variantlar"],
                                                    key=lambda v: v["harf"])]
    return {
        "turi": "mcq",
        "savol": brend(q["matn"]),
        "variantlar": variantlar,
        "kalit": "ABCD".index(q["kalit"]),
        "javob": None,
        "manba": q["manba"],
        "bet": q["bet"],
        "nomer": q["nomer"],
    }


def ochiq_yozuvi(q: dict) -> dict:
    # Kirish va qism-savol bitta savol matni: kirish kontekst, savol so'roq.
    savol = brend(q["kirish"])
    if savol:
        savol += "\n"
    savol += brend(q["savol"])
    return {
        "turi": "ochiq",
        "savol": savol,
        "variantlar": [],
        "kalit": None,
        "javob": brend(q["javob"]),
        "manba": q["manba"],
        "bet": q["bet"],
        "nomer": q["nomer"],
        "qism": q["qism"],
    }


def main() -> int:
    testlar = json.loads((PAPKA / "nomzod.json").read_text(encoding="utf-8"))
    ochiqlar = json.loads((PAPKA / "ochiq_nomzod.json").read_text(encoding="utf-8"))

    tayyor, rad = [], []
    for yozuv in [test_yozuvi(q) for q in testlar] + [ochiq_yozuvi(q) for q in ochiqlar]:
        topildi = _qoldiq(yozuv["savol"], *(yozuv["variantlar"]), yozuv["javob"] or "")
        if topildi:
            yozuv["rad_sababi"] = f"manbaga ishora qolgan: «{topildi}»"
            rad.append(yozuv)
            continue
        if ICHKI_SAVOL.search(yozuv["savol"]):
            yozuv["rad_sababi"] = "savol ichida boshqa savol (qo'shilib ketgan)"
            rad.append(yozuv)
            continue
        if JADVALLI.search(yozuv["savol"]):
            yozuv["rad_sababi"] = "jadvalli savol (jadval matnda buzilgan)"
            rad.append(yozuv)
            continue
        if len(yozuv["savol"]) > ENG_UZUN_SAVOL:
            yozuv["rad_sababi"] = f"savol juda uzun ({len(yozuv['savol'])} belgi)"
            rad.append(yozuv)
            continue
        if yozuv["turi"] == "ochiq" and not yozuv["javob"]:
            yozuv["rad_sababi"] = "javob bo'sh"
            rad.append(yozuv)
            continue
        tayyor.append(yozuv)

    (PAPKA / "brend.json").write_text(
        json.dumps(tayyor, ensure_ascii=False, indent=1), encoding="utf-8")
    (PAPKA / "brend_rad.json").write_text(
        json.dumps(rad, ensure_ascii=False, indent=1), encoding="utf-8")

    mcq = sum(1 for y in tayyor if y["turi"] == "mcq")
    print(f"Tayyor: {len(tayyor)}  (test {mcq} · ochiq {len(tayyor) - mcq})")
    print(f"Rad:    {len(rad)}")
    sabablar: dict = {}
    for y in rad:
        k = re.sub(r"«.*»", "«…»", y["rad_sababi"])
        sabablar[k] = sabablar.get(k, 0) + 1
    for k, n in sabablar.items():
        print(f"   {n:4}  {k}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
