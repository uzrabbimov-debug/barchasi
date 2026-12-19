# -*- coding: utf-8 -*-
"""Darslikdan chiqarilgan savolni AYNAN o'sha darsga bog'lash.

NEGA. Savolning `question_bank_v2.source_ref` maydonida u olingan
darslik BETI yozilgan («6-sinf Qadimgi dunyo tarixi (2022), 47-bet, №1»).
`tools/qbank/tarix_darslik_matni.py` esa har darsning bet oralig'ini
beradi. Ikkalasini qo'yib, savolning darsi TAXMINSIZ aniqlanadi.

Bu shart edi: 06.09.2026 da o'lchandi — shu 49 savolning eski bog'lanishi
100% xato edi (bet bo'yicha haqiqiy dars bilan bittasi ham mos kelmadi).
Matn o'xshashligi bo'yicha taxmin qilganda aniqlik 86% ga chiqadi, lekin
bet raqami turgan joyda taxmin qilishning hojati yo'q.

    python -m migrations.tarix_savolni_bet_boyicha_bogla        # ko'rish
    python -m migrations.tarix_savolni_bet_boyicha_bogla --yoz
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
MATN = ILDIZ / "data" / "tarix_darslik_matn"
# Serverda `question_bank_v2` yo'q (u mualliflik jadvali, faqat lokalda).
# Shuning uchun lokal yugurish qaror ro'yxatini shu faylga yozadi va
# serverda o'sha ro'yxat SAVOL MATNI bo'yicha qo'llanadi. `baza_import`
# faqat qo'shadi — mavjud testni boshqa mavzuga KO'CHIRA olmaydi.
QAROR = ILDIZ / "data" / "tarix_bet_qarori.json"
FAN_ID = 5

# Darslik fayli -> (sinf, kitob). `tools/qbank/tarix_darslik_matni.py`
# dagi jadvalning NUSXASI: `tools/` paketga kirmaydi (make_deploy.py),
# import qilinsa migratsiya serverda yiqiladi.
FAYLLAR = {
    (6, 1): "6-sinf Qadimgi dunyo tarixi. Yangi darslik kitob.pdf",
    (7, 1): "7-sinf O'zbekiston tarix - 2022.pdf",
    (7, 2): "7-sinf Jahon tarixi - 2022.pdf",
    (8, 1): "8 uzb 2023 @Tarixchi_Usmonov.pdf",
    (8, 2): "8-Jahon tarixi - 2024           [To'xtayev_Alpomish].pdf",
    (9, 1): "9-Oʼzbekiston tarixi 2024  [Toʼxtayev_Alpomish].pdf",
    (9, 2): "9-sinf jahon tarixi 2024.pdf",
    (10, 1): "10-Oʼzbekiston tarixi 2022  [Toʼxtayev_Alpomish].pdf",
    (10, 2): "10-Jahon tarixi 2022  [Toʼxtayev_Alpomish].pdf",
    (11, 1): "11-SINF O'ZBEKISTON TARIXI.pdf",
    (11, 2): "11-sinf Jahon tarixi.pdf",
}


def darslar() -> list[dict]:
    natija = []
    for fayl in sorted(MATN.glob("*-sinf.json")):
        natija += [d for d in json.loads(fayl.read_text(encoding="utf-8"))
                   if d.get("bet") is not None]
    return natija


def _dars(hamma: list[dict], pdf: str, bet: int) -> dict | None:
    """Bet raqami -> dars. Bet ASL PDF indeksi (1 dan sanaladi)."""
    for d in hamma:
        # `source_ref` bet raqamini 1 dan sanaydi, `bet` esa 0 dan.
        if d["bet"] <= bet - 1 < d["oxiri"]:
            return d
    return None


def _qaror_boyicha(db, kod_id, yozamiz: bool) -> int:
    """Serverdagi yo'l: qaror ro'yxatini SAVOL MATNI bo'yicha qo'llash."""
    if not QAROR.exists():
        print(f"Qaror fayli yo'q: {QAROR} — avval lokalda --yoz bering.")
        return 1
    qaror = json.loads(QAROR.read_text(encoding="utf-8"))
    kochdi = joyida = topilmadi = 0
    for matn, kod in qaror.items():
        nishon = kod_id.get(kod)
        if nishon is None:
            topilmadi += 1
            continue
        qatorlar = db.execute(
            "SELECT te.id, te.topic_id FROM tests te JOIN topics t "
            "ON t.id=te.topic_id WHERE t.subject_id=? AND "
            "replace(replace(te.question_text, char(10), ' '), char(13), '') "
            "LIKE ?", (FAN_ID, matn[:80] + "%")).fetchall()
        if not qatorlar:
            topilmadi += 1
            continue
        usul = db.execute(
            "SELECT m.id FROM method_types m JOIN subtopics s "
            'ON s.id=m.subtopic_id WHERE s.topic_id=? ORDER BY m."order", '
            "m.id LIMIT 1", (nishon[0],)).fetchone()
        for tid, eski in qatorlar:
            if eski == nishon[0]:
                joyida += 1
                continue
            kochdi += 1
            if yozamiz and usul:
                db.execute("UPDATE tests SET topic_id=?, method_type_id=? "
                           "WHERE id=?", (nishon[0], usul[0], tid))
    if yozamiz:
        db.commit()
    print(f"Qaror: {len(qaror)} | joyida: {joyida} | ko'chdi: {kochdi} | "
          f"topilmadi: {topilmadi}")
    if not yozamiz:
        print("(quruq rejim — bazaga yozilmadi; --yoz bering)")
    return 0


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()

    hamma = darslar()
    db = sqlite3.connect(a.baza)
    kod_id = {r[1]: (r[0], r[2]) for r in db.execute(
        "SELECT id, code, name_uz_lat FROM topics WHERE subject_id=?",
        (FAN_ID,))}

    bank_bor = db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' "
        "AND name='question_bank_v2'").fetchone() is not None
    if not bank_bor:
        return _qaror_boyicha(db, kod_id, a.yoz)

    savollar = db.execute(
        "SELECT id, source_pdf, source_ref, topic_id FROM question_bank_v2 "
        "WHERE source_kind='darslik' AND source_ref LIKE '%-bet%'").fetchall()

    fayl_sinf = {v: k for k, v in FAYLLAR.items()}

    kochdi = joyida = topilmadi = 0
    misol = []
    qaror: dict[str, str] = {}      # savol matni -> mavzu kodi
    for qid, pdf, ref, eski_topic in savollar:
        kalit = fayl_sinf.get(pdf)
        if kalit is None:
            topilmadi += 1
            continue
        sinf, kitob = kalit
        kitob_darslari = [d for d in hamma
                          if d["kod"].startswith(f"trd_{sinf}_")
                          and d["kitob"] == kitob]
        m = re.search(r"(\d+)-bet", ref or "")
        d = _dars(kitob_darslari, pdf, int(m.group(1))) if m else None
        if d is None:
            topilmadi += 1
            continue
        nishon = kod_id.get(d["kod"])
        if nishon is None:
            topilmadi += 1
            continue

        stem = db.execute("SELECT question_text FROM tests WHERE source=?",
                          (f"bank:{qid}",)).fetchone()
        if stem and stem[0]:
            qaror[" ".join(stem[0].split())] = d["kod"]

        if nishon[0] == eski_topic:
            joyida += 1
            continue
        kochdi += 1
        if len(misol) < 8:
            eski = db.execute("SELECT name_uz_lat FROM topics WHERE id=?",
                              (eski_topic,)).fetchone()
            misol.append(f"  {ref[:44]:<44} {str(eski and eski[0])[:26]:<26}"
                         f" -> {nishon[1][:30]}")

        if a.yoz:
            qism = db.execute(
                "SELECT id FROM subtopics WHERE topic_id=? "
                'ORDER BY "order", id LIMIT 1', (nishon[0],)).fetchone()
            usul = db.execute(
                "SELECT m.id FROM method_types m JOIN subtopics s "
                'ON s.id=m.subtopic_id WHERE s.topic_id=? ORDER BY m."order", '
                "m.id LIMIT 1", (nishon[0],)).fetchone()
            if usul:
                db.execute(
                    "UPDATE question_bank_v2 SET topic_id=?, subtopic_id=?, "
                    "method_type_id=? WHERE id=?",
                    (nishon[0], qism[0] if qism else None, usul[0], qid))
                db.execute(
                    "UPDATE tests SET topic_id=?, method_type_id=? "
                    "WHERE source=?", (nishon[0], usul[0], f"bank:{qid}"))

    if a.yoz:
        db.commit()
        QAROR.write_text(json.dumps(qaror, ensure_ascii=False, indent=1),
                         encoding="utf-8")
        print(f"Qaror ro'yxati yozildi: {QAROR.name} ({len(qaror)} savol)")
    print(f"Savol: {len(savollar)} | joyida: {joyida} | ko'chdi: {kochdi} | "
          f"beti aniqlanmadi: {topilmadi}")
    for m in misol:
        print(m)
    if not a.yoz:
        print("(quruq rejim — bazaga yozilmadi; --yoz bering)")
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
