# -*- coding: utf-8 -*-
"""Savol banki holati — Must Haves mezonlarini o'lchaydi.

`gates.py` dan farqi: darvozalar **strukturaviy invariantlarni** tekshiradi
va buzilsa `exit 1` beradi (partiya rad etiladi). Bu yerda esa maslahat
xarakteridagi o'lchovlar: qamrov foizi, sifat ko'rsatkichlari va
**mazmuniy evristikalar** (o'lchov birligi bor-yo'qligi kabi).

Nega ajratilgan: `gates.py` o'z izohida aniq aytadi — «Darvozalar savolning
MAZMUNIY to'g'riligini tekshirmaydi». O'lchov birligi evristikasi sifat
savollarida, nisbat javoblarida va o'lchamsiz kattaliklarda (μ, η, n)
yolg'on-ijobiy beradi. Uni qattiq darvozaga qo'yish agentlarni «chetlab
o'tish uchun izoh yozish» odatiga o'rgatardi va haqiqiy darvozalarga
ishonchni pasaytirardi.

    python tools/qbank/qbank_holat.py --subject fizika
    python tools/qbank/qbank_holat.py --egasiz
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
# `migrations` paketi loyiha ildizidan import qilinadi (xlsx yo'li uchun)
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import subject as S  # noqa: E402

DB_PATH = Path("data/ai_ustoz.db")

# O'lchov birligi izlari: savol matnida «(m/s)», «(N)», «necha metr» kabi
# ko'rsatma bo'lishi kutiladi.
BIRLIK = re.compile(
    r"\(\s*(m|s|kg|g|N|J|W|A|V|Ω|Om|Pa|K|C|Гц|Hz|mol|m/s|km/soat|m/s\^?2|"
    r"kg/m\^?3|g/sm\^?3|kPa|MPa|mA|kV|mkF|nF|eV|MeV|Tl|Vb|lm|lk|marta)\s*\)"
    r"|necha\s+(metr|sekund|kilogramm|nyuton|joul|vatt|amper|volt)"
    r"|birligi|o'lchov", re.IGNORECASE)

# Sifat (raqamsiz) savollari — birlik kutilmaydi
SIFAT = re.compile(
    r"qanday o'zgaradi|nima uchun|taqqoslang|to'g'ri mulohaza|"
    r"qaysi (jism|grafik|holat|nuqta)|o'zgarmaydi|necha marta|nisbat",
    re.IGNORECASE)


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=120)
    conn.row_factory = sqlite3.Row
    return conn


def _foiz(a: int, b: int) -> str:
    return f"{100 * a / b:.1f}%" if b else "—"


def _belgi(shart: bool) -> str:
    return "OK  " if shart else "FAIL"


def holat(subject_id: int) -> int:
    conn = db()
    try:
        fan = S.fan(subject_id)
        print(f"═══ {fan.nom} (subject_id={subject_id}) ═══\n")

        jami = conn.execute(
            "SELECT count(*) FROM question_bank_v2 WHERE subject_id=?",
            (subject_id,)).fetchone()[0]
        mock = conn.execute(
            """SELECT count(*) FROM question_bank_v2
                WHERE subject_id=? AND source_kind=?""",
            (subject_id, f"{fan.papka}_mock" if fan.papka == "fizika" else "mock"),
        ).fetchone()[0]
        passed = conn.execute(
            """SELECT count(*) FROM question_bank_v2
                WHERE subject_id=? AND status='qc_passed'""", (subject_id,)).fetchone()[0]
        human = conn.execute(
            """SELECT count(*) FROM question_bank_v2
                WHERE subject_id=? AND status='needs_human'""", (subject_id,)).fetchone()[0]

        print(f"  savollar jami        : {jami}")
        print(f"    — mock manbadan    : {mock}")
        print(f"    — qc_passed        : {passed}  ({_foiz(passed, jami)})")
        print(f"    — needs_human      : {human}  ({_foiz(human, jami)})")

        # Biriktirish
        usulli = conn.execute(
            """SELECT count(*) FROM question_bank_v2
                WHERE subject_id=? AND method_type_id IS NOT NULL""",
            (subject_id,)).fetchone()[0]
        taksonomiyasiz = conn.execute(
            """SELECT count(*) FROM question_bank_v2
                WHERE subject_id=? AND (topic_id IS NULL OR subtopic_id IS NULL)""",
            (subject_id,)).fetchone()[0]
        print(f"\n  {_belgi(taksonomiyasiz == 0)} mavzu+qism mavzu to'liq : "
              f"{jami - taksonomiyasiz}/{jami}")
        print(f"  {_belgi(jami and usulli / jami >= 0.95)} usulga biriktirilgan   : "
              f"{usulli}/{jami}  ({_foiz(usulli, jami)}, mezon >=95%)")

        # Javob va QC
        javobsiz = conn.execute(
            """SELECT count(*) FROM question_bank_v2
                WHERE subject_id=? AND status='qc_passed'
                  AND (answer_key IS NULL OR answer_key='')""", (subject_id,)).fetchone()[0]
        qc_ok = conn.execute(
            """SELECT count(*) FROM question_bank_v2
                WHERE subject_id=? AND status='qc_passed' AND qc_answer='pass'""",
            (subject_id,)).fetchone()[0]
        print(f"  {_belgi(javobsiz == 0)} qc_passed da javob bor  : "
              f"{passed - javobsiz}/{passed}")
        print(f"  {_belgi(qc_ok == passed)} qc_answer='pass'       : {qc_ok}/{passed}")
        print(f"  {_belgi(jami and human / jami <= 0.05)} needs_human ulushi     : "
              f"{_foiz(human, jami)}  (mezon <=5%)")

        # Ochiq savollar va chizma
        ochiq = conn.execute(
            """SELECT count(*) FROM question_bank_v2
                WHERE subject_id=? AND answer_kind='ochiq'""", (subject_id,)).fetchone()[0]
        tikz = conn.execute(
            """SELECT count(*) FROM question_bank_v2
                WHERE subject_id=? AND figure_kind='tikz'""", (subject_id,)).fetchone()[0]
        print(f"\n  ochiq javobli savol  : {ochiq}")
        print(f"  TikZ chizmali savol  : {tikz}")

        # Rasm papkasi
        notogri = conn.execute(
            """SELECT count(*) FROM question_bank_v2
                WHERE subject_id=? AND image_path IS NOT NULL
                  AND replace(image_path,'\\','/') NOT LIKE ?""",
            (subject_id, f"%/{fan.papka}/%")).fetchone()[0]
        print(f"  {_belgi(notogri == 0)} rasm fan papkasida     : "
              f"noto'g'ri {notogri} ta")

        # xlsx <-> baza usullari
        if subject_id == 4:
            try:
                import openpyxl
                from migrations.seed_physics_full import XLSX
                wb = openpyxl.load_workbook(XLSX, read_only=True)
                xlsx_n = sum(1 for r in list(
                    wb["Misol turlari"].iter_rows(values_only=True))[1:]
                    if r[0] is not None and r[5])
                wb.close()
                baza_n = conn.execute(
                    """SELECT count(*) FROM method_types m JOIN topics t ON t.id=m.topic_id
                        WHERE t.subject_id=4""").fetchone()[0]
                print(f"  {_belgi(baza_n == xlsx_n)} usullar xlsx<->baza    : "
                      f"{baza_n} / {xlsx_n}")
            except Exception as e:                       # noqa: BLE001
                print(f"  ??   usullar xlsx<->baza    : o'qib bo'lmadi ({e})")

        # Ledger
        r = conn.execute(
            """SELECT count(*) jami, sum(status='done') done FROM qbank_pages
                WHERE source_kind='fizika_mock'""").fetchone()
        if r["jami"]:
            print(f"\n  ledger: {r['done'] or 0} / {r['jami']} birlik tugallangan")

        # ── Maslahat qatlami: o'lchov birligi (DARVOZA EMAS) ──
        shubhali = []
        for row in conn.execute(
            """SELECT id, stem_text, options_json FROM question_bank_v2
                WHERE subject_id=? AND status='qc_passed' AND answer_kind='mcq'""",
            (subject_id,)):
            matn = row["stem_text"] or ""
            if SIFAT.search(matn) or BIRLIK.search(matn):
                continue
            try:
                variantlar = " ".join(json.loads(row["options_json"] or "{}").values())
            except (TypeError, ValueError):
                variantlar = ""
            if not BIRLIK.search(variantlar) and not re.search(r"[a-zA-Z]", variantlar):
                shubhali.append(row["id"])
        print(f"\n  maslahat — o'lchov birligi ko'rinmagan savollar: {len(shubhali)}")
        if shubhali[:8]:
            print(f"    id: {shubhali[:8]}")
        print("    (bu DARVOZA emas — sifat savollari va o'lchamsiz kattaliklarda "
              "yolg'on-ijobiy beradi)")
        return 0
    finally:
        conn.close()


def egasiz() -> int:
    """Diskda bor, bazada yo'q rasm fayllari."""
    conn = db()
    try:
        bazada = set()
        for r in conn.execute(
                "SELECT image_path FROM question_bank_v2 WHERE image_path IS NOT NULL"):
            bazada.add(Path(str(r["image_path"]).replace("\\", "/")).name)
    finally:
        conn.close()

    jami = 0
    for papka in sorted(S.papkalar()):
        yo_l = S.RASM_ILDIZ / papka
        if not yo_l.exists():
            continue
        yetim = [p.name for p in yo_l.iterdir() if p.is_file() and p.name not in bazada]
        jami += len(yetim)
        print(f"  {papka:<12} egasiz: {len(yetim)}")
        for nom in yetim[:5]:
            print(f"      {nom}")
    ildizda = [p.name for p in S.RASM_ILDIZ.iterdir()
               if p.is_file()] if S.RASM_ILDIZ.exists() else []
    print(f"  ildizda qolgan fayl : {len(ildizda)}")
    return 1 if jami else 0


def main() -> int:
    for oqim in (sys.stdout, sys.stderr):
        try:
            oqim.reconfigure(encoding="utf-8")
        except (AttributeError, OSError):
            pass

    p = argparse.ArgumentParser(description="Savol banki holati")
    p.add_argument("--subject", default=None, help="fan papkasi: matematika | fizika")
    p.add_argument("--egasiz", action="store_true")
    a = p.parse_args()

    if a.egasiz:
        return egasiz()
    if not a.subject:
        p.print_help()
        return 1
    idlar = S.id_papka_boyicha(a.subject)
    if not idlar:
        raise SystemExit(f"Noma'lum fan: {a.subject}. Mavjud: {sorted(S.papkalar())}")
    for sid in idlar:
        holat(sid)
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
