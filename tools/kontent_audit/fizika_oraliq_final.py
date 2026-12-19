# -*- coding: utf-8 -*-
"""FIZIKA ORALIQ TESTLARI — ANIQ MANIFEST VA EKSPERT PAKETI (A, H bandlari).

Ikki fayl:

  INTERMEDIATE_TESTS_FINAL.csv   har haqiqiy oraliq test — bitta qator,
                                 hamma son ANIQ (taxmin yo'q)
  EXPERT_REVIEW_PACKAGE.csv      shu testlarning NOYOB savollari,
                                 `DECISION` ustuni BO'SH

HAQIQIY ORALIQ TEST nima. 132 hujjatdan faqat
`Bo'limlar bo'yicha Nazorat testlar/` ichidagilar bo'lim yakunidagi
nazorat testi — 📋 Oraliq test aynan shu. Qolganlari:
`30 talik` papkalari mavzu mashqi, `… KALITLARI.docx` javob kaliti
hujjati, `(tayyormas)` esa tugallanmagan manba. Ular bu faylga
kirmaydi va sababi bilan hisobotda ko'rsatiladi.

KANONIK MOSLIK. Test sarlavhasi INOVA taksonomiyasining BO'LIM yoki
MAVZU nomi bilan mexanik solishtiriladi. Nom aynan mos kelsa —
`SECTION_EXACT` / `TOPIC_EXACT`; faqat ichida bo'lsa va YAKKA
nomzod chiqsa — `*_STRONG`; aks holda `MAPPING_REVIEW`. «O'xshash
ko'rinadi» degan moslik YOZILMAYDI.

DARAJA. Manbada 1..5 darajasi YO'Q, shuning uchun L1..L5 ning
hammasi 0 va `daraja_holati = UNCLASSIFIED_NO_SOURCE`. Daraja
taxmin qilinmaydi.

JAVOB KALITI. Manbada kalit yo'q → `MISSING_KEY`. Kalit qo'yilmaydi.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sqlite3
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FIZIKA = 4
RAQAMLI_BOSH = re.compile(r"^[\d.]+\s*")
QUYRUQ = re.compile(r"\b(nazorat\s+testi|testi|test)\b", re.I)
NOHARF = re.compile(r"[^\w\s]", re.U)
QARORLAR = ("APPROVE", "FIX", "REJECT", "REVIEW_REQUIRED")


def normal(s: str) -> str:
    s = unicodedata.normalize("NFKD", (s or "").lower())
    s = s.replace("\u2018", "").replace("\u2019", "").replace("'", "")
    s = s.replace("\u02bb", "").replace("\u02bc", "").replace("`", "")
    s = NOHARF.sub(" ", s)
    return re.sub(r"\s+", " ", s).strip()


def sarlavha_tozala(s: str) -> str:
    return normal(QUYRUQ.sub(" ", RAQAMLI_BOSH.sub("", s)))


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--savollar",
                   default="data/rebuild/fizika_oraliq_savollar.jsonl")
    p.add_argument("--testlar",
                   default="audit/fizika/INTERMEDIATE_TESTS_FINAL.csv")
    p.add_argument("--paket", default="audit/fizika/EXPERT_REVIEW_PACKAGE.csv")
    a = p.parse_args(argv)

    savollar = [json.loads(l) for l in io.open(a.savollar, encoding="utf-8")]

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    mavzular = [dict(r) for r in c.execute(
        "select id, code, name_uz_lat, section_no, section from topics"
        " where subject_id=? and code like 'fzi/_%' escape '/'", (FIZIKA,))]
    bolimlar: dict[str, list[dict]] = defaultdict(list)
    for m in mavzular:
        bolimlar[normal(m["section"])].append(m)
    mavzu_nomi = {normal(m["name_uz_lat"]): m for m in mavzular}

    def moslash(sarlavha: str) -> tuple[str, str, str, str]:
        """(moslik_turi, topic_code, section, dalil)"""
        n = sarlavha_tozala(sarlavha)
        if n in mavzu_nomi:
            m = mavzu_nomi[n]
            return ("TOPIC_EXACT", m["code"], m["section"] or "",
                    f"sarlavha kanonik mavzu nomiga AYNAN mos: {m['code']}")
        if n in bolimlar:
            return ("SECTION_EXACT", "", bolimlar[n][0]["section"] or "",
                    f"sarlavha INOVA bo'limi nomiga AYNAN mos "
                    f"({len(bolimlar[n])} mavzu)")
        b_moslar = [b for b in bolimlar if b and (b in n or n in b)]
        if len(b_moslar) == 1:
            return ("SECTION_STRONG", "",
                    bolimlar[b_moslar[0]][0]["section"] or "",
                    f"bo'lim nomi bilan yakka qism-moslik: «{b_moslar[0]}»")
        t_moslar = [t for t in mavzu_nomi if t and (t in n or n in t)]
        if len(t_moslar) == 1:
            m = mavzu_nomi[t_moslar[0]]
            return ("TOPIC_STRONG", m["code"], m["section"] or "",
                    f"mavzu nomi bilan yakka qism-moslik: {m['code']}")
        return ("MAPPING_REVIEW", "", "",
                f"yakka nomzod chiqmadi (bo'lim: {len(b_moslar)}, "
                f"mavzu: {len(t_moslar)})")

    # ── testlar ──────────────────────────────────────────────────
    guruh = defaultdict(list)
    for s in savollar:
        guruh[s["test"]].append(s)

    # Savol ajratilmagan hujjat ham manifestda KO'RINADI: «29 test»
    # deb yozib, 30-hujjatni jimgina tashlab ketish mumkin emas.
    tomir = Path("E:/soxb/testyangiloyiha/mavzularboyicha/fizika/Ruziyev Akram"
                 " Fizika milliy sertifikat/Fizika testlar/Bo'limlar bo'yicha"
                 " Nazorat testlar")
    for yol in sorted(tomir.glob("*.docx")):
        if not yol.name.startswith("~$"):
            guruh.setdefault(yol.stem, [])

    qatorlar, moslik_sanoq = [], Counter()
    korilgan_izi: set[str] = set()
    paket = []
    for test in sorted(guruh):
        qs = guruh[test]
        if not qs:
            tur, kod, bolim, dalil = moslash(test)
            moslik_sanoq[tur] += 1
            qatorlar.append({
                "test": test,
                "fayl": str((tomir / (test + ".docx")).relative_to(
                    Path("E:/soxb/testyangiloyiha"))),
                "blok_soni": 0, "savol_instansiyasi": 0, "noyob_savol": 0,
                "dublikat": 0, "variantli_savol": 0, "variantsiz_savol": 0,
                "bosh_variantli_savol": 0, "chegara_shubhali": 0,
                "kalit_bor": 0, "kalit_yoq": 0, "rasm_kerak": 0,
                "rasm_butun": 0, "rasm_uzilgan": 0, "formulali_savol": 0,
                "L1": 0, "L2": 0, "L3": 0, "L4": 0, "L5": 0,
                "daraja_holati": "UNCLASSIFIED_NO_SOURCE",
                "kanonik_moslik": tur, "kanonik_topic_code": kod,
                "kanonik_bolim": bolim, "moslik_dalili": dalil,
                "bazaga_kirganmi": "YO'Q",
                "holat": "SOURCE_UNREADABLE_NO_NUMBERED_QUESTIONS",
            })
            continue
        izlar = [q["izi"] for q in qs]
        noyob = len(set(izlar))
        tur, kod, bolim, dalil = moslash(test)
        moslik_sanoq[tur] += 1
        rasm_kerak = sum(1 for q in qs if q["rasm_soni"] or q.get("rasm_yoq"))
        rasm_butun = sum(1 for q in qs if q["rasm_soni"] and not q.get("rasm_yoq"))
        qatorlar.append({
            "test": test,
            "fayl": qs[0]["fayl"],
            "blok_soni": len({q["blok"] for q in qs}),
            "savol_instansiyasi": len(qs),
            "noyob_savol": noyob,
            "dublikat": len(qs) - noyob,
            "variantli_savol": sum(1 for q in qs if q["variant_soni"] >= 2),
            "variantsiz_savol": sum(1 for q in qs if q["variant_soni"] < 2),
            "bosh_variantli_savol": sum(1 for q in qs if q["bosh_variant"]),
            "chegara_shubhali": sum(1 for q in qs if q["chegara_shubhali"]),
            "kalit_bor": sum(1 for q in qs if q["kalit_holati"] == "KEY_IN_DOC"),
            "kalit_yoq": sum(1 for q in qs if q["kalit_holati"] == "MISSING_KEY"),
            "rasm_kerak": rasm_kerak,
            "rasm_butun": rasm_butun,
            "rasm_uzilgan": sum(q.get("rasm_yoq", 0) for q in qs),
            "formulali_savol": sum(1 for q in qs if q["formula_bor"]),
            "L1": 0, "L2": 0, "L3": 0, "L4": 0, "L5": 0,
            "daraja_holati": "UNCLASSIFIED_NO_SOURCE",
            "kanonik_moslik": tur,
            "kanonik_topic_code": kod,
            "kanonik_bolim": bolim,
            "moslik_dalili": dalil,
            "bazaga_kirganmi": "YO'Q",
            "holat": ("READY_FOR_EXPERT" if noyob else "SOURCE_UNREADABLE"),
        })

        for q in qs:
            if q["izi"] in korilgan_izi:
                continue                    # paketga NOYOB savol kiradi
            korilgan_izi.add(q["izi"])
            paket.append({
                # ── manba ustunlari: O'ZGARTIRILMAYDI ──
                "paket_id": f"FZ-INT-{len(paket) + 1:04d}",
                "manba_fayl": q["fayl"],
                "manba_test": q["test"],
                "manba_blok": q["blok"],
                "manba_savol_raqami": q["raqam"],
                "savol_matni": q["stem"],
                "variant_A": q["variantlar"][0] if len(q["variantlar"]) > 0 else "",
                "variant_B": q["variantlar"][1] if len(q["variantlar"]) > 1 else "",
                "variant_C": q["variantlar"][2] if len(q["variantlar"]) > 2 else "",
                "variant_D": q["variantlar"][3] if len(q["variantlar"]) > 3 else "",
                "variant_E": q["variantlar"][4] if len(q["variantlar"]) > 4 else "",
                "variant_soni": q["variant_soni"],
                "rasm_bormi": "HA" if q["rasm_soni"] else "YO'Q",
                "formula_bormi": "HA" if q["formula_bor"] else "YO'Q",
                "javob_kaliti_manbada": "",
                "kalit_holati": q["kalit_holati"],
                "chegara_shubhali": q["chegara_shubhali"],
                "kanonik_moslik": tur,
                "kanonik_topic_code": kod,
                "kanonik_bolim": bolim,
                "mazmun_izi": q["izi"][:16],
                # ── ekspert ustunlari: FAQAT shu yerga yoziladi ──
                "DECISION": "",
                "TOGRI_JAVOB": "",
                "FORMULA_TUZATISHI": "",
                "BIRLIK_SI_TUZATISHI": "",
                "SON_JAVOB_TEKSHIRUVI": "",
                "RASM_GRAFIK_HOLATI": "",
                "MAVZU_TUZATISHI": "",
                "QIYINLIK_1_5": "",
                "MS_MOSLIGI": "",
                "TAKRORMI": "",
                "EKSPERT_IZOHI": "",
                "EKSPERT_ISMI": "",
                "KORIK_SANASI": "",
            })

    for yol, qat in ((a.testlar, qatorlar), (a.paket, paket)):
        y = Path(yol)
        y.parent.mkdir(parents=True, exist_ok=True)
        with open(y, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(qat[0]), delimiter=";",
                               lineterminator="\n")
            w.writeheader()
            w.writerows(qat)

    j = lambda k: sum(q[k] for q in qatorlar)                # noqa: E731
    print(f"HAQIQIY ORALIQ TEST      : {len(qatorlar)}")
    print(f"savol instansiyasi       : {j('savol_instansiyasi')}")
    print(f"NOYOB savol (paketda)    : {len(paket)}")
    print(f"dublikat (manbada)       : {j('savol_instansiyasi') - len(paket)}")
    print(f"variantli / variantsiz   : {j('variantli_savol')} / "
          f"{j('variantsiz_savol')}")
    print(f"bo'sh variantli          : {j('bosh_variantli_savol')}")
    print(f"chegara shubhali         : {j('chegara_shubhali')}")
    print(f"kalit bor / yo'q         : {j('kalit_bor')} / {j('kalit_yoq')}")
    print(f"rasm kerak / butun / uzilgan : {j('rasm_kerak')} / "
          f"{j('rasm_butun')} / {j('rasm_uzilgan')}")
    print(f"formulali savol          : {j('formulali_savol')}")
    print(f"L1..L5                   : 0 / 0 / 0 / 0 / 0 "
          f"(UNCLASSIFIED_NO_SOURCE)")
    print("\n-- kanonik moslik --")
    for k, v in moslik_sanoq.most_common():
        print(f"   {v:>4}  {k}")
    print(f"\nEkspert qarorlari: {', '.join(QARORLAR)} (DECISION bo'sh)")
    print(f"-> {a.testlar}\n-> {a.paket}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
