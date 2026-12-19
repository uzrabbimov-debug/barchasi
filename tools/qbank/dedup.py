"""Butun bazadagi takror savollarni topish.

Parallel agentlar bir-birining ishini ko'ra olmaydi, shuning uchun betlararo
takrorni har agent emas, shu skript markazdan topadi.

Ikki savol takror deb hisoblanadi (foydalanuvchi qoidasi: «bitta misolni ikki
qaytadan saqlama»):
  - normallashtirilgan ifodasi bir xil, VA
  - to'g'ri javob qiymati bir xil.

Chalg'ituvchilar, javob harfi, topshiriq so'zi va o'zgaruvchi nomi farq qilsa
ham takror hisoblanadi. Sonlari yoki ishorasi farq qilsa — takror EMAS
(normallashtirish sonlarni saqlaydi).

    python tools/qbank/dedup.py            # faqat ko'rsatadi
    python tools/qbank/dedup.py --apply    # eski nusxani qoldirib qolganini o'chiradi
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
from collections import defaultdict

DB_PATH = "data/ai_ustoz.db"

# Bir xil masalani turli ko'rinishda yozishga imkon beruvchi farqlar.
_STRIP = re.compile(r"""
      \\(?:left|right|big|Big|bigg|Bigg|,|;|:|!|quad|qquad|medskip|smallskip)\b
    | \\(?:displaystyle|textstyle|limits)\b
    | [\s{}$]
""", re.VERBOSE)

# Bir ma'noli buyruq juftliklari.
_ALIASES = [
    (r"\\dfrac", r"\\frac"),
    (r"\\tfrac", r"\\frac"),
    (r"\\cdot", "*"),
    (r"\\times", "*"),
    (r"\\ldots", "..."),
    (r"\\dots", "..."),
    (r"\\cdots", "..."),
]

# O'zgaruvchi nomi almashtirilgan takrorni ham ushlash uchun (b43 #71 = b42 #37
# da aynan shunday bo'lgan: b -> x). Barcha yakka lotin harflari bitta belgiga
# keltiriladi; sonlar va butun buyruq nomlari tegilmaydi.
_VAR = re.compile(r"(?<![A-Za-z\\])[a-z](?![A-Za-z])")


def norm(latex: str, *, fold_vars: bool = False) -> str:
    s = latex or ""
    # variantlar jadvalini tashlab yuboramiz — faqat savol ifodasi qiziq
    s = s.split(r"\begin{tabular}")[0]
    for a, b in _ALIASES:
        s = re.sub(a, b, s)
    s = _STRIP.sub("", s)
    if fold_vars:
        s = _VAR.sub("@", s)
    return s


def answer_value(options_json: str | None, key: str | None) -> str:
    if not options_json or not key:
        return ""
    try:
        opts = json.loads(options_json)
    except Exception:
        return ""
    return norm(str(opts.get(key, "")))


def find_groups(conn: sqlite3.Connection, *, fold_vars: bool):
    rows = conn.execute(
        "SELECT id, source_pdf, source_page, source_number, source_ref, "
        "       latex_body, options_json, answer_key, image_path, status "
        "FROM question_bank_v2 ORDER BY id"
    ).fetchall()

    buckets: dict[tuple[str, str, str], list] = defaultdict(list)
    for r in rows:
        body = norm(r["latex_body"], fold_vars=fold_vars)
        if len(body) < 25:          # juda qisqa ifodalar tasodifan mos kelishi mumkin
            continue
        ans = answer_value(r["options_json"], r["answer_key"])
        buckets[(r["source_pdf"], body, ans)].append(r)

    # Guruh ichida qaysi nusxa qolishi: avval sifati o'tganlari, so'ng eskisi.
    # Aks holda `needs_human` nusxa qolib, `qc_passed` nusxa o'chib ketishi mumkin.
    def rank(r):
        return (0 if r["status"] == "qc_passed" else 1, r["id"])

    return [sorted(g, key=rank) for g in buckets.values() if len(g) > 1]


def reconcile_ledger(conn: sqlite3.Connection) -> int:
    """`questions_saved` ni bazadagi haqiqiy son bilan tenglashtirish.

    Takror o'chirilgandan keyin ledger eskirib qoladi; `gates.py` buni ushlamaydi,
    chunki u faqat `status` ni tekshiradi. Shuning uchun har o'chirishdan so'ng
    yuritiladi.
    """
    rows = conn.execute("""
        SELECT p.source_pdf, p.page_no, p.questions_saved,
               (SELECT count(*) FROM question_bank_v2 q
                 WHERE q.source_pdf = p.source_pdf AND q.source_page = p.page_no) AS actual
          FROM qbank_pages p
         WHERE p.status = 'done'
           AND p.questions_saved <> (SELECT count(*) FROM question_bank_v2 q
                                      WHERE q.source_pdf = p.source_pdf
                                        AND q.source_page = p.page_no)
    """).fetchall()

    for r in rows:
        conn.execute(
            "UPDATE qbank_pages SET questions_saved=? WHERE source_pdf=? AND page_no=?",
            (r["actual"], r["source_pdf"], r["page_no"]))
    conn.commit()
    return len(rows)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true",
                    help="takrorlarni o'chirish (eng eski nusxa qoladi)")
    ap.add_argument("--fold-vars", action="store_true",
                    help="o'zgaruvchi nomlarini ham tenglashtirish (b->x kabi)")
    ap.add_argument("--reconcile-only", action="store_true",
                    help="takrorga tegmasdan, faqat ledger sonlarini tenglashtirish")
    args = ap.parse_args()

    conn = sqlite3.connect(DB_PATH, timeout=120)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=120000")

    if args.reconcile_only:
        fixed = reconcile_ledger(conn)
        print(f"{fixed} ta betning ledger soni tenglashtirildi." if fixed
              else "Ledger sonlari allaqachon to'g'ri.")
        return 0

    groups = find_groups(conn, fold_vars=args.fold_vars)
    if not groups:
        print("Takror topilmadi.")
        fixed = reconcile_ledger(conn)
        if fixed:
            print(f"{fixed} ta betning ledger soni tenglashtirildi.")
        return 0

    total_extra = sum(len(g) - 1 for g in groups)
    print(f"{len(groups)} ta takror guruh, {total_extra} ta ortiqcha nusxa:\n")

    for g in groups:
        keep, drop = g[0], g[1:]
        print(f"  QOLADI  {keep['source_ref']}  (id {keep['id']}, {keep['status']})")
        for d in drop:
            print(f"  o'chadi {d['source_ref']}  (id {d['id']}, {d['status']})")
        print()

    if not args.apply:
        print("Ko'rish rejimi. O'chirish uchun: --apply")
        return 0

    removed = 0
    for g in groups:
        for d in g[1:]:
            path = d["image_path"]
            conn.execute("DELETE FROM question_bank_v2 WHERE id=?", (d["id"],))
            if path and os.path.exists(path):
                os.remove(path)
            removed += 1
    conn.commit()
    print(f"{removed} ta takror o'chirildi (rasmlari bilan).")

    fixed = reconcile_ledger(conn)
    print(f"{fixed} ta betning ledger soni tenglashtirildi." if fixed
          else "Ledger sonlari o'zgarishsiz.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
