# -*- coding: utf-8 -*-
"""Shubhali savollar uchun ko'rik hujjati.

`holat='shubha'` -- mustaqil yechim DTM ning rasmiy kaliti bilan
kelishmagan savollar. Ular hujjatlarga CHIQMAYDI, chunki qaysi biri
to'g'ri ekanini odam hal qilishi kerak. Shu hujjat qarorni tez qabul
qilish uchun: chapda savol (chizmasi bilan), o'ngda yechim va
nomuvofiqlik izohi.

    python tools/materials/yangibaza_shubha.py
"""
from __future__ import annotations

import re
import sqlite3
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
from yangibaza_hujjat import BOSH, CHIQISH, variantlar  # noqa: E402
sys.path.insert(0, str(ILDIZ / "migrations"))
from qism_mavzular import royxat  # noqa: E402

BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"


def main() -> int:
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    rows = db.execute("SELECT * FROM savollar WHERE holat='shubha' "
                      "ORDER BY qism_mavzu, manba_id, manba_bet, "
                      "manba_raqam").fetchall()
    if not rows:
        print("shubhali savol yo'q")
        return 0

    tana = [r"\bolimsar{Shubhali savollar \textperiodcentered{} mustaqil "
            r"yechim manba kaliti bilan kelishmadi "
            r"\textperiodcentered{} %d ta}" % len(rows)]
    # Guruhlash `bolim` bilan EMAS, mavzu bilan: DTM dan boshqa
    # manbalardan kelgan savollarda `bolim` yo'q (u faqat o'sha
    # kitobga tegishli) va `None.replace(...)` bilan yiqilardi.
    nomlar = {q["id"]: q for q in royxat()}
    oldingi = None
    for i, r in enumerate(rows, 1):
        q = nomlar.get(r["qism_mavzu"])
        sarl = (f"{q['mavzu']}. {q['mavzu_nomi']} \\textperiodcentered{{}} "
                f"{q['id']} {q['nom']}") if q else (r["qism_mavzu"] or "?")
        if sarl != oldingi:
            oldingi = sarl
            tana.append(r"\bolimsar{%s}" % sarl)

        savol = r"\savolraq{%d} %s" % (i, r["matn"])
        if r["shakl"]:
            savol += "\n\\shakl{%s}" % r["shakl"]
        savol += variantlar(r["variant_a"], r["variant_b"],
                            r["variant_c"], r["variant_d"])

        qadamlar = [q for q in (r["yechim"] or "").split("\n") if q.strip()]
        qadamlar = [re.sub(r"\s*Javob\s*:\s*[A-D]\s*[.)]?\s*$", "", q)
                    for q in qadamlar]
        ong = ["\\yechimsar"]
        ong += ["\\qadam{%s}" % q for q in qadamlar if q.strip()]
        # `javob` bo'sh bo'lishi mumkin -- to'g'ri javobi aniqlanmagan
        # savol. `%s` uni jimgina «None» qilib bosardi: LaTeX xato
        # bermaydi, hujjatda esa «Javob: None» turadi.
        ong.append(r"\javob{%s \textnormal{\small(mustaqil yechim)}}"
                   % (r["javob"] or r"\textit{aniqlanmadi}"))
        if r["izoh"]:
            ong.append(r"\par\vspace{1mm}\colorbox{tzoch}{\parbox{0.95\ustun}"
                       r"{\footnotesize\textbf{Nomuvofiqlik.} %s}}"
                       % r["izoh"])
        tana.append("\\juft{%s}{%s}" % (savol, "\n".join(ong)))

    CHIQISH.mkdir(parents=True, exist_ok=True)
    tex = CHIQISH / "shubhali.tex"
    tex.write_text(
        BOSH.replace("@@KOLONTITUL@@", "Shubhali savollar -- ko'rik uchun")
        + "\n".join(tana) + "\n\\end{document}\n", encoding="utf-8")

    subprocess.run(["xelatex", "-interaction=nonstopmode", tex.name],
                   cwd=CHIQISH, capture_output=True)
    log = (CHIQISH / "shubhali.log").read_text(encoding="utf-8",
                                               errors="replace")
    xatolar = re.findall(r"^! (.+)$", log, re.M)
    print(f"{len(rows)} shubhali savol, LaTeX xato: {len(xatolar)}")
    for x in xatolar[:5]:
        print(f"   {x}")
    pdf = CHIQISH / "shubhali.pdf"
    if pdf.exists():
        info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True,
                              text=True).stdout
        m = re.search(r"^Pages:\s+(\d+)", info, re.M)
        print(f"PDF: {pdf.relative_to(ILDIZ)} ({m.group(1) if m else '?'} bet)")
    for chiqindi in ("aux", "log", "out"):
        (CHIQISH / f"shubhali.{chiqindi}").unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
