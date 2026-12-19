# -*- coding: utf-8 -*-
"""«Har mavzu 20 test» to'plamini bazaga yozadi (7-sinf, ikki kitob).

6-sinf uchun `tarix_har_mavzu_20_yukla.py` bor; bu — o'sha ishning 7-sinf
davomi. Ikki fayl: O'zbekiston tarixi (30 mavzu, 600 savol) va Jahon
tarixi (23 mavzu, 460 savol). Ikkalasi ham `fanlar/tarix/testlar/` da.

BOG'LASHDA TAXMIN YO'Q. Fayldagi mavzular soni va ketma-ketligi bazadagi
bo'lim bilan bir xil (71 -> 30 dars, 72 -> 23 dars), savol esa darsning
O'Z NOMI ostida turadi. Nom baza nomi bilan so'z darajasida solishtiriladi;
mos kelmasa migratsiya TO'XTAYDI — matn o'xshashligi bo'yicha bog'lash
o'lchanganda 54% aniqlik bergan va «test boshqa mavzuda» xatosining sababi
shu edi.

Kalit har mavzu oxirida (`1-A | 2-B | ...`). Kalit harfi variantlar orasida
bo'lmasa, savol TASHLANADI — siljigan kalit yolg'on javob demakdir.

Test qism mavzuga faqat `method_types` orqali bog'lanadi, shuning uchun
har mavzuning birinchi usul turi olinadi.

    python -m migrations.tarix_7sinf_har_mavzu_20_yukla --json   # deploy uchun
    python -m migrations.tarix_7sinf_har_mavzu_20_yukla          # quruq
    python -m migrations.tarix_7sinf_har_mavzu_20_yukla --yoz
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

BAZA = ILDIZ / "data" / "ai_ustoz.db"
FAN_ID = 5
TESTLAR = ILDIZ / "fanlar" / "tarix" / "testlar"
# Variantga keyingi savol matni qo'shilib ketgan bo'lsa — tashlanadi
# (`tools/qollanma/test_varaq.MAKS_VARIANT` bilan bir xil chegara).
MAKS_VARIANT = 180
# Nom mosligi chegarasi: ikki nomdan birining so'zlari shuncha ulushda
# ikkinchisida uchrashi shart. Ikki nom bir xil darsni ataydi, lekin
# so'z tartibi va imlosi farq qiladi («Kunchiqar mamlakat — Yaponiya
# o'rta asrlarda» / «O'rta asrlarda kunchiqar mamlakat — Yaponiya»).
NOM_CHEGARA = 0.6

KITOBLAR = (
    {"kalit": "7uz", "fayl": "7_sinf_ozbekiston_tarixi_har_mavzu_20_test.docx",
     "bolim": 71, "manba": "har-mavzu-20-7uz", "nom": "7-sinf O'zbekiston tarixi"},
    {"kalit": "7jahon", "fayl": "7_sinf_jahon_tarixi_har_mavzu_20_test.docx",
     "bolim": 72, "manba": "har-mavzu-20-7jahon", "nom": "7-sinf Jahon tarixi"},
)

# Serverda `python-docx` yo'q va docx fayllari ham bormaydi. Shuning
# uchun docx lokalda bir marta o'qilib, tayyor JSON deploy bilan boradi
# (6-sinfda ham shunday). JSON bo'lmasa — docx dan o'qiladi.
#     python -m migrations.tarix_7sinf_har_mavzu_20_yukla --json
TAYYOR = ILDIZ / "data" / "tarix_7sinf_har_mavzu_20.json"

PARAGRAF = re.compile(r"^\s*\d{1,2}(\s*[–—-]\s*\d{1,2})?\s*-?\s*§\s*\.?\s*")


def _norm(s: str) -> str:
    s = PARAGRAF.sub("", s)
    s = unicodedata.normalize("NFKD", s).lower().replace("‘", "'").replace("’", "'")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def _sozlar(s: str) -> set[str]:
    return {x for x in _norm(s).split() if len(x) > 2}


def _mos(fayl_nomi: str, db_nomi: str) -> bool:
    a, b = _sozlar(fayl_nomi), _sozlar(db_nomi)
    if not a or not b:
        return False
    # Ikki tomonlama: baza nomi qisqartirilgan bo'lishi mumkin
    # («Kirish» / «Kirish. O'rta asrlar tarixi va manbalari»).
    umumiy = len(a & b)
    return max(umumiy / len(a), umumiy / len(b)) >= NOM_CHEGARA


def _bloklar(kitob: dict) -> list[dict]:
    if TAYYOR.exists():
        return json.loads(TAYYOR.read_text(encoding="utf-8"))[kitob["kalit"]]
    import tarix_har_mavzu_20 as H                           # noqa: PLC0415
    return H.oqi(TESTLAR / kitob["fayl"])


def _kitob(db: sqlite3.Connection, kitob: dict, yoz: bool,
           mavjud: set[tuple[int, str]]) -> tuple[int, int, int]:
    bloklar = _bloklar(kitob)
    mavzular = [(r[0], r[1]) for r in db.execute(
        'SELECT id, name_uz_lat FROM topics WHERE subject_id=? AND section_no=? '
        'ORDER BY "order"', (FAN_ID, kitob["bolim"]))]
    print("\n== %s: faylda %d mavzu, bazada %d dars"
          % (kitob["nom"], len(bloklar), len(mavzular)))
    if len(bloklar) != len(mavzular):
        raise SystemExit("XATO: mavzular soni mos emas")

    qoshildi = tashlandi = takror = 0
    for b, (tid, dbnom) in zip(bloklar, mavzular):
        if not _mos(b["nom"], dbnom):
            raise SystemExit("XATO: %d-mavzu nomi mos emas\n  fayl: %s\n  baza: %s"
                             % (b["tartib"], b["nom"], dbnom))
        usul = db.execute(
            "SELECT id FROM method_types WHERE topic_id=? ORDER BY id LIMIT 1",
            (tid,)).fetchone()
        if usul is None:
            raise SystemExit("XATO: %d-mavzuda (%d) usul turi yo'q"
                             % (b["tartib"], tid))
        usul_id = usul[0]

        mavzuda = 0
        for s in b["savollar"]:
            kalit = (s.get("answer_key") or "").strip().upper()
            v = s.get("variantlar") or {}
            if (not kalit or kalit not in v or len(v) < 4
                    or any(len(x) > MAKS_VARIANT for x in v.values())):
                tashlandi += 1
                continue
            matn = s["matn"].strip()
            if (tid, matn) in mavjud:
                takror += 1
                continue
            variantlar = json.dumps(
                [{"id": h, "text": v[h]} for h in sorted(v)],
                ensure_ascii=False)
            if yoz:
                db.execute(
                    # `explanation` NOT NULL — manba izoh bermaydi,
                    # bo'sh satr yoziladi (yolg'on izoh to'qilmaydi).
                    "INSERT INTO tests (topic_id, question_text, options, "
                    "correct_option_id, explanation, difficulty, source, "
                    "is_premium_only, is_published, is_ai_generated, "
                    "method_type_id, answer_kind, total_attempts, "
                    "correct_attempts, created_at)"
                    " VALUES (?,?,?,?,'',0.0,?,0,1,0,?,'mcq',0,0,"
                    "CURRENT_TIMESTAMP)",
                    (tid, matn, variantlar, kalit,
                     "%s:%d-%d" % (kitob["manba"], b["tartib"], s["raqam"]),
                     usul_id))
            mavjud.add((tid, matn))
            qoshildi += 1
            mavzuda += 1
        print("%2d. %-50s topic %4d  +%2d"
              % (b["tartib"], dbnom[:50], tid, mavzuda))
    return qoshildi, tashlandi, takror


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--json", action="store_true",
                   help="docx dan o'qib deploy uchun JSON yozadi (lokal)")
    a = p.parse_args()

    if a.json:
        import tarix_har_mavzu_20 as H                        # noqa: PLC0415
        TAYYOR.write_text(json.dumps(
            {k["kalit"]: H.oqi(TESTLAR / k["fayl"]) for k in KITOBLAR},
            ensure_ascii=False), encoding="utf-8")
        print("Yozildi:", TAYYOR)
        return 0

    db = sqlite3.connect(BAZA)
    mavjud = {(r[0], r[1]) for r in db.execute(
        "SELECT topic_id, question_text FROM tests")}
    jami = tashlandi = takror = 0
    for kitob in KITOBLAR:
        q, t, r = _kitob(db, kitob, a.yoz, mavjud)
        jami += q
        tashlandi += t
        takror += r

    if a.yoz:
        db.commit()
        print("\nYozildi: %d savol qo'shildi" % jami)
    else:
        print("\nQuruq ishladi: %d savol qo'shilardi" % jami)
    print("Tashlandi (kalit/variant nuqsoni): %d, takror: %d" % (tashlandi, takror))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
