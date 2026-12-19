# -*- coding: utf-8 -*-
"""Savol bankasidagi matnni yozuv standartiga keltiradi.

Nuqsonlar `qollanma.py` da render paytida tuzatilardi, ya'ni faqat PDF
qo'llanmada. Bot va mock test esa `question_bank_v2` dan TO'G'RIDAN-TO'G'RI
o'qiydi -- u yerda nuqsonlar o'z holicha qolib kelgan:

  * apostrof o'rnida olti xil belgi (` ' ’ ‘ ʻ ‟). Backtick LaTeX da
    TESKARI qaragan tirnoq bo'lib teriladi: `bo`lgan` -> «bo‘lgan»;
  * qo'shtirnoq “ ” (o'zbek matnida « » bo'lishi kerak);
  * shriftda glifi yo'q belgilar (₀ ₁ ₂ ⇒ ≈ ≤ ✓) -- XATO BERMASDAN
    tushib qoladi, `v₀ = 30 m/s` -> `v = 30 m/s`;
  * `~` proporsionallik belgisi (LaTeX da uzilmas bo'shliq);
  * xom `sqrt(...)`, `ildiz(...)`, `*` ko'paytirish, `m/s2`;
  * tekshiruvchining ichki qaydlari («Manba kaliti ham A.», «Betni
    render qilib rasm ko'rildi.», «Javob: 40 m/s -> A.»);
  * savol oxiriga yopishib kelgan manba raqami (`...tushadi? . $13$`).

Normallash `qollanma.py` ning AYNAN o'sha funksiyalari bilan bajariladi,
shunda baza va qo'llanma bir xil natija beradi.

Chizma qo'shilmaydi: chizmasi yo'q savolga chizma o'ylab topish savolni
o'zgartirish demak. Ular `chizmasiz_savollarni_karantinga.py` ishi.

    python migrations/manba_matnini_normallash.py --quruq
    python migrations/manba_matnini_normallash.py --quruq --namuna 12
    python migrations/manba_matnini_normallash.py
"""
from __future__ import annotations

import argparse
import re
import shutil
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "materials"))

import qollanma as Q  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"


def belgilar(s: str) -> str:
    """Apostrof, qo'shtirnoq va shriftda glifi yo'q belgilar."""
    for eski, yangi in Q._QOSHTIRNOQ:
        s = s.replace(eski, yangi)
    s = Q._EGRI_APOSTROF.sub("'", s)
    return Q.glif_tuzat(s)


def yozuv(s: str) -> str:
    """Ko'paytirish va birlik darajasi.

    Ildiz BU YERDA yasalmaydi. TARTIB muhim: agar ildiz oldin yasalsa,
    `$\\sqrt{2*H/g}$` hosil bo'lib, keyin `*` uning ICHIGA `$\\cdot$`
    bo'lib tushadi va matematikani yopib qo'yadi. `glif_tuzat()`
    ichidagi `ildiz_tikla()` ildiz ostini o'zi tozalaydi, shuning uchun
    u OXIRIDA chaqiriladi (2026-08-27).
    """
    s = s.replace("m/s^2", "m/s$^{2}$").replace("m/s^{2}", "m/s$^{2}$")
    return Q._KOPAYTIR.sub(r"\1$\\cdot$", s)


def _math_tashqarisida(s: str, amal) -> str:
    """`amal` ni faqat `$...$` va buyruqlardan TASHQARIDAGI matnga qo'llaydi.

    Bazada matematika allaqachon terilgan: `$1*2*3*\\ldots*n$ ifodada
    $*$ lar...` -- bu savolda `*` ning o'zi mavzu. Uni `$\\cdot$` ga
    almashtirish LaTeX ni ham buzadi, savolning ma'nosini ham
    yo'q qiladi (2026-08-27).
    """
    natija, oxir = [], 0
    for m in Q._HIMOYA.finditer(s):
        natija.append(amal(s[oxir:m.start()]))
        natija.append(m.group(0))
        oxir = m.end()
    natija.append(amal(s[oxir:]))
    return "".join(natija)


