# -*- coding: utf-8 -*-
"""DOCX korpusidan savol ajratishning to'liqligini tekshiradi.

NEGA: agentlar yo'qolgan savollarni bittalab kashf qilishdi — har biri
alohida xabar, alohida tekshiruv. Bu vosita butun korpusni bir marta
ko'rib chiqadi va ikki xil nuqsonni AJRATIB ko'rsatadi:

  TIRQISH   — raqam ketma-ketligida savol yo'q. Sababi odatda manba:
              muallif `23.` o'rniga `3.` yozgan (nol tushib qolgan) yoki
              `30.` o'rniga `27.` yozgan (orqaga sakrash). Ajratuvchi
              bunday raqamni qabul qilmaydi — ataylab, chunki savol
              matnidagi har qanday songa ishonish soxta savollar yasaydi.
              Yechim: `fizika_import.py` ning `"qolgan"` maydoni.

  VARIANTSIZ — savol topilgan, lekin to'rttadan kam variant bor.
              Odatda manbaning o'zida variant yetishmaydi yoki `A)`
              markeri umuman yozilmagan.

Ishlatish:
    python tools/qbank/ajratish_audit.py <papka> [<papka> ...]
    python tools/qbank/ajratish_audit.py --hammasi
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import docx_extract as D  # noqa: E402
import subject as S  # noqa: E402


def _fayllar(papka: Path) -> list[Path]:
    return [f for f in sorted(papka.rglob("*.docx"))
            if "KALIT" not in f.name.upper() and not f.name.startswith("~$")]


def tekshir(fayl: Path) -> dict:
    savollar = D.savollar(fayl)
    raqamlar = [q["raqam"] for q in savollar]
    natija = {"fayl": fayl, "soni": len(savollar), "tirqish": [],
              "takror": [], "variantsiz": [], "xato": None}
    if not raqamlar:
        natija["xato"] = "0 savol"
        return natija
    natija["tirqish"] = [x for x in range(1, max(raqamlar) + 1)
                         if x not in raqamlar]
    natija["takror"] = sorted({x for x in raqamlar if raqamlar.count(x) > 1})
    # Variantsiz OCHIQ savol normal holat — faqat variantlari BOR, ammo
    # to'rttaga yetmagan savol shubhali.
    natija["variantsiz"] = [q["raqam"] for q in savollar
                            if q["variantlar"] and len(q["variantlar"]) < 4]
    return natija


def hisobot(papkalar: list[Path]) -> int:
    jami = nuqsonli = 0
    satrlar = []
    for papka in papkalar:
        for fayl in _fayllar(papka):
            try:
                r = tekshir(fayl)
            except Exception as e:                # noqa: BLE001
                satrlar.append(f"  XATO  {fayl.name[:44]:<44} {type(e).__name__}: {e}")
                nuqsonli += 1
                continue
            jami += r["soni"]
            belgi = []
            if r["xato"]:
                belgi.append(r["xato"])
            if r["takror"]:
                belgi.append(f"TAKROR {r['takror']}")
            if r["tirqish"]:
                belgi.append(f"tirqish {r['tirqish']}")
            if r["variantsiz"]:
                belgi.append(f"variantsiz {r['variantsiz']}")
            if belgi:
                nuqsonli += 1
                satrlar.append(f"  {fayl.name[:44]:<44} {r['soni']:>3}  "
                               + "; ".join(belgi))
    print(f"JAMI: {jami} savol, nuqsonli fayl: {nuqsonli}")
    for s in satrlar:
        print(s)
    # TAKROR — jimgina buzilish, shuning uchun chiqish kodi bilan ajratiladi.
    return 1 if any("TAKROR" in s for s in satrlar) else 0


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == "--hammasi":
        papkalar = S.docx_manbalari(4)                # 4 = fizika
    else:
        papkalar = [Path(a) for a in argv]
    yoq = [p for p in papkalar if not p.is_dir()]
    if yoq:
        print("Papka topilmadi: " + ", ".join(str(p) for p in yoq))
        return 2
    return hisobot(papkalar)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
