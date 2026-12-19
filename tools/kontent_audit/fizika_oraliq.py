# -*- coding: utf-8 -*-
"""FIZIKA ORALIQ (NAZORAT) TESTLARI MANIFESTI (17–19-band).

Diskda ikki xil to'plam bor:

  BO'LIM NAZORAT TESTI   `Bo'limlar bo'yicha Nazorat testlar/` —
                         bo'lim yakunidagi test (📋 Oraliq test uchun
                         eng mos manba)
  MAVZU TESTI            `Mavzular bo'yicha testlar/*30 talik*/` —
                         mavzu bo'yicha 30 talik to'plamlar

MUALLIF MASALASI. Papka nomi «Ruziyev Akram …» deb ataladi, LEKIN
hujjatlarning ichida ham, `docProps/core.xml` metama'lumotida ham bu
ism YO'Q (`dc:creator` = «us er», `Company` = «SPecialiST RePack»).
Tarixdagi xato aynan shu edi — fayl nomi yoki papka nomiga qarab
muallif yozib qo'yish. Shuning uchun bu yerda muallif ustuni
`ATRIBUTSIYA_YO'Q` bo'lib qoladi va dalil sifatida faqat papka yo'li
ko'rsatiladi. Mock README dan farqli: u yerda muallif hujjatning
O'ZIDA yozilgan.

IMPORT HOLATI. Bazadagi fizika savollarining manba prefikslari faqat
`inova:` va `bank:`. Ya'ni bu to'plamlarning birortasi ham bazaga
kirmagan. Bu MISSING_CONTENT emas — `SOURCE_EXISTS_NOT_IMPORTED`.
"""
from __future__ import annotations

import argparse
import csv
import re
import sqlite3
import sys
import zipfile
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FIZIKA = 4
TEG = re.compile(r"<[^>]+>")
BOSHLIQ = re.compile(r"\s+")
# «1. …» dan «60. …» gacha savol raqami.
SAVOL_RAQAMI = re.compile(r"(?<![\d.,])(\d{1,2})\s*\.\s+(?=[A-Za-z\u2018\u2019\u00c0-\u02af])")
VARIANT = re.compile(r"\b[ABCD]\s*\)")
MUALLIF = re.compile(r"Ruziyev|Akram", re.I)


def docx_matn(yol: Path) -> tuple[str, str]:
    """(hujjat matni, docProps xom matni) — hech narsa yozilmaydi."""
    try:
        z = zipfile.ZipFile(yol)
    except Exception:                                      # noqa: BLE001
        return "", ""
    with z:
        try:
            xml = z.read("word/document.xml").decode("utf-8", "ignore")
        except KeyError:
            return "", ""
        props = ""
        for nom in ("docProps/core.xml", "docProps/app.xml"):
            try:
                props += z.read(nom).decode("utf-8", "ignore")
            except KeyError:
                pass
    return BOSHLIQ.sub(" ", TEG.sub(" ", xml)), props


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--ildiz", default="E:/soxb/testyangiloyiha")
    p.add_argument("--csv", default="audit/fizika/INTERMEDIATE_TESTS_MANIFEST.csv")
    a = p.parse_args(argv)

    ildiz = Path(a.ildiz)
    tomir = ildiz / ("mavzularboyicha/fizika/Ruziyev Akram Fizika milliy "
                     "sertifikat/Fizika testlar")

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    prefikslar = {(r[0] or "").split(":")[0] for r in c.execute(
        "select distinct t.source from tests t join topics tp"
        " on tp.id=t.topic_id where tp.subject_id=?", (FIZIKA,))}

    qatorlar, holat = [], Counter()
    for yol in sorted(tomir.rglob("*.docx")):
        if yol.name.startswith("~$"):
            continue
        matn, props = docx_matn(yol)
        raqamlar = [int(m.group(1)) for m in SAVOL_RAQAMI.finditer(matn)]
        variantlar = len(VARIANT.findall(matn))
        # Savol soni: raqamlash ketma-ketligining eng kattasi bilan
        # variant bloklari sonini solishtiramiz — ikkisi ham TAXMIN,
        # shuning uchun ikkalasi ham yoziladi.
        taxmin_raqam = max(raqamlar) if raqamlar else 0
        taxmin_variant = variantlar // 4
        nazorat = "Nazorat testlar" in str(yol)
        tayyormas = "tayyormas" in str(yol).lower()
        muallif_matnda = bool(MUALLIF.search(matn) or MUALLIF.search(props))

        # «… KALITLARI.docx» — savollar emas, javob kaliti hujjati.
        kalit_hujjati = "KALIT" in yol.stem.upper()
        h = ("ANSWER_KEY_DOCUMENT" if kalit_hujjati else
             "SOURCE_INCOMPLETE" if tayyormas else
             "SOURCE_EXISTS_NOT_IMPORTED" if taxmin_variant else
             "SOURCE_UNREADABLE")
        holat[h] += 1
        qatorlar.append({
            "fayl": str(yol.relative_to(ildiz)),
            "tur": "BOLIM_NAZORAT_TESTI" if nazorat else "MAVZU_TESTI",
            "guruh": yol.parent.name,
            "sarlavha": yol.stem,
            "savol_taxmini_raqamlash": taxmin_raqam,
            "savol_taxmini_variant": taxmin_variant,
            "javob_kaliti_hujjatda": "HA" if kalit_hujjati else "",
            "muallif": "",
            "muallif_dalili": ("HUJJAT ICHIDA" if muallif_matnda else
                               "ATRIBUTSIYA_YO'Q — faqat papka nomi: "
                               "«Ruziyev Akram Fizika milliy sertifikat»"),
            "bazaga_kirganmi": "YO'Q",
            "import_dalili": "bazadagi fizika manba prefikslari: "
                             + ", ".join(sorted(prefikslar)),
            "holat": h,
            "bayt": yol.stat().st_size,
        })

    y = Path(a.csv)
    y.parent.mkdir(parents=True, exist_ok=True)
    with open(y, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)

    tur = Counter(q["tur"] for q in qatorlar)
    print(f"hujjat jami          : {len(qatorlar)}")
    for k, v in tur.most_common():
        print(f"   {v:>4}  {k}")
    print(f"savol taxmini (jami) : "
          f"{sum(q['savol_taxmini_variant'] for q in qatorlar)}")
    print("-- holat --")
    for k, v in holat.most_common():
        print(f"   {v:>4}  {k}")
    print(f"muallifi hujjatda yozilgan: "
          f"{sum(1 for q in qatorlar if q['muallif_dalili'] == 'HUJJAT ICHIDA')}")
    print(f"\n-> {y}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
