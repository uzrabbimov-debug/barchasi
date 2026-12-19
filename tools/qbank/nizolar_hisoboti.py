# -*- coding: utf-8 -*-
"""Ekspert ko'rigini kutayotgan savollarni fayl bo'yicha hisobot qiladi.

NEGA: `needs_human` savollari to'rt XIL navbatga boradi va ular aralashib
ketsa hech biri bajarilmaydi:

    javob nizosi       -> fizik ekspert hal qiladi (kalit xatomi, agent xatomi)
    variant_buzuq      -> manba matnini qo'lda tiklash kerak
    chizma_kutilmoqda  -> TikZ kutubxonasi ishi
    usul_yoq           -> usul karantini ko'rigi (`usul_karantin.py`)

Javob nizolari alohida ko'rsatiladi, chunki ular MUALLIFGA qaytariladigan
ro'yxat: agentlar 60 dan ortiq manba xatosini (kalit xato, to'g'ri javob
variantlar orasida yo'q, birlik/daraja xatosi) hujjatlashtirgan.

    python tools/qbank/nizolar_hisoboti.py                 # ekranga
    python tools/qbank/nizolar_hisoboti.py --md fayl.md     # markdown
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

SABABLAR = ("javob nizosi", "variant_buzuq", "chizma_kutilmoqda", "usul_yoq")
# `qc_notes` ichidagi solishtiruv izohi: «agent=D manba=B» yoki
# «rangli kalit solishtiruvi: baza=B, manba=D».
_SOLISHTIRUV = re.compile(
    r"(?:agent|baza)\s*=\s*'?([A-F])'?[,;\s]+manba(?:\s*kaliti)?\s*=\s*'?([A-F])'?")


def _satrlar(conn: sqlite3.Connection) -> list[str]:
    out: list[str] = []

    out.append("## Umumiy taqsimot\n")
    out.append("| Navbat | Savol |")
    out.append("|---|---|")
    for s in SABABLAR:
        n = conn.execute(
            "SELECT COUNT(*) FROM question_bank_v2"
            " WHERE subject_id = 4 AND needs_human_reason LIKE ?",
            (f"%{s}%",)).fetchone()[0]
        out.append(f"| {s} | {n} |")
    jami = conn.execute(
        "SELECT COUNT(*) FROM question_bank_v2"
        " WHERE subject_id = 4 AND status = 'needs_human'").fetchone()[0]
    toza = conn.execute(
        "SELECT COUNT(*) FROM question_bank_v2"
        " WHERE subject_id = 4 AND status = 'qc_passed'").fetchone()[0]
    out.append(f"| **jami needs_human** | **{jami}** |")
    out.append(f"| qc_passed | {toza} |")

    out.append("\n## Javob nizolari — muallifga qaytariladigan ro'yxat\n")
    out.append("Mustaqil yechim manba kaliti bilan mos kelmadi. Qaysi tomon "
               "haq ekani HAL QILINMAGAN — ikkalasi ham xato bo'lishi mumkin.\n")
    out.append("| Manba | № | Baza | Kalit | Izoh |")
    out.append("|---|---|---|---|---|")
    rows = conn.execute(
        "SELECT source_book, source_number, answer_key, qc_notes"
        "  FROM question_bank_v2"
        " WHERE subject_id = 4 AND needs_human_reason LIKE '%javob nizosi%'"
        " ORDER BY source_book, CAST(source_number AS INTEGER)").fetchall()
    for r in rows:
        m = _SOLISHTIRUV.search(r["qc_notes"] or "")
        baza = (r["answer_key"] or "?").strip()
        kalit = m.group(2) if m else "?"
        izoh = "kalitsiz solishtiruv" if not m else ""
        kitob = (r["source_book"] or "?")[:44]
        out.append(f"| {kitob} | {r['source_number']} | {baza} | {kalit} "
                   f"| {izoh} |")

    out.append("\n## Fayl bo'yicha navbat\n")
    out.append("| Manba | jami | nizo | variant | chizma | usul |")
    out.append("|---|---|---|---|---|---|")
    fayllar = conn.execute(
        "SELECT source_book,"
        "       COUNT(*) AS jami,"
        "       SUM(needs_human_reason LIKE '%javob nizosi%') AS nizo,"
        "       SUM(needs_human_reason LIKE '%variant_buzuq%') AS variant,"
        "       SUM(needs_human_reason LIKE '%chizma%') AS chizma,"
        "       SUM(needs_human_reason LIKE '%usul_yoq%') AS usul"
        "  FROM question_bank_v2 WHERE subject_id = 4"
        " GROUP BY source_book"
        " HAVING nizo + variant + chizma + usul > 0"
        " ORDER BY nizo DESC, chizma DESC").fetchall()
    for f in fayllar:
        out.append(f"| {(f['source_book'] or '?')[:44]} | {f['jami']} "
                   f"| {f['nizo']} | {f['variant']} | {f['chizma']} "
                   f"| {f['usul']} |")
    return out


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--md", type=Path)
    a = p.parse_args(argv)
    conn = sqlite3.connect(BAZA)
    conn.row_factory = sqlite3.Row
    try:
        satrlar = _satrlar(conn)
    finally:
        conn.close()
    matn = "\n".join(satrlar)
    if a.md:
        a.md.write_text("# Fizika — ekspert navbati\n\n" + matn + "\n",
                        encoding="utf-8")
        print(f"Yozildi: {a.md}")
        print("\n".join(satrlar[:12]))
    else:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        print(matn)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
