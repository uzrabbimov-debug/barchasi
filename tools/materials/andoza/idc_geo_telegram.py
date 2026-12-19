# -*- coding: utf-8 -*-
"""IDC "Geometriya" boblarining KITOB KO'CHIRMASI PDF'ini Telegram uchun yig'adi.

Nega aynan ko'chirma. Bir qism-mavzuda ikki xil PDF bor va ular bir xil
emas:

  * `IDC-NN-bob_kochirma.pdf` — kitobning ASL ko'chirmasi: masalalar
    kitobdagi tartibda, chizmalar qayta chizilgan, oxirida kitobning
    JAVOBLAR kaliti. Kitobda nima bo'lsa — shu, ortiqchasi yo'q.
  * `NN-qism_*.pdf` — savol bankidan yig'ilgan qo'llanma. U shu qism
    mavzuning BARCHA manbalaridan misol oladi, shuning uchun ba'zi
    qismlarda 200 dan ortiq misol to'planib qolgan — kitobda bo'lmagan
    misollar ham ichida.

Guruhga kitobning o'zi yuboriladi, shuning uchun standart holatda faqat
ko'chirma olinadi. Bank qo'llanmasi kerak bo'lsa `--bank-ham` bilan.

Manba — `fanlar/matematika/` eksporti, aynan uning MANIFEST fayllari:
har PDF qaysi qism-mavzuga tegishli ekani (`qism_id`) o'sha yerda
yozilgan, papka nomida esa yo'q.

Fayl nomida qaysi KITOB, nechanchi BOB, bobning NOMI va u qaysi
qism-mavzuga tegishli ekani to'liq yozilgan. Shunda PDF papkasidan
ajralib qolsa ham -- telegramda yuborilgani, yuklab olingani --
qayerdan kelgani nomining o'zidan o'qiladi.

    telegram_uchun/idc-geometriya/
        IDC-geometriya_01-bob_Burchaklar-va-masofalar_qism-153.pdf
        IDC-geometriya_02-bob_Parallel-togri-chiziqlarda_qism-154.pdf
        ...
        ROYXAT.md

    python tools/materials/andoza/idc_geo_telegram.py
    python tools/materials/andoza/idc_geo_telegram.py --papka D:/yuborish
    python tools/materials/andoza/idc_geo_telegram.py --bank-ham
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from idc_boblar import BOBLAR  # noqa: E402

FAN = ILDIZ / "fanlar" / "matematika"
STANDART_CHIQISH = ILDIZ / "telegram_uchun" / "idc-geometriya"

# Fayl nomidagi bob raqami: "IDC-07-bob_kochirma.pdf" -> 7
KOCHIRMA = re.compile(r"IDC-(\d+)-bob")


def manifest(bolim: str) -> list[dict]:
    yol = FAN / bolim / "MANIFEST.json"
    return json.loads(yol.read_text(encoding="utf-8"))["fayllar"]


def hujjatlarni_yigish() -> tuple[dict[int, Path], dict[int, Path]]:
    """(bob -> kitob ko'chirmasi), (qism_id -> bank qo'llanmasi)."""
    kochirma: dict[int, Path] = {}
    bank: dict[int, Path] = {}

    for f in manifest("qollanma"):
        if f.get("tur") != "pdf" or f.get("qism_id") is None:
            continue
        yol = FAN / "qollanma" / f["yol"]
        nomi = Path(f["yol"]).name
        mos = KOCHIRMA.search(nomi)
        if mos:
            kochirma[int(mos.group(1))] = yol
        elif "-yangi" not in nomi:
            bank.setdefault(f["qism_id"], yol)

    return kochirma, bank


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--papka", type=Path, default=STANDART_CHIQISH,
                    help="nusxa saqlanadigan papka")
    ap.add_argument("--bank-ham", action="store_true",
                    help="savol bankidan yig'ilgan qo'llanmani ham olish "
                         "(kitobda yo'q misollar ham ichida bo'ladi)")
    args = ap.parse_args()

    kochirma, bank = hujjatlarni_yigish()
    args.papka.mkdir(parents=True, exist_ok=True)

    qatorlar: list[dict] = []
    nusxa = 0
    for raqam in sorted(BOBLAR):
        b = BOBLAR[raqam]
        asos = args.papka / b.fayl_asosi()
        olingan: list[str] = []

        manba = kochirma.get(raqam)
        if manba is not None and manba.exists():
            shutil.copyfile(manba, Path(f"{asos}.pdf"))
            olingan.append("kitob")
            nusxa += 1

        if args.bank_ham:
            manba = bank.get(b.subtopic)
            if manba is not None and manba.exists():
                shutil.copyfile(
                    manba,
                    args.papka
                    / (b.fayl_asosi("_bank-qollanma") + ".pdf"))
                olingan.append("bank")
                nusxa += 1

        qatorlar.append({
            "raqam": raqam,
            "nom": b.nom,
            "bet": f"{b.bet_bosh}-{b.bet_oxir}",
            "savol": b.savol,
            "fayl": asos.name + ".pdf",
            "olingan": olingan,
        })

    yoz_royxat(args.papka, qatorlar, args.bank_ham)

    yoq = [q["raqam"] for q in qatorlar if "kitob" not in q["olingan"]]
    print(f"Papka: {args.papka}")
    print(f"Bob: {len(qatorlar)} | nusxa olingan PDF: {nusxa}")
    if yoq:
        print(f"Ko'chirmasi hali tayyor emas ({len(yoq)} bob): "
              + ", ".join(str(r) for r in yoq))
    return 0


def yoz_royxat(papka: Path, qatorlar: list[dict], bank_ham: bool) -> None:
    """Guruhga yuborilganda hamrohlik qiladigan ro'yxat."""
    tayyor = [q for q in qatorlar if "kitob" in q["olingan"]]
    yoq = [q for q in qatorlar if "kitob" not in q["olingan"]]

    s = ["# IDC «Geometriya» — bob PDF'lari", "",
         f"Yig'ildi: {datetime.now():%Y-%m-%d %H:%M}",
         "Manba: `fanlar/matematika/qollanma/` (kitobning asl ko'chirmasi)",
         "",
         f"Kitobda {len(qatorlar)} bob, "
         f"{sum(q['savol'] for q in qatorlar)} masala. "
         f"Tayyor: **{len(tayyor)} bob**, "
         f"{sum(q['savol'] for q in tayyor)} masala.",
         "",
         "Har PDF — kitobning shu bobi aynan o'zi: masalalar kitobdagi "
         "tartibda, oxirida kitobning javob kaliti. Qo'shimcha misol yo'q.",
         "",
         "| Bob | Mavzu | Kitob beti | Masala | Holat | Fayl |",
         "|--:|---|---|--:|---|---|"]
    for q in qatorlar:
        holat = "✅ tayyor" if "kitob" in q["olingan"] else "— tayyorlanmagan"
        if bank_ham and "bank" in q["olingan"]:
            holat += " (+ bank qo'llanmasi)"
        fayl = f"`{q['fayl']}`" if "kitob" in q["olingan"] else "—"
        s.append(f"| {q['raqam']:02d} | {q['nom']} | {q['bet']}-bet | "
                 f"{q['savol']} | {holat} | {fayl} |")

    if yoq:
        s += ["",
              f"Tayyorlanmagan {len(yoq)} bob "
              f"({sum(q['savol'] for q in yoq)} masala): "
              + ", ".join(f"{q['raqam']:02d}" for q in yoq) + ".",
              "Ular kitobning "
              f"{yoq[0]['bet'].split('-')[0]}-betidan boshlanadi."]
    s.append("")
    (papka / "ROYXAT.md").write_text("\n".join(s), encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