def _matn(s: str) -> str:
    # Apostrof va qo'shtirnoq -- sof belgi almashtirish, matematikaga
    # ta'sir qilmaydi, shuning uchun hamma joyda.
    for eski, yangi in Q._QOSHTIRNOQ:
        s = s.replace(eski, yangi)
    s = Q._EGRI_APOSTROF.sub("'", s)
    # Qolganlari `$...$` ni ochib yuborishi mumkin -- faqat tashqarida.
    # Avval ko'paytirish, KEYIN glif/ildiz -- tartib `yozuv()` da izohlangan.
    return _math_tashqarisida(s, lambda x: Q.glif_tuzat(yozuv(x)))


def tana_normal(s: str | None) -> str | None:
    """Savol tanasi.

    `chizmasiz()` shart: TikZ kodi ichida almashtirish qilinsa,
    `scale=0.62` -> `scale=0{,}62` kabi buzilish yuz beradi va chizma
    umuman chiqmay qoladi.
    """
    if not s:
        return s
    bosh, ajratkich, qolgan = s.partition("\\par")
    # Oxirgi bo'shliq/qator belgisi SAQLANADI: aks holda migratsiya
    # mazmunan hech nima o'zgarmagan minglab qatorni ham "o'zgargan"
    # deb sanaydi va haqiqiy tuzatishlar ular ichida ko'rinmay ketadi.
    kesilgan = bosh.rstrip()
    bosh = Q.savol_chiqindi(kesilgan) + bosh[len(kesilgan):]
    return Q.chizmasiz(bosh + ajratkich + qolgan, _matn)


def izoh_normal(s: str | None) -> str | None:
    """Yechim izohi: yuqoridagilar + tekshiruvchining ichki qaydlari."""
    if not s:
        return s
    kesilgan = s.rstrip()
    yangi = Q._META_JUMLA.sub("", kesilgan)
    yangi = re.sub(r"\s*Javob\s*:\s*\.?\s*[A-D]\s*\.", "", yangi)
    return Q.chizmasiz(yangi, _matn) + s[len(kesilgan):]


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--quruq", action="store_true",
                   help="hech narsa yozilmaydi, faqat hisobot")
    p.add_argument("--namuna", type=int, default=0,
                   help="shuncha o'zgarish namunasini ko'rsatadi")
    p.add_argument("--fan", type=int, default=None,
                   help="faqat shu subject_id (berilmasa - hammasi)")
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    shart = "WHERE subject_id = ?" if a.fan else ""
    arg = (a.fan,) if a.fan else ()
    rows = db.execute(
        f"SELECT id, latex_body, answer_explanation FROM question_bank_v2 {shart}",
        arg).fetchall()

    ozgarish, sanoq, namunalar = [], Counter(), []
    for r in rows:
        yangi_b = tana_normal(r["latex_body"])
        yangi_e = izoh_normal(r["answer_explanation"])
        if yangi_b == r["latex_body"] and yangi_e == r["answer_explanation"]:
            continue
        ozgarish.append((r["id"], yangi_b, yangi_e))
        if yangi_b != r["latex_body"]:
            sanoq["savol tanasi"] += 1
        if yangi_e != r["answer_explanation"]:
            sanoq["yechim izohi"] += 1
        if len(namunalar) < a.namuna:
            eski = r["latex_body"] if yangi_b != r["latex_body"] else r["answer_explanation"]
            yangi = yangi_b if yangi_b != r["latex_body"] else yangi_e
            namunalar.append((r["id"], (eski or "")[:110], (yangi or "")[:110]))

    print(f"tekshirilgan savol : {len(rows)}")
    print(f"o'zgaradigan savol : {len(ozgarish)}")
    for k, n in sanoq.most_common():
        print(f"    {n:>6}  {k}")
    for i, eski, yangi in namunalar:
        print(f"\n  id={i}\n    eski : {eski!r}\n    yangi: {yangi!r}")

    if a.quruq:
        print("\n--quruq: hech narsa yozilmadi.")
        return 0
    if not ozgarish:
        print("\no'zgarish yo'q.")
        return 0

    zaxira = BAZA.with_name(
        f"{BAZA.stem}_backup_{datetime.now():%Y%m%d_%H%M}_normallash.db")
    shutil.copy2(BAZA, zaxira)
    print(f"\nzaxira: {zaxira.name}")

    db.executemany(
        "UPDATE question_bank_v2 SET latex_body = ?, answer_explanation = ? "
        "WHERE id = ?",
        [(b, e, i) for i, b, e in ozgarish])
    db.commit()
    print(f"yangilandi: {len(ozgarish)} ta savol")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
