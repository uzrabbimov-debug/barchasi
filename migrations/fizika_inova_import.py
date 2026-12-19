# -*- coding: utf-8 -*-
"""INOVA savollarini Fizika test bazasiga yozadi va eski savollarni nashrdan oladi.

Oldin: `migrations/fizika_inova_taksonomiya.py --yoz` (143 mavzu, qism, usul).
Kirish:
    data/fanlar/fizika/03_test_baza/inova_savollar.jsonl   (tools/qbank/inova_ajrat.py)
    data/fanlar/fizika/03_test_baza/inova_rasm_natija.json (tools/qbank/inova_rasm.py)

NASHR QARORI ajratuvchida bir marta hisoblangan (`nashr`,
`yashirish_sabablari`). Bu skript unga faqat ikki texnik shart qo'shadi:
savol rasmi tayyor bo'lishi va variant harflari aniq bo'lishi. Yashirilgan
savol ham bazaga yoziladi (`is_published=0`) — ekspert uni ko'radi.

Eski savollar (`source='bank:*'`, eski `fz0*` mavzularda) O'CHIRILMAYDI:
`is_published=0`. `test_attempts` tarixi joyida qoladi.

Idempotent: kalit `tests.source='inova:<canonical_id>:<n>'`. Qayta
ishga tushirilsa mavjud qator yangilanadi.

    python migrations/fizika_inova_import.py           # quruq
    python migrations/fizika_inova_import.py --yoz     # zaxira + yozadi
    python migrations/fizika_inova_import.py --qaytar  # eski savollarni qaytaradi, inova:* ni yashiradi
"""
from __future__ import annotations

import argparse
import collections
import io
import json
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ))
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

from migrations._zaxira import BAZA, hisobot, qatorlar, solishtir, zaxira_ol  # noqa: E402
from migrations.fizika_inova_taksonomiya import (  # noqa: E402
    ESKI_KOD, FIZIKA, KOD, QISM_OFFSET, usul_nomi)

PAPKA = ILDIZ / "data" / "fanlar" / "fizika" / "03_test_baza"
SAVOLLAR = PAPKA / "inova_savollar.jsonl"
RASMLAR = PAPKA / "inova_rasm_natija.json"
HISOBOT = PAPKA / "inova_import_hisobot.json"
QAYTARISH = Path(__file__).with_name("fizika_inova_import_qaytarish.json")

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


# ── matn: bot kartasi zaxirasi, qidiruv va AI konteksti uchun ────────
def makro_kengaytir(s: str) -> str:
    """Mavzuga xos MATN makrolari — Unicode kartada o'qiladigan shaklga."""
    s = re.sub(r"\\yadm\{([^{}]*)\}\{([^{}]*)\}\{([^{}]*)\}",
               r"{}^{\1}_{\2}\\mathrm{\3}", s)
    s = re.sub(r"\\yad\{([^{}]*)\}\{([^{}]*)\}\{([^{}]*)\}",
               r"${}^{\1}_{\2}\\mathrm{\3}$", s)
    s = s.replace("\\checkmark", "✓")
    s = re.sub(r"\\newline\b", "\n", s)
    s = re.sub(r"\\(?:quad|qquad)\b", " ", s)
    s = s.replace("\\ldots", "…")
    s = s.replace("``", "«").replace("''", "»")
    return s


def matn(s: str) -> str:
    import bank_to_bot as B

    s = B.matn_tozala(makro_kengaytir(s or ""))
    s = re.sub(r"\\\[(.*?)\\\]", r"$\1$", s, flags=re.S)
    return re.sub(r"\n{3,}", "\n\n", s).strip()


def yechim_matni(yechim: list) -> str:
    qatorlar_ = []
    for sar, tana in yechim:
        t = matn(tana)
        if not t:
            continue
        sar = (sar or "").strip().rstrip(".")
        qatorlar_.append(("%s: %s" % (sar.capitalize(), t)) if sar else t)
    return "\n".join(qatorlar_)


