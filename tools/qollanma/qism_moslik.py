# -*- coding: utf-8 -*-
"""Tarix nazariya varaqlari <-> bazadagi qism mavzular mosligi.

NEGA KERAK. Varaqlar 6-sinf DARSLIGI tasnifida yasalgan (40 mavzu),
botdagi `subtopics` esa MILLIY SERTIFIKAT tasnifida (426 qism mavzu).
Ikkalasi bir xil emas: 40 tadan 18 tasigina nomi bilan aynan mos
keladi. Qolganlari uch xil sababdan farq qiladi:

  * ikki varaq bitta qism mavzuga tushadi
    («Qadimgi Xorazm» + «Qang' va Davan» -> «Qadimgi Xorazm, Davan,
     Qang' davlati»);
  * nom biroz boshqacha («Qadimgi Italiya va uning aholisi» ->
    «Italiya va uning aholisi»);
  * MS tasnifida umuman yo'q («Yunon fuqarolari tarbiyasi»).

NEGA AVTOMATIK EMAS. Noto'g'ri biriktirilgan nazariya jimgina
noto'g'ri qismda chiqadi va uni keyin topib bo'lmaydi. Shuning uchun
skript faqat TAKLIF qiladi: aniq mos kelganini `aniq`, o'xshaganini
`taklif`, past ballni `topilmadi` deb belgilaydi va odam ko'rib
tasdiqlaydigan jadval yozadi.

O'xshashlik `tools/qbank/usul_oxshash.py` dagi `yaqinlik()` bilan
o'lchanadi — o'sha modul aynan shu ish uchun yozilgan (so'z kesishmasi
va harflar ketma-ketligining o'rtachasi), yangisi yozilmaydi.

    python tools/qollanma/qism_moslik.py
    python tools/qollanma/qism_moslik.py --chek 0.55
"""
from __future__ import annotations

import argparse
import glob
import io
import json
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import usul_oxshash as UO  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
VARAQLAR = ILDIZ / "data" / "qollanma"
CHIQISH_JSON = ILDIZ / "data" / "tarix_qism_moslik.json"
CHIQISH_MD = ILDIZ / "docs" / "TARIX-QISM-MOSLIK.md"

TARIX_FAN = 5

# Shu balldan past taklif ishonchsiz — `topilmadi` deb belgilanadi.
# 0.62 sinovda tanlandi: «Qadimgi Italiya va uning aholisi» ->
# «Italiya va uning aholisi» (0.83) o'tadi, «Yunon fuqarolari
# tarbiyasi» -> «Yunon koloniyalari» (0.41) o'tmaydi.
CHEK = 0.62

APOS = re.compile(r"[’'`‘ʻʼ´]")
PARAGRAF = re.compile(r"^\s*\d+[-–]?\d*\s*-?§\.?\s*")

# ── QO'LDA TASDIQLANGAN MOSLIK ──────────────────────────────────
#
# Avtomatik o'xshashlik 41 varaqdan 18 tasinigina aniq topdi. Sabab
# ikki tasnif turlicha bo'laklangani: darslikda «Qadimgi Misrda din»,
# «Piramidalar va daxmalar», «Qadimgi Misr madaniyati» uchta alohida
# dars, Milliy sertifikatda esa bitta «Qadimgi Misr madaniyati» qism
# mavzu. Bunday holatni ball bilan hal qilib bo'lmaydi — u ma'no
# masalasi, shuning uchun quyida QO'LDA yozilgan (2026-09-05).
#
# Kalit — varaq raqami (`excel_id`), qiymat — `subtopics.id`.
# Bir nechta varaq bitta qiymatga qarasa, joylashda ular bitta PDFga
# birlashtiriladi (`migrations/tarix_nazariya_joylash.py`).
QOLDA: dict[int, int] = {
    5: 632,    # O'rta Osiyo temir asriga o'tish davrida
    7: 366,    # Qadimgi Misr va qo'shni davlatlar -> «Qadimgi Misr»
    8: 725,    # Qadimgi Misrda din       ─┐
    9: 725,    # Piramidalar va daxmalar   ├─ «Qadimgi Misr madaniyati»
    10: 725,   # Qadimgi Misr madaniyati  ─┘
    12: 368,   # Bobil podsholigi -> «...va Yangi Bobil podsholigi»
    15: 371,   # Qadimgi Hindistondagi ilk sivilizatsiya
    17: 372,   # Qadimgi Xitoy sivilizatsiyalari  ─┐ «Xitoy
    18: 372,   # Mil. avv. III asrda Xitoy        ─┘  sivilizatsiyasi»
    19: 383,   # O'zbekiston hududidagi qadimiy davlatlar
    20: 738,   # Zardushtiylik va «Avesto» -> «Zardushtiylik»
    22: 374,   # Yunonistonning yuksalishi ─┐ «...va Buyuk yunon
    23: 374,   # Yunon koloniyalari        ─┘  kolonizatsiyasi»
    25: 376,   # Yunon-fors urushlari. Makedoniyaning bosib olishi
    26: 730,   # Yunon fuqarolari tarbiyasi ─┐ «Qadimgi Yunoniston
    27: 730,   # Qadimgi Yunoniston madaniyati ─┘  madaniyati»
    30: 384,   # Ahamoniylarning yurishlari ─┐ «O'rta Osiyoda Ahamoniylar
    31: 384,   # yunon-makedonga qarshi kurash ─┘ hukmronligi va ...»
    33: 386,   # Qadimgi Xorazm            ─┐ «Qadimgi Xorazm, Davan,
    34: 386,   # Qang' va Davan davlatlari ─┘  Qang' davlati»
    35: 387,   # Kushon davlati -> «Qadimgi Kushon davlati»
    37: 377,   # Qadimgi Italiya va uning aholisi -> «Italiya va ...»
    39: 733,   # Rim respublikasida hayot -> «Qadimgi Rim madaniyati»
}

