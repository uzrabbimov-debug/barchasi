# -*- coding: utf-8 -*-
"""Fizika release candidate → bot bazasi (`tests`) — LOKAL importer.

NEGA YANGI SKRIPT. Mavjud importerlar bu ishni qilmaydi:

  * `migrations/baza_import.py` — faqat QO'SHADI (mavzu kodi + matn
    bo'yicha). Nashrdan olish, variant/kalit tuzatishi, mavzu ko'chishi
    unda yo'q: release pooli bilan jonli nashr to'plami mos kelmay qoladi.
  * `tools/qbank/fizika_import.py` — mock partiyalarini `question_bank`
    staging'iga yozadi, `tests` ga emas.

Manba — `data/rebuild/fizika_bot_release_candidate.db` (`release_items`).
Student pooli = `bot_activation_ready` ko'rinishi (release_status='READY').

BARQAROR KALIT (server va lokal `id` lari mos kelmaydi):
  INOVA   `tests.source` (inova:INNOVA_NNN:n — noyob)
  arxiv   `source` + savol matni xeshi (arxivda `source` takrorlanadi)

AMALLAR (faqat Fizika, subject_id=4):
  READY savol topilmasa        → INSERT (mavzu `topic_code` bo'yicha)
  READY savol farq qilsa       → UPDATE (mavzu, matn, variant, kalit, rasm,
                                  is_published=1; usul boshqa mavzuniki
                                  bo'lsa method_type_id=NULL)
  READY savol bir xil          → UNCHANGED
  nashrdagi, lekin READY emas  → UPDATE is_published=0 (UNPUBLISH;
                                  O'CHIRILMAYDI — urinishlar tarixi saqlanadi)
  BLOCKED                      → tegilmaydi (nashrda bo'lsa UNPUBLISH)

XAVFSIZLIK:
  * `--dry-run` hech narsa yozmaydi; `--local-apply` bitta tranzaksiya
    (BEGIN IMMEDIATE … COMMIT, xatoda ROLLBACK), oldidan zaxira nusxa
    (sqlite backup API — WAL ham to'liq), keyin qaytarish (undo) fayli
    va PRAGMA quick/integrity/foreign_key tekshiruvi.
  * PRODUCTION REJIMI YO'Q. Asosiy `E:/soxb/testyangiloyiha/data/ai_ustoz.db`
    va `MUHIT=production` rad etiladi; yozish faqat `data/local_release/`
    yoki vaqtinchalik papkadagi nusxaga.
  * Idempotent: ikkinchi `--local-apply` → INSERT 0, UPDATE 0.

    python -m tools.qbank.fizika_release_import --baza data/local_release/ai_ustoz_local.db --dry-run
    python -m tools.qbank.fizika_release_import --baza data/local_release/ai_ustoz_local.db --local-apply
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import tempfile
from datetime import datetime
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

RC = Path("data/rebuild/fizika_bot_release_candidate.db")
FIZIKA = 4
ASOSIY_BAZA = Path("E:/soxb/testyangiloyiha/data/ai_ustoz.db")
INOVA_MANBA = re.compile(r"^inova:INNOVA_(\d{3}):(\d+)$")
MAYDONLAR = ("topic_id", "question_text", "options", "correct_option_id", "answer_kind",
             "image_path", "is_published", "method_type_id")


class ImportXatosi(RuntimeError):
    pass


def barqaror_kalit(source: str, question_text: str) -> str:
    """`fizika_bot_release.barqaror_kalit` bilan AYNAN bir xil (sinov tekshiradi)."""
    if INOVA_MANBA.match(source or ""):
        return source
    return f"{source}|{hashlib.sha1((question_text or '').encode('utf-8')).hexdigest()[:16]}"


def _xavfsiz_manzil(baza: Path, yoz: bool) -> None:
    if os.environ.get("MUHIT", "").lower() == "production":
        raise ImportXatosi("MUHIT=production — bu importer faqat lokal nusxa uchun")
    if not baza.exists():
        raise ImportXatosi(f"baza topilmadi: {baza}")
    if not yoz:
        return
    haqiqiy = baza.resolve()
    if haqiqiy == ASOSIY_BAZA.resolve():
        raise ImportXatosi("asosiy lokal baza (data/ai_ustoz.db) ga yozilmaydi — nusxa oling")
    ruxsat = [Path("data/local_release").resolve(), Path(tempfile.gettempdir()).resolve()]
    if not any(str(haqiqiy).lower().startswith(str(r).lower()) for r in ruxsat):
        raise ImportXatosi(f"yozish faqat data/local_release/ yoki vaqtinchalik papkada: {baza}")


def _variantlar(x) -> list:
    if isinstance(x, str):
        try:
            return json.loads(x or "[]")
        except ValueError:
            return []
    return list(x or [])


def reja(baza: Path, rc: Path = RC) -> dict:
    """Nima o'zgarishini hisoblaydi (yozmaydi)."""
    r = sqlite3.connect(f"file:{rc.as_posix()}?mode=ro", uri=True)
    r.row_factory = sqlite3.Row
    items = [dict(x) for x in r.execute("SELECT * FROM release_items ORDER BY canonical_question_id")]
    tayyor = [x for x in items if x["release_status"] == "READY"]
    blok = [x for x in items if x["release_status"] == "BLOCKED"]
    meta = dict(r.execute("SELECT k, v FROM meta").fetchall())
    r.close()

    c = sqlite3.connect(f"file:{baza.as_posix()}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    ustun = {x[1] for x in c.execute("PRAGMA table_info(tests)")}
    yetishmaydi = {"source", "answer_kind", "image_path", "method_type_id"} - ustun
    if yetishmaydi:
        raise ImportXatosi(f"tests jadvalida ustun yo'q: {sorted(yetishmaydi)} (init_db yurmagan?)")
    mavzu_kod = {x["code"]: x["id"] for x in c.execute(
        "SELECT id, code FROM topics WHERE subject_id = ?", (FIZIKA,))}
    usul_mavzu = {x[0]: x[1] for x in c.execute("SELECT id, topic_id FROM method_types")}
    fiz = [dict(x) for x in c.execute(
        "SELECT t.* FROM tests t JOIN topics o ON o.id = t.topic_id WHERE o.subject_id = ? "
        "ORDER BY t.id", (FIZIKA,))]
    c.close()

    kalit_boyicha: dict[str, list[dict]] = {}
    manba_boyicha: dict[str, list[dict]] = {}
    for t in fiz:
        kalit_boyicha.setdefault(barqaror_kalit(t["source"], t["question_text"]), []).append(t)
        manba_boyicha.setdefault(t["source"] or "", []).append(t)

    amallar, xatolar = [], []
    tanlangan: set[int] = set()
    sanoq = {"INSERT": 0, "UPDATE": 0, "UNCHANGED": 0, "UNPUBLISH": 0, "SKIPPED": 0,
             "BLOCKED": len(blok), "ERROR": 0, "AMBIGUOUS_RESOLVED": 0}
    for it in tayyor:
        tid = mavzu_kod.get(it["topic_code"])
        if tid is None:
            xatolar.append({"id": it["canonical_question_id"],
                            "xato": f"mavzu kodi bazada yo'q: {it['topic_code']}"})
            continue
        nomzod = kalit_boyicha.get(it["stable_key"], [])
        if len(nomzod) > 1:
            # Bir xil kalitli takror qator: lokal kanonik id bo'lsa o'sha, aks holda eng kichigi
            asosiy = next((t for t in nomzod if t["id"] == it["canonical_question_id"]), nomzod[0])
            sanoq["AMBIGUOUS_RESOLVED"] += 1
        else:
            asosiy = nomzod[0] if nomzod else None
        v = _variantlar(it["options_json"])
        if asosiy is None:
            manba = it["stable_key"].split("|", 1)[0]
            if manba_boyicha.get(manba) and not INOVA_MANBA.match(manba):
                # Manba bor, matn boshqa — yangi qator qo'shish takror yaratardi
                xatolar.append({"id": it["canonical_question_id"],
                                "xato": f"manba {manba} bor, matn mos emas — INSERT qilinmadi"})
                continue
            amallar.append({"amal": "INSERT", "kalit": it["stable_key"], "yangi": {
                "topic_id": tid, "question_text": it["question_text"], "options": v,
                "correct_option_id": it["correct_option_id"], "answer_kind": "mcq",
                "image_path": it["image_path"], "is_published": 1, "method_type_id": None,
                "source": manba}})
            sanoq["INSERT"] += 1
            continue
        tanlangan.add(asosiy["id"])
        mt = asosiy["method_type_id"]
        mt_yangi = mt if (mt and usul_mavzu.get(mt) == tid) else None
        kerak = {"topic_id": tid, "question_text": it["question_text"], "options": v,
                 "correct_option_id": it["correct_option_id"], "answer_kind": "mcq",
                 "image_path": it["image_path"], "is_published": 1, "method_type_id": mt_yangi}
        joriy = {k: (_variantlar(asosiy[k]) if k == "options" else asosiy[k]) for k in MAYDONLAR}
        joriy["is_published"] = int(bool(joriy["is_published"]))
        farq = {k: kerak[k] for k in MAYDONLAR if joriy[k] != kerak[k]}
        if farq:
            amallar.append({"amal": "UPDATE", "id": asosiy["id"], "kalit": it["stable_key"],
                            "farq": farq, "eski": {k: joriy[k] for k in farq}})
            sanoq["UPDATE"] += 1
        else:
            sanoq["UNCHANGED"] += 1
    for t in fiz:
        if t["id"] in tanlangan:
            continue
        if t["is_published"]:
            amallar.append({"amal": "UNPUBLISH", "id": t["id"],
                            "kalit": barqaror_kalit(t["source"], t["question_text"]),
                            "farq": {"is_published": 0}, "eski": {"is_published": 1}})
            sanoq["UNPUBLISH"] += 1
        else:
            sanoq["SKIPPED"] += 1
    sanoq["ERROR"] = len(xatolar)
    return {"sanoq": sanoq, "amallar": amallar, "xatolar": xatolar,
            "ready": len(tayyor), "fizika_qatorlar": len(fiz), "meta": meta}


def _pragma(c: sqlite3.Connection) -> dict:
    return {p: [tuple(x) for x in c.execute(f"PRAGMA {p}").fetchall()]
            for p in ("quick_check", "integrity_check", "foreign_key_check")}


def _pragma_toza(p: dict, oldin: dict | None = None) -> bool:
    """quick/integrity «ok»; foreign_key_check da YANGI buzilish yo'q.

    Lokal bazada importdan oldin ham bitta buzilish bor
    (`user_topic_progress` → o'chirilgan mavzu) — u Fizika savollariga
    aloqasiz va importer unga tegmaydi. Talab: import yangisini qo'shmasin.
    """
    fk_oldin = set(oldin["foreign_key_check"]) if oldin else set()
    return (p["quick_check"] == [("ok",)] and p["integrity_check"] == [("ok",)]
            and set(p["foreign_key_check"]) <= fk_oldin)


def qollash(baza: Path, rc: Path = RC, zaxira_papka: Path | None = None) -> dict:
    """Lokal nusxaga yozadi: zaxira → tranzaksiya → undo fayli → PRAGMA."""
    _xavfsiz_manzil(baza, yoz=True)
    rj = reja(baza, rc)
    if rj["xatolar"]:
        raise ImportXatosi(f"{len(rj['xatolar'])} xato — yozilmadi: {rj['xatolar'][:3]}")
    vaqt = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    zaxira_papka = zaxira_papka or baza.parent
    zaxira = zaxira_papka / f"{baza.stem}.before_{vaqt}.db"
    c = sqlite3.connect(baza)
    oldin = _pragma(c)
    if not (oldin["quick_check"] == [("ok",)] and oldin["integrity_check"] == [("ok",)]):
        c.close()
        raise ImportXatosi(f"baza importdan OLDIN buzuq: {oldin}")
    z = sqlite3.connect(zaxira)
    c.backup(z)
    z.close()
    hozir = datetime.utcnow().isoformat(sep=" ", timespec="seconds")
    try:
        c.execute("BEGIN IMMEDIATE")
        for a in rj["amallar"]:
            if a["amal"] == "INSERT":
                y = a["yangi"]
                cur = c.execute(
                    "INSERT INTO tests (topic_id, method_type_id, question_text, options, "
                    "correct_option_id, explanation, answer_kind, image_path, difficulty, source, "
                    "is_premium_only, is_published, is_ai_generated, total_attempts, "
                    "correct_attempts, created_at) VALUES (?,?,?,?,?,'', 'mcq', ?, 0, ?, 0, 1, 0, "
                    "0, 0, ?)",
                    (y["topic_id"], None, y["question_text"],
                     json.dumps(y["options"], ensure_ascii=False), y["correct_option_id"],
                     y["image_path"], y["source"], hozir))
                a["id"] = cur.lastrowid
                continue
            f = dict(a["farq"])
            if "options" in f:
                f["options"] = json.dumps(f["options"], ensure_ascii=False)
            ustunlar = ", ".join(f"{k} = ?" for k in f)
            n = c.execute(f"UPDATE tests SET {ustunlar} WHERE id = ?",
                          (*f.values(), a["id"])).rowcount
            if n != 1:
                raise ImportXatosi(f"UPDATE {a['id']}: {n} qator")
        c.commit()
    except Exception:
        c.rollback()
        c.close()
        raise
    keyin = _pragma(c)
    # Natija: nashrdagi Fizika to'plami == READY
    nashr = c.execute(
        "SELECT count(*) FROM tests t JOIN topics o ON o.id = t.topic_id "
        "WHERE o.subject_id = ? AND t.is_published = 1", (FIZIKA,)).fetchone()[0]
    c.close()
    undo = zaxira_papka / f"{baza.stem}.undo_{vaqt}.json"
    undo.write_text(json.dumps([{k: a.get(k) for k in ("amal", "id", "kalit", "eski")}
                                for a in rj["amallar"]], ensure_ascii=False, default=str),
                    encoding="utf-8")
    return {"sanoq": rj["sanoq"], "ready": rj["ready"], "nashrdagi_fizika": nashr,
            "pool_mos": nashr == rj["ready"], "pragma_oldin": oldin, "pragma_keyin": keyin,
            "pragma_toza": _pragma_toza(keyin, oldin),
            "fk_oldindan_bor": oldin["foreign_key_check"], "zaxira": str(zaxira), "undo": str(undo),
            "xatolar": rj["xatolar"]}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Fizika release → lokal bot bazasi")
    p.add_argument("--baza", required=True, help="LOKAL nusxa (data/local_release/…)")
    p.add_argument("--rc", default=str(RC))
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--local-apply", action="store_true")
    p.add_argument("--hisobot", help="natija JSON fayli")
    a = p.parse_args(argv)
    baza, rc = Path(a.baza), Path(a.rc)
    try:
        if a.dry_run:
            _xavfsiz_manzil(baza, yoz=False)
            rj = reja(baza, rc)
            natija = {"rejim": "dry-run", "sanoq": rj["sanoq"], "ready": rj["ready"],
                      "fizika_qatorlar": rj["fizika_qatorlar"], "xatolar": rj["xatolar"],
                      "update_maydonlari": _maydon_sanoq(rj["amallar"]), "rc_meta": rj["meta"]}
        else:
            natija = {"rejim": "local-apply", **qollash(baza, rc)}
    except ImportXatosi as e:
        print(f"XATO: {e}", file=sys.stderr)
        return 2
    natija["baza"] = str(baza)
    matn = json.dumps(natija, ensure_ascii=False, indent=1, default=str)
    if a.hisobot:
        Path(a.hisobot).write_text(matn, encoding="utf-8")
    print(matn)
    return 0 if not natija.get("xatolar") else 1


def _maydon_sanoq(amallar: list[dict]) -> dict:
    from collections import Counter

    return dict(Counter(k for a in amallar if a["amal"] == "UPDATE" for k in a["farq"]))


if __name__ == "__main__":
    raise SystemExit(main())
