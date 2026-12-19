# -*- coding: utf-8 -*-
"""IDC-1 qo'llanmasidagi YANGI misol turlarini bazaga qo'shadi.

`idc_alg_bob<N>_qollanma.py` da `usul=None` bilan belgilangan guruhlar
— kitobda bor, taksonomiyada yo'q turlar. Ular o'z qism mavzusining
oxiriga qo'shiladi; mavzu va qism mavzu O'ZGARMAYDI (ular Excel
mundarijasidan keladi).

Skript IDEMPOTENT: tur nomi bo'yicha tekshiriladi, ikkinchi yurishda
takror yaratilmaydi.

Bazaga yozgandan keyin Excelni ham yangilash SHART:

    venv/Scripts/python.exe -m scripts.excel_usul_sinxron --korish
    venv/Scripts/python.exe -m scripts.excel_usul_sinxron

Ishlatish:
    python tools/materials/andoza/idc_alg_usul_qosh.py 1 --korish
    python tools/materials/andoza/idc_alg_usul_qosh.py 1 --yoz
"""
from __future__ import annotations

import argparse
import importlib
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from idc_alg_boblar import MAVZULAR, baza_topic     # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"


def qism_id(con: sqlite3.Connection, topic: int, order: int) -> int | None:
    r = con.execute(
        'SELECT id FROM subtopics WHERE topic_id = ? AND "order" = ?',
        (topic, order)).fetchone()
    return r[0] if r else None


def mavjud(con: sqlite3.Connection, subtopic: int) -> dict[str, int]:
    return {r[0].strip().lower(): r[1] for r in con.execute(
        'SELECT name, "order" FROM method_types WHERE subtopic_id = ?',
        (subtopic,))}


def eng_katta_order(con: sqlite3.Connection, subtopic: int) -> int:
    r = con.execute(
        'SELECT COALESCE(MAX("order"), 0) FROM method_types '
        'WHERE subtopic_id = ?', (subtopic,)).fetchone()
    return int(r[0])


def bajar(mavzu: int, yoz: bool) -> int:
    reja = importlib.import_module("idc_alg_bob%d_qollanma" % mavzu)
    con = sqlite3.connect(BAZA)
    con.row_factory = sqlite3.Row

    qoshildi = bor = xato = 0
    try:
        # Bazadagi haqiqiy mavzu id si (reyestrdagi raqam eski bo'lishi
        # mumkin — izohi `idc_alg_boblar.baza_topic` da).
        topic = baza_topic(con, reja.TOPIC, MAVZULAR[mavzu].qismlar)
        if topic is None:
            raise SystemExit("XATO: %d-mavzu bazada topilmadi (reyestrda "
                             "topic=%d)" % (mavzu, reja.TOPIC))
        if topic != reja.TOPIC:
            print("Bazadagi mavzu id: %d (reyestrda %d)"
                  % (topic, reja.TOPIC))

        # `section_no` mavzudan olinadi — qidiruv shunga tayanadi.
        bolim = con.execute(
            "SELECT section_no FROM topics WHERE id = ?",
            (topic,)).fetchone()
        section_no = bolim[0] if bolim else 0

        for sid, turlar in reja.QISMLAR:
            subtopic = qism_id(con, topic, sid)
            if subtopic is None:
                print("XATO: %d-mavzuning %d-qismi bazada yo'q"
                      % (topic, sid))
                xato += 1
                continue

            nomlar = mavjud(con, subtopic)
            keyingi = eng_katta_order(con, subtopic)

            for usul, nom, raqamlar in turlar:
                if usul is not None:
                    # Mavjud turga bog'langan — nomi mos kelishini
                    # tekshiramiz, aks holda taksonomiya ajralib ketadi.
                    r = con.execute(
                        'SELECT name FROM method_types '
                        'WHERE subtopic_id = ? AND "order" = ?',
                        (subtopic, usul)).fetchone()
                    if r is None:
                        print("XATO: qism %d da %d-tartibli usul yo'q "
                              "(«%s»)" % (sid, usul, nom))
                        xato += 1
                    elif r[0].strip().lower() != nom.strip().lower():
                        print("XATO: qism %d · %d-tur nomi mos emas\n"
                              "   bazada:     %s\n   qo'llanmada: %s"
                              % (sid, usul, r[0], nom))
                        xato += 1
                    else:
                        bor += 1
                    continue

                if nom.strip().lower() in nomlar:
                    bor += 1
                    continue

                keyingi += 1
                print("+ qism %d · %2d · %s  (%d masala)"
                      % (sid, keyingi, nom, len(raqamlar)))
                if yoz:
                    # `created_at` NOT NULL va SQL darajasida standart
                    # qiymati yo'q (uni SQLAlchemy Python tomonda
                    # to'ldiradi), shuning uchun o'zimiz beramiz.
                    con.execute(
                        'INSERT INTO method_types (subtopic_id, topic_id,'
                        ' section_no, name, "order", created_at)'
                        " VALUES (?,?,?,?,?,datetime('now'))",
                        (subtopic, topic, section_no, nom, keyingi))
                nomlar[nom.strip().lower()] = keyingi
                qoshildi += 1

        if yoz:
            con.commit()
    finally:
        con.close()

    print("\nyangi tur: %d · avvaldan bor: %d · xato: %d"
          % (qoshildi, bor, xato))
    if not yoz:
        print("(sinov rejimi — hech narsa yozilmadi; saqlash uchun --yoz)")
    elif qoshildi:
        print("\nENDI EXCELNI YANGILANG:")
        print("  venv/Scripts/python.exe -m scripts.excel_usul_sinxron --korish")
        print("  venv/Scripts/python.exe -m scripts.excel_usul_sinxron")
    return 1 if xato else 0


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("mavzu", type=int)
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--korish", action="store_true")
    a = p.parse_args()
    if a.mavzu not in MAVZULAR:
        raise SystemExit("bunday mavzu yo'q: %d" % a.mavzu)
    return bajar(a.mavzu, a.yoz and not a.korish)


if __name__ == "__main__":
    raise SystemExit(main())
