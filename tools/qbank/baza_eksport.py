# -*- coding: utf-8 -*-
"""O'quv bazasini serverga ko'chirish uchun eksport (LOKALDA ishga tushiriladi).

NEGA KERAK. Serverda savol bankasi hech qachon to'liq bo'lmagan:
03.09.2026 o'lchovi — serverda 630 ta matematika savoli, lokalda esa
30 717 ta; fizika va tarix serverda umuman yo'q. Sabab: mavjud
`export_bank` / `import_bank` juftligi BOSHQA jadval (`question_bank`)
bilan ishlaydi, botning savol jadvali `tests` bilan emas. Ya'ni
savollarni serverga ko'chiradigan quvur umuman yo'q edi.

NIMA KO'CHADI (to'rt qatlam + savollar):

    subjects → topics → subtopics → method_types → tests

BARQAROR KALITLAR. Server va lokalning `id` lari mos kelmaydi,
shuning uchun hech qayerda `id` ishlatilmaydi:

    fan        `code`                                   (noyob)
    mavzu      `code`                                   (noyob)
    qism       (mavzu_kodi, source_id)                  (Excel T/r)
    usul       (mavzu_kodi, qism_source_id, nom)        10424/10424 noyob
    savol      (mavzu_kodi, savol_matni)                30559/30717 noyob

Oxirgisidagi farq — 158 ta dublikat; import paytida ular birlashadi.

Ishlatish:
    venv/Scripts/python.exe -m tools.qbank.baza_eksport
→ migrations/baza_export.json.gz  (~4 MB)

Keyin `make_deploy.py` uni paketga soladi, serverda esa:
    venv/bin/python -m migrations.baza_import --apply
"""
from __future__ import annotations

import gzip
import json
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
CHIQISH = ILDIZ / "migrations" / "baza_export.json.gz"

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def main() -> int:
    if not BAZA.exists():
        print("Baza topilmadi:", BAZA)
        return 1
    c = sqlite3.connect(BAZA)
    c.row_factory = sqlite3.Row

    fanlar = [dict(r) for r in c.execute(
        'SELECT code, name_uz_lat, name_uz_cyr, icon, description, '
        '"order", is_active FROM subjects')]

    mavzular = [dict(r) for r in c.execute(
        'SELECT t.code, t.name_uz_lat, t.name_uz_cyr, t.description, t.icon, '
        't."order", t.target_goal, t.section_no, t.section, s.code AS fan_kodi '
        'FROM topics t JOIN subjects s ON s.id = t.subject_id')]

    qismlar = [dict(r) for r in c.execute(
        'SELECT t.code AS mavzu_kodi, sub.name, sub."order", sub.source_id, '
        'sub.description FROM subtopics sub '
        'JOIN topics t ON t.id = sub.topic_id')]

    usullar = [dict(r) for r in c.execute(
        'SELECT t.code AS mavzu_kodi, sub.source_id AS qism_src, m.name, '
        'm.canonical_template, m.sample_solved, m.difficulty, m.frequency, '
        'm."order", m.source_id, m.section_no, m.cognitive_level, '
        'm.test_kind, m.ball_official '
        'FROM method_types m JOIN topics t ON t.id = m.topic_id '
        'LEFT JOIN subtopics sub ON sub.id = m.subtopic_id')]

    savollar = [dict(r) for r in c.execute(
        'SELECT t.code AS mavzu_kodi, sub.source_id AS qism_src, '
        'm.name AS usul_nomi, te.question_text, te.options, '
        'te.correct_option_id, te.explanation, te.difficulty, te.source, '
        'te.is_premium_only, '
        # Ochiq (yozma javobli) savol: turi va javob matni ham ketishi
        # SHART. Aks holda serverda u variantsiz MCQ bo'lib qoladi —
        # tugmasiz savol, unga javob berib bo'lmaydi.
        "COALESCE(te.answer_kind, 'mcq') AS answer_kind, te.open_answer "
        'FROM tests te JOIN topics t ON t.id = te.topic_id '
        'LEFT JOIN method_types m ON m.id = te.method_type_id '
        'LEFT JOIN subtopics sub ON sub.id = m.subtopic_id '
        'WHERE te.is_published = 1')]

    c.close()

    paket = {
        "versiya": 1,
        "fanlar": fanlar,
        "mavzular": mavzular,
        "qismlar": qismlar,
        "usullar": usullar,
        "savollar": savollar,
    }
    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(CHIQISH, "wt", encoding="utf-8") as f:
        json.dump(paket, f, ensure_ascii=False)

    hajm = CHIQISH.stat().st_size / 1024 / 1024
    print(f"Eksport → {CHIQISH.relative_to(ILDIZ)}  ({hajm:.1f} MB)")
    print(f"  fanlar   : {len(fanlar)}")
    print(f"  mavzular : {len(mavzular)}")
    print(f"  qismlar  : {len(qismlar)}")
    print(f"  usullar  : {len(usullar)}")
    print(f"  savollar : {len(savollar)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