# Ataylab biriktirilmaydigan varaqlar: Milliy sertifikat tasnifida
# mos qism mavzu YO'Q. Noto'g'ri joyga qo'yishdan ko'ra qo'ymagan
# afzal — o'quvchi begona qismda begona nazariyani ko'rmaydi.
BIRIKMAYDI: dict[int, str] = {
    1: "«Qadimgi tarix ildizlari» — kirish darsi (manbalar, xronologiya). "
       "MS tasnifida bunday qism mavzu yo'q.",
}


def kalit(matn: str) -> str:
    """Nomni taqqoslash uchun tekislaydi.

    `usul_oxshash.norm` dan farqi: bu yerda avval «23–24-§.» kabi
    paragraf raqami olib tashlanadi. Exceldagi ba'zi qism mavzu
    nomlari raqam bilan boshlanadi va u taqqoslashga xalaqit beradi.
    """
    matn = unicodedata.normalize("NFKD", matn or "")
    matn = APOS.sub("'", matn).replace("–", "-").replace("—", "-")
    matn = PARAGRAF.sub("", matn)
    return UO.norm(matn).strip()


def varaqlar() -> list[dict]:
    """`data/qollanma/*.json` -> [{raqam, mavzu, fayl}] tartiblangan."""
    royxat = []
    for yol in glob.glob(str(VARAQLAR / "*.json")):
        d = json.load(io.open(yol, encoding="utf-8-sig"))
        raqam = d.get("excel_id")
        if raqam is None:
            # `excel_id` yo'q fayl — tasnifga bog'lanmagan qoralama.
            # Jimgina tashlab ketmaymiz, chunki u varaq ham yasalgan.
            royxat.append({"raqam": None, "mavzu": d.get("mavzu", ""),
                           "fayl": d.get("fayl", ""), "json": Path(yol).name})
            continue
        mavzu = re.sub(r"^\d+-Mavzu:\s*", "", d.get("mavzu", ""))
        royxat.append({"raqam": int(raqam), "mavzu": mavzu,
                       "fayl": d.get("fayl", ""), "json": Path(yol).name})
    royxat.sort(key=lambda x: (x["raqam"] is None, x["raqam"] or 0))
    return royxat


def qism_mavzular(conn: sqlite3.Connection) -> list[tuple[int, int, str]]:
    """Tarix qism mavzulari: [(subtopic_id, topic_id, nom)]."""
    return conn.execute(
        "SELECT s.id, s.topic_id, s.name"
        "  FROM subtopics s JOIN topics t ON t.id = s.topic_id"
        " WHERE t.subject_id = ?"
        " ORDER BY t.\"order\", s.\"order\"", (TARIX_FAN,)).fetchall()


