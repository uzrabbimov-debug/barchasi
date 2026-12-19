# -*- coding: utf-8 -*-
"""UZZEHN Premium mocklarini botga yuklaydi (29.09.2026).

    python -m migrations.premium_mock_yukla            # hammasini yuklash (eski e'lonlar yopiladi)
    python -m migrations.premium_mock_yukla --quruq    # faqat nima qilinishini ko'rsatadi
    python -m migrations.premium_mock_yukla --slug uzzehn-premium-fizika-02,uzzehn-premium-fizika-03
    python -m migrations.premium_mock_yukla --faqat geografiya          # slug ichidagi so'z(lar), vergul bilan
    python -m migrations.premium_mock_yukla --orqaga   # ENG OXIRGI yuklashni qaytarish
    python -m migrations.premium_mock_yukla --orqaga --holat <fayl>     # aniq bir yuklashni qaytarish

Paket: migrations/premium_mock_20260929/<slug>/{mock.json, 01..45.png}
(tools/mock_premium/qur.py, matematika.py, geografiya.py chiqishi).

Nima qiladi:
  1. Bazaning to'liq zaxirasi: <baza>.premium_mock_<vaqt>.bak
  2. Mocklar `mock_tests` + `mock_test_items` ga yoziladi (slug bo'yicha
     idempotent: qayta ishga tushsa yangilaydi, ikkinchi nusxa yaratmaydi),
     e'lon qilingan holda. Savol rasmlari `data/mock_rasm/<slug>/NN.png` ga —
     Mini App varaqasi va bot savolni shu rasmlardan ko'rsatadi.
  3. Faqat TO'LIQ yuklashda (--slug/--faqat YO'Q): HOZIR E'LON QILINGAN boshqa mocklar
     ro'yxatdan olinadi: is_published=0, closed_at=hozir, code_active_until=hozir.
     O'CHIRILMAYDI: urinish va natijalar (`mock_attempts`/`mock_answers`) saqlanadi.
     E'lon qilinmagan (faqat kod bilan ishlaydigan) mocklarga tegilmaydi.
     --slug/--faqat bilan boshqa mocklarga (eski ham) umuman tegilmaydi.
  4. Har yuklash o'z holatini ALOHIDA faylga yozadi (ustidan yozilmaydi):
     `<baza>.premium_mock_holat_<vaqt>.json` — nima yaratildi, nima yangilandi (oldingi
     qatori, topshiriqlari va rasmlari bilan), qaysi eski mock yopildi. `--orqaga`
     sukut bo'yicha eng oxirgi (hali qaytarilmagan) holatni qaytaradi; qaytarilgan fayl
     `….qaytarilgan_<vaqt>.json` ga o'zgartiriladi. Eski `<baza>.premium_mock_holat.json`
     (30.09.2026 gacha bitta fayl) ham tanlovda qatnashadi va avvalgidek qaytariladi.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

from bot.config import settings

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PAKET = Path("migrations/premium_mock_20260929")
RASM_ILDIZ = Path("data/mock_rasm")

# Kanal havolasi: t.me/<bot>?start=mock<KOD>, Mini App: ?startapp=mock<KOD>
KODLAR = {
    "uzzehn-premium-matematika-01": "7101",
    "uzzehn-premium-fizika-01": "7104",
    "uzzehn-premium-tarix-01": "7105",
    "uzzehn-premium-geografiya-01": "7106",
    "uzzehn-premium-fizika-02": "7204",
    "uzzehn-premium-fizika-03": "7304",
    "uzzehn-premium-fizika-04": "7404",
    "uzzehn-premium-fizika-05": "7504",
    # faksimil variantlardan qayta terilgan (tools/mock_premium/faksimil/qur.py), 29.09.2026;
    # kod mock.json dagi `kod` bilan bir xil (output/UZZEHN_MOCKLAR/ROYXAT.csv)
    "uzzehn-premium-tarix-02": "7205",      # TARIX 018
    "uzzehn-premium-tarix-03": "7305",      # TARIX 019
    "uzzehn-premium-tarix-04": "7405",      # TARIX 020
    "uzzehn-premium-tarix-05": "7505",      # TARIX 021
    "uzzehn-premium-tarix-06": "7605",      # TARIX 022
    "uzzehn-premium-tarix-07": "7705",      # TARIX 023
    "uzzehn-premium-tarix-08": "7805",      # TARIX 024
    "uzzehn-premium-tarix-09": "7905",      # TARIX 025
    "uzzehn-premium-tarix-10": "71005",     # TARIX 026
    "uzzehn-premium-tarix-11": "71105",     # TARIX 027
    "uzzehn-premium-tarix-12": "71205",     # TARIX 029 — 4-slot manba xatosi, kalitsiz (hisobga olinmaydi)
    "uzzehn-premium-tarix-13": "71305",     # TARIX 030 — 3-slot manba xatosi, kalitsiz (hisobga olinmaydi)
    "uzzehn-premium-tarix-14": "71405",     # 04.10.2026 FANLAR/tarix/TEST 6-sinf MOCK_3 (DOCX, kaliti ichida)
    # 03.10.2026: kaliti to'liq tasdiqlangan qolgan mocklar (ROYXAT.csv BOTDA_YOQ dan)
    "uzzehn-premium-fizika-06": "7604",     # FIZIKA 012 — 26 kalitsiz, 43 b) hisobga olinmaydi (manba xatosi)
    "uzzehn-premium-fizika-07": "7704",     # FIZIKA 013 — 7, 30 kalitsiz (manba xatosi)
    "uzzehn-premium-fizika-08": "7804",     # FIZIKA 014
    "uzzehn-premium-fizika-09": "7904",     # FIZIKA 015 — 3 kalitsiz (manba xatosi)
    "uzzehn-premium-fizika-10": "71004",    # FIZIKA 016
    "uzzehn-premium-geografiya-04": "7406",  # Samadova IV variant (rasmiy kalit)
    # geografiya-02, -03, -05 — kalitlari ekspert tasdig'ini kutmoqda, YUKLANMAYDI
    # 06.10.2026: MS MOCK №01–20 (tools/<fan>_mock20, hovuzdan terilgan) — tools/mock_premium/mock20_bot.py;
    # kod 8<NN><fan>. Kaliti ekspert tasdig'ini kutayotgan slotlar `yaroqsiz` (bot baholamaydi).
    # Biologiya MOCK lari faqat 1–32 — botga kirmaydi.
    "uzzehn-ms-matematika-01": "80101",
    "uzzehn-ms-matematika-02": "80201",
    "uzzehn-ms-matematika-03": "80301",
    "uzzehn-ms-matematika-04": "80401",
    "uzzehn-ms-matematika-05": "80501",
    "uzzehn-ms-matematika-06": "80601",
    "uzzehn-ms-matematika-07": "80701",
    "uzzehn-ms-matematika-08": "80801",
    "uzzehn-ms-matematika-09": "80901",
    "uzzehn-ms-matematika-10": "81001",
    "uzzehn-ms-matematika-11": "81101",  # yaroqsiz [41]
    "uzzehn-ms-matematika-12": "81201",
    "uzzehn-ms-matematika-13": "81301",
    "uzzehn-ms-matematika-14": "81401",
    "uzzehn-ms-matematika-15": "81501",
    "uzzehn-ms-matematika-16": "81601",
    "uzzehn-ms-matematika-17": "81701",
    "uzzehn-ms-matematika-18": "81801",
    "uzzehn-ms-matematika-19": "81901",
    "uzzehn-ms-matematika-20": "82001",
    "uzzehn-ms-fizika-01": "80104",  # yaroqsiz [13]
    "uzzehn-ms-fizika-02": "80204",
    "uzzehn-ms-fizika-03": "80304",  # yaroqsiz [11, 14]
    "uzzehn-ms-fizika-04": "80404",
    "uzzehn-ms-fizika-05": "80504",
    "uzzehn-ms-fizika-06": "80604",
    "uzzehn-ms-fizika-07": "80704",
    "uzzehn-ms-fizika-08": "80804",
    "uzzehn-ms-fizika-09": "80904",
    "uzzehn-ms-fizika-10": "81004",
    "uzzehn-ms-fizika-11": "81104",  # yaroqsiz [11]
    "uzzehn-ms-fizika-12": "81204",
    "uzzehn-ms-fizika-13": "81304",
    "uzzehn-ms-fizika-14": "81404",
    "uzzehn-ms-fizika-15": "81504",
    "uzzehn-ms-fizika-16": "81604",
    "uzzehn-ms-fizika-17": "81704",
    "uzzehn-ms-fizika-18": "81804",
    "uzzehn-ms-fizika-19": "81904",
    "uzzehn-ms-fizika-20": "82004",
    "uzzehn-ms-tarix-01": "80105",
    "uzzehn-ms-tarix-02": "80205",
    "uzzehn-ms-tarix-03": "80305",
    "uzzehn-ms-tarix-04": "80405",
    "uzzehn-ms-tarix-05": "80505",
    "uzzehn-ms-tarix-06": "80605",
    "uzzehn-ms-tarix-07": "80705",
    "uzzehn-ms-tarix-08": "80805",
    "uzzehn-ms-tarix-09": "80905",
    "uzzehn-ms-tarix-10": "81005",
    "uzzehn-ms-tarix-11": "81105",
    "uzzehn-ms-tarix-12": "81205",
    "uzzehn-ms-tarix-13": "81305",
    "uzzehn-ms-tarix-14": "81405",
    "uzzehn-ms-tarix-15": "81505",
    "uzzehn-ms-tarix-16": "81605",
    "uzzehn-ms-tarix-17": "81705",
    "uzzehn-ms-tarix-18": "81805",
    "uzzehn-ms-tarix-19": "81905",
    "uzzehn-ms-tarix-20": "82005",
    "uzzehn-ms-geografiya-01": "80109",  # yaroqsiz [35, 36, 41, 43]
    "uzzehn-ms-geografiya-02": "80209",  # yaroqsiz [33, 35, 39, 40, 44, 45]
    "uzzehn-ms-geografiya-03": "80309",  # yaroqsiz [22, 43]
    "uzzehn-ms-geografiya-04": "80409",  # yaroqsiz [5, 38]
    "uzzehn-ms-geografiya-05": "80509",  # yaroqsiz [36, 42]
    "uzzehn-ms-geografiya-06": "80609",  # yaroqsiz [35, 36, 41, 43, 44]
    "uzzehn-ms-geografiya-07": "80709",  # yaroqsiz [33, 35, 39, 40, 45]
    "uzzehn-ms-geografiya-08": "80809",  # yaroqsiz [38, 43]
    "uzzehn-ms-geografiya-09": "80909",  # yaroqsiz [13, 22]
    "uzzehn-ms-geografiya-10": "81009",  # yaroqsiz [13, 36, 42, 44]
    "uzzehn-ms-geografiya-11": "81109",  # yaroqsiz [25, 35, 36, 41, 43]
    "uzzehn-ms-geografiya-12": "81209",  # yaroqsiz [33, 35, 38, 39, 40, 45]
    "uzzehn-ms-geografiya-13": "81309",  # yaroqsiz [43]
    "uzzehn-ms-geografiya-14": "81409",  # yaroqsiz [26, 44]
    "uzzehn-ms-geografiya-15": "81509",  # yaroqsiz [13, 32, 36, 42]
    "uzzehn-ms-geografiya-16": "81609",  # yaroqsiz [35, 36, 38, 41, 43]
    "uzzehn-ms-geografiya-17": "81709",  # yaroqsiz [33, 35, 39, 40, 45]
    "uzzehn-ms-geografiya-18": "81809",  # yaroqsiz [43, 44]
    "uzzehn-ms-geografiya-19": "81909",
    "uzzehn-ms-geografiya-20": "82009",  # yaroqsiz [36, 38, 42]
    # 06.10.2026: yangi premium mocklar — matematika «1-10 MOCKLAR» (MOCK 10 = MATH-MS-014 ball 98,2 —
    # chiqarilmadi, o'rniga №12), fizika Ruziyev DOCX 10 ta, tarix GURUH3 10 ta, umumiy: №13 / fizika №21
    "uzzehn-premium-matematika-02": "7201", # MATH-MS-006
    "uzzehn-premium-matematika-03": "7301", # MATH-MS-007 — yaroqsiz [30]
    "uzzehn-premium-matematika-04": "7401", # MATH-MS-008
    "uzzehn-premium-matematika-05": "7501", # MATH-MS-009
    "uzzehn-premium-matematika-06": "7601", # MATH-MS-010
    "uzzehn-premium-matematika-07": "7701", # MATH-MS-011
    "uzzehn-premium-matematika-08": "7801", # MATH-MS-012 — yaroqsiz [24, 36]
    "uzzehn-premium-matematika-09": "7901", # MATH-MS-013
    "uzzehn-premium-matematika-11": "71101", # MATH-MS-021
    "uzzehn-premium-matematika-12": "71201", # MATH-MS-022
    "uzzehn-premium-matematika-13": "71301", # MS 03.10.2026 1-smena
    "uzzehn-premium-fizika-11": "71104", # RUZIYEV-DOCX MS 06.04.2026, 2-smena — yaroqsiz [3, 7, 10, 18]
    "uzzehn-premium-fizika-12": "71204", # RUZIYEV-DOCX MS 18.01.2026 — yaroqsiz [26, 31]
    "uzzehn-premium-fizika-13": "71304", # RUZIYEV-DOCX MS 13.05.2025, 2-smena
    "uzzehn-premium-fizika-14": "71404", # RUZIYEV-DOCX MS 13.05.2025, 1-smena
    "uzzehn-premium-fizika-15": "71504", # RUZIYEV-DOCX MS 22.02.2025
    "uzzehn-premium-fizika-16": "71604", # RUZIYEV-DOCX MS 01.12.2024 — yaroqsiz [32]
    "uzzehn-premium-fizika-17": "71704", # RUZIYEV-DOCX MS 12.10.2024 — yaroqsiz [23, 24, 29]
    "uzzehn-premium-fizika-18": "71804", # RUZIYEV-DOCX MS 07.04.2024 — yaroqsiz [29, 41]
    "uzzehn-premium-fizika-19": "71904", # RUZIYEV-DOCX MS 03.12.2023 — yaroqsiz [13, 19]
    "uzzehn-premium-fizika-20": "72004", # RUZIYEV-DOCX MS 02.04.2023
    "uzzehn-premium-fizika-21": "72104", # MS 30.09.2026
    "uzzehn-premium-tarix-15": "71505", # TARIX 002 — [36] manba ziddiyati, hisobga olinmaydi
    "uzzehn-premium-tarix-16": "71605", # TARIX 003
    "uzzehn-premium-tarix-17": "71705", # TARIX 004 — [36] manba ziddiyati, hisobga olinmaydi
    "uzzehn-premium-tarix-18": "71805", # TARIX 005
    "uzzehn-premium-tarix-19": "71905", # TARIX 007
    "uzzehn-premium-tarix-20": "72005", # TARIX 009
    "uzzehn-premium-tarix-21": "72105", # TARIX 010 — [35] manba ziddiyati, hisobga olinmaydi
    "uzzehn-premium-tarix-22": "72205", # TARIX 013
    "uzzehn-premium-tarix-23": "72305", # TARIX 014 — [24] manba ziddiyati, hisobga olinmaydi
    "uzzehn-premium-tarix-24": "72405", # TARIX 015 — [28] manba ziddiyati, hisobga olinmaydi
    # 13.10.2026: 7-sinf O‘zbekiston tarixi I–III BOB mocklari (Tarix-guruh, UZZEHN_TARIX_MOCK_25–27.pdf)
    "uzzehn-premium-tarix-25": "72505",
    "uzzehn-premium-tarix-26": "72605", # [27] manba xatosi (savol yo‘q), hisobga olinmaydi
    "uzzehn-premium-tarix-27": "72705",
    "uzzehn-premium-tarix-28": "72805",  # IV BOB, [42] kalit to'liq emas
    "uzzehn-premium-tarix-29": "72905",  # V BOB, [45] kalit yo'q
    "uzzehn-geografiya-shamerika-xarita": "86109",  # 6-sinf, 61 savol, xaritali (13.10.2026)
    "uzzehn-geografiya-olimp9-2022": "86209",  # 9-sinf olimpiada, viloyat 2022 (15.10.2026)
    "uzzehn-geografiya-olimp10-2022": "86309",  # 10-sinf olimpiada, viloyat 2022 (15.10.2026)
    "uzzehn-geografiya-yevrosiyo-xarita": "86409",  # Yevrosiyo 60 ta xaritali test (16.10.2026)
    "uzzehn-geografiya-janubiy-amerika-xarita": "86509",  # Janubiy Amerika 64 ta xaritali test (16.10.2026)
    "uzzehn-geografiya-avstraliya-xarita": "86609",  # Avstraliya va Okeaniya 60 ta xaritali test (Furqat, 20.10.2026)
    "uzzehn-geografiya-ortaosiyo-xarita": "86709",  # O‘rta Osiyo tabiiy geografik o‘lkalari 19 ta xaritali test (Furqat, 20.10.2026)
    "uzzehn-geografiya-aholi-60": "86809",  # Aholi geografiyasi 60 test (Furqat, 21.10.2026)
    "uzzehn-premium-tarix-30": "73005",  # 7-sinf umumiy №1 (Aytmuratov manbasi, 14.10.2026)
    "uzzehn-premium-tarix-31": "73105",  # 7-sinf umumiy №2 (Nabijonov manbasi, 14.10.2026)
    # 15.10.2026: 9-sinf Jahon tarixi I, II(a), II(b), III BOB mocklari (Tarix-guruh, Rufat Karimov kaliti 14.10)
    "uzzehn-premium-tarix-32": "73205",
    "uzzehn-premium-tarix-33": "73305",
    "uzzehn-premium-tarix-34": "73405", # [39] manbada savol yo‘q, hisobga olinmaydi
    "uzzehn-premium-tarix-35": "73505",
    # 19.10.2026: 7-sinf Jahon tarixi I–III BOB mocklari (Nabijonov Shohruh TMS, Rufat Karimov tahlili)
    "uzzehn-premium-tarix-36": "73605",
    "uzzehn-premium-tarix-37": "73705", # [26] variantlar tahlilga mos emas, [41b], [43b] kalit o‘qilmadi — hisobga olinmaydi
    "uzzehn-premium-tarix-38": "73805", # [15] ikki javob belgilangan — hisobga olinmaydi
    # 21.10.2026: Tarix-guruh (Rufat Karimov, 20.10): 6-sinf Qadimgi dunyo I–V BOB + 9-sinf Jahon tarixi IV–V BOB (a/b), D. Tilavaddinov
    "uzzehn-premium-tarix-39": "73905",
    "uzzehn-premium-tarix-40": "74005",
    "uzzehn-premium-tarix-41": "74105",  # [19] manbada yo‘q
    "uzzehn-premium-tarix-42": "74205",
    "uzzehn-premium-tarix-43": "74305",  # [20], [25] manbada yo‘q
    "uzzehn-premium-tarix-44": "74405",  # [40] manbada yo‘q (PDFda 45 ikki marta)
    "uzzehn-premium-tarix-45": "74505",
    "uzzehn-premium-tarix-46": "74605",
    "uzzehn-premium-tarix-47": "74705",
    # 24.10.2026: 7-sinf Jahon tarixi I–III BOB (6–8-variant) va 9-sinf O‘zbekiston tarixi I–V BOB (Tarix-guruh, D. Tilavaddinov)
    "uzzehn-premium-tarix-48": "74805",
    "uzzehn-premium-tarix-49": "74905",
    "uzzehn-premium-tarix-50": "75005",
    "uzzehn-premium-tarix-51": "75105",
    "uzzehn-premium-tarix-52": "75205",
    "uzzehn-premium-tarix-53": "75305",
    "uzzehn-premium-tarix-54": "75405",
    "uzzehn-premium-tarix-55": "75505",
    "uzzehn-premium-tarix-56": "75605",  # 10-sinf JT xaritali, 75 savol
    "uzzehn-premium-tarix-57": "75705",  # 10-sinf JT shaxslar, 25 savol
    "uzzehn-premium-tarix-58": "75805",  # 9-sinf OT tarixiy shaxslar, 103 savol
    "uzzehn-premium-tarix-59": "75905",  # 8-sinf JT I BOB (a)
    "uzzehn-premium-tarix-60": "76005",  # 8-sinf JT I BOB (b)
    "uzzehn-premium-tarix-61": "76105",  # 8-sinf JT I BOB (c)
    "uzzehn-premium-tarix-62": "76205",  # 8-sinf JT II BOB (a)
    "uzzehn-premium-tarix-63": "76305",  # 8-sinf JT II BOB (b)
    "uzzehn-premium-tarix-64": "76405",  # 8-sinf JT III BOB
    "uzzehn-premium-tarix-65": "76505",  # 8-sinf OT I BOB
    "uzzehn-premium-tarix-66": "76605",  # 8-sinf OT II BOB
    "uzzehn-premium-tarix-67": "76705",  # 8-sinf OT III BOB
    "uzzehn-premium-tarix-68": "76805",  # 8-sinf OT IV BOB
    "uzzehn-premium-tarix-69": "76905",  # 8-sinf OT V BOB
    # 02.11.2026: 6-sinf Qadimgi dunyo tarixi umumiy mocklari (Tarix-guruh, Rufat Karimov javoblari)
    "uzzehn-premium-tarix-70": "77005",  # 6-sinf TMS (O. Ismatov, J. Salimov, J. Ochilov) — [42 b] qo‘lyozma noaniq, baholanmaydi
    "uzzehn-premium-tarix-71": "77105",  # 6-sinf MS (M. Halimov), 37 topshiriq — [19] manba xatosi, hisobga olinmaydi
}

# Fan bo'yicha sozlama ustidan yozish. Tarix (fan 5) mocklari — cheksiz urinish (max_attempts=0),
# test ham, to'liq tahlil ham bepul (egasining qarori, 03.10.2026).
FAN_SOZLAMA = {
    5: {"max_attempts": 0, "access_level": "free", "analysis_level": "free"},
    1: {"max_attempts": 0},   # matematika — cheksiz urinish (egasining qarori, 06.10.2026)
}

# Botda hali bo'lmagan fan: NOFAOL holda yaratiladi (fan tanlash menyusida ko'rinmaydi —
# mavzu/test kontenti yo'q), mock esa havola va kod bilan ishlaydi (29.09.2026).
YANGI_FAN = {
    "uzzehn-premium-geografiya-01": {"code": "geography", "name_uz_lat": "Geografiya",
                                     "name_uz_cyr": "География", "icon": "🌍", "order": 9,
                                     "description": "Milliy sertifikat geografiya — hozircha faqat mock (kod/havola)"},
}
YANGI_FAN["uzzehn-premium-geografiya-04"] = YANGI_FAN["uzzehn-premium-geografiya-01"]

SOZLAMA = {
    "difficulty": "o'rta", "version": 1, "time_limit_min": 150,
    "is_published": 1, "timer_mode": "timed", "entry_mode": "both",
    "access_level": "free", "analysis_level": "free", "max_attempts": 1,
    "keyboard_mode": "auto", "is_manual": 0, "result_mode": "instant",
}

_BAND_RE = re.compile(r"([abcd])\)")
_ESKI_USTUN = ("id", "slug", "name", "subject_id", "is_published", "closed_at", "code", "code_active_until")


def _baza_yoli() -> Path:
    url = settings.DATABASE_URL
    return Path(url.split("///")[-1]) if "///" in url else Path("data/ai_ustoz.db")


def _eski_holat_yoli(baza: Path) -> Path:
    """30.09.2026 gacha yagona holat fayli — orqaga moslik uchun o'qiladi, endi yozilmaydi."""
    return baza.with_name(f"{baza.stem}.premium_mock_holat.json")


