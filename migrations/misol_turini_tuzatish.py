# -*- coding: utf-8 -*-
"""Savolga noto'g'ri biriktirilgan misol turini tuzatadi.

Misol turlari agentlar tomonidan biriktirilgan edi. Beshta mustaqil
audit (har biri savolni O'ZI yechib, keyin tur nomi bilan solishtirib)
1957 biriktirmadan 26 tasida usul haqiqatan boshqa ekanini topdi.

Xatoning asosiy shakli -- NOMA'LUM teskari qo'yilgan: tur «tormoz
yo'lini topish» deydi, savolda esa tormoz yo'li BERILGAN va ishqalanish
koeffitsiyenti so'ralgan. Formula bir xil, lekin o'quvchiga ko'rsatilgan
usul nomi yo'ldan ozdiradi.

`None` -- turni olib tashlash: qism-mavzu ro'yxatida mos usul YO'Q.
Yolg'on nom ko'rsatgandan ko'ra hech narsa ko'rsatmagan yaxshi.

    python migrations/misol_turini_tuzatish.py --quruq
    python migrations/misol_turini_tuzatish.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"

# savol id -> (yangi misol_turi_id yoki None, sabab)
TUZATISH = {
    # 1-5 mavzular
    53:   (1753, "yechim momentlar muvozanati, bir nuqtadagi kuchlar emas"),
    254:  (308,  "umumiy tezlik oraliq qadam, so'ralgani yo'qolgan energiya foizi"),
    255:  (305,  "tezlik hisoblanmaydi, impuls o'zgarishi bo'yicha savol"),
    256:  (308,  "qarshi vagonlarda yo'qolgan energiya foizi so'ralgan"),
    261:  (None, "so'ralgani sakrash davri (vaqt); 0308 da vaqt turi yo'q"),
    1089: (546,  "sifat savoli emas, rezonans shartidan v = 2*pi*R*nu hisobi"),
    1319: (None, "kema bir yo'nalishda: ayirma formulasi kerak; 0108 da mos tur yo'q"),
    1424: (238,  "tormoz yo'li berilgan, so'ralgani ishqalanish koeffitsiyenti"),
    # 6-10 mavzular
    741:  (735,  "p-V grafigi ostidagi yuzalar taqqoslanadi, izotermik formula emas"),
    # 11-14 mavzular
    1897: (969,  "potensiallar farqi berilgan, so'ralgani zaryad q = A/U"),
    938:  (1018, "energiya berilmagan, kuchlanishlardan natijaviy energiya izlanadi"),
    940:  (1018, "energiya berilmagan, kuchlanishlardan natijaviy energiya izlanadi"),
    # 15-18 mavzular
    1254: (1208, "so'ralgani EYuK emas, induksion tok kuchi"),
    2055: (1222, "rels yo'q, tok berilgan; noma'lum -- o'tkazgich tezligi"),
    802:  (1371, "ko'zgu qo'zg'almas: javob jismning tasvirga nisbatan tezligi"),
    803:  (1371, "shu munosabatning teskarisi, ko'zguga nisbatan emas"),
    1274: (1324, "FIK berilgan, noma'lum -- ikkilamchi quvvat"),
    1102: (1453, "D = -2,25 dptr sochuvchi linza -- miyopiya"),
    1103: (1453, "ko'zoynak -4 dptr sochuvchi -- miyopiya"),
    2157: (1453, "ko'zoynak -6 dptr sochuvchi -- miyopiya"),
    2175: (1499, "hisob yo'q, nurlanishlarni chastota bo'yicha tartiblash"),
    # 19-22 mavzular
    579:  (None, "birlik almashtirish (m/s -> cm/s); 1901 da mos tur yo'q"),
    611:  (1546, "E = 5*Ek nisbatidan tezlik topiladi, Ek = E0 sharti yo'q"),
    614:  (1539, "impuls berilgan, so'ralgani massa m = p/v"),
    621:  (1548, "Ek = h*nu dan to'liq energiya E = Ek + m*c^2"),
    2200: (None, "sof sifat savoli, hisob yo'q; 2101 da mos tur yo'q"),
}


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    yozuv, xato, otib = [], [], 0
    for sid, (yangi, sabab) in TUZATISH.items():
        r = db.execute(
            "SELECT s.qism_mavzu, s.misol_turi_id, t.nom FROM savollar s "
            "LEFT JOIN misol_turlari t ON t.id = s.misol_turi_id "
            "WHERE s.id = ?", (sid,)).fetchone()
        if r is None:
            xato.append(f"savol {sid}: bazada yo'q")
            continue
        if r["misol_turi_id"] == yangi:
            otib += 1                       # allaqachon tuzatilgan
            continue
        nom = "(olib tashlanadi)"
        if yangi is not None:
            # YANGI TUR SHU QISM-MAVZUNIKI bo'lishi SHART. Boshqa
            # qism-mavzu turini biriktirish jim nuqson: hujjat
            # terilaveradi, lekin nom mavzuga aloqasiz bo'lib qoladi.
            y = db.execute("SELECT nom, qism_mavzu FROM misol_turlari "
                           "WHERE id = ?", (yangi,)).fetchone()
            if y is None:
                xato.append(f"savol {sid}: {yangi} turi yo'q")
                continue
            if y["qism_mavzu"] != r["qism_mavzu"]:
                xato.append(f"savol {sid}: {yangi} turi "
                            f"{y['qism_mavzu']} ga tegishli, "
                            f"savol esa {r['qism_mavzu']} da")
                continue
            nom = y["nom"]
        print(f"  {sid} ({r['qism_mavzu']})")
        print(f"      eski : {r['nom']}")
        print(f"      yangi: {nom}")
        print(f"      sabab: {sabab}")
        yozuv.append((yangi, f"Misol turi tuzatildi: {sabab}", sid))

    print(f"\ntuzatiladi: {len(yozuv)}, o'tkazildi: {otib}, xato: {len(xato)}")
    for x in xato:
        print(f"   {x}")
    if xato:
        return 1
    if quruq:
        print("(quruq -- yozilmadi)")
        return 0
    if not yozuv:
        print("hammasi joyida")
        return 0

    zaxira = BAZA.with_name(f"fizika.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")
    db.executemany(
        "UPDATE savollar SET misol_turi_id = ?, "
        "izoh = COALESCE(izoh || ' | ', '') || ? WHERE id = ?", yozuv)
    db.commit()
    print(f"{len(yozuv)} savol tuzatildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
