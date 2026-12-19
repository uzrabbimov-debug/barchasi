"""Tarix: qism mavzu bo'yicha test qamrovi hisoboti.

Bot testni qism mavzuga IKKI QADAM orqali bog'laydi
(`bot/services/oquv/adaptiv.py:361-379`):

    tests.method_type_id -> method_types.subtopic_id

`tests` da `subtopic_id` ustuni yo'q. Shu sababli `method_type_id` bo'sh
test hech qaysi qism mavzu filtriga tushmaydi — o'quvchi uni qism orqali
ko'rmaydi. Hisobot aynan shuni ko'rsatadi.

    python tools/qbank/tarix_test_qamrov.py            # umumiy
    python tools/qbank/tarix_test_qamrov.py --nazariya # faqat nazariyasi borlari
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
FAN = 5  # tarix

sys.path.insert(0, str(ILDIZ))
from bot.services.kontent.nazariya_pdf import qism_fayli  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--nazariya", action="store_true",
                   help="faqat nazariya PDFi bor qism mavzular")
    a = p.parse_args()

    c = sqlite3.connect(BAZA)
    qismlar = list(c.execute("""
        SELECT s.id, t.id, t.name_uz_lat, s.name
          FROM subtopics s JOIN topics t ON t.id = s.topic_id
         WHERE t.subject_id = ?
      ORDER BY t.id, s."order", s.id""", (FAN,)))

    sanoq = dict(c.execute("""
        SELECT mt.subtopic_id, COUNT(*)
          FROM tests te JOIN method_types mt ON mt.id = te.method_type_id
          JOIN topics t ON t.id = te.topic_id
         WHERE t.subject_id = ?
      GROUP BY mt.subtopic_id""", (FAN,)))

    bank = dict(c.execute("""
        SELECT subtopic_id, COUNT(*) FROM question_bank_v2
         WHERE subject_id = ? AND subtopic_id IS NOT NULL
      GROUP BY subtopic_id""", (FAN,)))

    (yetim,) = c.execute("""
        SELECT COUNT(*) FROM tests te JOIN topics t ON t.id = te.topic_id
         WHERE t.subject_id = ? AND te.method_type_id IS NULL""",
                         (FAN,)).fetchone()
    (usulsiz,) = c.execute("""
        SELECT COUNT(*) FROM question_bank_v2
         WHERE subject_id = ? AND method_type_id IS NULL""",
                          (FAN,)).fetchone()

    oxirgi, bosh, nazariyali, nazariya_testli = None, 0, 0, 0
    for sid, tid, tnom, snom in qismlar:
        nz = qism_fayli(sid) is not None
        if a.nazariya and not nz:
            continue
        n = sanoq.get(sid, 0)
        b = bank.get(sid, 0)
        if n == 0:
            bosh += 1
        if nz:
            nazariyali += 1
            if n:
                nazariya_testli += 1
        if tid != oxirgi:
            print(f"\n{tnom}")
            oxirgi = tid
        belgi = "📖" if nz else "  "
        holat = "—" if n == 0 else str(n)
        qosh = f"   (bank: {b})" if b and b != n else ""
        print(f"  {belgi} {sid:>4}  {snom[:60]:<62} test {holat:>3}{qosh}")

    print(f"\nQism mavzu: {len(qismlar)}   testsiz: {bosh}")
    print(f"Nazariyasi bor: {nazariyali}, shundan testi ham bor: "
          f"{nazariya_testli}")
    print(f"method_type_id bo'sh: tests {yetim} ta, bank {usulsiz} ta "
          "(qism mavzu filtriga tushmaydi)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
