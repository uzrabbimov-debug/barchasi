# -*- coding: utf-8 -*-
"""Innova to'plami mundarijasini o'qiydi va Excel qism-mavzulariga bog'laydi.

Innova to'plamida 145 ta raqamlangan bo'lim bor, Excel mundarijasida
esa 134 ta qism-mavzu. Ular BIR XIL EMAS: Innova ba'zi mavzuni ikkiga
bo'lgan (masalan «Vazn» va «Vaznsizlik» alohida), ba'zisini esa
birlashtirgan. Shu sababli moslik BIR-BIRGA emas.

Loyiha qarori: TUZILMA -- Innova. Hujjatlar Innova bo'limlari
tartibida chiqadi, Excel misol turlari esa shu bo'limlarga taqsimlanadi.
Bu jadval o'sha bog'lanishni saqlaydi.

`MOSLIK` da har Innova bo'limi uchun Excel qism-mavzu kodi turadi.
Qiymat RO'YXAT bo'lishi mumkin: Innova ba'zi bo'limda bir nechta
Excel qism-mavzusini birga beradi (masalan «64. Izojarayonlar» --
izotermik, izobarik va izoxorik jarayonlarning uchalasi ham).
`None` -- Excel'da bunday qism-mavzu YO'Q (yangi ochilishi kerak yoki
Innova bo'limi bizning dasturga kirmaydi). Taxmin qilinmaydi: aniq
bilinmagan joyda `None` turadi va hisobotda ko'rinadi.

    python tools/materials/innova_mundarija.py            # jadval
    python tools/materials/innova_mundarija.py --bogsiz   # faqat bog'lanmagan
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
PDF = ILDIZ / "fanlar" / "fizika" / "Bazauchun" / "Innova to'plam 2023 (3).pdf"

# Innova bo'lim raqami -> Excel qism-mavzu kodi
MOSLIK: dict[int, str | list[str] | None] = {
    # --- KINEMATIKA ---
    1: "0101", 2: "0102", 3: "0102", 4: "0103", 5: "0104",
    6: "0105", 7: "0105", 8: "0105", 9: "0106",
    10: "0110", 11: "0110", 12: "0111", 13: "0110",
    # --- DINAMIKA ASOSLARI ---
    14: "0202", 15: "0201", 16: "0203", 17: "0204", 18: "0205",
    19: "0205", 20: "0208", 21: "0210", 22: "0210", 23: "0107",
    24: "0108", 25: "0109", 26: "0206", 27: "0209", 28: "0209",
    # Innova «Bir necha kuch ta'siridagi harakat» -- 159 savollik keng
    # bo'lim. Uning ichida bitta jism dinamikasi (ishqalanish, qiya
    # tekislik, havo qarshiligi) ham, bog'langan jismlar (blok, arqon)
    # ham bor. Faqat `0212` ga bog'lansa 80 dan ortiq savolga mos usul
    # topilmaydi -- tekshiruvda aynan shu chiqdi.
    29: ["0203", "0207", "0209", "0211", "0212"],
    # --- STATIKA ---
    30: "0402",   # og'irlik markazi -- 0401 (kuch momenti) emas
    31: "0401",
    # --- SAQLANISH QONUNLARI ---
    32: "0301",
    33: ["0302", "0303"],   # saqlanish qonuni + to'qnashuvlar birga berilgan
    34: "0304",
    35: "0306",   # kinetik energiya (avval xato: 0305 quvvat)
    36: "0307", 37: "0307",
    38: "0308", 39: "0308",
    40: "0305",   # Quvvat
    41: "0309",   # FIK (avval yo'q kod 0310)
    # --- SUYUQLIK VA GAZLAR MEXANIKASI ---
    42: ["0404", "0405"],   # «Bosim. Paskal qonuni» -- ikkala qism-mavzu
    43: "0404", 44: "0404", 45: "0406", 46: "0405",
    47: "0407", 48: "0408",
    # --- TEBRANISH VA TO'LQINLAR ---
    49: "0501", 50: "0502", 51: "0503", 52: "0501", 53: "0504",
    54: "0505", 55: "0506", 56: "0507",
    # --- MOLEKULYAR KINETIK NAZARIYA ---
    57: ["0601", "0602"],   # modda tuzilishi: mol/Avogadro + diffuziya, Broun
    58: "0603", 59: "0604", 60: "0604",
    61: "0701",
    62: "0702",
    63: "0701",   # gaz massasi o'zgarishi -- Mendeleyev-Klapeyron tatbiqi
    64: ["0703", "0704", "0705"],   # izotermik, izobarik, izoxorik
    65: "0706",   # izojarayon grafiklari
    66: "0904",   # to'yingan bug', kritik temperatura
    67: "0905",   # havo namligi
    68: ["1001", "1002"],   # sirt taranglik + kapillyarlik
    69: ["1003", "1004"],   # kristall/amorf + deformatsiya, Yung moduli
    70: "0907",   # issiqlikdan kengayish
    # --- TERMODINAMIKA ASOSLARI ---
    71: "0801", 72: "0802", 73: "0803",
    74: ["0804", "0805"],   # 1-qonun va uning izojarayonlarga tatbiqi
    75: ["0806", "0808"],   # adiabatik jarayon + 2-qonun (Karno)
    76: "0807",
    # --- ELEKTROSTATIKA ---
    77: "1101", 78: "1101", 79: "1102",
    80: ["1103", "1106"],   # zaryadlangan shar/tekislik maydoni + o'tkazgichlar
    81: "1106",
    82: "1104", 83: "1104", 84: "1104",
    85: "1105",
    86: "1107", 87: "1108", 88: "1109",
    # --- O'ZGARMAS TOK QONUNLARI ---
    89: "1201",
    90: ["1202", "1203"],   # zanjir qismi uchun Om qonuni + qarshilik
    91: "1204",
    92: "1208",
    93: "1206", 94: "1206",
    95: ["1204", "1206"],   # lampalar ulanishi: qarshilik + quvvat
    96: "1205", 97: "1207",
    # --- TURLI MUHITLARDA ELEKTR TOKI ---
    98: "1301", 99: "1304", 100: "1303", 101: "1302", 102: "1303",
    103: None,   # «Aralash masalalar» -- takrorlash bo'limi, Excel'da mos
                 # qism-mavzu yo'q (bir nechta mavzuga tegishli aralash misollar)
    # --- ELEKTROMAGNIT HODISALAR ---
    104: ["1401", "1402"],   # magnit maydon + tokning magnit maydoni
    105: "1401", 106: "1403",
    107: "1404", 108: "1404",
    109: ["1501", "1502"],   # induksiya qonuni, Lens qoidasi + harakatdagi o'tkazgich
    110: "1503", 111: "1503",
    # --- ELEKTROMAGNIT TEBRANISHLAR VA TO'LQINLAR ---
    112: "1601", 113: "1601", 114: "1601",
    115: "1602",
    116: ["1602", "1603"],   # aktiv qarshilik: ta'sir etuvchi qiymatlar ham
    117: "1603", 118: "1603",
    119: ["1603", "1604"],   # RLC zanjiri: impedans + rezonans, quvvat
    120: "1605", 121: "1606", 122: "1606",
    # --- OPTIKA ---
    123: "1702", 124: "1704",
    125: None,   # «Yorug'likning to'lqin tabiati» -- Gyuygens prinsipi va
                 # yorug'lik tezligi; Excel'da bunday nazariy qism-mavzu yo'q
    126: "1704",
    127: "1705",
    # 128 va 131 -- Innova mundarijasida YO'Q (kitobning o'zida raqam tashlab
    # ketilgan), shu sababli jadvalda ham yo'q
    129: "1706", 130: "1707",
    132: "1801", 133: "1802", 134: "1804",
    135: "1901", 136: "1902",
    137: "1803",   # nurlanish va yutilish spektrlari
    138: "2001",
    139: None,   # «Rentgen nurlari» -- Excel mundarijasida rentgen nurlari
                 # bo'yicha qism-mavzu ochilmagan
    140: "2002",
    # --- ATOM VA YADRO FIZIKASI ---
    141: ["2101", "2102"],   # Rezerford tajribasi + Bor postulatlari
    142: ["2201", "2202"],   # yadro tuzilishi + radioaktivlik
    143: "2203",
    144: "2201",
    145: "2204",
}


def mundarija() -> list[tuple[int | None, str, int]]:
    """(bo'lim raqami, nom, bet). Raqami yo'q qator -- bo'lim sarlavhasi."""
    xom = subprocess.run(["pdftotext", "-f", "1", "-l", "4", str(PDF), "-"],
                         capture_output=True).stdout.decode("utf-8", "replace")
    t = re.sub(r"\.{2,}", " | ", xom)
    t = re.sub(r"\s+", " ", t)
    natija = []
    for nom, bet in re.findall(r"([^|]{3,90}?)\s*\|\s*(\d{1,3})\b", t):
        # Mundarija betining o'z belgisi qatorga yopishib keladi:
        # « ~2~ 40. Quvvat». Tilda IKKI TOMONDA -- oldingi naqsh faqat
        # keyingisini kutgani uchun 40, 77 va 116-bo'lim nomsiz qolib,
        # `qollanma.py` da KeyError bergan. FAQAT shu belgi olinadi:
        # undan keyingi raqam BO'LIM RAQAMI, uni kesib bo'lmaydi.
        nom = re.sub(r"^\s*~?\s*\d+\s*~\s*", "", nom.strip())
        nom = nom.strip(" ~-–")
        m = re.match(r"(\d{1,3})\.\s*(.+)", nom)
        if m:
            natija.append((int(m.group(1)), m.group(2).strip(), int(bet)))
        elif nom:
            natija.append((None, nom, int(bet)))
    return natija


def main() -> int:
    faqat_bogsiz = "--bogsiz" in sys.argv
    sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
    from qism_mavzular import royxat
    nomlar = {q["id"]: q["nom"] for q in royxat()}

    bogsiz = xato = 0
    for raqam, nom, bet in mundarija():
        if raqam is None:
            if not faqat_bogsiz:
                print(f"\n== {nom}  [{bet}]")
            continue
        kod = MOSLIK.get(raqam)
        if kod is None:
            bogsiz += 1
            print(f"  {raqam:>3}. {nom[:52]:<52} -> BOG'LANMAGAN")
            continue
        kodlar = [kod] if isinstance(kod, str) else list(kod)
        yoq = [k for k in kodlar if k not in nomlar]
        if yoq:
            xato += 1
            print(f"  {raqam:>3}. {nom[:52]:<52} -> XATO, yo'q kod: {yoq}")
        elif not faqat_bogsiz:
            tavsif = ", ".join(f"{k} {nomlar[k][:26]}" for k in kodlar)
            print(f"  {raqam:>3}. {nom[:52]:<52} -> {tavsif}")

    print(f"\nbog'langan: {len(MOSLIK) - xato}, bog'lanmagan: {bogsiz}, "
          f"xato kod: {xato}")
    return 1 if xato else 0


if __name__ == "__main__":
    raise SystemExit(main())
