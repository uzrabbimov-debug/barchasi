# -*- coding: utf-8 -*-
"""EKSPERT KO'RIK PAKETI — 200 mashq namunasi + 270 oraliq savol.

Ikkisi BITTA faylda, lekin BITTA ko'lmakka aralashtirilmaydi (1-band).
Har qatorda `REVIEW_SET` ustuni bor:

    PRACTICE_SAMPLE     — qat'iy urug'li 200 ta stratifikatsiyalangan namuna
    INTERMEDIATE_TEST   — 9 blokdagi 270 savolning HAMMASI

Nega ikkisini birga yuboramiz. Ekspertga ikki marta murojaat qilish
o'rniga bitta marta murojaat qilinadi, lekin qaror natijalari ALOHIDA
tahlil qilinadi: 200 ta namuna 2033 ta savol haqida STATISTIK xulosa
beradi, 270 ta oraliq savol esa o'zining TO'LIQ populyatsiyasi —
undan ekstrapolyatsiya qilinmaydi.

Ekspert ustunlari BO'SH qoladi. AI hech bir qarorni oldindan
to'ldirmaydi.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# Ekspert to'ldiradigan ustunlar — tartibi ataylab shunday: avval
# faktik to'g'rilik, keyin yaroqlilik, oxirida qaror.
EKSPERT_USTUNLARI = [
    "FACTUALLY_CORRECT",
    "ANSWER_CORRECT",
    "QUESTION_CLEAR",
    "OPTIONS_VALID",
    "TOPIC_MAPPING_CORRECT",
    "DIFFICULTY_CORRECT",
    "SUITABLE_FOR_PRACTICE",
    "SUITABLE_FOR_INTERMEDIATE",
    "ISSUE_TYPE",
    "CORRECTION_NEEDED",
    "EXPERT_COMMENT",
    "DECISION",
]

QARORLAR = ("APPROVE", "FIX", "REJECT", "REVIEW_REQUIRED")

MAZMUN_USTUNLARI = [
    "REVIEW_SET",
    "row_no",
    "question_id",
    "subject",
    "class",
    "topic_id",
    "topic_name",
    "question",
    "A", "B", "C", "D", "E",
    "matching_items",
    "correct_answer",
    "correct_answer_text",
    "source",
    "source_page",
    "source_quote",
    "difficulty_level_5",
    "difficulty_label",
    "difficulty_reason",
    "question_type",
    "construction_type",
    "intermediate_test_id",
    "intermediate_test_name",
    "intermediate_block",
    "original_order",
    "duplicate_group",
    "provenance_classification",
]


def namuna_200(bank, namuna_json: Path) -> list[dict]:
    """Mavjud 200 lik namunani bankdan qayta o'qiydi (CSV ga tayanmaydi)."""
    meta = json.loads(namuna_json.read_text(encoding="utf-8"))
    idlar = list(meta["savol_idlari"])
    belgi = ",".join("?" * len(idlar))
    qatorlar = {}
    for r in bank.execute(
            f"select id, sinf, topic_id, question_text, options_json,"
            f" correct_option_id, explanation, manba_prefiksi, manba_xom,"
            f" manba_fayl, tasnif, dublikat_guruhi from savollar"
            f" where id in ({belgi})", idlar):
        v = {str(o.get("id")): (o.get("text") or "")
             for o in json.loads(r["options_json"] or "[]")}
        qatorlar[r["id"]] = {
            "REVIEW_SET": "PRACTICE_SAMPLE",
            "question_id": r["id"],
            "subject": "tarix",
            "class": r["sinf"] or "",
            "topic_id": r["topic_id"],
            "question": r["question_text"],
            "A": v.get("A", ""), "B": v.get("B", ""),
            "C": v.get("C", ""), "D": v.get("D", ""), "E": v.get("E", ""),
            "matching_items": "",
            "correct_answer": r["correct_option_id"],
            "correct_answer_text": v.get(str(r["correct_option_id"]), ""),
            "source": r["manba_fayl"] or r["manba_xom"] or r["manba_prefiksi"],
            # Manba DOCX da bet raqami YO'Q — to'qilmaydi.
            "source_page": "",
            "source_quote": "",
            # Mashq savollarida 5 darajali qiymat manbada yo'q.
            "difficulty_level_5": "",
            "difficulty_label": "",
            "difficulty_reason": "",
            "question_type": "",
            "intermediate_test_id": "",
            "intermediate_test_name": "",
            "intermediate_block": "",
            "original_order": "",
            "duplicate_group": r["dublikat_guruhi"] or "",
            "provenance_classification": r["tasnif"],
        }
    # Namunadagi tartibni saqlaymiz.
    return [qatorlar[i] for i in idlar if i in qatorlar]


