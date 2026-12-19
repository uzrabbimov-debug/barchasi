# -*- coding: utf-8 -*-
"""Bazadagi javoblarni DOCX dagi RANGLI kalit bilan solishtiradi.

NEGA: «Bo'limlar bo'yicha Nazorat testlar» va «Mavzular bo'yicha testlar»
korpuslarida javob kaliti alohida blok ham, alohida fayl ham emas — TO'G'RI
VARIANT HARFI QIZIL RANGDA terilgan. Bu keyin aniqlandi, shuning uchun
o'sha savollar import paytida HECH QANDAY manba bilan solishtirilmagan:
agent javobi yagona manba bo'lib, `qc_answer='pass'` bo'lib saqlangan.

Bu skript farq qilganlarni ekspert navbatiga qo'yadi. QAYSI TOMON HAQ
ekanini HAL QILMAYDI — manba kaliti ham tez-tez xato bo'lib chiqmoqda
(agentlar 40 dan ortiq manba xatosini hujjatlashtirgan). Shuning uchun
javob O'ZGARTIRILMAYDI, faqat `needs_human` belgisi qo'yiladi.

    python migrations/rangli_kalit_solishtiruv.py           # ko'rsatadi
    python migrations/rangli_kalit_solishtiruv.py --yoz     # yozadi
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import docx_extract as D          # noqa: E402
import subject as S               # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
SABAB = "javob nizosi"
HARFLAR = set("ABCDEF")


def _fayllar():
    for papka in S.docx_manbalari(4):
        for f in sorted(papka.rglob("*.docx")):
            if f.name.startswith("~$") or "KALIT" in f.name.upper():
                continue
            yield f


def yugur(yoz: bool) -> int:
    conn = sqlite3.connect(BAZA, timeout=120)
    conn.row_factory = sqlite3.Row
    farqlar = tekshirilgan = belgilanadi = 0
    try:
        for fayl in _fayllar():
            try:
                kalit = D.kalitlar_rangdan(fayl)
            except Exception as e:                       # noqa: BLE001
                print(f"  ! {fayl.name[:44]}: {type(e).__name__}: {e}")
                continue
            if not kalit:
                continue
            rows = conn.execute(
                "SELECT id, source_number, answer_key, qc_answer, qc_notes,"
                "       needs_human_reason"
                "  FROM question_bank_v2"
                " WHERE subject_id = 4"
                "   AND replace(source_pdf, '\\', '/') LIKE ?",
                ('%/' + fayl.name + '%',)).fetchall()
            for r in rows:
                try:
                    n = int(r["source_number"])
                except (TypeError, ValueError):
                    continue
                manba = kalit.get(n)
                javob = (r["answer_key"] or "").strip().upper()
                # Ochiq savol (harf emas) bu yo'l bilan solishtirilmaydi.
                if not manba or javob not in HARFLAR:
                    continue
                tekshirilgan += 1
                if javob == manba:
                    continue
                farqlar += 1
                izoh = (f"rangli kalit solishtiruvi: baza={javob}, "
                        f"manba={manba}")
                # IDEMPOTENT: skript bir necha marta yugurtiriladi (agentlar
                # savol qo'shib turadi). Aynan shu izoh allaqachon bo'lsa
                # qayta yozilmaydi — aks holda `qc_notes` takrorlanardi.
                if izoh in (r["qc_notes"] or ""):
                    continue
                belgilanadi += 1
                print(f"  {r['id']:>7}  {fayl.name[:38]:<38} #{n:<3} "
                      f"{javob} vs {manba}")
                if yoz:
                    yangi_izoh = "; ".join(
                        x for x in (r["qc_notes"], izoh) if x)
                    # `status` ham ko'chirilishi SHART: `qc_consistent`
                    # darvozasi `qc_passed` bo'lgan qatorda uchala QC ham
                    # `pass` bo'lishini talab qiladi. Faqat `qc_answer` ni
                    # o'zgartirish bazani nomuvofiq holatga solardi.
                    conn.execute(
                        "UPDATE question_bank_v2"
                        "   SET qc_answer = 'fail',"
                        "       status = 'needs_human',"
                        "       needs_human_reason = COALESCE("
                        "           NULLIF(needs_human_reason, ''), ?),"
                        "       qc_notes = ?"
                        " WHERE id = ?", (SABAB, yangi_izoh, r["id"]))
        if yoz:
            conn.commit()
    finally:
        conn.close()
    print(f"\nSolishtirildi: {tekshirilgan}, farq: {farqlar}, "
          f"yangi belgilanadigan: {belgilanadi}")
    if not yoz:
        print("Yozish uchun: --yoz")
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yoz", action="store_true")
    return yugur(p.parse_args(argv).yoz)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
