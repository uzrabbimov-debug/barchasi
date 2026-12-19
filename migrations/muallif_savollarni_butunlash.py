# -*- coding: utf-8 -*-
"""`source_kind='muallif'` savollaridagi uchta bo'shliqni to'ldiradi.

Nuqson (2026-08-22 da `bot_darvoza.py` orqali topildi, 30 qator,
id 40350-40379, fizika, `Muallif - Excel kanonik shabloni asosida`):

    subject_id      NULL   -> fan bo'yicha har qanday so'rov ularni ko'rmaydi
    classify_level  NULL   -> `taxonomy_present` darvozasi buziladi
    image_path      NULL   -> savol hech qachon render qilinmagan, ya'ni
                              `qc_visual='pass'` HECH NARSAGA tayanmaydi

Uchinchisi eng jiddiy: qator `status='qc_passed'` deb belgilangan, lekin
uni tasdiqlaydigan rasm yo'q. Bu skript rasmni bazadagi LaTeX'dan
yaratadi — shundan keyingina "ko'z bilan tekshirildi" degan belgi
ma'noga ega bo'ladi.

    python migrations/muallif_savollarni_butunlash.py          # ko'rsatadi
    python migrations/muallif_savollarni_butunlash.py --yoz    # tuzatadi

Qayta ishga tushirish xavfsiz: allaqachon to'la qatorlar chetlab o'tiladi.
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


def nomzodlar(db: sqlite3.Connection) -> list[sqlite3.Row]:
    return db.execute(
        """SELECT q.id, q.latex_body, q.source_pdf, q.source_page,
                  q.source_number, q.subject_id, q.classify_level,
                  q.image_path, q.method_type_id, q.subtopic_id,
                  t.subject_id AS mavzu_fani
             FROM question_bank_v2 q JOIN topics t ON t.id = q.topic_id
            WHERE q.status = 'qc_passed'
              AND (q.subject_id IS NULL
                   OR q.classify_level IS NULL
                   OR q.image_path IS NULL OR q.image_path = '')
            ORDER BY q.id""").fetchall()


# DIQQAT — `needs_human` qatorlar ATAYLAB tegilmaydi.
# Xuddi shu bo'shliq (rasmsiz, `classify_level` siz) matematikaning 34 ta
# `needs_human` qatorida ham bor (id 22453+, "Andoza skript variantlarni
# ajratmagan"). Ular botga chiqmaydi va darvozani buzmaydi — ular 2 133
# talik backlogning bir qismi. Foydalanuvchi qarori (2026-08-22):
# backlogga hozircha tegilmaydi. Bu skript faqat BOTGA CHIQADIGAN
# qatorlarni butunlaydi.


def daraja(row: sqlite3.Row) -> str:
    """`classify_level` — biriktirish qaysi chuqurlikda tasdiqlangan."""
    if row["method_type_id"]:
        return "method"
    if row["subtopic_id"]:
        return "subtopic"
    return "topic"


def slug(row: sqlite3.Row) -> str:
    """Rasm fayl nomi. `store.py` dagi shakl + savol id si.

    Nega id qo'shiladi. `store.py` nomni `<pdf>_p<bet>_<raqam>` dan
    yasaydi. Muallif savollarida bet = 0 va raqam = NULL — ya'ni O'TTIZ
    savolning hammasi bitta nom oladi. Birinchi urinishda aynan shunday
    bo'ldi: har render oldingisining ustiga yozdi va 30 qator bitta
    rasmga ishora qilib qoldi. Oqibati eng yomon turdagi nuqson —
    `qc_visual='pass'` belgisi BOSHQA savolning rasmiga tayanadi, hech
    bir darvoza esa buni ko'rmaydi, chunki fayl mavjud.
    """
    xom = "%s_p%s_%s_id%s" % (
        Path(row["source_pdf"]).stem, row["source_page"],
        row["source_number"] if row["source_number"] else "x", row["id"])
    return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in xom)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    qatorlar = nomzodlar(db)
    print("To'ldirish kerak bo'lgan qatorlar:", len(qatorlar))
    if not qatorlar:
        return 0

    fanlar = {}
    for r in qatorlar:
        fanlar[r["mavzu_fani"]] = fanlar.get(r["mavzu_fani"], 0) + 1
    print("Fan bo'yicha:", fanlar)

    if not a.yoz:
        for r in qatorlar[:5]:
            print("  id=%s fan=%s daraja=%s rasm=%s"
                  % (r["id"], r["mavzu_fani"], daraja(r), r["image_path"]))
        print("QURUQ YURISH — yozish uchun: --yoz")
        return 0

    tuzatildi = xato = buzuq_soni = 0
    for r in qatorlar:
        fan_id = r["mavzu_fani"]
        try:
            papka = subject.image_dir(fan_id)
            papka.mkdir(parents=True, exist_ok=True)
            rasm = papka / (slug(r) + ".jpg")
            info = render_question(r["latex_body"], rasm,
                                   subject_code=subject.fan(fan_id).code)
            nisbiy = rasm.relative_to(subject.ILDIZ).as_posix()

            # Render BUZILGAN bo'lsa savol «tekshirilgan» bo'lib qolmaydi.
            # Bu qatorlarda `qc_visual='pass'` generator tomonidan
            # SHART-SHAROITSIZ yozilgan; endi u hech bo'lmaganda rasm
            # to'g'ri chiqqaniga tayanishi kerak.
            buzuq = []
            if info.get("overflow"):
                buzuq.append("matn chekkadan chiqdi")
            if info.get("too_tall"):
                buzuq.append("rasm juda baland")

            if buzuq:
                db.execute(
                    """UPDATE question_bank_v2
                          SET subject_id = ?, classify_level = ?, image_path = ?,
                              image_width = ?, image_height = ?,
                              qc_visual = 'fail', status = 'needs_human',
                              needs_human_reason = ?
                        WHERE id = ?""",
                    (fan_id, daraja(r), nisbiy, info.get("width"),
                     info.get("height"), "render: " + ", ".join(buzuq), r["id"]))
                db.commit()
                buzuq_soni += 1
                print("  !!  id=%s -> %s (%s)" % (r["id"], nisbiy, ", ".join(buzuq)))
                continue

            db.execute(
                """UPDATE question_bank_v2
                      SET subject_id = ?, classify_level = ?, image_path = ?,
                          image_width = ?, image_height = ?
                    WHERE id = ?""",
                (fan_id, daraja(r), nisbiy, info.get("width"),
                 info.get("height"), r["id"]))
            db.commit()
            tuzatildi += 1
            if tuzatildi % 50 == 0:
                print("  ... %d/%d" % (tuzatildi, len(qatorlar)))
        except Exception as e:            # render yiqilsa qator TEGILMAYDI
            xato += 1
            print("  XATO id=%s: %s" % (r["id"], e))

    print("\nTuzatildi: %d, render buzuq (needs_human): %d, xato: %d"
          % (tuzatildi, buzuq_soni, xato))
    db.close()
    return 1 if xato else 0


if __name__ == "__main__":
    sys.exit(main())