RASM_HARF = re.compile(r"(?<![A-Za-z0-9\\])([A-E])\)")
# `\foreach \i/\dx in {A/0, B/3.4, C/6.8}` — variant yorlig'i ro'yxat bandida
FOREACH_ROYXAT = re.compile(r"\\foreach\b[^{]*\bin\s*\{")
FOREACH_HARF = re.compile(r"(?:^|[{,/])\s*([A-E])\s*(?=[/,}])")
# Variant harflari PNG ichida — matndan o'qib bo'lmaydi. Rasm ko'z bilan
# tekshirilgan (2026-09-13); yangi yozuv faqat shunday tekshiruvdan keyin.
KOZDA_TASDIQLANGAN = {
    "INNOVA_091_121": "ABCD",   # sxema + 4 ta montaj rasmi A)–D)
}


def _foreach_harflari(s: str) -> set[str]:
    harflar = set()
    for m in FOREACH_ROYXAT.finditer(s):
        chuqur, i = 1, m.end()
        while i < len(s) and chuqur:
            chuqur += {"{": 1, "}": -1}.get(s[i], 0)
            i += 1
        harflar |= set(FOREACH_HARF.findall(s[m.end() - 1:i]))
    return harflar


def variantlar(y: dict) -> tuple[list[dict], str | None]:
    """(options, muammo). Variant rasmda bo'lsa harflar chizma va savol
    matnidan (jadval qatori `A) &`, `A) \\quad B)`) olinadi.

    Qabul sharti: harflar A dan UZLUKSIZ, kamida 4 ta va javob ular
    ichida — aks holda chizmadagi nuqta nomi (A, B) variant deb o'tadi.
    """
    if not y["variant_rasmda"]:
        return [{"id": v["id"], "text": matn(v["tex"])} for v in y["variantlar"]], None
    kalit = "%s_%03d" % (y.get("canonical_id"), y.get("n") or 0)
    if kalit in KOZDA_TASDIQLANGAN:
        harflar = list(KOZDA_TASDIQLANGAN[kalit])
        if y.get("javob") not in harflar:
            return [], "variant_harflari_aniqlanmadi"
        return [{"id": h, "text": "(rasmda)"} for h in harflar], None
    chizma = " ".join(y["chizmalar"])
    harflar = sorted(set(RASM_HARF.findall(chizma))
                     | set(RASM_HARF.findall(y.get("stem_tex", "")))
                     | _foreach_harflari(chizma)
                     | {v["id"] for v in y["variantlar"]})
    if (len(harflar) < 4 or harflar != list("ABCDEF"[:len(harflar)])
            or y.get("javob") not in harflar):
        return [], "variant_harflari_aniqlanmadi"
    matnli = {v["id"]: matn(v["tex"]) for v in y["variantlar"]}
    return [{"id": h, "text": matnli.get(h) or "(rasmda)"} for h in harflar], None


def reja(conn: sqlite3.Connection) -> dict:
    yozuvlar = [json.loads(q) for q in io.open(SAVOLLAR, encoding="utf-8")]
    rasmlar = json.load(io.open(RASMLAR, encoding="utf-8"))
    c = conn.cursor()

    mavzu = {}
    for (kod, tid) in c.execute(
            "SELECT code, id FROM topics WHERE subject_id=? AND code LIKE 'fzi!_%' ESCAPE '!'",
            (FIZIKA,)):
        mavzu[kod] = tid
    if len(mavzu) != 143:
        raise SystemExit("Avval taksonomiya: fzi_* mavzular %d ta (143 kutilgan)" % len(mavzu))
    usul = {}
    for tid, src, sid, mid, nom in c.execute(
            "SELECT s.topic_id, s.source_id, s.id, m.id, m.name FROM subtopics s "
            "JOIN method_types m ON m.subtopic_id=s.id "
            "WHERE s.source_id BETWEEN ? AND ?", (QISM_OFFSET + 1, QISM_OFFSET + 143)):
        usul[(src - QISM_OFFSET, nom)] = mid

    qatorlar_ = []
    for y in yozuvlar:
        n = y["raqam_mavzu"]
        tid = mavzu[KOD % n]
        mid = usul.get((n, usul_nomi(y.get("misolturi"))))
        opts, muammo = variantlar(y)
        sabab = list(y["yashirish_sabablari"])
        if muammo:
            sabab.append(muammo)
        if mid is None:
            sabab.append("usul_topilmadi")
        kalit = "%s_%03d" % (y["canonical_id"], y["n"])
        r = rasmlar.get(kalit, {})
        rasm = r.get("yol") if r.get("ok") and not r.get("overflow") else None
        if rasm is None or not (ILDIZ / rasm).exists():
            sabab.append("rasm_yoq")
            rasm = None
        izoh = yechim_matni(y["yechim"])
        qatorlar_.append({
            "source": "inova:%s:%d" % (y["canonical_id"], y["n"]),
            "topic_id": tid, "method_type_id": mid,
            "question_text": "\n\n".join(
                x for x in (matn(y["stem_tex"]), matn(y.get("keyin_tex", ""))) if x
            ) or "Rasmdagi savol",
            "options": opts, "correct_option_id": y.get("javob") or "",
            "explanation": izoh, "difficulty": 0.5 if y.get("yulduz") else 0.0,
            "image_path": rasm, "is_published": 0 if sabab else 1,
            "_sabab": sabab, "_kalit": kalit,
        })
    return {"qatorlar": qatorlar_}


