# -*- coding: utf-8 -*-
"""Xom satr ishlatilmagani sababli buzilgan LaTeX ni tiklaydi.

Muammo: andoza skript LaTeX ni oddiy Python satrida yozgan (`r"..."` emas),
shuning uchun Python escape'lari matnni jimgina o'zgartirib yuborgan:

    manba:   "\\n\\\\par\\\\medskip\\n\\noindent\\begin{tabular}"
    bazada:  ... \\par \\medskip <NL> <NL> oindent <BACKSPACE> egin{tabular}

    `\\noindent` -> yangi qator + «oindent»   (`\\n` escape'i)
    `\\begin`    -> BACKSPACE (U+0008) + «egin» (`\\b` escape'i)

Ta'siri **foydalanuvchiga ko'rinadi**: 11 savol botda savol matni ostida
«oindent␈egin{tabular}{@{}p{0.45\\linewidth}…» degan axlat bilan chiqadi.
Shu 11 savol render ham bo'lmaydi (xelatex: «invalid character»), shuning
uchun `gates.py` ning `rows_complete` darvozasi ochiq qoladi.

Qamrov o'lchangan (butun korpus skani): `question_bank_v2` da **aynan 11**
qator, faqat `latex_body`; `tests` da o'sha 11 ning `question_text` i.
`stem_text` va `options_json` toza — variantlar alohida maydondan keladi,
shuning uchun javob va variantlar TO'G'RI edi, faqat ko'rinish buzilgan.

Ishlatish:
    python migrations/latex_escape_tuzatish.py            # quruq yurish (render bilan)
    python migrations/latex_escape_tuzatish.py --apply
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

BAZA = ILDIZ / "data" / "ai_ustoz.db"
RASM_ILDIZ = ILDIZ / "data" / "qbank_v2_images"

# `\n` escape'i qo'shib yuborgan ortiqcha bo'sh qator + yalang'och «oindent»
# + `\b` escape'i yeb ketgan `\begin`. Uchalasi bitta manba xatosidan.
_NOINDENT_BEGIN = re.compile(r"\n\noindent\x08egin\{")
# Zaxira yo'l: agar faqat bittasi buzilgan bo'lsa
_OINDENT = re.compile(r"(?m)^oindent\b")
# Jadval qatori uzilishi: manbada `\\[1.6ex]` bo'lishi kerak edi, lekin
# `"\\[1.6ex]"` (xom satr emas) `\[1.6ex]` bo'lib qolgan — LaTeX buni
# DISPLAY MATH boshlanishi deb o'qiydi va «Display math should end with $$»
# xatosini beradi. Oldida boshqa teskari chiziq bo'lsa — tegmaymiz.
_QATOR_UZILISHI = re.compile(r"(?<!\\)\\\[(\d[\d.]*(?:ex|pt|mm|em|cm))\]")


def tuzat(s: str | None) -> str | None:
    """Buzilgan escape izlarini tiklaydi. Toza matnga tegmaydi.

    Sog'lom yozuv bilan solishtirish (id 22765) shu uch farqni ko'rsatdi:
        \\noindent\\begin{tabular}   <->  <bo'sh qator> oindent<BS>egin{tabular}
        ... \\\\[1.6ex]              <->  ... \\[1.6ex]
    """
    if not s:
        return s
    natija = _NOINDENT_BEGIN.sub("\n\\\\noindent\\\\begin{", s)
    natija = natija.replace("\x08egin{", "\\begin{")
    natija = _OINDENT.sub(r"\\noindent", natija)
    natija = _QATOR_UZILISHI.sub(r"\\\\[\1]", natija)
    return natija


def buzuqlar(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    return conn.execute(
        """SELECT q.id, q.latex_body, x.id AS test_id, x.question_text
             FROM question_bank_v2 q
             LEFT JOIN tests x ON x.source = 'bank:' || q.id
            WHERE q.latex_body LIKE '%' || char(8) || '%'
               OR q.latex_body LIKE '%' || char(10) || 'oindent%'
            ORDER BY q.id""").fetchall()


def bajar(yoz: bool) -> dict:
    import render as R

    conn = sqlite3.connect(BAZA, timeout=120)
    conn.row_factory = sqlite3.Row
    natija = {"topildi": 0, "render_ok": 0, "render_xato": 0,
              "xatolar": [], "tests_yangilandi": 0}
    try:
        rows = buzuqlar(conn)
        natija["topildi"] = len(rows)

        for r in rows:
            yangi = tuzat(r["latex_body"])
            if yangi == r["latex_body"]:
                natija["xatolar"].append(f"id={r['id']}: naqsh mos kelmadi")
                continue

            # Tuzatilgan LaTeX chindan kompilyatsiya bo'lishini TEKSHIRAMIZ —
            # quruq yurishda ham. Aks holda «tuzatdim» degan yolg'on signal chiqadi.
            nishon = RASM_ILDIZ / f"poydevor_{r['id']}.jpg"
            try:
                info = R.render_question(yangi, nishon if yoz else
                                         Path(str(nishon) + ".sinov"))
                natija["render_ok"] += 1
            except Exception as e:                       # noqa: BLE001
                natija["render_xato"] += 1
                natija["xatolar"].append(
                    f"id={r['id']}: {type(e).__name__}: {str(e)[:110]}")
                continue
            finally:
                if not yoz:
                    sinov = Path(str(nishon) + ".sinov")
                    if sinov.exists():
                        sinov.unlink()

            if yoz:
                conn.execute(
                    "UPDATE question_bank_v2 SET latex_body=?, image_path=?, "
                    "image_width=?, image_height=? WHERE id=?",
                    (yangi, str(nishon.relative_to(ILDIZ)),
                     info["width"], info["height"], r["id"]))
                if r["test_id"] is not None:
                    conn.execute(
                        "UPDATE tests SET question_text=? WHERE id=?",
                        (tuzat(r["question_text"]), r["test_id"]))
                    natija["tests_yangilandi"] += 1

        if yoz:
            conn.commit()
        return natija
    finally:
        conn.close()


def main() -> int:
    p = argparse.ArgumentParser(description="Buzilgan LaTeX escape'larini tiklash")
    p.add_argument("--apply", action="store_true")
    a = p.parse_args()

    n = bajar(a.apply)
    print("Rejim:", "BAJARILDI" if a.apply else "quruq yurish (render sinovi bilan)")
    print(f"  buzuq qator      : {n['topildi']}")
    print(f"  render muvaffaqi.: {n['render_ok']}")
    print(f"  render xato      : {n['render_xato']}")
    print(f"  tests yangilandi : {n['tests_yangilandi']}")
    for x in n["xatolar"][:10]:
        print(f"    ! {x}")
    return 1 if n["render_xato"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
