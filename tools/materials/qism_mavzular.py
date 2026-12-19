# -*- coding: utf-8 -*-
"""Excel dan qism-mavzular ro'yxatini o'qiydi va JSON ga chiqaradi.

Bitta manba: `fanlar/fizika/mavzular/...xlsx` (`Mavzular` varag'i).
Agentlar savolni tasniflashda aynan shu ro'yxatdan tanlaydi --
o'ylab topilgan mavzu nomi darvozadan o'tmaydi.

Qism-mavzu ID si: mavzu raqami (2 xona) + tartib (2 xona).
Masalan `0104` -- 1-mavzuning 4-qism mavzusi.

    python tools/materials/qism_mavzular.py            # ro'yxat
    python tools/materials/qism_mavzular.py --json     # JSON fayl
    python tools/materials/qism_mavzular.py 1 2 5      # tanlangan mavzular
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

import openpyxl

ILDIZ = Path(__file__).resolve().parents[2]
EXCEL = (ILDIZ / "fanlar" / "fizika" / "mavzular" /
         "Fizika_Milliy_Sertifikat_Mavzular (misol turlari 1692).xlsx")
JSON_YOL = ILDIZ / "fanlar" / "fizika" / "mavzular" / "qism_mavzular.json"


def slug(matn: str) -> str:
    matn = matn.replace("'", "").replace("'", "").replace("`", "")
    matn = unicodedata.normalize("NFKD", matn)
    matn = "".join(c for c in matn if not unicodedata.combining(c))
    matn = re.sub(r"[^0-9A-Za-z]+", "-", matn).strip("-").lower()
    return re.sub(r"-{2,}", "-", matn)[:58]


def royxat() -> list[dict]:
    """[{id, mavzu, mavzu_nomi, bolim, nom, papka}, ...]"""
    w = openpyxl.load_workbook(EXCEL, read_only=True, data_only=True)
    natija, tartib, oldingi = [], 0, None
    for _, bolim, mavzu, qism in w["Mavzular"].iter_rows(min_row=2,
                                                         values_only=True):
        if not mavzu or not qism:
            continue
        m = re.match(r"\s*(\d+)\.\s*(.+)", str(mavzu))
        if not m:
            continue
        raqam = int(m.group(1))
        tartib = tartib + 1 if raqam == oldingi else 1
        oldingi = raqam
        natija.append({
            "id": f"{raqam:02d}{tartib:02d}",
            "mavzu": raqam,
            "mavzu_nomi": m.group(2).strip(),
            "bolim": str(bolim).strip(),
            "nom": str(qism).strip(),
            "papka": f"{raqam:02d}{tartib:02d}-{slug(str(qism).strip())}",
        })
    return natija


def main() -> int:
    qq = royxat()
    tanlov = {int(a) for a in sys.argv[1:] if a.isdigit()}
    if "--json" in sys.argv:
        JSON_YOL.write_text(json.dumps(qq, ensure_ascii=False, indent=1),
                            encoding="utf-8")
        print(f"{len(qq)} qism-mavzu -> {JSON_YOL.relative_to(ILDIZ)}")
        return 0
    oldingi = None
    for q in qq:
        if tanlov and q["mavzu"] not in tanlov:
            continue
        if q["mavzu"] != oldingi:
            oldingi = q["mavzu"]
            print(f"\n{q['mavzu']}. {q['mavzu_nomi']}   [{q['bolim']}]")
        print(f"  {q['id']}  {q['nom']}")
    print(f"\njami: {len(qq)} qism-mavzu")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
