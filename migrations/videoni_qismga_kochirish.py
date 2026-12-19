# -*- coding: utf-8 -*-
"""Videolarni qism mavzu darajasiga ko'chirish va yetimlarni arxivlash.

NEGA. 03.09.2026 dan boshlab video AYNAN qism mavzuga bog'lanadi
(`lessons.subtopic_id`). Ilgari ikki daraja bor edi va ikkalasi ham
qism emas edi:

    · mavzu darajasi  — `kind='main'`, hech qanday bog'lanishsiz
    · usul turi       — `method_type_id`

Bu skript ikki ish qiladi, aynan shu tartibda:

  A) BOG'LASH. Usul turiga yuklangan videolarga o'sha usulning qismi
     yoziladi (`method_types.subtopic_id`). Hech narsa yo'qolmaydi —
     aksincha, video endi qism ekranida ham ko'rinadi.

  B) ARXIVLASH. A dan KEYIN ham hech qayerga bog'lanmagan yozuvlar
     (`subtopic_id`, `method_type_id`, `test_id` — uchalasi ham bo'sh)
     ro'yxatdan olinadi: `is_published=0` va sarlavhaga arxiv belgisi.
     Qator O'CHIRILMAYDI.

Nishonni `kind` bo'yicha emas, BOG'LANISH YO'QLIGI bo'yicha tanlaymiz:
`kind` qiymati bazada ishonchsiz (bir xil videoning ikki nusxasi bor).

Alohida sanaladi: `mavzu_videosini_tiklash.py` yaratgan
«[vaqtinchalik mavzu videosi]» nusxalari — ular haqiqiy mavzu videosi
emas, mavjud qisqa videoning takrori. Ular arxivga tushishi normal.

Ishlatish:
    python -m migrations.videoni_qismga_kochirish            # quruq yurish
    python -m migrations.videoni_qismga_kochirish --namuna    # qatorlarni ko'rsatadi
    python -m migrations.videoni_qismga_kochirish --apply
    python -m migrations.videoni_qismga_kochirish --qaytar
    python -m migrations.videoni_qismga_kochirish --baza /yo'l/ai_ustoz.db

MUHIM TARTIB (serverda): avval bot yangi kod bilan ishga tushsin —
u `subtopic_id` ustunini qo'shadi. Ustun yo'q bo'lsa skript ishlamaydi
va buni ochiq aytadi.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BELGI = "[arxiv]"
VAQTINCHALIK = "[vaqtinchalik mavzu videosi]"

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def _baza() -> Path:
    try:
        from bot.config import settings

        return Path(settings.DATABASE_URL.split("///")[-1])
    except Exception:
        return ILDIZ / "data" / "ai_ustoz.db"


def _jadval_bormi(con: sqlite3.Connection, nom: str) -> bool:
    return con.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
        (nom,)).fetchone() is not None


def _ustunlar(con: sqlite3.Connection, jadval: str) -> list[str]:
    return [r[1] for r in con.execute(f"PRAGMA table_info({jadval})")]


def _zaxira_yoli(baza: Path) -> Path:
    """Zaxira o'z bazasi yonida turadi.

    Loyiha ildiziga yozilsa, boshqa baza ustida yurgan skript birinchi
    bazaning zaxirasini bosib ketardi va `--qaytar` noto'g'ri qatorlarni
    tiklardi.
    """
    return baza.parent / f"{baza.stem}_video_arxiv.json"


def _boglanadiganlar(con: sqlite3.Connection) -> list[sqlite3.Row]:
    return con.execute("""
        SELECT l.id, l.method_type_id, mt.subtopic_id AS yangi
        FROM lessons l
        JOIN method_types mt ON mt.id = l.method_type_id
        WHERE l.subtopic_id IS NULL AND mt.subtopic_id IS NOT NULL
        ORDER BY l.id
    """).fetchall()


def _arxivlanadiganlar(con: sqlite3.Connection,
                       boglanadigan_idlar: set[int]) -> list[sqlite3.Row]:
    """Bog'lashdan KEYIN yetim qoladigan VIDEOLAR.

    Bog'lanadiganlar ro'yxatidan chiqarib tashlanadi — quruq yurishda
    baza hali o'zgarmagani uchun ular hamon `subtopic_id IS NULL`.

    Videoligi ALOHIDA tekshiriladi. `lessons` jadvalida video bo'lmagan
    yozuvlar ham bor: `kind='text'` — AI yozgan matnli darsning keshi
    (`journey.py`). U ham hech qayerga bog'lanmagan, ya'ni faqat
    bog'lanish yo'qligi bo'yicha tanlansa arxivga tushardi va AI matnni
    har safar qaytadan yozardi. Lokal bazadagi quruq yurish shuni
    ko'rsatdi (03.09.2026).
    """
    qatorlar = con.execute("""
        SELECT * FROM lessons
        WHERE is_published = 1
          AND subtopic_id IS NULL
          AND method_type_id IS NULL
          AND test_id IS NULL
          AND (tg_file_id IS NOT NULL
               OR video_url IS NOT NULL
               OR tg_message_id IS NOT NULL)
        ORDER BY id
    """).fetchall()
    return [q for q in qatorlar if q["id"] not in boglanadigan_idlar]


def _hisobot(con: sqlite3.Connection, boglash, arxiv) -> None:
    vaqtinchalik = sum(1 for q in arxiv if VAQTINCHALIK in (q["title"] or ""))
    jami = con.execute("SELECT COUNT(*) FROM lessons").fetchone()[0]
    faol = con.execute(
        "SELECT COUNT(*) FROM lessons WHERE is_published = 1").fetchone()[0]

    print("═" * 60)
    print(f"Bazadagi darslar : {jami} ta ({faol} tasi e'lon qilingan)")
    print("─" * 60)
    print(f"Qismga bog'lanadi : {len(boglash)} ta")
    print(f"Arxivlanadi       : {len(arxiv)} ta")
    print(f"   · vaqtinchalik nusxa : {vaqtinchalik} ta"
          f"  ({VAQTINCHALIK})")
    print(f"   · haqiqiy mavzu video: {len(arxiv) - vaqtinchalik} ta")

    # Natijada nechta qismda video bo'ladi
    hozir = con.execute("""
        SELECT COUNT(DISTINCT subtopic_id) FROM lessons
        WHERE subtopic_id IS NOT NULL AND is_published = 1""").fetchone()[0]
    yangi = hozir + len({r["yangi"] for r in boglash})
    print(f"Videoli qism      : {hozir} → ~{yangi}")
    print("═" * 60)


def _namuna(boglash, arxiv) -> None:
    if boglash:
        print("\nBog'lanadigan yozuvlar (birinchi 15):")
        for r in boglash[:15]:
            print(f"  #{r['id']:>4}  usul {r['method_type_id']} → qism {r['yangi']}")
    if arxiv:
        print("\nArxivlanadigan yozuvlar (birinchi 15):")
        for r in arxiv[:15]:
            nom = (r["title"] or "—")[:52]
            print(f"  #{r['id']:>4}  kind={r['kind']:<6} {nom}")


def qoll(con: sqlite3.Connection, baza: Path) -> int:
    boglash = _boglanadiganlar(con)
    arxiv = _arxivlanadiganlar(con, {r["id"] for r in boglash})

    zaxira = {
        "sana": datetime.now().isoformat(timespec="seconds"),
        "boglangan": [{"id": r["id"], "subtopic_id_yangi": r["yangi"]}
                      for r in boglash],
        "arxiv": [dict(r) for r in arxiv],
    }
    yol = _zaxira_yoli(baza)
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(zaxira, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    print(f"Zaxira yozildi: {yol}")

    for r in boglash:
        con.execute("UPDATE lessons SET subtopic_id = ? WHERE id = ?",
                    (r["yangi"], r["id"]))
    for r in arxiv:
        yangi_nom = f"{BELGI} {r['title'] or ''}".strip()
        con.execute(
            "UPDATE lessons SET is_published = 0, title = ? WHERE id = ?",
            (yangi_nom[:250], r["id"]))
    con.commit()
    print(f"✅ {len(boglash)} ta bog'landi, {len(arxiv)} ta arxivlandi.")
    return 0


def qaytar(con: sqlite3.Connection, baza: Path) -> int:
    yol = _zaxira_yoli(baza)
    if not yol.exists():
        print(f"Zaxira fayli yo'q: {yol}")
        return 0
    zaxira = json.loads(yol.read_text(encoding="utf-8"))

    n = 0
    for r in zaxira.get("boglangan", []):
        n += con.execute(
            "UPDATE lessons SET subtopic_id = NULL WHERE id = ?",
            (r["id"],)).rowcount
    m = 0
    for r in zaxira.get("arxiv", []):
        m += con.execute(
            "UPDATE lessons SET is_published = ?, title = ? WHERE id = ?",
            (r.get("is_published", 1), r.get("title"), r["id"])).rowcount
    con.commit()
    print(f"↩️ {n} ta bog'lanish bekor qilindi, {m} ta arxiv tiklandi.")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--apply", action="store_true", help="o'zgarishni yozadi")
    p.add_argument("--qaytar", action="store_true", help="zaxiradan tiklaydi")
    p.add_argument("--namuna", action="store_true", help="qatorlarni ko'rsatadi")
    p.add_argument("--baza", help="baza fayli yo'li")
    a = p.parse_args()

    yol = Path(a.baza) if a.baza else _baza()
    if not yol.exists():
        print(f"Baza topilmadi: {yol}")
        return 0

    con = sqlite3.connect(yol)
    con.row_factory = sqlite3.Row
    try:
        for jadval in ("lessons", "method_types"):
            if not _jadval_bormi(con, jadval):
                print(f"`{jadval}` jadvali yo'q — bu baza mos emas.")
                return 0
        if "subtopic_id" not in _ustunlar(con, "lessons"):
            print("`lessons.subtopic_id` ustuni yo'q.\n"
                  "Avval botni yangi kod bilan ishga tushiring — u ustunni "
                  "qo'shadi, keyin shu skriptni qayta yuriting.")
            return 0

        if a.qaytar:
            return qaytar(con, yol)

        boglash = _boglanadiganlar(con)
        arxiv = _arxivlanadiganlar(con, {r["id"] for r in boglash})
        _hisobot(con, boglash, arxiv)
        if a.namuna:
            _namuna(boglash, arxiv)

        if not a.apply:
            print("\nQuruq yurish — hech narsa o'zgartirilmadi.")
            print("Yozish uchun: --apply")
            return 0
        return qoll(con, yol)
    finally:
        con.close()


if __name__ == "__main__":
    sys.exit(main())
