# -*- coding: utf-8 -*-
"""Innova to'plamining BARCHA bo'limlari uchun qo'llanma teradi.

Har bo'lim `qollanma.py` ning alohida jarayonida teriladi: bittasi
yiqilsa qolganlari to'xtamasin va sabab aniq yozilib qolsin.

`topic_id` Innova rejimida faqat FAN papkasini belgilaydi (sarlavha va
papka nomi `--innova` dan olinadi), lekin baribir mazmunan to'g'risi
tanlanadi: Excel kodining birinchi ikki raqami = `topics."order"`.

    venv/Scripts/python.exe tools/materials/innova_hammasi.py
    venv/Scripts/python.exe tools/materials/innova_hammasi.py --dan 25 --gacha 29
    venv/Scripts/python.exe tools/materials/innova_hammasi.py --royxat
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from innova_mundarija import MOSLIK, mundarija  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
PYTHON = ILDIZ / "venv" / "Scripts" / "python.exe"
QOLLANMA = ILDIZ / "tools" / "materials" / "qollanma.py"
HISOBOT = ILDIZ / "oquv_materiallari" / "fizika" / "innova" / "_holat.json"
FAN = 4


def mavzu_id(db, kod: str) -> int | None:
    """Excel kodining birinchi ikki raqami -> fizika mavzusi."""
    r = db.execute('SELECT id FROM topics WHERE "order"=? AND subject_id=?',
                   (int(kod[:2]), FAN)).fetchone()
    return r[0] if r else None


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--dan", type=int, default=0)
    p.add_argument("--gacha", type=int, default=10 ** 6)
    p.add_argument("--bolimlar", default=None,
                   help="vergul bilan ajratilgan bo'lim raqamlari -- "
                        "faqat shular teriladi")
    p.add_argument("--royxat", action="store_true",
                   help="nima terilishini ko'rsatadi, termaydi")
    p.add_argument("--faqat-tex", action="store_true", dest="faqat_tex")
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    nomlar = {r[0]: r[1] for r in mundarija() if r[0]}
    tanlangan = ({int(x) for x in a.bolimlar.replace(" ", "").split(",") if x}
                 if a.bolimlar else None)
    ish = []
    for n in sorted(MOSLIK):
        if tanlangan is not None:
            if n not in tanlangan:
                continue
        elif not a.dan <= n <= a.gacha:
            continue
        kod = MOSLIK[n]
        if not kod:
            # Excel qism-mavzusiga bog'lanmagan bo'lim -- `qollanma.py`
            # ham uni tera olmaydi, shuning uchun ro'yxatga olinmaydi.
            print("  %3d  Excel kodi yo'q -- o'tkazib yuborildi" % n)
            continue
        birinchi = kod if isinstance(kod, str) else kod[0]
        tid = mavzu_id(db, birinchi)
        if tid is None:
            print("  %3d  MAVZU TOPILMADI (kod %s)" % (n, birinchi))
            continue
        ish.append((n, tid, nomlar.get(n, "?")))

    print("terilishi kerak: %d bo'lim" % len(ish))
    if a.royxat:
        for n, tid, nom in ish:
            print("  %3d  topic %-4d %s" % (n, tid, nom[:62]))
        return 0

    HISOBOT.parent.mkdir(parents=True, exist_ok=True)
    holat, boshlandi = [], time.time()
    for i, (n, tid, nom) in enumerate(ish, 1):
        buyruq = [str(PYTHON), str(QOLLANMA), str(tid),
                  "--innova", str(n), "--variant", "5"]
        if a.faqat_tex:
            buyruq.append("--faqat-tex")
        t0 = time.time()
        r = subprocess.run(buyruq, cwd=ILDIZ, capture_output=True,
                           text=True, errors="replace")
        chiq = (r.stdout or "") + (r.stderr or "")
        yozuv = {
            "bolim": n, "topic": tid, "nom": nom,
            "kod": r.returncode,
            "soniya": round(time.time() - t0, 1),
            "qoplam": next((s.strip() for s in chiq.splitlines()
                            if "misol turi" in s), ""),
            "nuqson": [s.strip() for s in chiq.splitlines()
                       if " · " in s and s.strip()[:1].isdigit()],
            "latex_xato": [s.strip() for s in chiq.splitlines()
                           if "XATO" in s],
        }
        holat.append(yozuv)
        belgi = "ok " if r.returncode == 0 else "YIQ"
        otgan = time.time() - boshlandi
        qolgan = otgan / i * (len(ish) - i)
        print("[%3d/%3d] %s %3d  %-46s %5.1fs  qolgan ~%.0f daq"
              % (i, len(ish), belgi, n, nom[:46], yozuv["soniya"],
                 qolgan / 60))
        for x in yozuv["nuqson"][:4]:
            print("           nuqson: %s" % x[:92])
        for x in yozuv["latex_xato"][:2]:
            print("           %s" % x[:92])
        HISOBOT.write_text(json.dumps(holat, ensure_ascii=False, indent=1),
                           encoding="utf-8")

    yiqilgan = [h for h in holat if h["kod"] != 0]
    print("\n%d bo'limdan %d tasi terildi, %d yiqildi"
          % (len(holat), len(holat) - len(yiqilgan), len(yiqilgan)))
    for h in yiqilgan:
        print("  %3d  %s" % (h["bolim"], h["nom"][:60]))
    print("holat:", HISOBOT.relative_to(ILDIZ))
    return 1 if yiqilgan else 0


if __name__ == "__main__":
    raise SystemExit(main())
