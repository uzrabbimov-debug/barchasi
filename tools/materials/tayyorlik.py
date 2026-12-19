# -*- coding: utf-8 -*-
"""Fan bo'yicha tayyorlik jadvalini bazadan yangilaydi.

Jadval qo'lda yozilsa darhol eskiradi -- shuning uchun u har safar
bazadan qayta hisoblanadi. Ko'rsatkichlar:

  usul      -- qism mavzudagi usul turlari soni;
  kam       -- kamida 2 ta yaroqli savoli yo'q usullar soni;
  muallif   -- shu qism mavzu uchun qo'lda yozilgan misollar
               (`dedup_key` prefiksi bo'yicha);
  nazariya  -- `materials/qoidalar/topic-<id>-qism-<n>.tex` bormi;
  hujjat    -- yaratilgan PDF bormi.

Ishlatish:
    venv/Scripts/python.exe tools/materials/tayyorlik.py [--fan fizika]
"""
from __future__ import annotations

import argparse
import io
import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"


def _pdf_bor(fan_papka: Path, mavzu_no: int, qism_no: int) -> bool:
    for p in fan_papka.glob("%02d-mavzu_*" % mavzu_no):
        for q in p.glob("%02d-qism_*" % qism_no):
            if any(f for f in q.glob("*.pdf")
                   if "yechim" not in f.name):
                return True
    return False


def jadval(fan: str = "fizika") -> str:
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    fan_papka = ILDIZ / "oquv_materiallari" / fan
    qoidalar = ILDIZ / "materials" / "qoidalar"

    qator = ["# Fizika - qism mavzular tayyorligi", "",
             "Bu fayl `tools/materials/tayyorlik.py` bilan bazadan",
             "qayta hisoblanadi -- qo'lda tahrirlanmaydi.", ""]
    jami_usul = jami_kam = jami_qism = tayyor_qism = 0

    for t in db.execute(
            "SELECT id, \"order\" AS o, name_uz_lat AS nom FROM topics "
            "WHERE subject_id=(SELECT id FROM subjects WHERE code=?) "
            "ORDER BY \"order\"", (("physics" if fan == "fizika"
                                    else fan),)):
        qator.append("## %d. %s" % (t["o"], t["nom"]))
        qator.append("")
        qator.append("| qism | nom | usul | kam | muallif | nazariya "
                     "| hujjat |")
        qator.append("|---|---|---|---|---|---|---|")
        for s in db.execute(
                "SELECT id, \"order\" AS o, name FROM subtopics "
                "WHERE topic_id=? ORDER BY \"order\"", (t["id"],)):
            usul = db.execute(
                "SELECT COUNT(*) c FROM method_types WHERE subtopic_id=?",
                (s["id"],)).fetchone()["c"]
            kam = db.execute("""SELECT COUNT(*) c FROM (
                SELECT m.id FROM method_types m
                LEFT JOIN question_bank_v2 q
                  ON q.method_type_id=m.id AND q.status='qc_passed'
                WHERE m.subtopic_id=? GROUP BY m.id
                HAVING COUNT(q.id)<2)""", (s["id"],)).fetchone()["c"]
            mua = db.execute(
                "SELECT COUNT(*) c FROM question_bank_v2 "
                "WHERE dedup_key LIKE ?",
                ("fz%d-q%d-%%" % (t["id"], s["o"]),)).fetchone()["c"]
            naz = (qoidalar / ("topic-%d-qism-%d.tex"
                               % (t["id"], s["o"]))).exists()
            pdf = _pdf_bor(fan_papka, t["o"], s["o"])
            jami_usul += usul
            jami_kam += kam
            jami_qism += 1
            if kam == 0 and pdf:
                tayyor_qism += 1
            qator.append("| %d | %s | %d | %d | %d | %s | %s |"
                         % (s["o"], s["name"][:44], usul, kam, mua,
                            "ha" if naz else "-",
                            "ha" if pdf else "-"))
        qator.append("")

    db.close()
    qator.insert(4, "**Jami:** %d qism mavzu, %d usul turi, "
                    "%d usulda 2 tadan savol yo'q. "
                    "To'liq tayyor qism mavzular: %d/%d."
                    % (jami_qism, jami_usul, jami_kam,
                       tayyor_qism, jami_qism))
    qator.insert(5, "")
    return "\n".join(qator) + "\n"


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fan", default="fizika")
    a = p.parse_args()
    yol = ILDIZ / "oquv_materiallari" / a.fan / "TAYYORLIK.md"
    yol.parent.mkdir(parents=True, exist_ok=True)
    with io.open(yol, "w", encoding="utf-8") as f:
        f.write(jadval(a.fan))
    print("yozildi:", yol.relative_to(ILDIZ))


if __name__ == "__main__":
    main()