def _holat_yoli(baza: Path, vaqt: datetime) -> Path:
    """Har yuklashning o'z holat fayli (bazaning yonida — bir nechta baza aralashmasin)."""
    return baza.with_name(f"{baza.stem}.premium_mock_holat_{vaqt:%Y%m%d_%H%M%S_%f}Z.json")


def _holatlar(baza: Path) -> list[Path]:
    """Hali qaytarilmagan holat fayllari, eskidan yangiga (holat ichidagi vaqt bo'yicha)."""
    yollar = [p for p in baza.parent.glob(f"{baza.stem}.premium_mock_holat_*.json") if "qaytarilgan" not in p.name]
    if _eski_holat_yoli(baza).exists():
        yollar.append(_eski_holat_yoli(baza))

    def kalit(p: Path) -> tuple[str, str]:
        try:
            h = json.loads(p.read_text(encoding="utf-8"))
            return (h.get("yaratilgan") or h.get("vaqt") or "", p.name)
        except (OSError, ValueError):
            return ("", p.name)
    return sorted(yollar, key=kalit)


def _ball_jami(ball: str) -> float:
    return sum(float(x.replace(",", ".")) for x in ball.split("+"))


_BAND_YOQ = re.compile(r"([abcd]\))\s*[—–-]\s*(?=;|$)")