def moslashtir(varaq: dict, qismlar: list[tuple[int, int, str]],
               chek: float) -> dict:
    raqam = varaq["raqam"]

    if raqam in BIRIKMAYDI:
        return {"subtopic_id": None, "topic_id": None, "qism": "",
                "ball": 0.0, "holat": "birikmaydi",
                "izoh": BIRIKMAYDI[raqam]}

    if raqam in QOLDA:
        sid = QOLDA[raqam]
        topildi = next((q for q in qismlar if q[0] == sid), None)
        if topildi is None:
            # Baza o'zgargan: qo'lda yozilgan id endi yo'q. Jimgina
            # avtomatik taklifga tushmaymiz — bu xatoni yashiradi.
            return {"subtopic_id": None, "topic_id": None, "qism": "",
                    "ball": 0.0, "holat": "xato",
                    "izoh": f"QOLDA dagi subtopic_id={sid} bazada topilmadi"}
        return {"subtopic_id": topildi[0], "topic_id": topildi[1],
                "qism": topildi[2], "ball": 1.0, "holat": "qolda"}

    k = kalit(varaq["mavzu"])
    eng_yaxshi, eng_ball = None, 0.0
    for sid, tid, nom in qismlar:
        if kalit(nom) == k:                      # aynan mos
            return {"subtopic_id": sid, "topic_id": tid, "qism": nom,
                    "ball": 1.0, "holat": "aniq"}
        ball = UO.yaqinlik(varaq["mavzu"], nom)
        if ball > eng_ball:
            eng_yaxshi, eng_ball = (sid, tid, nom), ball
    if eng_yaxshi and eng_ball >= chek:
        sid, tid, nom = eng_yaxshi
        return {"subtopic_id": sid, "topic_id": tid, "qism": nom,
                "ball": round(eng_ball, 3), "holat": "taklif"}
    sid, tid, nom = eng_yaxshi if eng_yaxshi else (None, None, "")
    return {"subtopic_id": None, "topic_id": None, "qism": nom,
            "ball": round(eng_ball, 3), "holat": "topilmadi"}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--chek", type=float, default=CHEK,
                   help="taklif uchun eng kam o'xshashlik balli")
    a = p.parse_args()

    if not BAZA.exists():
        p.error(f"baza topilmadi: {BAZA}")

    conn = sqlite3.connect(BAZA)
    qismlar = qism_mavzular(conn)
    vs = varaqlar()

    natija = []
    for v in vs:
        m = moslashtir(v, qismlar, a.chek)
        natija.append({**v, **m})

    # Bitta qism mavzuga necha varaq tushganini sanaymiz — birlashtirish
    # kerak bo'ladigan joylarni ko'rsatish uchun.
    sanoq: dict[int, int] = {}
    for r in natija:
        if r["subtopic_id"]:
            sanoq[r["subtopic_id"]] = sanoq.get(r["subtopic_id"], 0) + 1
    for r in natija:
        r["birga"] = sanoq.get(r["subtopic_id"] or -1, 0) > 1

    sanoq_holat: dict[str, int] = {}
    for r in natija:
        sanoq_holat[r["holat"]] = sanoq_holat.get(r["holat"], 0) + 1
    bogliq = sum(1 for r in natija if r["subtopic_id"])

    CHIQISH_JSON.parent.mkdir(parents=True, exist_ok=True)
    io.open(CHIQISH_JSON, "w", encoding="utf-8").write(
        json.dumps({"chek": a.chek, "qatorlar": natija},
                   ensure_ascii=False, indent=1))

    belgi = {"aniq": "✅", "qolda": "✍️", "taklif": "🟡",
             "topilmadi": "❌", "birikmaydi": "➖", "xato": "⛔"}
    qatorlar = [
        "# Tarix nazariya varaqlari — qism mavzu mosligi",
        "",
        f"Jami **{len(natija)}** varaq, shundan **{bogliq}** tasi qism "
        f"mavzuga bog'landi.",
        "",
        "| belgi | holat | ma'nosi |",
        "|---|---|---|",
        "| ✅ | aniq | nomi bazadagi qism mavzu bilan aynan bir xil |",
        "| ✍️ | qolda | `QOLDA` jadvalida qo'lda tasdiqlangan |",
        "| 🟡 | taklif | o'xshashlik balli chegaradan yuqori |",
        "| ➖ | birikmaydi | MS tasnifida mos qism mavzu yo'q (ataylab) |",
        "| ❌ | topilmadi | mos keladigani topilmadi — ko'rib chiqing |",
        "| ⛔ | xato | `QOLDA` dagi id bazada yo'q |",
        "",
        "| № | Varaq mavzusi | Qism mavzu | id | Ball | Holat |",
        "|---|---|---|---|---|---|",
    ]
    for r in natija:
        birga = " ⧉" if r["birga"] else ""
        qatorlar.append(
            "| %s | %s | %s | %s | %s | %s %s%s |" % (
                r["raqam"] if r["raqam"] is not None else "—",
                r["mavzu"], r["qism"] or "—",
                r["subtopic_id"] or "—", r["ball"],
                belgi.get(r["holat"], "?"), r["holat"], birga))
    qatorlar += [
        "",
        "⧉ — shu qism mavzuga bir nechta varaq tushdi; joylashda ular "
        "bitta PDFga birlashtiriladi.",
        "",
    ]
    izohli = [r for r in natija if r.get("izoh")]
    if izohli:
        qatorlar.append("## Izohlar\n")
        for r in izohli:
            qatorlar.append("* **%s** — %s" % (r["mavzu"], r["izoh"]))
        qatorlar.append("")
    CHIQISH_MD.parent.mkdir(parents=True, exist_ok=True)
    io.open(CHIQISH_MD, "w", encoding="utf-8").write("\n".join(qatorlar))

    print("Varaq: %d   bog'landi: %d" % (len(natija), bogliq))
    for h, n in sorted(sanoq_holat.items()):
        print("   %-11s %d" % (h, n))
    print("Jadval:", CHIQISH_MD.relative_to(ILDIZ).as_posix())
    print("JSON:  ", CHIQISH_JSON.relative_to(ILDIZ).as_posix())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
