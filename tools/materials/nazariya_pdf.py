# -*- coding: utf-8 -*-
"""Har qism mavzu uchun nazariya + masalalar qo'llanmasini yasaydi.

    venv/Scripts/python.exe tools/materials/nazariya_pdf.py --qism 175
    venv/Scripts/python.exe tools/materials/nazariya_pdf.py --hammasi

Hujjat `qollanma.py` bilan yasaladi — ya'ni IDC boblari uchun yasalgan
qo'llanmalar bilan bir xil ko'rinishda:

    1. Boshida qism mavzu nazariyasi (qoidalar bloki)
    2. Har misol turi sarlavhasi bilan ajratilgan masalalar
    3. Har masala yonida yechish uchun bo'sh joy

Masalalar shu qism mavzuga tegishli BARCHA yaroqli savollardan olinadi;
afzal manba — shu qismda eng ko'p masalasi bor IDC kitobi.

Natija ikkita PDF:

    fanlar/<fan>/nazariya/<bo'lim>/<mavzu>/<qism>/NAZARIYA.pdf
    fanlar/<fan>/yechimlar/<bo'lim>/<mavzu>/<qism>/YECHIM.pdf

Asl fayllar `oquv_materiallari/` da qoladi (qollanma.py qayerga yozsa).
"""
from __future__ import annotations

import argparse
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))

from scripts.fanlar_testlar_eksport import slug            # noqa: E402
from tools.materials import qollanma as Q                  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BAZA = ILDIZ / "data" / "ai_ustoz.db"
PYTHON = ILDIZ / "venv" / "Scripts" / "python.exe"
FAN_PAPKA = {1: "matematika", 4: "fizika", 5: "tarix"}


def qismlar(c: sqlite3.Connection, tanlov: int | None) -> list[dict]:
    shart = "and s.id = ?" if tanlov else ""
    arg = (tanlov,) if tanlov else ()
    q = [dict(r) for r in c.execute(
        'select s.id, s.name, s."order", s.topic_id, t.name_uz_lat mavzu,'
        " t.section bolim, t.section_no, t.subject_id"
        " from subtopics s join topics t on t.id = s.topic_id"
        " where t.subject_id = 1 %s"
        ' order by t.section_no, t.id, s."order"' % shart, arg)]
    for x in q:
        x["manba"], x["ochiq"], x["savol"] = afzal_manba(c, x["id"])
        x["yaroqli"] = max(yaroqli_soni(c, x["id"], True),
                           yaroqli_soni(c, x["id"], False))
    return q


def yaroqli_soni(c: sqlite3.Connection, qism_id: int, ochiq: bool) -> int:
    """Qo'llanmaga tushadigan savollar soni (generator filtrlaridan keyin).

    Bank yozuvlarining bir qismi qo'llanmaga yaramaydi: javob variantlari
    savol matnining ichiga kirib ketgan, chizmasi yo'q yoki QC dan
    o'tmagan. Shularni oldindan sanab, bo'sh hujjat yasamaymiz.
    """
    eski = Q.OCHIQ_JAVOB
    Q.OCHIQ_JAVOB = ochiq
    jami = 0
    for u in c.execute("select id from method_types where subtopic_id = ?",
                       (qism_id,)):
        jami += len(Q.bank_misollari(c, u["id"]))
    Q.OCHIQ_JAVOB = eski
    return jami


def afzal_manba(c: sqlite3.Connection, qism_id: int) -> tuple:
    """Qismda eng ko'p masalasi bor kitob; IDC kitoblari ustun turadi."""
    qatorlar = [dict(r) for r in c.execute(
        "select source_book, count(*) n,"
        " sum(case when options_json is null or options_json in ('', '[]')"
        "     then 1 else 0 end) ochiq"
        " from question_bank_v2 where subtopic_id = ?"
        " and source_book is not null and source_book <> ''"
        " group by 1 order by n desc", (qism_id,))]
    if not qatorlar:
        return None, False, 0
    idc = [r for r in qatorlar if r["source_book"].upper().startswith("IDC")]
    eng = (idc or qatorlar)[0]
    jami = sum(r["n"] for r in qatorlar)
    return eng["source_book"], eng["ochiq"] > eng["n"] / 2, jami