def _kalit(s: dict) -> str:
    """Kalit bazadagi shaklda: yopiq — bitta harf, ochiq — «a) …; b) …».

    Manba xatosi tufayli hisobga olinmaydigan band «b) —» deb yozilgan — bazaga BO'SH qiymat
    bilan («b)») yoziladi: bot bo'sh kalitli bandni baholamaydi. «—» qolsa, «—» deb yozgan
    o'quvchi ball olib qo'yardi."""
    return _BAND_YOQ.sub(r"\1", s["kalit"].strip())


def _fan_id(db: sqlite3.Connection, m: dict, holat: dict | None) -> int | None:
    """mock.json da fan_id bo'lmasa — YANGI_FAN kodi bo'yicha topiladi yoki (nofaol) yaratiladi."""
    if m.get("fan_id"):
        return m["fan_id"]
    f = YANGI_FAN[m["slug"]]
    bor = db.execute("SELECT id FROM subjects WHERE code=?", (f["code"],)).fetchone()
    if bor:
        return bor[0]
    if holat is None:                  # quruq rejim
        return None
    cur = db.execute('INSERT INTO subjects (code, name_uz_lat, name_uz_cyr, icon, description, "order", '
                     "is_active, created_at) VALUES (?,?,?,?,?,?,0,?)",
                     (f["code"], f["name_uz_lat"], f["name_uz_cyr"], f["icon"], f["description"], f["order"],
                      holat["vaqt"]))
    holat.setdefault("yangi_fanlar", []).append({"id": cur.lastrowid, "code": f["code"]})
    print(f"   + fan yaratildi (nofaol): id={cur.lastrowid} {f['name_uz_lat']}")
    return cur.lastrowid