def oraliq_270(bank) -> list[dict]:
    qatorlar = []
    sql = """
      select k.test_id, k.tartib, t.sarlavha, t.mavzu_oraligi, s.*
        from oraliq_tarkib k
        join oraliq_test  t on t.test_id = k.test_id
        join oraliq_savol s on s.savol_id = k.savol_id
       order by k.test_id, k.tartib
    """
    for r in bank.execute(sql):
        bandlar = json.loads(r["bandlar_json"]) if r["bandlar_json"] else None
        qatorlar.append({
            "REVIEW_SET": "INTERMEDIATE_TEST",
            "question_id": r["savol_id"],
            "subject": "tarix",
            "class": r["sinf"] or "",
            "topic_id": r["topic_id"] or "",
            "question": r["savol_matni"],
            "A": r["variant_a"] or "", "B": r["variant_b"] or "",
            "C": r["variant_c"] or "", "D": r["variant_d"] or "",
            "E": r["variant_e"] or "",
            "matching_items": " | ".join(str(x) for x in bandlar) if bandlar else "",
            "correct_answer": r["kalit"],
            "correct_answer_text": r["kalit_matni"] or "",
            "source": r["manba_fayl"],
            "source_page": r["manba_bet"] or "",
            "source_quote": r["manba_iqtibos"] or "",
            "difficulty_level_5": r["daraja_5"] or "",
            "difficulty_label": r["daraja_5_yorlig"] or "",
            "difficulty_reason": r["daraja_5_sababi"] or "",
            "question_type": r["savol_turi"] or "",
            "intermediate_test_id": r["test_id"],
            "intermediate_test_name": r["sarlavha"],
            "intermediate_block": r["mavzu_oraligi"],
            "original_order": r["tartib"],
            "duplicate_group": "",
            "provenance_classification": r["tasnif"],
        })
    return qatorlar


def mavzu_nomlari(ish) -> dict:
    return {r[0]: r[1] for r in ish.execute(
        "select id, name_uz_lat from topics where subject_id=5")}