def yasa(q: dict) -> bool:
    buyruq = [str(PYTHON), "tools/materials/qollanma.py", str(q["topic_id"]),
              "--qism", str(q["id"]), "--hammasi", "--kitob-tartibi"]
    if q["manba"]:
        buyruq += ["--manba", q["manba"]]
    if q["ochiq"]:
        buyruq.append("--ochiq-javob")
    p = subprocess.run(buyruq, cwd=str(ILDIZ), capture_output=True,
                       text=True, errors="replace")
    if p.returncode != 0:
        print("     XATO:", (p.stdout or p.stderr or "")[-300:])
        return False
    # `qollanma.py` LaTeX xatosida ham PDF chiqaradi (kesilgan holda) --
    # shuning uchun chiqishdagi ogohlantirishni ushlab, ko'rsatamiz.
    for satr in (p.stdout or "").splitlines():
        if "XATO: LaTeX" in satr:
            print("     %s" % satr.strip())
    return True


def kochir(c: sqlite3.Connection, q: dict) -> int:
    """qollanma.py yasagan PDF larni fanlar daraxtiga qo'yadi."""
    qism_qatori = c.execute('select id, "order", name from subtopics'
                            " where id = ?", (q["id"],)).fetchone()
    papka, asos = Q.chiqish_papkasi(c, q["topic_id"], qism_qatori)
    nom, qisqa = asos.split("|", 1)
    juft = [("%s_%s.pdf" % (nom, qisqa), "qollanma", "QOLLANMA.pdf"),
            ("%s_yechim_%s.pdf" % (nom, qisqa), "yechimlar", "YECHIM.pdf")]
    olindi = 0
    fan = FAN_PAPKA.get(q["subject_id"], "matematika")
    for fayl, bolim, yangi in juft:
        manba = papka / fayl
        if not manba.exists():
            continue
        nishon = (ILDIZ / "fanlar" / fan / bolim
                  / ("%02d_%s" % (q["section_no"] or 0,
                                  slug(q["bolim"] or "Boshqa", 40)))
                  / ("topic-%d_%s" % (q["topic_id"], slug(q["mavzu"])))
                  / ("qism-%02d_%s" % (q["order"], slug(q["name"], 50))))
        nishon.mkdir(parents=True, exist_ok=True)
        shutil.copy2(manba, nishon / yangi)
        olindi += 1
    return olindi


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--qism", type=int, default=None)
    p.add_argument("--hammasi", action="store_true")
    p.add_argument("--boshlab", type=int, default=0)
    p.add_argument("--faqat-idc", action="store_true", dest="faqat_idc",
                   help="faqat IDC manbasi bor qismlar")
    a = p.parse_args()
    if not a.qism and not a.hammasi:
        raise SystemExit("--qism <id> yoki --hammasi kerak")

    c = sqlite3.connect(BAZA)
    c.row_factory = sqlite3.Row
    royxat = qismlar(c, a.qism)
    if a.faqat_idc:
        royxat = [q for q in royxat
                  if (q["manba"] or "").upper().startswith("IDC")]
    # IDC manbasi borlar oldin: ular kitob tartibida to'liq chiqadi
    royxat.sort(key=lambda q: (0 if (q["manba"] or "").upper()
                               .startswith("IDC") else 1,
                               q["section_no"] or 0, q["topic_id"],
                               q["order"]))
    royxat = royxat[a.boshlab:]
    print("Qism mavzu: %d ta" % len(royxat))

    tayyor = xato = bosh = 0
    for i, q in enumerate(royxat, 1):
        if not q["yaroqli"]:
            bosh += 1
            print("  [%d/%d] qism %-4d %-46s yaroqli savol yo'q — o'tkazildi"
                  % (i, len(royxat), q["id"], q["name"][:46]))
            continue
        print("  [%d/%d] qism %-4d %-46s manba: %s (%d yaroqli)"
              % (i, len(royxat), q["id"], q["name"][:46],
                 q["manba"] or "—", q["yaroqli"]))
        if not yasa(q):
            xato += 1
            continue
        if kochir(c, q):
            tayyor += 1
        else:
            xato += 1
            print("     XATO: PDF topilmadi")
    c.close()
    print("\nTayyor: %d, xato: %d, savolsiz: %d" % (tayyor, xato, bosh))
    return 1 if xato else 0


if __name__ == "__main__":
    raise SystemExit(main())
