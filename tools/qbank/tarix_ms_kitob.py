# -*- coding: utf-8 -*-
"""«Milliy Sertifikat namunasidagi testlar (kitob)» -> variant bo'yicha partiya.

Nega alohida o'quvchi. Kitobda 15 ta variant bor va javoblari oxirida
(160-161-betlar) JADVAL ko'rinishida turadi: ustunlar — variantlar
(I..XI), qatorlar — savol raqami. Umumiy ajratuvchi bu jadvalni kalit
sifatida ko'rmaydi, shuning uchun 452 ta to'liq savolning birortasi ham
kalitsiz qolgan edi (o'lchandi 06.09.2026).

Har variant o'z bet oralig'ida va savollari 1 dan qayta raqamlanadi —
shu sababli savol raqami + bet oralig'i kalitni aniq beradi.

Variant nomlari SINFNI bildiradi (I — 6-sinf, II — 7-sinf O'zbekiston
tarixi, ...). Mavzuga bog'lash uchun bu yetarli emas, shuning uchun bu
modul bazaga YOZMAYDI — u varaqa yasash uchun partiya beradi.

    python tools/qbank/tarix_ms_kitob.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import tarix_import as TI                                   # noqa: E402

ILDIZ = Path(__file__).resolve().parents[2]
FAYL = (ILDIZ / "mavzularboyicha" / "tarix" / "Milliy sertifikat testlari"
        / "Milliy Sertifikat namunasidagi testlar (kitob).pdf")

# Mundarijadan (2-bet). Oxirgi bet — keyingi variantning boshidan bitta
# oldingisi; XI va IV variantlarniki javoblar bo'limigacha.
BOLIM1 = [
    ("I",    "6-sinf",                        4,  13),
    ("II",   "7-sinf O'zbekiston tarixi",     14,  24),
    ("III",  "7-sinf Jahon tarixi",           25,  35),
    ("IV",   "8-sinf umumiy",                 36,  45),
    ("V",    "6-8-sinflar umumiy",            46,  56),
    ("VI",   "9-sinf umumiy",                 57,  67),
    ("VII",  "10-sinf umumiy",                68,  77),
    ("VIII", "10-sinf O'zbekiston tarixi",    78,  87),
    ("IX",   "11-sinf O'zbekiston tarixi",    88,  97),
    ("X",    "11-sinf Jahon tarixi",          98, 107),
    ("XI",   "11-sinf umumiy",               108, 118),
]
BOLIM2 = [
    ("I",   "aralash", 119, 128),
    ("II",  "aralash", 129, 138),
    ("III", "aralash", 139, 149),
    ("IV",  "aralash", 150, 159),
]
KALIT_BETI = {1: 160, 2: 161}

HARF = re.compile(r"^[A-F]$")


def _kalit_jadvali(matn: str, ustunlar: int) -> dict[int, list[str]]:
    """{savol raqami: [variant1 harfi, variant2, ...]}."""
    bolaklar = [x for x in matn.split() if x]
    natija: dict[int, list[str]] = {}
    i = 0
    while i < len(bolaklar):
        b = bolaklar[i]
        if b.isdigit() and 1 <= int(b) <= 45:
            harflar = []
            j = i + 1
            while j < len(bolaklar) and len(harflar) < ustunlar:
                if not HARF.match(bolaklar[j]):
                    break
                harflar.append(bolaklar[j])
                j += 1
            if len(harflar) == ustunlar:
                natija[int(b)] = harflar
                i = j
                continue
        i += 1
    return natija


def oqi(fayl: Path = FAYL) -> list[dict]:
    import fitz                                             # noqa: PLC0415

    hujjat = fitz.open(fayl)
    kalitlar = {}
    for bolim, (variantlar, bet) in enumerate(
            [(BOLIM1, KALIT_BETI[1]), (BOLIM2, KALIT_BETI[2])], 1):
        jadval = _kalit_jadvali(hujjat[bet - 1].get_text(), len(variantlar))
        kalitlar[bolim] = jadval
    hujjat.close()

    xom = TI.savollar_betlardan(fayl)
    natija = []
    for bolim, variantlar in ((1, BOLIM1), (2, BOLIM2)):
        for ustun, (rim, sinf, bosh, oxir) in enumerate(variantlar):
            savollar = []
            for s in xom:
                bet = s.get("bet") or s.get("source_page")
                if bet is None or not bosh <= bet <= oxir:
                    continue
                raqam = s.get("raqam") or s.get("source_number")
                if not str(raqam).isdigit():
                    continue
                v = {h: TI.defis_birlashtir(x)
                     for h, x in (s.get("variantlar") or {}).items()}
                kalit = ""
                qator = kalitlar[bolim].get(int(raqam))
                if qator and ustun < len(qator):
                    kalit = qator[ustun]
                savollar.append({
                    "raqam": int(raqam),
                    "matn": TI.defis_birlashtir(s.get("matn") or ""),
                    "stem_text": TI.defis_birlashtir(s.get("matn") or ""),
                    "variantlar": v,
                    "answer_key": kalit if kalit in v else "",
                    "toliq": len(v) >= 4,
                })
            natija.append({"bolim": bolim, "variant": rim, "sinf": sinf,
                           "bet": bosh, "oxiri": oxir, "savollar": savollar})
    return natija


def main() -> int:
    jami = kalitli = 0
    for b in oqi():
        k = len([s for s in b["savollar"] if s["answer_key"] and s["toliq"]])
        jami += len(b["savollar"])
        kalitli += k
        print("%d-bo'lim %-5s %-30s %3d-%3d bet  %2d savol, %2d kalit"
              % (b["bolim"], b["variant"], b["sinf"], b["bet"], b["oxiri"],
                 len(b["savollar"]), k))
    print("\nJami %d savol, %d kaliti bor" % (jami, kalitli))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