def yoz(conn: sqlite3.Connection, r: dict) -> tuple[dict, dict]:
    c = conn.cursor()
    h = collections.Counter()
    for q in r["qatorlar"]:
        row = c.execute("SELECT id FROM tests WHERE source=?", (q["source"],)).fetchone()
        qiymat = (q["topic_id"], q["method_type_id"], q["question_text"],
                  json.dumps(q["options"], ensure_ascii=False), q["correct_option_id"],
                  q["explanation"], q["difficulty"], q["image_path"], q["is_published"])
        if row:
            c.execute("""UPDATE tests SET topic_id=?, method_type_id=?, question_text=?,
                         options=?, correct_option_id=?, explanation=?, difficulty=?,
                         image_path=?, is_published=?, answer_kind='mcq'
                         WHERE id=?""", qiymat + (row[0],))
            h["yangilandi"] += 1
        else:
            c.execute("""INSERT INTO tests (topic_id, method_type_id, question_text, options,
                         correct_option_id, explanation, difficulty, image_path, is_published,
                         source, answer_kind, is_premium_only, is_ai_generated,
                         total_attempts, correct_attempts, created_at)
                         VALUES (?,?,?,?,?,?,?,?,?,?,'mcq',0,0,0,0,datetime('now'))""",
                      qiymat + (q["source"],))
            h["yangi"] += 1
        h["nashr" if q["is_published"] else "yashirin"] += 1

    # Eski Fizika savollari — nashrdan
    eski_tid = [t for t, kod in c.execute(
        "SELECT id, code FROM topics WHERE subject_id=?", (FIZIKA,)) if ESKI_KOD.match(kod or "")]
    qaytarish = {"eski_nashrdan_olindi": []}
    if eski_tid:
        ph = ",".join("?" * len(eski_tid))
        idlar = [x[0] for x in c.execute(
            "SELECT id FROM tests WHERE is_published=1 AND source NOT LIKE 'inova:%%' "
            "AND topic_id IN (%s)" % ph, eski_tid)]
        for i in range(0, len(idlar), 500):
            bolak = idlar[i:i + 500]
            c.execute("UPDATE tests SET is_published=0 WHERE id IN (%s)"
                      % ",".join("?" * len(bolak)), bolak)
        qaytarish["eski_nashrdan_olindi"] = idlar
        h["eski_nashrdan_olindi"] = len(idlar)
    return dict(h), qaytarish


