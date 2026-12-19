# -*- coding: utf-8 -*-
"""Har darsning nazariyasi — DARSLIK BETLARINING O'ZIDAN (rasmlari bilan).

NEGA. Botda nazariya faqat 38 darsda bor edi, qolgan 300 dars bo'sh.
Talab 06.09.2026: «mavzularni nazariyasini PDF qilganding rasmli, hamma
mavzu qil». Matnni qayta terish yoki modelga yozdirish MUMKIN EMAS —
loyihaning qoidasi: nazariya faqat rasmiy manbadan
(`bot/services/kontent/nazariya.py`). Darslikning o'z beti esa aynan o'sha
rasmiy manba: matni ham, rasmi ham, jadvali ham kitobdagidek qoladi.

QANDAY. `tools/qbank/tarix_darslik_matni.py` har darsning darslikdagi
bet oralig'ini aniqlagan (Excel mundarijasidagi qism sarlavhalari
darslik ichidagi sarlavhalar bilan bir xil yozilgan; 6-sinfda 134
sarlavhadan 132 tasi topildi). Shu oraliq PDF bo'lib kesib olinadi.

NOM. `mavzu-<topic_id>_<slug>.pdf` — bot fayl nomidan topadi
(`bot/services/kontent/nazariya_pdf.py`), qaysi qism mavzu qaysi faylga
tegishli ekani `qism_indeks.json` da. Bitta dars PDF si o'sha darsning
BARCHA qism mavzulariga xizmat qiladi.

CHEKLOV. 11-sinfning ikkala darsligi — skaner (matn qatlami yo'q), shu
sababli ularning bet oralig'i aniqlanmagan va 52 dars bu yerda ham
bo'sh qoladi. Ular uchun OCR kerak.

    python -m migrations.tarix_nazariya_darslikdan            # ko'rish
    python -m migrations.tarix_nazariya_darslikdan --yoz
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

import fitz

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
MATN = ILDIZ / "data" / "tarix_darslik_matn"
KITOBLAR = ILDIZ / "mavzularboyicha" / "tarix"
CHIQISH = ILDIZ / "data" / "nazariya_tex"
INDEKS = CHIQISH / "qism_indeks.json"
FAN_ID = 5

sys.path.insert(0, str(ILDIZ))
from bot.services.kontent.nazariya_pdf import MAKS_BET  # noqa: E402

FAYLLAR = {
    (6, 1): "yangikitob/6-sinf Qadimgi dunyo tarixi. Yangi darslik kitob.pdf",
    (7, 1): "yangikitob/7-sinf O'zbekiston tarix - 2022.pdf",
    (7, 2): "yangikitob/7-sinf Jahon tarixi - 2022.pdf",
    (8, 1): "yangikitob/8 uzb 2023 @Tarixchi_Usmonov.pdf",
    (8, 2): "yangikitob/8-Jahon tarixi - 2024           [To'xtayev_Alpomish].pdf",
    (9, 1): "yangikitob/9-Oʼzbekiston tarixi 2024  [Toʼxtayev_Alpomish].pdf",
    (9, 2): "yangikitob/9-sinf jahon tarixi 2024.pdf",
    (10, 1): "yangikitob/10-Oʼzbekiston tarixi 2022  [Toʼxtayev_Alpomish].pdf",
    (10, 2): "yangikitob/10-Jahon tarixi 2022  [Toʼxtayev_Alpomish].pdf",
    # 11-SINF BOSHQA PAPKADAN. `yangikitob` dagi nusxasi skaner —
    # matn qatlami yo'q va dars chegarasi topilmaydi (o'lchandi
    # 06.09.2026: 52 darsdan 0 tasi). `maktab darsliklari` dagi
    # nusxasida matn bor.
    (11, 1): "maktab darsliklari/11-sinf 11-Sinf O‘zbekiston tarixi.pdf",
    (11, 2): "maktab darsliklari/11-sinf 11-Sinf Jahon tarixi.pdf",
}

# Betni rasm qilib qayta yozamiz. Sabab HAJM: darslik betini
# «insert_pdf» bilan ko'chirish ichidagi shriftlar va to'liq
# o'lchamli rasmlarni ham olib keladi — 9-sinf Jahon tarixi 68 MB,
# undan 34 ta dars kesilsa paket serverga sig'maydi. Bot baribir
# betni RASMGA aylantirib yuboradi (`nazariya_pdf.py`), ya'ni o'quvchi
# uchun farqi yo'q.
#
# 110 dpi + JPEG 55 — o'lchab tanlandi (06.09.2026, 6-sinf 9-12-betlar):
#
#     insert_pdf (asl)      7.6 MB / dars      papka 190 MB
#     150 dpi PNG           1.9 MB / bet
#     130 dpi JPEG 55       205 KB / bet
#     110 dpi JPEG 55       161 KB / bet   910x1300 — telefonda o'qiladi
#
# Farq hal qiluvchi: 284 dars × ~4 bet = ~1100 bet.
DPI = 110
SIFAT = 55


def slug(matn: str) -> str:
    matn = matn.replace("’", "").replace("'", "").replace("`", "")
    matn = unicodedata.normalize("NFKD", matn)
    matn = "".join(c for c in matn if not unicodedata.combining(c))
    matn = re.sub(r"[^0-9A-Za-z]+", "-", matn).strip("-").lower()
    return re.sub(r"-{2,}", "-", matn)[:58]


def darslar() -> list[dict]:
    natija = []
    for fayl in sorted(MATN.glob("*-sinf.json")):
        sinf = int(fayl.stem.split("-")[0])
        for d in json.loads(fayl.read_text(encoding="utf-8")):
            if d.get("bet") is None:
                continue
            d["sinf"] = sinf
            natija.append(d)
    return natija


def yasa(kitob: fitz.Document, bosh: int, oxir: int, nishon: Path) -> int:
    yangi = fitz.open()
    betlar = 0
    for i in range(bosh, min(oxir, bosh + MAKS_BET, kitob.page_count)):
        rasm = kitob.load_page(i).get_pixmap(dpi=DPI)
        jpeg = rasm.tobytes("jpeg", jpg_quality=SIFAT)
        bet = yangi.new_page(width=rasm.width * 72 / DPI,
                             height=rasm.height * 72 / DPI)
        bet.insert_image(bet.rect, stream=jpeg)
        betlar += 1
    yangi.save(nishon, deflate=True, garbage=4)
    yangi.close()
    return betlar


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--sinf", type=int)
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()

    db = sqlite3.connect(a.baza)
    kod_id = {r[1]: (r[0], r[2]) for r in db.execute(
        "SELECT id, code, name_uz_lat FROM topics WHERE subject_id=?",
        (FAN_ID,))}
    qismlar: dict[int, list[int]] = {}
    for sid, tid in db.execute(
            "SELECT s.id, s.topic_id FROM subtopics s JOIN topics t "
            "ON t.id=s.topic_id WHERE t.subject_id=?", (FAN_ID,)):
        qismlar.setdefault(tid, []).append(sid)

    hamma = darslar()
    if a.sinf:
        hamma = [d for d in hamma if d["sinf"] == a.sinf]

    indeks: dict[str, str] = {}
    if INDEKS.exists():
        indeks = json.loads(INDEKS.read_text(encoding="utf-8"))

    if a.yoz:
        CHIQISH.mkdir(parents=True, exist_ok=True)

    ochilgan: dict[tuple, fitz.Document] = {}
    yozildi = betlar = otkazildi = 0
    try:
        for d in hamma:
            nishon_topic = kod_id.get(d["kod"])
            if nishon_topic is None:
                otkazildi += 1
                continue
            kalit = (d["sinf"], d["kitob"])
            yol = KITOBLAR / FAYLLAR.get(kalit, "")
            if not yol.exists():
                otkazildi += 1
                continue

            tid, nom = nishon_topic
            fayl_nomi = f"mavzu-{tid}_{slug(nom)}.pdf"
            if a.yoz:
                if kalit not in ochilgan:
                    ochilgan[kalit] = fitz.open(yol)
                n = yasa(ochilgan[kalit], d["bet"], d["oxiri"],
                         CHIQISH / fayl_nomi)
                betlar += n
            for sid in qismlar.get(tid, []):
                indeks[str(sid)] = fayl_nomi
            yozildi += 1
    finally:
        for k in ochilgan.values():
            k.close()

    if a.yoz:
        INDEKS.write_text(json.dumps(indeks, ensure_ascii=False, indent=1),
                          encoding="utf-8")
        hajm = sum(f.stat().st_size for f in CHIQISH.glob("mavzu-*.pdf"))
        print(f"Yozildi: {yozildi} dars, {betlar} bet, "
              f"papka hajmi {hajm // 1024 // 1024} MB")
        print(f"Indeksda qism mavzu: {len(indeks)}")
    else:
        print(f"Yasaladi: {yozildi} dars nazariyasi, "
              f"indeksga tushadi: {len(indeks)} qism mavzu, "
              f"o'tkazib yuboriladi: {otkazildi}")
        print("(quruq rejim — fayl yozilmadi; --yoz bering)")
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
