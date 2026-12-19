# -*- coding: utf-8 -*-
"""STRUKTURA TEKSHIRUVI — bazadagi savollarni qoida bo'yicha tekshiradi.

14-band validatorlari. Bu skript BAZANI O'QIYDI, YOZMAYDI.

Har savol uchun nuqson kodlari chiqadi. Kod — sabab, ball emas:
«AI ishonchi 97%» kabi soxta raqam berilmaydi (49-band).

Ishlatish:

    python tools/kontent_audit/tekshir.py --baza E:/soxb/testyangiloyiha/data/ai_ustoz.db \
        --fan 5 --chiqish audit/tarix/nuqsonlar.jsonl
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ── Nuqson kodlari (14-band) ──────────────────────────────────────
BOSH_SAVOL = "EMPTY_QUESTION"
BOSH_VARIANT = "EMPTY_OPTION"
KALIT_NOTOGRI = "INVALID_CORRECT_KEY"
VARIANT_DUBLIKAT = "DUPLICATE_OPTIONS"
KODLASH_BUZUQ = "BROKEN_ENCODING"
HTML_BUZUQ = "BROKEN_HTML"
LATEX_BUZUQ = "BROKEN_LATEX"
LATEX_SHUBHA = "LATEX_SUSPECT"
RASM_YOQ = "MISSING_IMAGE"
MAVZU_YOQ = "MISSING_TOPIC"
MAVZU_NOTOGRI = "INVALID_TOPIC"
FAN_NOTOGRI = "WRONG_SUBJECT"
ANIQ_DUBLIKAT = "DUPLICATE_EXACT"
YAQIN_DUBLIKAT = "DUPLICATE_NEAR"
MANBA_YOQ = "SOURCE_MISSING"
BET_YOQ = "SOURCE_PAGE_MISSING"
IZOH_YOQ = "EXPLANATION_MISSING"
JAVOB_MATNDA = "ANSWER_IN_STEM"
VARIANT_KAM = "TOO_FEW_OPTIONS"

# Jiddiylik (48-band). CRITICAL — bank uchun yaroqsiz.
JIDDIYLIK = {
    BOSH_SAVOL: "CRITICAL",
    KALIT_NOTOGRI: "CRITICAL",
    FAN_NOTOGRI: "CRITICAL",
    MAVZU_YOQ: "CRITICAL",
    MAVZU_NOTOGRI: "CRITICAL",
    BOSH_VARIANT: "CRITICAL",
    RASM_YOQ: "CRITICAL",
    VARIANT_KAM: "CRITICAL",
    ANIQ_DUBLIKAT: "HIGH",
    VARIANT_DUBLIKAT: "HIGH",
    LATEX_BUZUQ: "HIGH",
    LATEX_SHUBHA: "LOW",
    KODLASH_BUZUQ: "HIGH",
    HTML_BUZUQ: "HIGH",
    JAVOB_MATNDA: "HIGH",
    YAQIN_DUBLIKAT: "MEDIUM",
    MANBA_YOQ: "MEDIUM",
    BET_YOQ: "MEDIUM",
    IZOH_YOQ: "LOW",
}

# Buzuq kodlash belgilari: almashtirish belgisi, mojibake naqshlari.
BUZUQ_BELGI = re.compile(r"[\ufffd]|Ã[\u0080-\u00bf]|Ð[\u0080-\u00bf]|â€™|â€œ|Â ")
# HTML: FAQAT haqiqiy teg, ya'ni `<word ...>` ko'rinishi va u ruxsat
# etilganlar ro'yxatida bo'lmasa.
#
# Nega shunchaki `<` ni tekshirmaymiz. Fizika matnida `<` — KICHIK
# belgisi: «$v_1 < v_2$», «$F < 10$ N». Oldingi qoida (`<` dan keyin
# ruxsat etilgan teg kelmasa nuqson) butun fizika bankida 571 ta
# savolni «buzuq HTML» deb belgilagan edi; tekshirib ko'rilganda
# ularning hammasi matematik tengsizlik bo'lib chiqdi.
HTML_NAQSH = re.compile(r"</?(?!(?:b|i|u|s|code|pre|a|br|em|strong)\b)"
                        r"[a-zA-Z][a-zA-Z0-9]*(?:\s[^<>]*)?>")

# LaTeX: FAQAT juft bo'lmagan `$`. Bu deterministik nuqson —
# yopilmagan matematik blok butun xabarni buzadi.
LATEX_DOLLAR = re.compile(r"\$")

# Teskari chiziqsiz makros izi. Bu ALOHIDA va PAST darajali kod:
# u ehtimol, dalil emas. Ro'yxatdan `mu`, `pi`, `le`, `ge`, `ne`
# ATAYLAB olib tashlandi — ular o'zbek matnida uchraydigan bo'g'inlar
# va soxta nuqson beradi.
LATEX_YOQOLGAN = re.compile(r"(?<![\\\w])(frac|sqrt|cdot|times|alpha|beta|gamma|"
                           r"delta|theta|lambda|sigma|omega|infty)\b")


def normalize(s: str) -> str:
    """Dublikat uchun kanonik shakl — SEMANTIKANI o'zgartirmaydi.

    Faqat qiyoslash uchun: bo'shliq, registr, apostrof va tinish
    belgilari birxillashtiriladi. Bazadagi matn TEGILMAYDI.
    """
    s = unicodedata.normalize("NFKC", s or "")
    s = s.lower()
    # O'zbek apostroflarining hamma ko'rinishi bitta belgiga.
    s = re.sub(r"[\u2018\u2019\u02bb\u02bc\u0027`\u00b4]", "'", s)
    s = re.sub(r"[\u2010-\u2015\u2212]", "-", s)
    s = re.sub(r"[«»\u201c\u201d\"]", '"', s)
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"[^\w\s'\"-]", "", s)
    return s.strip()


def variantlar_matni(options) -> list[str]:
    if not options:
        return []
    if isinstance(options, str):
        try:
            options = json.loads(options)
        except Exception:
            return []
    chiq = []
    for o in options or []:
        if isinstance(o, dict):
            chiq.append(str(o.get("text", "")))
        else:
            chiq.append(str(o))
    return chiq


def variant_idlari(options) -> list[str]:
    if isinstance(options, str):
        try:
            options = json.loads(options)
        except Exception:
            return []
    return [str(o.get("id", "")) for o in (options or []) if isinstance(o, dict)]


def mazmun_xeshi(savol: str, variantlar: list[str], kalit: str) -> str:
    """Aniq dublikat kaliti: savol + TARTIBLANGAN variantlar + javob MATNI.

    Variantlar TARTIBLANADI va javob harf emas, MATN bo'yicha olinadi —
    shunda variant tartibi almashtirilgan nusxa ham bitta dublikat
    guruhiga tushadi (17-band: harfni ko'r-ko'rona ishlatmaslik).
    """
    v = sorted(normalize(x) for x in variantlar)
    return hashlib.sha256(
        ("|".join([normalize(savol)] + v + [normalize(kalit)])).encode("utf-8")
    ).hexdigest()


def barmoq(savol: str) -> str:
    """Yaqin dublikat uchun blok kaliti — normallashgan matnning boshi."""
    n = normalize(savol)
    return hashlib.sha1(n[:60].encode("utf-8")).hexdigest()[:12]


def javob_matni(options, correct_id: str) -> str:
    if isinstance(options, str):
        try:
            options = json.loads(options)
        except Exception:
            return ""
    for o in options or []:
        if isinstance(o, dict) and str(o.get("id", "")) == str(correct_id):
            return str(o.get("text", ""))
    return ""


def tekshir_bitta(q: dict, mavzu_fani: dict, ildiz: Path) -> list[str]:
    nuqson = []
    matn = (q.get("question_text") or "").strip()
    options = q.get("options")
    variantlar = variantlar_matni(options)
    idlar = variant_idlari(options)
    kalit = (q.get("correct_option_id") or "").strip()
    ochiq = (q.get("answer_kind") or "mcq") == "ochiq"

    if not matn:
        nuqson.append(BOSH_SAVOL)

    if not ochiq:
        if len(variantlar) < 2:
            nuqson.append(VARIANT_KAM)
        if any(not v.strip() for v in variantlar):
            nuqson.append(BOSH_VARIANT)
        # 13-band: kalit MAVJUD variantlardan biri bo'lishi shart.
        if not kalit or (idlar and kalit not in idlar):
            nuqson.append(KALIT_NOTOGRI)
        else:
            jm = javob_matni(options, kalit)
            if not (jm or "").strip():
                nuqson.append(KALIT_NOTOGRI)
        tozalar = [normalize(v) for v in variantlar if v.strip()]
        if len(tozalar) != len(set(tozalar)):
            nuqson.append(VARIANT_DUBLIKAT)
        # Javob savol matnining ichida ko'rinib turibdimi.
        jm = normalize(javob_matni(options, kalit))
        if jm and len(jm) > 12 and jm in normalize(matn):
            nuqson.append(JAVOB_MATNDA)
    else:
        if not (q.get("open_answer") or "").strip():
            nuqson.append(KALIT_NOTOGRI)

    hamma = " ".join([matn] + variantlar + [q.get("explanation") or ""])
    if BUZUQ_BELGI.search(hamma):
        nuqson.append(KODLASH_BUZUQ)
    if HTML_NAQSH.search(hamma):
        nuqson.append(HTML_BUZUQ)
    if len(LATEX_DOLLAR.findall(hamma)) % 2 == 1:
        nuqson.append(LATEX_BUZUQ)
    elif LATEX_YOQOLGAN.search(hamma):
        # Ehtimol, dalil emas — savolni karantinga tushirmaydi.
        nuqson.append(LATEX_SHUBHA)

    tid = q.get("topic_id")
    if not tid:
        nuqson.append(MAVZU_YOQ)
    elif tid not in mavzu_fani:
        nuqson.append(MAVZU_NOTOGRI)

    rasm = (q.get("image_path") or "").strip()
    if rasm and not (ildiz / rasm).exists():
        nuqson.append(RASM_YOQ)

    if not (q.get("source") or "").strip():
        nuqson.append(MANBA_YOQ)
    if not (q.get("explanation") or "").strip():
        nuqson.append(IZOH_YOQ)

    return nuqson


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", required=True)
    p.add_argument("--fan", type=int, required=True)
    p.add_argument("--ildiz", default=None, help="rasm yo'llari uchun repo ildizi")
    p.add_argument("--chiqish", required=True)
    a = p.parse_args(argv)

    ildiz = Path(a.ildiz or Path(a.baza).resolve().parents[1])
    conn = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row

    mavzu_fani = {r["id"]: r["subject_id"]
                  for r in conn.execute("select id, subject_id from topics")}

    savollar = [dict(r) for r in conn.execute(
        """select t.* from tests t join topics tp on tp.id = t.topic_id
           where tp.subject_id = ?""", (a.fan,))]

    xesh_guruh = defaultdict(list)
    barmoq_guruh = defaultdict(list)
    natijalar = []

    for q in savollar:
        nuqson = tekshir_bitta(q, mavzu_fani, ildiz)
        fan = mavzu_fani.get(q.get("topic_id"))
        if fan is not None and fan != a.fan:
            nuqson.append(FAN_NOTOGRI)
        h = mazmun_xeshi(q.get("question_text") or "",
                         variantlar_matni(q.get("options")),
                         javob_matni(q.get("options"), q.get("correct_option_id")))
        xesh_guruh[h].append(q["id"])
        barmoq_guruh[barmoq(q.get("question_text") or "")].append(q["id"])
        natijalar.append({"id": q["id"], "topic_id": q.get("topic_id"),
                          "source": q.get("source"), "nuqson": nuqson,
                          "mazmun_xeshi": h})

    aniq = {h: ids for h, ids in xesh_guruh.items() if len(ids) > 1}
    aniq_idlar = {i for ids in aniq.values() for i in ids[1:]}
    yaqin = {b: ids for b, ids in barmoq_guruh.items() if len(ids) > 1}
    yaqin_idlar = {i for ids in yaqin.values() for i in ids}

    for r in natijalar:
        if r["id"] in aniq_idlar:
            r["nuqson"].append(ANIQ_DUBLIKAT)
        elif r["id"] in yaqin_idlar and r["id"] not in aniq_idlar:
            r["nuqson"].append(YAQIN_DUBLIKAT)
        r["jiddiylik"] = (
            "CRITICAL" if any(JIDDIYLIK.get(k) == "CRITICAL" for k in r["nuqson"]) else
            "HIGH" if any(JIDDIYLIK.get(k) == "HIGH" for k in r["nuqson"]) else
            "MEDIUM" if any(JIDDIYLIK.get(k) == "MEDIUM" for k in r["nuqson"]) else
            "LOW" if r["nuqson"] else "TOZA")

    chiqish = Path(a.chiqish)
    chiqish.parent.mkdir(parents=True, exist_ok=True)
    with open(chiqish, "w", encoding="utf-8") as f:
        for r in natijalar:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    guruhlar = chiqish.with_name(chiqish.stem + "_dublikat_guruhlari.json")
    with open(guruhlar, "w", encoding="utf-8") as f:
        json.dump({"aniq": {h: ids for h, ids in aniq.items()},
                   "yaqin": {b: ids for b, ids in yaqin.items()}},
                  f, ensure_ascii=False, indent=1)

    sanoq = Counter(k for r in natijalar for k in r["nuqson"])
    jid = Counter(r["jiddiylik"] for r in natijalar)
    print(f"savol: {len(natijalar)}")
    print(f"aniq dublikat guruhi: {len(aniq)} (ortiqcha nusxa: {len(aniq_idlar)})")
    print(f"yaqin dublikat guruhi: {len(yaqin)}")
    print("\n-- jiddiylik --")
    for k in ("CRITICAL", "HIGH", "MEDIUM", "LOW", "TOZA"):
        print(f"{jid.get(k, 0):>6}  {k}")
    print("\n-- nuqson kodlari --")
    for k, v in sanoq.most_common():
        print(f"{v:>6}  {k}  [{JIDDIYLIK.get(k, '?')}]")
    print(f"\n-> {chiqish}\n-> {guruhlar}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