def darvoza(conn: sqlite3.Connection, r: dict) -> list[str]:
    c = conn.cursor()
    xato = []
    kutilgan = sum(1 for q in r["qatorlar"] if q["is_published"])
    nashr = c.execute("SELECT count(*) FROM tests WHERE source LIKE 'inova:%' AND is_published=1"
                      ).fetchone()[0]
    if nashr != kutilgan:
        xato.append("nashr %d != kutilgan %d" % (nashr, kutilgan))
    jami = c.execute("SELECT count(*) FROM tests WHERE source LIKE 'inova:%'").fetchone()[0]
    if jami != len(r["qatorlar"]):
        xato.append("inova savollar %d != %d" % (jami, len(r["qatorlar"])))
    for kod, n in c.execute(
            "SELECT t.code, count(s.id) FROM topics t LEFT JOIN tests s ON s.topic_id=t.id "
            "AND s.is_published=1 WHERE t.subject_id=? AND t.code LIKE 'fzi!_%' ESCAPE '!' "
            "GROUP BY t.id", (FIZIKA,)):
        if n == 0:
            xato.append("%s: nashr qilingan savol yo'q" % kod)
    for tid, opts, kalit, mid, rasm, src in c.execute(
            "SELECT id, options, correct_option_id, method_type_id, image_path, source "
            "FROM tests WHERE source LIKE 'inova:%' AND is_published=1"):
        ids = [o["id"] for o in json.loads(opts)]
        if kalit not in ids:
            xato.append("%s: kalit variantlarda yo'q" % src)
        if len(set(ids)) != len(ids) or len(ids) < 2:
            xato.append("%s: variant harflari buzuq" % src)
        if mid is None:
            xato.append("%s: method_type_id yo'q" % src)
        if not rasm or not (ILDIZ / rasm).exists():
            xato.append("%s: rasm fayli yo'q" % src)
    eski = c.execute(
        "SELECT count(*) FROM tests s JOIN topics t ON t.id=s.topic_id "
        "WHERE t.subject_id=? AND s.is_published=1 AND s.source NOT LIKE 'inova:%'",
        (FIZIKA,)).fetchone()[0]
    if eski:
        xato.append("Fizikada eski nashr savol qoldi: %d" % eski)
    return xato


def qaytar(conn: sqlite3.Connection) -> None:
    if not QAYTARISH.exists():
        raise SystemExit("Qaytarish fayli yo'q: %s" % QAYTARISH)
    q = json.load(io.open(QAYTARISH, encoding="utf-8"))
    c = conn.cursor()
    idlar = q["eski_nashrdan_olindi"]
    for i in range(0, len(idlar), 500):
        bolak = idlar[i:i + 500]
        c.execute("UPDATE tests SET is_published=1 WHERE id IN (%s)"
                  % ",".join("?" * len(bolak)), bolak)
    c.execute("UPDATE tests SET is_published=0 WHERE source LIKE 'inova:%'")
    print("qaytarildi: eski %d savol nashrga; inova:* yashirildi" % len(idlar))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--yoz", action="store_true")
    ap.add_argument("--qaytar", action="store_true")
    ap.add_argument("--baza", default=str(BAZA))
    a = ap.parse_args()

    if a.yoz or a.qaytar:
        print("zaxira:", zaxira_ol(a.baza))
    conn = sqlite3.connect(a.baza)
    ustunlar = [x[1] for x in conn.execute("PRAGMA table_info(tests)")]
    if "image_path" not in ustunlar:
        # bot/database.py::init_db ham qo'shadi; skript botsiz ham ishlasin
        conn.execute("ALTER TABLE tests ADD COLUMN image_path VARCHAR(256)")
        conn.commit()
    oldin = qatorlar(conn)
    conn.execute("BEGIN")
    try:
        if a.qaytar:
            qaytar(conn)
            xato = []
        else:
            r = reja(conn)
            h, q = yoz(conn, r)
            print("natija:", h)
            sabablar = collections.Counter(s for x in r["qatorlar"] for s in x["_sabab"])
            print("yashirish sabablari:", dict(sabablar))
            xato = darvoza(conn, r)
            if a.yoz:
                io.open(QAYTARISH, "w", encoding="utf-8").write(json.dumps(q))
                io.open(HISOBOT, "w", encoding="utf-8").write(json.dumps(
                    [{"kalit": x["_kalit"], "source": x["source"], "sabab": x["_sabab"]}
                     for x in r["qatorlar"] if x["_sabab"]],
                    ensure_ascii=False, indent=1))
    except BaseException:
        conn.rollback()
        raise
    if xato:
        conn.rollback()
        print("DARVOZA: FAIL (%d)" % len(xato))
        for x in xato[:40]:
            print("  -", x)
        return 1
    keyin = qatorlar(conn)
    kamaydi = solishtir(oldin, keyin)
    if kamaydi:
        conn.rollback()
        print("TO'XTADI — qatorlar kamaydi:", kamaydi)
        return 2
    if a.yoz or a.qaytar:
        conn.commit()
        print(hisobot(oldin, keyin))
    else:
        conn.rollback()
        print("DARVOZA: PASS (quruq — hech narsa yozilmadi; --yoz bilan yozing)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
