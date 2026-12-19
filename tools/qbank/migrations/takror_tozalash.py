# -*- coding: utf-8 -*-
"""Aynan bir xil savollardan bittasini qoldiradi.

Foydalanuvchi qoidasi: «Matni sonlari birga bir bo'lgan dublikat
savollardan faqat bittasini bazaga qo'sh. Agar matn bir xil bo'lib sonlar
farq qilsa ularni bazaga qo'shaver.»

`fizika_import.find_duplicate` importda ishlaydi, lekin u `dedup_key`
(normallashtirilgan `latex_body` + javob) ga tayanadi. Ikki manba bir
savolni BIR OZ boshqacha tersa (variant soni 4 va 5, LaTeX bezagi
boshqacha) kalit farq qiladi va takror o'tib ketadi — `tg-46` shunday
holatni topdi.

Bu vosita esa MATN darajasida solishtiradi va qat'iy shart qo'yadi:
normallashtirilgan savol matni, javob kaliti VA variantlar to'plami
uchchalasi ham aynan mos kelishi kerak.

Normallashtirishda `^` va `_` ATAYLAB saqlanadi: aks holda `10^{2}` va
`102` bir xil ko'rinardi va daraja yo'qolgan savol (`tg-33` topgan
nuqson) sog' savolning takrori deb o'chirilardi.

Qaysi nusxa QOLADI — ko'proq ma'lumotga ega bo'lgani:
`qc_passed` > usuli bor > manba raqami bor > chizmasi bor > eski `id`.
"""
import json
import re
import shutil
import sqlite3
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gates as G  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[3]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
CHIZMA = re.compile(r"\\begin\{tikzpicture\}|\\shakl|\\includegraphics")


def norm(s: str) -> str:
    s = (s or "").lower()
    s = re.sub(r"['`‘’ʻʼ]", "'", s)
    s = re.sub(r"\\[a-z]+", "", s)
    s = re.sub(r"[^0-9a-zа-яё^_]+", " ", s)
    return " ".join(s.split())


def variantlar(oj: str):
    try:
        o = json.loads(oj or "{}")
    except (ValueError, TypeError):
        return None
    if not isinstance(o, dict):
        return None
    return tuple(sorted((k, norm(str(v))) for k, v in o.items()))


def ball(r: sqlite3.Row) -> tuple:
    """Katta = yaxshiroq. Teng bo'lsa kichik `id` yutadi."""
    return (r["status"] == "qc_passed",
            r["method_type_id"] is not None,
            r["source_number"] is not None,
            bool(CHIZMA.search(r["latex_body"] or "")),
            -r["id"])


def main(yoz: bool) -> int:
    con = sqlite3.connect(BAZA, timeout=120)
    con.row_factory = sqlite3.Row
    guruh = defaultdict(list)
    for r in con.execute(
        "SELECT id, status, source_pdf, source_number, stem_text, answer_key,"
        " options_json, method_type_id, latex_body, needs_human_reason"
        " FROM question_bank_v2 WHERE subject_id = 4"
    ):
        kalit = norm(r["stem_text"])
        if len(kalit) < 40:      # juda qisqa matn ishonchsiz
            continue
        guruh[(kalit, (r["answer_key"] or "").strip(),
               variantlar(r["options_json"]))].append(r)

    # Guruhni RAD ETADIGAN shartlar. Ular bo'lmasa vosita turli savollarni
    # takror deb o'chirardi:
    #   «Zanjirning K va L nuqtalari orasidagi umumiy» — to'rtta AR
    #   savolning matni bir joyda kesilgan, javob variantlari esa
    #   `1,2,3,4` (chizmadagi sxemaga ishora). Matn bo'yicha ular aynan
    #   bir xil ko'rinadi, aslida esa to'rt xil zanjir.
    ochiriladi = []
    rad = 0
    for a in guruh.values():
        if len(a) < 2:
            continue
        # 1) Matni kesilgan bo'lsa — solishtirish ishonchsiz.
        if any(G.MATN_DEFIS.search((x["stem_text"] or "").strip())
               or G.MATN_UZILGAN.search((x["stem_text"] or "").strip())
               for x in a):
            rad += 1
            continue
        # 2) Savol chizmaga tayansa — farq matnda emas, RASMDA bo'lishi
        #    mumkin. Bunday guruhga tegilmaydi.
        if any(CHIZMA.search(x["latex_body"] or "")
               or G.CHIZMAGA_MUROJAAT.search(x["stem_text"] or "")
               or "chizma" in (x["needs_human_reason"] or "")
               for x in a):
            rad += 1
            continue
        # 3) Variantlar mazmunsiz bo'lsa (`1,2,3,4` — chizmaga ishora),
        #    ular savollarni ajratmaydi.
        v = variantlar(a[0]["options_json"]) or ()
        if v and all(re.fullmatch(r"\d{1,2}", q) for _, q in v):
            rad += 1
            continue
        a = sorted(a, key=ball, reverse=True)
        ochiriladi.extend(a[1:])
        print("qoladi id=%s (%s) | o'chadi: %s"
              % (a[0]["id"], a[0]["status"],
                 ", ".join("%s(%s)" % (x["id"], x["status"]) for x in a[1:])))

    print("\nguruh: %d | o'chiriladigan qator: %d"
          % (sum(1 for v in guruh.values() if len(v) > 1), len(ochiriladi)))
    if not yoz:
        print("(quruq yurish — yozish uchun --yoz)")
        return 0
    if not ochiriladi:
        return 0

    # `VACUUM INTO` mavjud faylga yozmaydi — bir kunda ikkinchi marta
    # ishlatilsa nom to'qnashadi va migratsiya yiqilardi.
    zaxira_papka = ILDIZ / "data" / "backup"
    zaxira_papka.mkdir(parents=True, exist_ok=True)
    zaxira = zaxira_papka / f"ai_ustoz_takror_{date.today():%Y%m%d}.db"
    n_z = 1
    while zaxira.exists():
        n_z += 1
        zaxira = (zaxira_papka
                  / f"ai_ustoz_takror_{date.today():%Y%m%d}_{n_z}.db")
    con.execute("VACUUM INTO ?", (str(zaxira),))
    print("zaxira:", zaxira)

    idlar = [x["id"] for x in ochiriladi]
    for i in range(0, len(idlar), 200):
        bolak = idlar[i:i + 200]
        qmark = ",".join("?" * len(bolak))
        con.execute(
            f"DELETE FROM question_bank_v2 WHERE id IN ({qmark})", bolak)
    con.commit()
    print("o'chirildi:", len(idlar))
    return 0


if __name__ == "__main__":
    raise SystemExit(main("--yoz" in sys.argv))
