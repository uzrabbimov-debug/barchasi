# -*- coding: utf-8 -*-
"""0110 (Aylana bo'ylab tekis harakat) savollarini bittalab tuzatadi.

Beshta mustaqil tekshiruvchi 61 savolni O'ZI yechib chiqdi. Topilgan
nuqsonlar shu yerda tuzatiladi. Uch xil amal bor:

  ALMASH  -- matn/variant ichidagi aniq bo'lakni almashtirish;
  KALIT   -- javob harfini tuzatish;
  CHIQAR  -- savolni bankdan chiqarib tashlash (`status`ni o'zgartirib),
             chunki uni TUZATIB bo'lmaydi: chizmasi yo'q, matni chala
             yoki takroriy.

`CHIQAR` da savol O'CHIRILMAYDI -- `status` `chala` ga o'tadi va sabab
`qc_notes` ga yoziladi. Manba yo'qolmaydi, keyin tiklash mumkin.

    python migrations/qism0110_tuzatish.py --quruq
    python migrations/qism0110_tuzatish.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# (bank_id, ustun, eski, yangi, sabab)
ALMASH = [
    # Hujjatdagi variantlar tartibi `options_json` bilan ZID edi:
    # varaqda B=8, C=6; jsonda B=6, C=8. Kalit C, to'g'ri javob esa
    # T = 8 s. Ya'ni bosma varaqda kalit NOTO'G'RI variantni ko'rsatardi.
    # Butun bankda shunday savol bittagina -- shu.
    (37980, "latex_body", "A) $1{,}6$ & B) $8$ \\\\[1.6ex]\nC) $6$",
     "A) $1{,}6$ & B) $6$ \\\\[1.6ex]\nC) $8$",
     "variantlar tartibi options_json bilan zid edi"),
    (37980, "latex_body", "(p$i^{2}$=$10$)", "($\\pi^{2} = 10$)",
     "pi^2 buzuq terilgan edi"),
    # Savol matnida TENGLAMA yo'q edi -- «Disk tenglamaga ko'ra» deb
    # boshlanib, qaysi tenglama ekani aytilmagan. Shu holida savolni
    # yechib bo'lmasdi. Tenglama izohda saqlanib qolgan.
    (32542, "latex_body", "Disk tenglamaga ko'ra aylanma harakat qilmoqda.",
     "Disk $\\varphi = 40 + 50t - 25t^{2}$ tenglamaga ko'ra aylanma "
     "harakat qilmoqda.",
     "matndan tushib qolgan tenglama tiklandi (izohdan)"),
    # D variantiga kitob nomi yopishib qolgan. Uzunligi bilan javobni
    # ochib qo'yardi.
    (33387, "latex_body",
     "D) $1$, $4$, $5$ Lazizbek Norxo'rozov Milliy serfikat kitobi $10$",
     "D) $1$, $4$, $5$", "variantga kitob nomi yopishgan edi"),
    (33387, "options_json",
     '"D": "1, 4, 5 Lazizbek Norxo\'rozov Milliy serfikat kitobi 10"',
     '"D": "1, 4, 5"', "variantga kitob nomi yopishgan edi"),
    # Burchak birligi yo'qolgan yoki `^{0}` (nolinchi daraja) bo'lib qolgan
    (32286, "latex_body", "$1000$ burchakka", "$1000^{\\circ}$ burchakka",
     "burchak birligi yo'q edi"),
    (29067, "latex_body", "($60^{0}$)", "($60^{\\circ}$)",
     "^{0} nolinchi daraja o'qiladi, ^{\\circ} bo'lishi kerak"),
    (25532, "latex_body", "$30^{0}$ burchak", "$30^{\\circ}$ burchak",
     "^{0} nolinchi daraja o'qiladi"),
    # «gradus» so'zi burchak kontekstida -- o'zbekcha «daraja»
    (29869, "latex_body", "gradusdagi qiymatini", "darajadagi qiymatini",
     "burchakda «gradus» emas, «daraja»"),
    (37914, "latex_body", "necha gradusga", "necha darajaga",
     "burchakda «gradus» emas, «daraja»"),
    (37918, "latex_body", "necha gradusga", "necha darajaga",
     "burchakda «gradus» emas, «daraja»"),
    # Imlo va bo'shliq
    (28991, "latex_body", "Harakat tezligi", "harakat tezligi",
     "jumla o'rtasida bosh harf"),
    (36801, "latex_body", "notog'ri", "noto'g'ri", "imlo xatosi"),
    (34218, "latex_body", "tushmoqda.Jism", "tushmoqda. Jism",
     "nuqtadan keyin bo'shliq yo'q"),
    (30937, "latex_body", "r=$7{,}5$m", "r = $7{,}5$ m", "bo'shliq yo'q"),
    (30937, "latex_body", "$10$m/s", "$10$ m/s", "bo'shliq yo'q"),
]

# bank_id -> sabab
CHIQAR = {
    31756: "chizmaga tayanadi (C nuqta), chizma yo'q -- yechib bo'lmaydi",
    32607: "matn chala: harakat turlari ro'yxati tushib qolgan, "
           "oxirida begona «60» qolgan",
    28918: "25532 ning aynan dublikati; ustiga «30 gradus» «300» bo'lib "
           "buzilgan",
    36072: "23914 ning takrori; variantlarida pi ASCII harf bilan",
}


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    # DIQQAT: bir ustunga bir NECHTA tuzatish bo'lishi mumkin (37980 da
    # ham variantlar tartibi, ham `pi^2` tuzatiladi). Har safar bazadan
    # yangidan o'qilsa, ikkinchi tuzatish birinchisini BEKOR qiladi --
    # ikkalasi ham yozishdan oldin bir xil asl matnni ko'radi. Shuning
    # uchun o'zgarishlar shu yerda TO'PLANIB boradi.
    joriy: dict[tuple[int, str], str] = {}
    yozuv, xato, otib = {}, [], 0
    for bid, ustun, eski, yangi, sabab in ALMASH:
        kalit = (bid, ustun)
        if kalit not in joriy:
            r = db.execute(f"SELECT {ustun} AS q FROM question_bank_v2 "
                           "WHERE id = ?", (bid,)).fetchone()
            if r is None:
                xato.append(f"{bid}: bankda yo'q")
                continue
            joriy[kalit] = r["q"] or ""
        matn = joriy[kalit]
        if eski not in matn:
            if yangi in matn:
                otib += 1                 # allaqachon tuzatilgan
            else:
                xato.append(f"{bid} ({ustun}): topilmadi -> {eski[:46]!r}")
            continue
        print(f"  {bid} {ustun}: {sabab}")
        print(f"     - {eski[:78]}")
        print(f"     + {yangi[:78]}")
        joriy[kalit] = matn.replace(eski, yangi)
        yozuv[kalit] = joriy[kalit]

    print(f"\nalmashtirish: {len(yozuv)}, o'tkazildi: {otib}, "
          f"xato: {len(xato)}")
    for x in xato:
        print(f"   {x}")

    chiqim = []
    for bid, sabab in CHIQAR.items():
        r = db.execute("SELECT status FROM question_bank_v2 WHERE id = ?",
                       (bid,)).fetchone()
        if r is None:
            xato.append(f"{bid}: bankda yo'q")
            continue
        if r["status"] != "qc_passed":
            otib += 1
            continue
        print(f"  CHIQAR {bid}: {sabab}")
        chiqim.append((f"0110 ko'rigi: {sabab}", bid))
    print(f"chiqariladi: {len(chiqim)}")

    if xato:
        return 1
    if quruq:
        print("(quruq -- yozilmadi)")
        return 0
    if not yozuv and not chiqim:
        print("hammasi joyida")
        return 0

    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")
    for (bid, ustun), qiymat in yozuv.items():
        db.execute(f"UPDATE question_bank_v2 SET {ustun} = ? WHERE id = ?",
                   (qiymat, bid))
    db.executemany(
        "UPDATE question_bank_v2 SET status = 'chala', "
        "qc_notes = COALESCE(qc_notes || ' | ', '') || ? WHERE id = ?", chiqim)
    db.commit()
    print(f"{len(yozuv)} almashtirish, {len(chiqim)} savol chiqarildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