def tanla(faqat: str | None = None, sluglar: str | None = None) -> list[str]:
    """Yuklanadigan sluglar.

    --slug  — aniq sluglar, vergul bilan (noma'lum slug — xato);
    --faqat — slug ichidagi so'z(lar), vergul bilan (birortasi mos kelsa yetadi).
    Ikkalasi berilsa — ikkalasining birlashmasi. Hech biri — KODLAR dagi hammasi."""
    if not faqat and not sluglar:
        return list(KODLAR)
    tanlangan: set[str] = set()
    if sluglar:
        royxat = [s.strip() for s in sluglar.split(",") if s.strip()]
        yoq = [s for s in royxat if s not in KODLAR]
        if yoq:
            raise SystemExit(f"✗ Noma'lum slug: {', '.join(yoq)}. Mavjud: {', '.join(KODLAR)}")
        tanlangan.update(royxat)
    if faqat:
        sozlar = [s.strip() for s in faqat.split(",") if s.strip()]
        tanlangan.update(slug for slug in KODLAR if any(s in slug for s in sozlar))
    return [slug for slug in KODLAR if slug in tanlangan]


def _paketlar(sluglar: list[str]) -> list[dict]:
    natija = []
    for slug in sluglar:
        m = json.loads((PAKET / slug / "mock.json").read_text(encoding="utf-8"))
        assert m["slug"] == slug and len(m["slotlar"]) in (45, m.get("savol_soni", 45)), slug
        for s in m["slotlar"]:
            assert (PAKET / slug / f"{s['slot']:02d}.png").exists(), (slug, s["slot"])
            if s.get("yaroqsiz") and not s["kalit"]:
                continue                  # manba xatosi: kalit yo'q, bot bu slotni baholamaydi
            if s["tur"] in ("Y-1", "Y-2"):
                assert s["kalit"] in list("ABCDEF"), (slug, s)
            else:
                bandlar = set(_BAND_RE.findall(s["kalit"]))
                # 45 talik bo‘lmagan (savol_soni) manbada bitta bandli ochiq savol bo‘lishi mumkin
                assert {"a", "b"} <= bandlar or (m.get("savol_soni") and "a" in bandlar), (slug, s)
        natija.append(m)
    return natija


