# -*- coding: utf-8 -*-
r"""Ikki import savoliga chizma qo'shadi (6-qism mavzu).

SABAB: bosilgan varaqni ko'zdan kechirganda foydalanuvchi bu ikki savol
yoniga "Grafik bo'lsa yaxshi" deb yozgan. Savollarning matnida grafik
so'z bilan tavsiflangan, ya'ni ular chizmasiz ham yechiladi -- lekin
mavzu aynan GRAFIK O'QISH haqida, shuning uchun chizma bo'lgani ma'qul.

Savol matni, variantlari va javob kaliti O'ZGARTIRILMAYDI -- faqat
matn oxiriga chizma qo'shiladi va `figure_kind` `tikz` ga o'tadi.

  id=39631 (18-usul): qiyaligi kamayib boruvchi v(t) egri chizig'i,
      t1 < t2 < t3 paytlari belgilangan.
  id=37866 (24-usul): pog'onali a(t) -- 0..2 s da a=2, 2..5 s da a=3.

Ishlatish:
    venv/Scripts/python.exe migrations/fizika_qism6_chizma_qosh.py
    venv/Scripts/python.exe migrations/fizika_qism6_chizma_qosh.py --quruq
"""
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# id -> qo'shiladigan chizma (savol matnining oxiriga qo'yiladi)
CHIZMALAR = {
    39631: r"\shakl{\grafikEgri{8}{6}{1/t_1, 3/t_2, 6/t_3}}",
    37866: r"\shakl{\grafikA{5}{4}{0}{2/2, 3/3}}",
}


def qosh(baza: Path | str = BAZA, quruq: bool = False) -> dict:
    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    try:
        qoshildi, bor_edi, topilmadi = 0, 0, 0
        for qid, chizma in CHIZMALAR.items():
            r = db.execute(
                "SELECT id, latex_body FROM question_bank_v2 WHERE id=?",
                (qid,)).fetchone()
            if r is None:
                topilmadi += 1
                continue
            tana = r["latex_body"] or ""
            if "\\shakl" in tana or "tikzpicture" in tana:
                bor_edi += 1
                continue
            # Chizma savol matnidan keyin, variantlar jadvalidan OLDIN.
            ajratgich = "\n\\par\\medskip"
            if ajratgich in tana:
                bosh, qolgan = tana.split(ajratgich, 1)
                yangi = bosh + "\n" + chizma + ajratgich + qolgan
            else:
                yangi = tana + "\n" + chizma
            if not quruq:
                db.execute(
                    "UPDATE question_bank_v2 SET latex_body=?, figure_kind=? "
                    "WHERE id=?", (yangi, "tikz", qid))
            qoshildi += 1
        if not quruq:
            db.commit()
        return {"qoshildi": qoshildi, "bor_edi": bor_edi,
                "topilmadi": topilmadi}
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baza", default=str(BAZA))
    p.add_argument("--quruq", action="store_true",
                   help="hech narsa yozilmaydi, faqat sanoq")
    a = p.parse_args()
    n = qosh(a.baza, a.quruq)
    print("Chizma qo'shildi: %(qoshildi)d, allaqachon bor edi: %(bor_edi)d, "
          "savol topilmadi: %(topilmadi)d" % n)


if __name__ == "__main__":
    main()