def qurilish_turlari(csv_yoli: Path) -> dict:
    """Mavjud 200 lik CSV dagi `construction_type` ni qayta ishlatamiz."""
    if not csv_yoli.exists():
        return {}
    return {int(q["question_id"]): q.get("construction_type", "")
            for q in csv.DictReader(io.open(csv_yoli, encoding="utf-8-sig"),
                                    delimiter=";")}


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--bank", default="data/rebuild/tarix_bank.db")
    p.add_argument("--ishchi", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--namuna", default="audit/tarix/namuna_metodologiyasi.json")
    p.add_argument("--eski-csv", default="audit/tarix/EXPERT_SAMPLE_200.csv")
    p.add_argument("--csv", default="audit/tarix/EXPERT_REVIEW_PACKAGE.csv")
    p.add_argument("--yoriqnoma", default="audit/tarix/EXPERT_REVIEW_YORIQNOMA.md")
    a = p.parse_args(argv)

    bank = sqlite3.connect(f"file:{a.bank}?mode=ro", uri=True)
    bank.row_factory = sqlite3.Row
    ish = sqlite3.connect(f"file:{a.ishchi}?mode=ro", uri=True)

    nomlar = mavzu_nomlari(ish)
    qurilish = qurilish_turlari(Path(a.eski_csv))

    qatorlar = namuna_200(bank, Path(a.namuna)) + oraliq_270(bank)
    for i, q in enumerate(qatorlar, 1):
        q["row_no"] = i
        q["topic_name"] = nomlar.get(q["topic_id"], "") if q["topic_id"] else ""
        q["construction_type"] = qurilish.get(q["question_id"], "") \
            if isinstance(q["question_id"], int) else q.get("question_type", "")
        for u in EKSPERT_USTUNLARI:
            q[u] = ""          # EKSPERT TO'LDIRADI — oldindan yozilmaydi

    yol = Path(a.csv)
    yol.parent.mkdir(parents=True, exist_ok=True)
    with open(yol, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=MAZMUN_USTUNLARI + EKSPERT_USTUNLARI,
                           delimiter=";", lineterminator="\n",
                           extrasaction="ignore")
        w.writeheader()
        w.writerows(qatorlar)

    toplam = Counter(q["REVIEW_SET"] for q in qatorlar)
    idlar = [q["question_id"] for q in qatorlar]
    assert len(idlar) == len(set(idlar)), "paketda takror savol id bor"

    # ── Yo'riqnoma ────────────────────────────────────────────────
    y = Path(a.yoriqnoma)
    y.write_text(YORIQNOMA.format(
        jami=len(qatorlar),
        mashq=toplam["PRACTICE_SAMPLE"],
        oraliq=toplam["INTERMEDIATE_TEST"],
        bloklar=bank.execute("select count(*) from oraliq_test").fetchone()[0],
        qarorlar=" · ".join(QARORLAR),
    ), encoding="utf-8")

    print(f"jami qator            : {len(qatorlar)}")
    for k, v in toplam.items():
        print(f"  {k:<18}: {v}")
    print(f"ustun                 : {len(MAZMUN_USTUNLARI + EKSPERT_USTUNLARI)}"
          f" ({len(EKSPERT_USTUNLARI)} tasi ekspert uchun, hammasi BO'SH)")
    bosh = sum(1 for q in qatorlar if q["DECISION"] != "")
    print(f"oldindan to'ldirilgan qaror: {bosh}")
    print(f"\n-> {yol}")
    print(f"-> {y}")
    return 0


YORIQNOMA = """# UZZEHN TARIX — EKSPERT KO'RIGI YO'RIQNOMASI

**Fayl:** `EXPERT_REVIEW_PACKAGE.csv` — {jami} qator.
Excel'da oching: ajratgich **nuqtali vergul (;)**, kodlash UTF-8.

## Faylda nima bor

| REVIEW_SET | Qator | Nima bu |
|---|---|---|
| `PRACTICE_SAMPLE` | {mashq} | 2033 ta mashq savolidan olingan NAMUNA |
| `INTERMEDIATE_TEST` | {oraliq} | {bloklar} ta oraliq blokning TO'LIQ tarkibi |

Ikkisi har xil maqsadda:

* **PRACTICE_SAMPLE** — bu namuna. Sizning qarorlaringiz qolgan 1833 ta
  savol haqida statistik xulosa chiqarish uchun ishlatiladi. Shuning
  uchun «shubhali» deb o'tkazib yubormang — har qatorga qaror qo'ying.
* **INTERMEDIATE_TEST** — bu namuna EMAS, to'liq to'plam. Bu yerdagi
  qaror faqat o'sha savolning o'ziga tegishli.

## Qaysi ustunlarni to'ldirasiz

Oxirgi 12 ta ustun bo'sh va faqat siz uchun. Qolganiga tegmang —
ular savolning kelib chiqishini saqlaydi.

| Ustun | Nima yoziladi |
|---|---|
| `FACTUALLY_CORRECT` | HA / YO'Q — faktlar to'g'rimi |
| `ANSWER_CORRECT` | HA / YO'Q — belgilangan kalit to'g'rimi |
| `QUESTION_CLEAR` | HA / YO'Q — savol bir ma'noli tushunilyaptimi |
| `OPTIONS_VALID` | HA / YO'Q — variantlar yaroqlimi (ikki to'g'ri javob yo'qmi) |
| `TOPIC_MAPPING_CORRECT` | HA / YO'Q — savol shu mavzuga tegishlimi |
| `DIFFICULTY_CORRECT` | HA / YO'Q / — (daraja yozilmagan bo'lsa chiziqcha) |
| `SUITABLE_FOR_PRACTICE` | HA / YO'Q — mavzu mashqi uchun yaroqlimi |
| `SUITABLE_FOR_INTERMEDIATE` | HA / YO'Q — oraliq nazorat uchun yaroqlimi |
| `ISSUE_TYPE` | muammo turi: fakt · kalit · ikki javob · noaniq · mavzu · imlo |
| `CORRECTION_NEEDED` | nimani tuzatish kerakligi, qisqa |
| `EXPERT_COMMENT` | erkin izoh |
| `DECISION` | **{qarorlar}** |

`DECISION` dan boshqa qiymat qabul qilinmaydi.

* `APPROVE` — hozircha shu holida ishlatsa bo'ladi;
* `FIX` — kichik tuzatishdan keyin yaroqli (nimani — `CORRECTION_NEEDED`);
* `REJECT` — ishlatilmasin;
* `REVIEW_REQUIRED` — qaror qilish uchun qo'shimcha manba kerak.

## Nima QILMAYSIZ

* Savol matnini, variantlarni yoki kalitni faylda **o'zgartirmang** —
  tuzatishni `CORRECTION_NEEDED` ustuniga yozing. Fayl qaytganda
  asl matn bilan solishtiriladi.
* `question_id` ustuniga tegmang — o'quvchilarning eski natijalari
  shu raqamga bog'langan.
* Qatorlarni o'chirmang va tartibini o'zgartirmang.

## Qaytganda nima bo'ladi

Fayl `tools/kontent_audit/ekspert_natija.py` bilan tekshiriladi:
qarorlar to'g'riligi, buzilgan qatorlar, statistika va muammo
klasterlari chiqariladi. **Hech narsa avtomatik nashr qilinmaydi** —
avval tahlil, keyin egasining qarori.
"""


if __name__ == "__main__":
    raise SystemExit(main())
