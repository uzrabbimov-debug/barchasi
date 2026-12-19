# -*- coding: utf-8 -*-
"""12.10 yuklangan «Baza» savollaridagi matn qoldiqlarini tuzatish (13.10 skan, 53 savol).

Kim so'radi: 13.10 skanda topildi (variantga yopishgan «Izoh: Biologiya … kitobi, N bet», «11-SINF O‘ZBEKISTON TARIXI
DARSLIGIDAN … TO‘PLAMI» sarlavhalari, reklama / «Kanal nomi: …»). Productionda — faqat egasining «ha»si bilan.
Kirish: `data/baza/qoldiq_tuzatish.json` (tools/baza/qoldiq_tozala.py): source, eski_savol/eski_opts, savol/opts.
Faqat `question_text` va `options` yangilanadi (kalit, mavzu, statistikaga tegilmaydi). Hozirgi matn «eski» ga
aynan teng bo'lmasa — o'tkaziladi (kimdir allaqachon tahrirlagan). Kartalar (image_path) paket bilan almashadi.

    python migrations/baza_qoldiq_tuzat.py --baza data/ai_ustoz.db --quruq
    python migrations/baza_qoldiq_tuzat.py --baza data/ai_ustoz.db
    python migrations/baza_qoldiq_tuzat.py --baza data/ai_ustoz.db --orqaga
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path


def _zaxira(baza: Path, vaqt: str) -> Path:
    z = baza.with_name(f"{baza.stem}.qoldiq_{vaqt}.bak")
    with sqlite3.connect(baza) as a, sqlite3.connect(z) as b:
        a.backup(b)
    return z


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", required=True)
    p.add_argument("--fayl", default=str(Path(__file__).resolve().parents[1] / "data/baza/qoldiq_tuzatish.json"))
    p.add_argument("--quruq", action="store_true")
    p.add_argument("--orqaga", action="store_true")
    a = p.parse_args()
    baza = Path(a.baza)
    royxat = json.loads(Path(a.fayl).read_text(encoding="utf-8"))
    db = sqlite3.connect(baza)
    hisob, yoz = Counter(), []
    for r in royxat:
        assert r["source"].startswith("baza:"), r["source"]
        row = db.execute("select id, question_text, options from tests where source=?", (r["source"],)).fetchone()
        if row is None:
            hisob["o'tkazildi: bazada yo'q"] += 1
            continue
        tid, matn, opts = row
        eski = (r["eski_savol"], json.dumps(r["eski_opts"], ensure_ascii=False))
        yangi = (r["savol"], json.dumps(r["opts"], ensure_ascii=False))
        hozir, kerak = (yangi, eski) if a.orqaga else (eski, yangi)
        if (matn, opts) == kerak:
            hisob["o'tkazildi: allaqachon shunday"] += 1
            continue
        if (matn, json.dumps(json.loads(opts), ensure_ascii=False)) != hozir:
            hisob["o'tkazildi: matn kutilganidan farq qiladi"] += 1
            continue
        yoz.append((kerak[0], kerak[1], tid))
        hisob[f"{'qaytariladi' if a.orqaga else 'tuzatiladi'}: {r['fan']}"] += 1
    for k, v in sorted(hisob.items()):
        print(f"  {k:44} {v}")
    if a.quruq:
        print("(quruq rejim — hech narsa yozilmadi)")
        return 0
    if not yoz:
        print("yozildi: 0")
        return 0
    print("zaxira:", _zaxira(baza, datetime.now().strftime("%Y%m%d_%H%M%S")))
    with db:
        db.executemany("update tests set question_text=?, options=? where id=?", yoz)
    print("yozildi:", len(yoz))
    return 0


if __name__ == "__main__":
    sys.exit(main())
