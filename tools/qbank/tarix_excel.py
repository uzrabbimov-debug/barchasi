# -*- coding: utf-8 -*-
"""Tarix uchun «Mavzular va savol turlari» Excel faylini yasaydi.

Namuna — `Tarix_Milliy_Sertifikat_Mavzular_savol_turlari.xlsx`
(foydalanuvchi ko'rsatmasi 2026-08-27). Ustunlar AYNAN o'sha:

    Mavzular       : ID | Bo'lim | Mavzu | Qism mavzu
    Savol turlari  : T/r | ID | Bo'lim | Mavzu | Qism mavzu |
                     Usul nomi (savol turi) | Kanonik shablon |
                     Namunaviy ishlangan misol | Qiyinlik | Chastota

UCH DARAJA — darslik tuzilmasidan:

    Bo'lim      = sinf va kurs          «7-sinf. O'zbekiston tarixi»
    Mavzu       = darslik bobi          «Eng qadimgi tuzumdan sivilizatsiya sari»
    Qism mavzu  = darslik darsi         «Qadimgi tarix ildizlari»

TARTIB (foydalanuvchi talabi):

    6-sinf umumiy tarix
    7-sinf O'zbekiston -> 7-sinf Jahon
    8-sinf O'zbekiston -> 8-sinf Jahon
    ... 11-sinfgacha

Fayl nomi bo'yicha saralash BUZUQ tartib berardi (10, 10, 11, 6, 7 …),
chunki matn tartibida «10» «6» dan oldin keladi. Shu sababli sinf
raqami SON sifatida ajratiladi.

BO'LIM SARLAVHASINI DARSDAN AJRATISH. Mundarijada bob sarlavhasining
bet raqami YO'Q (`kitob_beti = 0`), darsda esa bor. Ilgari «bosh
harfli bo'lsa bob» qoidasi ishlatilgandi va u 6-sinfda ishlamasdi:
u yerda boblar bosh harf bilan emas, oddiy yoziladi
(«Qadimgi Sharq va O'rta Osiyo»).

    python tools/qbank/tarix_excel.py --skelet
    python tools/qbank/tarix_excel.py
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ILDIZ = Path(__file__).resolve().parents[2]
MUNDARIJA = ILDIZ / "data" / "tarix_mundarija.json"
MAZMUN = ILDIZ / "data" / "tarix_excel_mazmun.json"
CHIQISH = ILDIZ / "Tarix_Milliy_Sertifikat_Mavzular_savol_turlari_DARSLIK.xlsx"

SARLAVHA_FON = PatternFill("solid", fgColor="1F4E79")
SARLAVHA_SHRIFT = Font(color="FFFFFF", bold=True, size=11)

# Fayl nomi -> (sinf, kurs). Kurs tartibi: O'zbekiston tarixi oldin,
# keyin Jahon tarixi — foydalanuvchi ko'rsatgan tartib.
KITOB = {
    "6-sinf Qadimgi dunyo tarixi. Yangi darslik kitob.pdf":
        (6, 0, "6-sinf. Qadimgi dunyo tarixi"),
    "7-sinf O'zbekiston tarix - 2022.pdf":
        (7, 1, "7-sinf. O'zbekiston tarixi"),
    "7-sinf Jahon tarixi - 2022.pdf":
        (7, 2, "7-sinf. Jahon tarixi"),
    "8 uzb 2023 @Tarixchi_Usmonov.pdf":
        (8, 1, "8-sinf. O'zbekiston tarixi"),
    "8-Jahon tarixi - 2024           [To'xtayev_Alpomish].pdf":
        (8, 2, "8-sinf. Jahon tarixi"),
    "9-Oʼzbekiston tarixi 2024  [Toʼxtayev_Alpomish].pdf":
        (9, 1, "9-sinf. O'zbekiston tarixi"),
    "9-sinf jahon tarixi 2024.pdf":
        (9, 2, "9-sinf. Jahon tarixi"),
    "10-Oʼzbekiston tarixi 2022  [Toʼxtayev_Alpomish].pdf":
        (10, 1, "10-sinf. O'zbekiston tarixi"),
    "10-Jahon tarixi 2022  [Toʼxtayev_Alpomish].pdf":
        (10, 2, "10-sinf. Jahon tarixi"),
    "11-sinf 11-Sinf O‘zbekiston tarixi.pdf":
        (11, 1, "11-sinf. O'zbekiston tarixi"),
    "11-sinf 11-Sinf Jahon tarixi.pdf":
        (11, 2, "11-sinf. Jahon tarixi"),
    # Yangi nashrdagi 11-sinf kitoblari SKAN — mundarijasi matn sifatida
    # yo'q va ular 0 dars beradi. Eski nashr ularning o'rnini bosadi.
    "11-SINF O'ZBEKISTON TARIXI.pdf": (11, 1, "11-sinf. O'zbekiston tarixi"),
    "11-sinf Jahon tarixi.pdf": (11, 2, "11-sinf. Jahon tarixi"),
}

KIRISH = re.compile(r"^(kirish|so[’'`‘]zboshi|mundarija)$", re.IGNORECASE)


def _yukla(yol: Path, sukut):
    return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else sukut


def darslar() -> list[dict]:
    """Barcha darslar — sinf tartibida, bobi bilan birga."""
    mund = _yukla(MUNDARIJA, [])
    natija: list[dict] = []
    for r in mund:
        kitob = r["kitob"]
        if kitob not in KITOB:
            print("!! KITOB jadvalida yo'q:", kitob[:52])
            continue
        sinf, kurs, bolim = KITOB[kitob]
        xs = r.get("darslar", [])
        # Bob sarlavhasini darsdan ajratish qoidasi KITOBGA BOG'LIQ.
        #
        # Ko'p kitobda bob sarlavhasining bet raqami yo'q, darsda esa
        # bor — eng ishonchli belgi shu. Lekin uch kitobda (8-sinf
        # O'zbekiston, 9-sinf O'zbekiston, 9-sinf Jahon) mundarijada
        # bet raqami UMUMAN yozilmagan. U yerda «bet yo'q -> bob»
        # qoidasi HAMMA yozuvni bob deb belgilab, kitobni butunlay
        # bo'sh qoldirardi (2026-08-27 da shu regressiya bo'ldi).
        # Bunday kitoblarda `tur` maydoniga tayaniladi — u bosh harfli
        # yozuvni bob deb ajratadi va o'sha uchtasida to'g'ri ishlaydi.
        betlar_bor = any(x.get("kitob_beti") for x in xs)
        joriy_bob = ""
        for x in xs:
            nom = x["nom"].strip()
            bet = x.get("kitob_beti", 0)
            bobmi = (not bet) if betlar_bor else (x.get("tur") == "bolim")
            if bobmi or x.get("tur") == "bolim":
                joriy_bob = nom
                continue
            if KIRISH.match(nom):
                continue
            natija.append({
                "sinf": sinf, "kurs": kurs, "bolim": bolim,
                "mavzu": joriy_bob or bolim,
                "qism_mavzu": nom,
                "dars_raqami": x.get("dars", ""),
                "kitob": kitob, "kitob_beti": bet,
                "tartib": len(natija),
            })
    # Betsiz kitoblarda `kitob_beti` 0 — saralash tartibni buzardi.
    # Shuning uchun mundarijadagi TARTIB raqami zaxira kalit bo'ladi.
    natija.sort(key=lambda d: (d["sinf"], d["kurs"],
                               d["kitob_beti"] or d["tartib"]))
    for i, d in enumerate(natija, start=1):
        d["id"] = i
    return natija


def _varaq(wb, nom: str, ustunlar: list[tuple[str, int]]):
    ws = wb.create_sheet(nom)
    ws.append([u for u, _ in ustunlar])
    for i, (_, kenglik) in enumerate(ustunlar, start=1):
        ws.column_dimensions[get_column_letter(i)].width = kenglik
        h = ws.cell(row=1, column=i)
        h.fill = SARLAVHA_FON
        h.font = SARLAVHA_SHRIFT
        h.alignment = Alignment(vertical="center", wrap_text=True)
    ws.freeze_panes = "A2"
    return ws


def yoz(mazmun: list[dict], ds: list[dict]) -> Path:
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    ws = _varaq(wb, "Mavzular", [
        ("ID", 6), ("Bo'lim", 30), ("Mavzu", 44), ("Qism mavzu", 62),
        ("Manba kitob beti", 16)])
    for d in ds:
        ws.append([d["id"], d["bolim"], d["mavzu"], d["qism_mavzu"],
                   d["kitob_beti"]])

    ws2 = _varaq(wb, "Savol turlari", [
        ("T/r", 6), ("ID", 6), ("Bo'lim", 26), ("Mavzu", 36),
        ("Qism mavzu", 46), ("Usul nomi (savol turi)", 46),
        ("Kanonik shablon", 50), ("Namunaviy ishlangan misol", 74),
        ("Qiyinlik", 12), ("Chastota", 12), ("Manba", 24)])
    for i, m in enumerate(mazmun, start=1):
        ws2.append([i, m.get("id", ""), m.get("bolim", ""), m.get("mavzu", ""),
                    m.get("qism_mavzu", ""), m.get("usul", ""),
                    m.get("shablon", ""), m.get("namuna", ""),
                    m.get("qiyinlik", ""), m.get("chastota", ""),
                    m.get("manba", "")])

    ws3 = _varaq(wb, "Qamrov (statistika)", [
        ("Bo'lim", 30), ("Mavzular", 12), ("Qism mavzular", 14),
        ("Savol turlari", 14), ("O'rtacha tur/qism mavzu", 22)])
    tur_soni = collections.Counter(m.get("bolim", "") for m in mazmun)
    korilgan: list[str] = []
    for d in ds:
        if d["bolim"] not in korilgan:
            korilgan.append(d["bolim"])
    for bolim in korilgan:
        qism = [d for d in ds if d["bolim"] == bolim]
        mavzular = len({d["mavzu"] for d in qism})
        t = tur_soni.get(bolim, 0)
        ws3.append([bolim, mavzular, len(qism), t,
                    round(t / len(qism), 1) if qism else 0])
    ws3.append(["JAMI", len({(d["bolim"], d["mavzu"]) for d in ds}),
                len(ds), len(mazmun),
                round(len(mazmun) / max(len(ds), 1), 1)])

    wb.save(CHIQISH)
    return CHIQISH


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--skelet", action="store_true")
    a = p.parse_args(argv)

    ds = darslar()
    print("Qism mavzu (dars): %d" % len(ds))
    for bolim in dict.fromkeys(d["bolim"] for d in ds):
        qism = [d for d in ds if d["bolim"] == bolim]
        print("   %-32s %3d dars, %2d bob"
              % (bolim, len(qism), len({d["mavzu"] for d in qism})))
    if a.skelet:
        return 0

    mazmun = _yukla(MAZMUN, [])
    print("Tayyorlangan savol turlari: %d" % len(mazmun))
    print("Yozildi:", yoz(mazmun, ds))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
