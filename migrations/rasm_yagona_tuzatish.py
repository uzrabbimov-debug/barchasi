# -*- coding: utf-8 -*-
"""Bir rasmni bo'lishib olgan savollarni ajratadi — har biriga o'z rasmi.

Nuqson (2026-08-22, `rasm_yagona` darvozasi bilan topildi): fizikada
96 ta rasm 192 ta savol tomonidan bo'lishilgan. Sababi rasm nomining
`<pdf-nomi>_p<bet>_<raqam>` shaklida yasalishi — turli papkadagi bir
nomli manba fayllari bir xil nom beradi va ikkinchi savol birinchisining
rasmini ustiga yozadi.

Nega bu jiddiy. Savolning `qc_visual='pass'` belgisi "render qilingan
rasm manba beti bilan solishtirildi" degan ma'noni bildiradi. Rasm
boshqa savolniki bo'lsa, bu belgi hech narsani tasdiqlamaydi — savol
tekshirilgan ko'rinadi, aslida esa yo'q.

Tuzatish: bo'lishilgan rasmga tegishli HAR bir savol bazadagi o'z
LaTeX'idan qaytadan render qilinadi va nomiga `_id<id>` qo'shiladi.
Bitta savolni eski nomda qoldirib qo'ymaymiz — qaysi biri "asl" ekanini
bilishning yo'li yo'q, ikkalasi ham qayta render qilinadi.

    python migrations/rasm_yagona_tuzatish.py           # ko'rsatadi
    python migrations/rasm_yagona_tuzatish.py --yoz     # tuzatadi

Bu skript savol MATNIGA tegmaydi — faqat rasm fayli va `image_path`.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import subject  # noqa: E402
from render import render_question  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"


def bolishilganlar(db: sqlite3.Connection) -> list[sqlite3.Row]:
    return db.execute(
        """SELECT q.id, q.latex_body, q.image_path, q.subject_id,
                  t.subject_id AS mavzu_fani
             FROM question_bank_v2 q JOIN topics t ON t.id = q.topic_id
            WHERE q.image_path IN (
                    SELECT image_path FROM question_bank_v2
                     WHERE image_path IS NOT NULL AND image_path <> ''
                     GROUP BY image_path HAVING COUNT(*) > 1)
            ORDER BY q.image_path, q.id""").fetchall()


def yangi_yol(eski: str, savol_id: int) -> Path:
    """`.../nom.jpg` -> `.../nom_id<id>.jpg` (papka o'zgarmaydi)."""
    p = Path(eski)
    return p.with_name("%s_id%d%s" % (p.stem, savol_id, p.suffix))


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    qatorlar = bolishilganlar(db)

    rasmlar = {r["image_path"] for r in qatorlar}
    print("Bo'lishilgan rasm: %d ta, ta'sirlangan savol: %d ta"
          % (len(rasmlar), len(qatorlar)))
    fanlar: dict[int, int] = {}
    for r in qatorlar:
        fanlar[r["mavzu_fani"]] = fanlar.get(r["mavzu_fani"], 0) + 1
    print("Fan bo'yicha:", fanlar)

    if not qatorlar:
        return 0
    if not a.yoz:
        for r in qatorlar[:6]:
            print("  id=%s  %s  ->  %s"
                  % (r["id"], Path(r["image_path"]).name,
                     yangi_yol(r["image_path"], r["id"]).name))
        print("QURUQ YURISH — yozish uchun: --yoz")
        return 0

    tuzatildi = xato = 0
    for r in qatorlar:
        fan_id = r["subject_id"] or r["mavzu_fani"]
        try:
            nisbiy = yangi_yol(r["image_path"], r["id"])
            absolyut = ILDIZ / nisbiy
            absolyut.parent.mkdir(parents=True, exist_ok=True)
            info = render_question(r["latex_body"], absolyut,
                                   subject_code=subject.fan(fan_id).code)
            db.execute(
                """UPDATE question_bank_v2
                      SET image_path = ?, image_width = ?, image_height = ?
                    WHERE id = ?""",
                (nisbiy.as_posix(), info.get("width"), info.get("height"), r["id"]))
            db.commit()
            tuzatildi += 1
            if tuzatildi % 20 == 0:
                print("  ... %d/%d" % (tuzatildi, len(qatorlar)))
        except Exception as e:
            xato += 1
            print("  XATO id=%s: %s" % (r["id"], e))

    qolgan = db.execute(
        """SELECT COUNT(*) FROM (SELECT image_path FROM question_bank_v2
             WHERE image_path IS NOT NULL AND image_path <> ''
             GROUP BY image_path HAVING COUNT(*) > 1)""").fetchone()[0]
    print("\nTuzatildi: %d, xato: %d, qolgan bo'lishilgan rasm: %d"
          % (tuzatildi, xato, qolgan))
    db.close()
    return 1 if (xato or qolgan) else 0


if __name__ == "__main__":
    sys.exit(main())