def _zaxira(baza: Path) -> Path:
    yol = baza.with_name(f"{baza.name}.premium_mock_{datetime.now():%Y%m%d_%H%M%S_%f}.bak")
    manba = sqlite3.connect(baza)
    nusxa = sqlite3.connect(yol)
    with nusxa:
        manba.backup(nusxa)
    nusxa.close()
    manba.close()
    return yol


def yukla(quruq: bool, faqat: str | None = None, sluglar: str | None = None,
          rasm_ildiz: Path | None = None) -> Path | None:
    """Yuklaydi; holat fayli yo'lini qaytaradi (quruq rejimda None)."""
    rasm_ildiz = Path(rasm_ildiz or RASM_ILDIZ)
    baza = _baza_yoli()
    if not baza.exists():
        raise SystemExit(f"✗ Baza topilmadi: {baza}")
    tanlov = tanla(faqat, sluglar)
    if not tanlov:
        raise SystemExit(f"✗ --faqat {faqat!r} / --slug {sluglar!r} ga mos paket yo'q")
    qisman = bool(faqat or sluglar)
    paketlar = _paketlar(tanlov)
    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    boshlandi = datetime.utcnow()      # holat fayli nomi va tartibi — UTC, mikrosoniyagacha
    hozir = boshlandi.isoformat(sep=" ", timespec="seconds")

    # kod to'qnashuvi — boshqa mockda shu kod bo'lsa to'xtaymiz
    for slug, kod in ((m["slug"], KODLAR[m["slug"]]) for m in paketlar):
        band = db.execute("SELECT id, slug FROM mock_tests WHERE code=? AND slug<>?", (kod, slug)).fetchone()
        if band:
            raise SystemExit(f"✗ Kod {kod} band: mock id={band['id']} ({band['slug']}). KODLAR ni o'zgartiring.")

    # --slug/--faqat: faqat shu mock(lar) qo'shiladi/yangilanadi — boshqa mocklar (eski ham) TEGILMAYDI
    eskilar = [] if qisman else db.execute(
        f"SELECT {', '.join(_ESKI_USTUN)} "
        f"FROM mock_tests WHERE is_published=1 AND slug NOT IN ({','.join('?' * len(KODLAR))})",
        list(KODLAR)).fetchall()

    print(f"▶ Baza: {baza}")
    print("▶ Mocklar:")
    for m in paketlar:
        fid = _fan_id(db, m, None)
        fan = fid if fid else f"YANGI (nofaol): {YANGI_FAN[m['slug']]['name_uz_lat']}"
        bor = db.execute("SELECT id FROM mock_tests WHERE slug=?", (m["slug"],)).fetchone()
        amal = f"yangilanadi (id={bor['id']})" if bor else "yaratiladi"
        print(f"   + {m['nom']}  (fan={fan}, kod={KODLAR[m['slug']]}, slug={m['slug']}) — {amal}")
    print(f"▶ Ro'yxatdan olinadigan eski mocklar: {len(eskilar)}"
          + ("  (--slug/--faqat: boshqa mocklarga tegilmaydi)" if qisman else ""))
    for e in eskilar:
        n = db.execute("SELECT COUNT(*) FROM mock_attempts WHERE mock_id=?", (e["id"],)).fetchone()[0]
        print(f"   - id={e['id']} fan={e['subject_id']} kod={e['code']} «{e['name']}» — {n} urinish saqlanadi")
    if quruq:
        db.close()
        print("\n(quruq rejim — hech narsa yozilmadi)")
        return None

    zaxira = _zaxira(baza)
    print(f"▶ Zaxira: {zaxira}")
    holat_yoli = _holat_yoli(baza, boshlandi)
    rasm_zaxira = holat_yoli.with_name(holat_yoli.stem + "_rasm")
    holat = {"vaqt": hozir, "yaratilgan": boshlandi.isoformat(sep=" ", timespec="microseconds"),
             "zaxira": str(zaxira), "qisman": qisman, "sluglar": tanlov, "rasm_ildiz": str(rasm_ildiz),
             "eski": [dict(e) for e in eskilar], "yangi": []}

    ustunlar = {r[1] for r in db.execute("PRAGMA table_info(mock_tests)")}
    item_ustun = [r[1] for r in db.execute("PRAGMA table_info(mock_test_items)") if r[1] != "id"]
    for m in paketlar:
        slug, kod = m["slug"], KODLAR[m["slug"]]
        qator = {**SOZLAMA, **FAN_SOZLAMA.get(m.get("fan_id"), {}), "slug": slug, "name": m["nom"], "subject_id": _fan_id(db, m, holat),
                 "total_ball": round(sum(_ball_jami(s["ball"]) for s in m["slotlar"]), 1),
                 "question_count": len(m["slotlar"]), "code": kod, "code_active_until": None, "closed_at": None,
                 "created_at": hozir}
        qator = {k: v for k, v in qator.items() if k in ustunlar}
        mavjud = db.execute("SELECT * FROM mock_tests WHERE slug=?", (slug,)).fetchone()
        papka = rasm_ildiz / slug
        yozuv = {"slug": slug, "yaratildi": mavjud is None}
        if mavjud:
            mock_id = mavjud["id"]
            # qaytarish uchun: oldingi qator (faqat biz yozadigan ustunlar), topshiriqlar va rasmlar
            yozuv["oldingi"] = {k: mavjud[k] for k in qator if k != "created_at"}
            yozuv["oldingi_items"] = [dict(r) for r in db.execute(
                f"SELECT {', '.join(item_ustun)} FROM mock_test_items WHERE mock_id=? ORDER BY slot_no",
                (mock_id,))]
            if papka.exists():
                shutil.copytree(papka, rasm_zaxira / slug)
                yozuv["oldingi_rasm"] = str(rasm_zaxira / slug)
            qator.pop("created_at")
            db.execute(f"UPDATE mock_tests SET {','.join(f'{k}=?' for k in qator)} WHERE id=?",
                       [*qator.values(), mock_id])
        else:
            cur = db.execute(f"INSERT INTO mock_tests ({','.join(qator)}) VALUES ({','.join('?' * len(qator))})",
                             list(qator.values()))
            mock_id = cur.lastrowid
        yozuv["id"] = mock_id
        db.execute("DELETE FROM mock_test_items WHERE mock_id=?", (mock_id,))
        for s in m["slotlar"]:
            db.execute(
                "INSERT INTO mock_test_items (mock_id, slot_no, question_id, test_kind, ball, answer_key, "
                "source_ref, derived, band_count) VALUES (?,?,?,?,?,?,?,?,?)",
                (mock_id, s["slot"], None, s["tur"], s["ball"], _kalit(s), f"premium:{slug}:{s['slot']:02d}", 0,
                 1 if s["tur"] in ("Y-1", "Y-2") else len(set(_BAND_RE.findall(s["kalit"])))))
        holat["yangi"].append(yozuv)

        if papka.exists():
            shutil.rmtree(papka)          # eski telefon bo'laklari keshi ham ketadi
        papka.mkdir(parents=True)
        for s in m["slotlar"]:
            shutil.copy2(PAKET / slug / f"{s['slot']:02d}.png", papka / f"{s['slot']:02d}.png")
        print(f"   ✓ id={mock_id} {m['nom']} — {len(m['slotlar'])} topshiriq, {qator['total_ball']} ball, rasmlar: {papka}")

    for e in eskilar:
        db.execute("UPDATE mock_tests SET is_published=0, closed_at=COALESCE(closed_at, ?), "
                   "code_active_until=? WHERE id=?", (hozir, hozir, e["id"]))
    db.commit()
    db.close()
    holat_yoli.write_text(json.dumps(holat, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"✅ Tayyor. {len(eskilar)} eski mock ro'yxatdan olindi. Holat: {holat_yoli.name}  ·  qaytarish: --orqaga")
    for m in paketlar:
        kod = KODLAR[m["slug"]]
        print(f"   {m['nom']}: t.me/<bot>?start=mock{kod}  ·  Mini App: ?startapp=mock{kod}")
    return holat_yoli


def orqaga(holat_fayl: str | Path | None = None, rasm_ildiz: Path | None = None) -> Path:
    """Holatni qaytaradi (sukut — eng oxirgi qaytarilmagan). Qaytarilgan fayl yo'lini beradi."""
    baza = _baza_yoli()
    if holat_fayl:
        HOLAT = Path(holat_fayl)
        if not HOLAT.exists():
            raise SystemExit(f"✗ {HOLAT} yo'q")
    else:
        bor = _holatlar(baza)
        if not bor:
            raise SystemExit(f"✗ {baza.name} uchun holat fayli yo'q — qaytariladigan narsa yo'q")
        HOLAT = bor[-1]
    holat = json.loads(HOLAT.read_text(encoding="utf-8"))
    rasm_ildiz = Path(rasm_ildiz or holat.get("rasm_ildiz") or RASM_ILDIZ)
    print(f"▶ Holat: {HOLAT.name} ({holat.get('yaratilgan') or holat.get('vaqt')})")
    print(f"▶ Zaxira: {_zaxira(baza)}")
    db = sqlite3.connect(baza)
    for e in holat["eski"]:
        db.execute("UPDATE mock_tests SET is_published=?, closed_at=?, code_active_until=? WHERE id=?",
                   (e["is_published"], e["closed_at"], e["code_active_until"], e["id"]))
    yangilar = {y["id"]: y for y in holat.get("oldingi_yangi", []) + holat["yangi"]}.values()
    for y in yangilar:
        if not y.get("yaratildi", True):
            # bu yuklashda YANGILANGAN mock — oldingi qatori, topshiriqlari va rasmlari tiklanadi
            old = y["oldingi"]
            db.execute(f"UPDATE mock_tests SET {','.join(f'{k}=?' for k in old)} WHERE id=?",
                       [*old.values(), y["id"]])
            db.execute("DELETE FROM mock_test_items WHERE mock_id=?", (y["id"],))
            for it in y.get("oldingi_items", []):
                db.execute(f"INSERT INTO mock_test_items ({','.join(it)}) VALUES ({','.join('?' * len(it))})",
                           list(it.values()))
            papka = rasm_ildiz / y["slug"]
            if y.get("oldingi_rasm") and Path(y["oldingi_rasm"]).exists():
                shutil.rmtree(papka, ignore_errors=True)
                shutil.copytree(y["oldingi_rasm"], papka)
            print(f"   ↺ id={y['id']} {y['slug']}: oldingi holati tiklandi")
            continue
        urinish = db.execute("SELECT COUNT(*) FROM mock_attempts WHERE mock_id=?", (y["id"],)).fetchone()[0]
        if urinish:
            db.execute("UPDATE mock_tests SET is_published=0 WHERE id=?", (y["id"],))
            print(f"   ~ id={y['id']} {y['slug']}: {urinish} urinish bor — o'chirilmadi, faqat yopildi")
        else:
            db.execute("DELETE FROM mock_test_items WHERE mock_id=?", (y["id"],))
            db.execute("DELETE FROM mock_tests WHERE id=?", (y["id"],))
            shutil.rmtree(rasm_ildiz / y["slug"], ignore_errors=True)
            print(f"   - id={y['id']} {y['slug']} o'chirildi")
    for f in holat.get("yangi_fanlar", []):
        ishl = db.execute("SELECT COUNT(*) FROM mock_tests WHERE subject_id=?", (f["id"],)).fetchone()[0]
        if not ishl:
            db.execute("DELETE FROM subjects WHERE id=?", (f["id"],))
            print(f"   - fan o'chirildi: id={f['id']} {f['code']}")
        else:
            print(f"   ~ fan qoldirildi: id={f['id']} {f['code']} ({ishl} mock bog'langan)")
    db.commit()
    db.close()
    yangi_nom = HOLAT.with_name(f"{HOLAT.stem}.qaytarilgan_{datetime.now():%Y%m%d_%H%M%S_%f}.json")
    HOLAT.rename(yangi_nom)
    print(f"✅ Qaytarildi: {len(holat['eski'])} eski mock tiklandi. Holat → {yangi_nom.name}")
    return yangi_nom


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--quruq", action="store_true")
    p.add_argument("--orqaga", action="store_true", help="eng oxirgi yuklashni qaytarish")
    p.add_argument("--holat", help="--orqaga bilan: qaytariladigan aniq holat fayli")
    p.add_argument("--slug", help="aniq slug(lar), vergul bilan: uzzehn-premium-fizika-02,uzzehn-premium-fizika-03")
    p.add_argument("--faqat", help="slug ichidagi so'z(lar), vergul bilan: masalan geografiya yoki fizika-02,fizika-03")
    p.add_argument("--rasm-ildiz", help=f"savol rasmlari papkasi (sukut {RASM_ILDIZ})")
    a = p.parse_args(argv)
    if a.holat and not a.orqaga:
        p.error("--holat faqat --orqaga bilan ishlatiladi")
    if a.orqaga:
        orqaga(a.holat, a.rasm_ildiz)
    else:
        yukla(a.quruq, a.faqat, a.slug, a.rasm_ildiz)


if __name__ == "__main__":
    main()
