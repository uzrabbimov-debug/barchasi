# -*- coding: utf-8 -*-
"""`tarix_5d` — EXPERIMENTAL to'plam manifesti (egasining 4-qarori).

4 775 savol LIVE BANKKA QO'SHILMAYDI. Ular `tests` jadvalida yo'q,
shuning uchun `savollar` jadvaliga ham tushmaydi (u `tests.id` ga
bog'langan). Bu skript ularni ALOHIDA jadvalda qayd etadi: nima
borligi, qanday holatda va nega o'quvchiga berilmasligi ko'rinib
tursin.

Manba: `data/tarix_5d/qa/items.json` (oldingi sessiyaning mashina QA si).
"""
from __future__ import annotations

import argparse
import io
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.kontent_audit import provenans as P  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SXEMA = """
CREATE TABLE IF NOT EXISTS eksperimental (
  item_id         TEXT PRIMARY KEY,
  sinf            INTEGER,
  mavzu_kodi      TEXT,
  mavzu_nomi      TEXT,
  kitob           TEXT,
  savol_turi      TEXT,
  qiyinlik        TEXT,
  qiyinlik_kodi   INTEGER,
  savol           TEXT,
  a TEXT, b TEXT, c TEXT, d TEXT,
  kalit           TEXT,
  manba_pdf       TEXT,
  manba_betlar    TEXT,
  qa_holati       TEXT,          -- PASS | REVIEW | FAIL
  qa_kodlari      TEXT,
  tasnif          TEXT NOT NULL,
  tasdiq          TEXT NOT NULL,
  oquvchiga       INTEGER NOT NULL,
  sabab           TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_eksp_holat ON eksperimental (qa_holati);
CREATE INDEX IF NOT EXISTS ix_eksp_sinf  ON eksperimental (sinf);
"""

SABAB = ("mashina Excel ichidagi atama<->ta'rif juftliklarini aralashtirib "
         "tuzgan; ekspert ko'rigisiz o'quvchiga berilmaydi (egasining 4-qarori)")


def _holat(item: dict) -> tuple[str, list[str]]:
    """QA holati va kodlari — items.json dagi maydon nomlari har xil bo'lishi mumkin."""
    for kalit in ("qa_status", "status", "holat", "verdict"):
        if kalit in item:
            h = str(item[kalit]).upper()
            break
    else:
        h = "?"
    kodlar = []
    for kalit in ("qa_codes", "codes", "kodlar", "issues", "flags"):
        v = item.get(kalit)
        if isinstance(v, list):
            kodlar = [str(x) for x in v]
            break
        if isinstance(v, dict):
            kodlar = sorted(v)
            break
    if h == "?" and kodlar:
        h = "FAIL" if any("FAIL" in k for k in kodlar) else "REVIEW"
    return h, kodlar


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--items", required=True)
    p.add_argument("--baza", required=True, help="tarix_bank.db (qo'shiladi)")
    a = p.parse_args(argv)

    items = json.load(io.open(a.items, encoding="utf-8"))
    print(f"items.json: {len(items)} savol")
    # Maydon nomlarini bir marta ko'rsatamiz — taxminga tayanmaslik uchun.
    print("maydonlar:", sorted(items[0])[:20])

    conn = sqlite3.connect(a.baza)
    conn.executescript(SXEMA)
    conn.execute("delete from eksperimental")     # idempotent

    holatlar = Counter()
    for it in items:
        h, kodlar = _holat(it)
        holatlar[h] += 1
        brand = it.get("brand") or {}
        conn.execute(
            "insert or replace into eksperimental (item_id, sinf, mavzu_kodi,"
            " mavzu_nomi, kitob, savol_turi, qiyinlik, qiyinlik_kodi, savol,"
            " a, b, c, d, kalit, manba_pdf, manba_betlar, qa_holati, qa_kodlari,"
            " tasnif, tasdiq, oquvchiga, sabab)"
            " values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (it.get("item_id"), it.get("grade"), it.get("topic_id"),
             it.get("topic_name"), it.get("subject"), it.get("question_type"),
             it.get("difficulty"), it.get("difficulty_code"),
             brand.get("stem"), brand.get("A"), brand.get("B"),
             brand.get("C"), brand.get("D"), it.get("key"),
             it.get("source_pdf"),
             json.dumps(it.get("source_pages"), ensure_ascii=False),
             h, json.dumps(kodlar, ensure_ascii=False),
             P.EXPERIMENTAL, P.TASDIQ_YOQ, 0, SABAB))
    conn.commit()

    print("\n-- QA holati --")
    for k, v in holatlar.most_common():
        print(f"{v:>6}  {k}")
    n = conn.execute("select count(*) from eksperimental").fetchone()[0]
    ochiq = conn.execute("select count(*) from eksperimental where oquvchiga=1"
                         ).fetchone()[0]
    print(f"\njadvalda: {n}   o'quvchiga ochiq: {ochiq} (0 bo'lishi SHART)")
    print("\n-- sinf bo'yicha --")
    for r in conn.execute("select sinf, count(*) from eksperimental"
                          " group by 1 order by 1"):
        print(f"  {r[0]}-sinf: {r[1]}")
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
