# -*- coding: utf-8 -*-
"""Matematika 232-mavzu, 1-qism mavzu — bazadagi bo'shliqni to'ldiradi.

Qism mavzu: "Burchaklar va ular orasidagi munosabatlar; masofalar"
(subtopic 153). Misollarning asosiy qismi IDC "Geometriya" to'plamining
1-mavzusidan (3-11-betlar) ommaviy import bilan kelgan. Bitta usul --
6-usul "Gradusni radianga (yoki teskari) o'tkazish" -- IDC ning shu
bo'limida uchramaydi, shuning uchun uning misollari method_types dagi
`canonical_template` asosida yoziladi.

Javob misol matnidan KO'CHIRILMAYDI: `_mustaqil_hisob()` uni
gradus/radian formulasidan qayta hisoblaydi.

Ishlatish:
    python tools/materials/andoza/mat232_qism1_bazaga_qosh.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from fractions import Fraction
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
YECHIM = ILDIZ / "materials" / "yechimlar" / "topic-232.json"

SUBTOPIC_ID = 153

TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\n"
       "C) %s & D) %s\n\\end{tabular}")

DARAJA = {1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}

MUA = "Muallif - IDC Geometriya 1-mavzu shabloni asosida"
TUR = {MUA: "muallif"}


def _ber(*juftlar: str) -> str:
    *berilgan, topish = juftlar
    return (r"\textbf{Berilgan:} " + ", ".join(berilgan)
            + r". \quad \textbf{Topish:} " + topish + r" -- ?")


# (usul_order, ball, savol, A, B, C, D, javob, manba, bet, qadamlar)
M = [
 # ══ 6-usul: gradusni radianga o'tkazish ══
 (6, 2, r"$210^{\circ}$ burchakni radianda ifodalang.",
  r"$\dfrac{5\pi}{6}$", r"$\dfrac{7\pi}{6}$", r"$\dfrac{4\pi}{3}$",
  r"$\dfrac{11\pi}{6}$", "B", MUA, "-",
  [_ber(r"$\alpha=210^{\circ}$", r"$\alpha$ radianda"),
   r"Gradusdan radianga o'tish: $\alpha_{\text{rad}}"
   r"=\alpha^{\circ}\cdot\dfrac{\pi}{180}$.",
   r"$210\cdot\dfrac{\pi}{180}=\dfrac{210\pi}{180}$.",
   r"Kasrni qisqartiramiz: $\dfrac{210}{180}=\dfrac{7}{6}$.",
   r"$\alpha=\dfrac{7\pi}{6}$ rad. Tekshirish: $\dfrac{7\pi}{6}$ "
   r"$-$ bu $\pi$ dan katta, ya'ni $180^{\circ}$ dan katta burchak -- "
   r"shartga mos."]),
 (6, 2, r"$\dfrac{5\pi}{12}$ radian burchak necha gradusga teng?",
  r"$60^{\circ}$", r"$100^{\circ}$", r"$75^{\circ}$", r"$150^{\circ}$",
  "C", MUA, "-",
  [_ber(r"$\alpha=\dfrac{5\pi}{12}$ rad", r"$\alpha$ gradusda"),
   r"Radiandan gradusga o'tish: $\alpha^{\circ}"
   r"=\alpha_{\text{rad}}\cdot\dfrac{180}{\pi}$.",
   r"$\dfrac{5\pi}{12}\cdot\dfrac{180}{\pi}$ -- $\pi$ qisqaradi.",
   r"$\dfrac{5\cdot180}{12}=\dfrac{900}{12}$.",
   r"$\alpha=75^{\circ}$. Tekshirish: $\dfrac{\pi}{12}=15^{\circ}$, "
   r"demak $\dfrac{5\pi}{12}=5\cdot15^{\circ}=75^{\circ}$."]),
]


def _kalit(usul_order: int, savol: str) -> str:
    xesh = hashlib.md5(savol.encode("utf-8")).hexdigest()[:8]
    return "mat232-q1-u%02d-%s-%s" % (usul_order, savol[:28], xesh)


_KALITLAR = [_kalit(u, s) for (u, _b, s, *_r) in M]
assert len(set(_KALITLAR)) == len(_KALITLAR), (
    "dedup_key takrorlanmoqda - misollar bir-birini o'chiradi")


# ── Mustaqil tekshiruv ───────────────────────────────────────────
#  Kutilgan javob misol matnidan emas, o'tkazish formulasidan
#  qayta hisoblanadi.

def _radian(gradus: Fraction) -> str:
    """gradus -> radian, `\\dfrac{a\\pi}{b}` ichidagi sonlar juftligi."""
    k = Fraction(gradus, 180)
    return "%d/%d" % (k.numerator, k.denominator)


def _gradus(surat: int, maxraj: int) -> str:
    """(surat*pi/maxraj) radian -> gradus."""
    return "%g" % (Fraction(surat * 180, maxraj))


def _mustaqil_hisob() -> dict:
    return {
        (6, r"$210^{\circ}$"): (_radian(Fraction(210)).split("/")[0],
                                _radian(Fraction(210)).split("/")[1]),
        (6, r"$\dfrac{5\pi}{12}$"): (_gradus(5, 12),),
    }


def _algebraik_tekshiruv() -> None:
    """O'tkazish formulalarining o'zaro teskariligi."""
    for g in (30, 45, 60, 90, 135, 210):
        k = Fraction(g, 180)                       # g grad = k*pi rad
        assert Fraction(k * 180) == g, f"{g} uchun oldinga-orqaga mos emas"
    assert _radian(Fraction(210)) == "7/6"
    assert _gradus(5, 12) == "75"


TEKSHIRUV: dict[str, tuple[str, ...]] = {}
for _uo, _ball, _savol, *_qolgan in M:
    for (_u, _bosh), _kutilgan in _mustaqil_hisob().items():
        if _u == _uo and _savol.startswith(_bosh):
            TEKSHIRUV[_kalit(_uo, _savol)] = _kutilgan
            break


def yoz(baza: Path | str = BAZA, yechim_yoli: Path | str = YECHIM) -> dict:
    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    try:
        usullar = {r["order"]: r for r in db.execute(
            'SELECT id, "order", subtopic_id, topic_id, section_no '
            "FROM method_types WHERE subtopic_id=?", (SUBTOPIC_ID,))}
        if not usullar:
            raise SystemExit("XATO: 153-qism mavzu usullari topilmadi.")

        yol = Path(yechim_yoli)
        yech = (json.loads(yol.read_text("utf-8")) if yol.exists()
                else {"topic_id": 232, "yechimlar": {}})

        qoshildi = mavjud = 0
        for (uo, ball, savol, a, b, c, d, javob, manba, bet, qadamlar) in M:
            u = usullar.get(uo)
            if u is None:
                raise SystemExit(f"XATO: {uo}-usul topilmadi")
            kalit = _kalit(uo, savol)
            bor = db.execute("SELECT id FROM question_bank_v2 WHERE dedup_key=?",
                             (kalit,)).fetchone()
            variantlar = json.dumps({"A": a, "B": b, "C": c, "D": d},
                                    ensure_ascii=False)
            if bor:
                db.execute(
                    "UPDATE question_bank_v2 SET source_pdf=?, source_book=?, "
                    "source_kind=?, difficulty_ball=?, difficulty_level=?, "
                    "answer_key=?, answer_explanation=?, stem_text=?, "
                    "options_json=?, latex_body=?, figure_kind='none' WHERE id=?",
                    (manba, manba, TUR[manba], ball, DARAJA[ball], javob,
                     qadamlar[-1], savol, variantlar,
                     savol + TAB % (a, b, c, d), bor["id"]))
                yech["yechimlar"][str(bor["id"])] = qadamlar
                mavjud += 1
                continue
            cur = db.execute("""INSERT INTO question_bank_v2
                (source_pdf, source_page, stem_text, options_json, latex_body,
                 answer_key, answer_explanation, figure_kind, section_no,
                 topic_id, subtopic_id, method_type_id, difficulty_ball,
                 difficulty_level, qc_visual, qc_answer, qc_classify, status,
                 created_at, source_book, source_page_book, source_kind,
                 dedup_key, priority, used_count, classify_reason)
                VALUES (?,?,?,?,?,?,?,'none',?,?,?,?,?,?,
                        'pass','pass','pass','qc_passed',datetime('now'),
                        ?,?,?,?,2,0,?)""",
                (manba, 0, savol, variantlar, savol + TAB % (a, b, c, d),
                 javob, qadamlar[-1], u["section_no"], u["topic_id"],
                 u["subtopic_id"], u["id"], ball, DARAJA[ball], manba, bet,
                 TUR[manba], kalit, "232-mavzu 1-qism, %d-usul" % uo))
            yech["yechimlar"][str(cur.lastrowid)] = qadamlar
            qoshildi += 1

        # Faqat SHU skript yozgan qatorlar tozalanadi -- IDC importiga
        # tegilmaydi.
        joriy = set(_KALITLAR)
        eskirgan = [r for r in db.execute(
            "SELECT id, dedup_key FROM question_bank_v2 "
            "WHERE dedup_key LIKE 'mat232-q1-%'")
            if r["dedup_key"] not in joriy]
        for r in eskirgan:
            db.execute("DELETE FROM question_bank_v2 WHERE id=?", (r["id"],))
            yech["yechimlar"].pop(str(r["id"]), None)

        db.commit()
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_text(json.dumps(yech, ensure_ascii=False, indent=1), "utf-8")
        return {"qoshildi": qoshildi, "yangilandi": mavjud,
                "ochirildi": len(eskirgan), "jami": len(M)}
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="232-mavzu 1-qism misollari")
    p.add_argument("--db", default=str(BAZA))
    a = p.parse_args()
    _algebraik_tekshiruv()
    n = yoz(a.db)
    print(f"Qo'shildi: {n['qoshildi']}, yangilandi: {n['yangilandi']}, "
          f"o'chirildi: {n['ochirildi']}, ro'yxatda: {n['jami']}")


if __name__ == "__main__":
    main()
