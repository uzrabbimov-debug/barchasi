"""INOVA to'plamidan bir mavzuning savollarini ko'chiradi.

Savol matni PDF matn qatlamidan, grafik/rasm esa asl joylashgan rasmdan
olinadi — ikkalasi ham o'zgartirilmaydi. Natija: JSON + rasm fayllari.

Ishlatish:  python tools/materials/fizika/inova_kochir.py 9
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import fitz

import inova_chizma as chizma

ILDIZ = Path(__file__).resolve().parents[3]
MANBA = ILDIZ / "fanlar" / "fizika" / "INOVA" / "Innova to'plam 2023.pdf"

# Bet ikki ustunli: chap ~40-300 pt, o'ng ~310-575 pt.
USTUN_CHEGARA = 300.0
# Savol raqami qatorning boshida turadi: "12. ", "15*. ".
# Kitobda nuqtasiz yozilgan holatlar ham bor ("31 Velosiped..."),
# shuning uchun nuqta ixtiyoriy — raqam ketma-ketligi baribir
# tekshiriladi, ya'ni matn ichidagi son savol boshi bo'lib qolmaydi.
# Ikki shakl qabul qilinadi:
#   "12." yoki "15*."  — nuqta bilan, matn keyingi qatorda bo'lsa ham;
#   "31 Velosiped..."  — nuqtasiz, lekin keyin kamida uch harfli so'z.
# Ikkinchi shaklda qisqa so'z talab qilinmaydi, aks holda savol matni
# ichidagi "40 m" ham savol boshi bo'lib qolardi.
SAVOL_BOSHI = re.compile(
    r"^\s*(\d{1,3})\s*\*?\s*(?:[.)]|\s+[^\W\d_]{3,})"
)
# Kolontitul — har betda takrorlanadi, savolga kirmasin.
KOLONTITUL = re.compile(r"^(~\s*\d+\s*~|Innova o.quv markazi|Sardor Berdiyev)\s*$")
# Javob kaliti bloki: "1b", "10d", "100 b" — savol emas va workbookka
# umuman tushmasligi kerak (14-band: javob ko'rsatilmaydi).
# Qator butunlay javob juftliklaridan iborat bo'lsa — bu kalit.
# Bitta qatorda bir nechta juftlik bo'lishi mumkin: "1a 2c 3b 4b".
KALIT_QATOR = re.compile(r"^\s*(?:\d{1,3}\s?[a-eA-E][\s.,;]*)+$")
# 1–4-betlar mundarija: u yerdagi sarlavhalar mavzu boshi emas.
BIRINCHI_BET = 4
# Sarlavha shrifti — savol matnidan kattaroq.
SARLAVHA_OLCHAMI = 12.5
# Matn qatlamidan ishonchli tiklab bo'lmaydigan savol belgisi:
# vektor strelkasi (combining U+20D7) yoki ustma-ust kasr, ular
# `_{...}` bo'lib o'qiladi va savol ma'nosini buzadi.
# Ketma-ket ikkita indeks (`_{a}_{b}`) — bu oddiy indeks emas, kasr
# maxraji: PDFda kasr chizig'i ostidagi qism kichik shriftda bo'ladi
# va indeks deb o'qiladi. `t_{1} va t_{2}` esa normal.
BUZILGAN_FORMULA = re.compile(
    r"⃗|_\{[^}]*\}\s*_\{|\^\{[^}]*\}\s*_\{|[A-E]\)\s*_\{")
# Ustma-ust kasrli variantlar PDFda ustun bo'lib joylashadi va matn
# qatlamida tartibi buziladi: `A)` yolg'iz qatorda qoladi, maxraj esa
# alohida qatorda `_{...}` bo'lib boshlanadi. Bunday savolni matndan
# tiklab bo'lmaydi — u asl ko'rinishida rasm sifatida olinadi.
YOLGIZ_VARIANT = re.compile(r"^\s*[A-E]\)\s*$", re.MULTILINE)
MAXRAJ_QATORI = re.compile(r"^\s*_\{", re.MULTILINE)


def buzilganmi(matn: str) -> bool:
    """Savol matni qatlamdan ishonchli tiklanadimi."""
    if BUZILGAN_FORMULA.search(matn):
        return True
    return bool(YOLGIZ_VARIANT.search(matn) and MAXRAJ_QATORI.search(matn))


MUNDARIJA = ILDIZ / "fanlar" / "fizika" / "PREMIUM_INNOVA" / "00_INDEX" / "innova_mundarija.xlsx"


def mundarija_qatori(raqam: int) -> dict:
    """Mavzuning Excel'dagi nomi va bet diapazonini qaytaradi."""
    import openpyxl

    varaq = openpyxl.load_workbook(MUNDARIJA, read_only=True).active
    for qator in varaq.iter_rows(min_row=2, values_only=True):
        if qator[1] == raqam:
            return {"raqam": qator[1], "bolim": qator[2], "mavzu": qator[3],
                    "bet0": qator[4], "bet1": qator[5]}
    raise SystemExit(f"{raqam}-mavzu mundarijada yo'q")


def mavzu_chegarasi(hujjat: fitz.Document, raqam: int) -> tuple[tuple, tuple]:
    """Sarlavha va keyingi sarlavha o'rnini topadi.

    Bet diapazoni mundarijadan olinadi — savol raqamlari sarlavha naqshiga
    o'xshab ketgani uchun butun kitobni qidirish chalkashtiradi.
    """
    qator = mundarija_qatori(raqam)
    boshi = keyingisi = None

    def nomga_moslik(qator: str, nom: str) -> bool:
        """Qator mundarijadagi mavzu nomiga to'g'ri kelayotganini tekshiradi.

        Faqat raqamga qarash yetmaydi: savol raqami ham «35. » bilan
        boshlanadi va savol matnida ham «?» bo'lmasligi mumkin.
        """
        toza = re.sub(r"[^a-z]", "", qator.lower())
        kalit = re.sub(r"[^a-z]", "", nom.lower())[:14]
        return bool(kalit) and kalit in toza

    def sarlavha_orni(nomer: int, nom: str, ydan_bet: int, ygacha_bet: int):
        naqsh = re.compile(rf"^\s*{nomer}\s*\.\s*\S")
        for bet in range(max(BIRINCHI_BET, ydan_bet - 1),
                         min(hujjat.page_count, ygacha_bet + 1)):
            for blok in hujjat[bet].get_text("blocks"):
                # Blok qatorma-qator tekshiriladi: sarlavha yuqorisida
                # bo'lim nomi (KINEMATIKA), ostida esa birinchi savol
                # turishi mumkin — uchalasi bitta blokka tushadi.
                for qator in blok[4].splitlines():
                    tekshir_qator = qator.strip()
                    if naqsh.match(tekshir_qator) and nomga_moslik(tekshir_qator, nom):
                        return orin(bet, blok[0], blok[1]), bet, blok[1]
        return None

    boshi = sarlavha_orni(raqam, qator["mavzu"], qator["bet0"] - 2,
                          qator["bet0"] + 1)
    if boshi is None:
        raise SystemExit(f"{raqam}-mavzu sarlavhasi {qator['bet0']}-bet atrofida topilmadi")
    # Mundarijada ba'zi raqamlar yo'q (127 dan keyin darhol 129) —
    # shuning uchun keyingi MAVJUD mavzu qidiriladi.
    keyingi = None
    for nomzod in range(raqam + 1, raqam + 4):
        try:
            keyingi = mundarija_qatori(nomzod)
            break
        except SystemExit:
            continue
    keyingisi = (sarlavha_orni(keyingi["raqam"], keyingi["mavzu"],
                               keyingi["bet0"] - 2, keyingi["bet0"] + 2)
                 if keyingi else None)
    if keyingisi is None:
        oxirgi_bet = qator["bet1"] - 1
        keyingisi = ((oxirgi_bet + 1) * 100_000, oxirgi_bet, 10_000.0)
    return boshi, keyingisi


def orin(bet_raqami: int, x0: float, y0: float) -> float:
    """Betdagi o'qish o'rni: avval chap ustun to'liq, keyin o'ng ustun.

    Oddiy y koordinatasi yaramaydi — sarlavha chap ustunning o'rtasida
    tursa, o'ng ustunning tepasi undan "oldin" bo'lib qolardi.
    """
    return bet_raqami * 100_000 + (0 if x0 < USTUN_CHEGARA else 50_000) + y0


def qatorlab(bet: fitz.Page, bet_raqami: int) -> list[tuple[float, str]]:
    """Bet matnini ustun tartibida, qator-qator qaytaradi.

    Blok darajasi yaramaydi: PyMuPDF ba'zan bir nechta savolni bitta blokka
    qo'shib yuboradi va savol chegarasi yo'qoladi.
    """
    natija: list[tuple[float, str]] = []
    for blok in bet.get_text("dict")["blocks"]:
        if blok.get("type") != 0:
            continue
        for qator in blok["lines"]:
            # Yuqori indeks (m/s^2) matn qatlamida oddiy raqam bo'lib
            # qoladi. Uni span o'lchami va yuqoriga siljishi bo'yicha
            # tiklaymiz — aks holda birlik noto'g'ri o'qiladi.
            asos = max((q["size"] for q in qator["spans"]), default=0)
            # Asosiy matnning tayanch chizig'i: eng katta span'lar bo'yicha.
            tayanchlar = [q["bbox"][3] for q in qator["spans"]
                          if q["size"] >= asos - 0.6]
            tayanch = sum(tayanchlar) / len(tayanchlar) if tayanchlar else 0
            bolaklar = []
            for span in qator["spans"]:
                matn_bolak = span["text"]
                kichik = span["size"] < asos - 0.6
                if matn_bolak.strip() and kichik:
                    # Bo'lakning oxiridagi bo'sh joy saqlanadi: `m/s^{2}`
                    # dan keyin bo'shliq yo'qolib, `m/s2tezlanish`
                    # bo'lib qolardi.
                    dum = matn_bolak[len(matn_bolak.rstrip()):]
                    siljish = span["bbox"][3] - tayanch
                    if siljish < -asos * 0.12:      # m/s^2 kabi daraja
                        matn_bolak = "^{" + matn_bolak.strip() + "}" + dum
                    else:
                        # Kichik span ko'tarilmagan bo'lsa — indeks.
                        # INOVAda `t_1` ning pastga siljishi 0,2 pt ga
                        # teng va eski chegara (0,05*size) uni sezmay,
                        # `t1` bo'lib chiqardi.
                        matn_bolak = "_{" + matn_bolak.strip() + "}" + dum
                bolaklar.append(matn_bolak)
            matn = "".join(bolaklar)
            if not matn.strip() or KOLONTITUL.match(matn.strip()):
                continue
            # Bo'lim va mavzu sarlavhasi 15 pt shriftda (savol matni
            # 10,6 pt). Sarlavha savol emas: «1. Mexanikadagi asosiy
            # tushunchalar.» birinchi savolning matniga qo'shilib
            # ketardi.
            if asos >= SARLAVHA_OLCHAMI:
                continue
            x0, y0, y1 = (qator["bbox"][0], qator["bbox"][1],
                          qator["bbox"][3])
            natija.append((orin(bet_raqami, x0, y0), x0, y0, y1,
                           matn.rstrip()))
    return _qatorlarga_yig(natija)


def _qatorlarga_yig(bolaklar: list[tuple]) -> list[tuple[float, str]]:
    """Bir ko'rinadigan qatorning bo'laklarini birlashtiradi.

    PyMuPDF bitta qatorni bir necha bo'lakka bo'ladi: savol raqami
    (`2.`) alohida, yuqori indeksli bo'lak (`^{2}/2µg ...`) alohida
    keladi. Ular y bo'yicha ustma-ust tushadi, lekin y0 lari bir xil
    emas — shuning uchun saralash y bo'yicha emas, QATOR bo'yicha
    bo'ladi, qator ichida esa x bo'yicha. Aks holda `24.` bo'lak
    o'rtasiga tushib, savol boshi yo'qolardi.
    """
    bolaklar.sort(key=lambda b: (b[2], b[1]))
    qatorlar: list[list[tuple]] = []
    for bolak in bolaklar:
        _tartib, _x0, y0, y1, _matn = bolak
        joriy = qatorlar[-1] if qatorlar else None
        if joriy is not None:
            past = min(b[3] for b in joriy)
            yuqori = max(b[2] for b in joriy)
            balandlik = min(past - yuqori, y1 - y0)
            ustma_ust = min(past, y1) - max(yuqori, y0)
            # Bir xil ustundagi va bo'yi bo'yicha yarmidan ko'p
            # ustma-ust tushgan bo'lak — o'sha qatorning davomi.
            if (ustma_ust > balandlik * 0.5
                    and int(joriy[0][0] // 50_000) == int(bolak[0] // 50_000)):
                joriy.append(bolak)
                continue
        qatorlar.append([bolak])

    natija = []
    for qator in qatorlar:
        qator.sort(key=lambda b: b[1])
        natija.append((min(b[0] for b in qator),
                       "".join(b[4] for b in qator).rstrip()))
    natija.sort()
    return natija


def chizmalar(bet: fitz.Page, bet_raqami: int) -> list[dict]:
    """Betdagi chizma hududlarini o'qish tartibida qaytaradi.

    Alohida rasm obyektlari emas, butun chizma hududi olinadi: INOVAda
    bitta chizma ko'p hollarda bir nechta mayda rasm va chiziqdan
    yig'ilgan.
    """
    natija = []
    for nom, (x0, _x1) in chizma.USTUNLAR.items():
        for hudud in chizma.chizma_hududlari(bet, nom, 0.0, bet.rect.y1):
            natija.append({
                "hudud": hudud,
                "ustun": nom,
                "bet": bet_raqami,
                "tartib": orin(bet_raqami, x0, hudud.y0),
            })
    natija.sort(key=lambda r: r["tartib"])
    return natija


def savollarga_bol(qatorlar: list[tuple[float, str]]) -> list[dict]:
    """Qatorlarni savol raqamiga qarab guruhlaydi.

    Raqam ketma-ketligi shart: shunda variant ichidagi son ham, javob
    kalitidagi "1b 2c" ham yangi savol deb o'qilmaydi.
    """
    savollar: list[dict] = []
    joriy: dict | None = None
    kutilgan = 1
    for y, matn in qatorlar:
        mos = SAVOL_BOSHI.match(matn)
        if mos and int(mos.group(1)) == kutilgan and not KALIT_QATOR.match(matn.strip()):
            joriy = {"raqam": kutilgan, "y": y, "matn": matn.strip()}
            savollar.append(joriy)
            kutilgan += 1
            continue
        # Javob kaliti savol matniga qo'shilib ketmasligi kerak:
        # bo'lim oxiridagi "1b 2c 3b ..." bloki o'quvchiga javobni
        # ochib qo'yadi.
        if KALIT_QATOR.match(matn.strip()):
            continue
        if joriy is not None:
            joriy["matn"] += chr(10) + matn.strip()
    return savollar


def hudud_boglamlari(hujjat, boshi: float, oxiri: float) -> list[dict]:
    """Ikki o'qish-tartib nuqtasi orasidagi ustun bo'laklari.

    Savol ustun yoki bet oxirida boshlanib, davomi keyingi ustunga
    o'tishi mumkin — chizma esa aynan o'sha davomida turadi. Shuning
    uchun hudud bitta to'rtburchak emas, bo'laklar ro'yxati.
    """
    bolaklar = []
    joriy = boshi
    while joriy < oxiri and len(bolaklar) < 4:
        bet = int(joriy // 100_000)
        ong = joriy % 100_000 >= 50_000
        if bet >= hujjat.page_count:
            break
        # Chap ustun shu betning o'ng ustunida tugaydi, o'ng ustun esa
        # keyingi betda. Ilgari chap ustun uchun ham keyingi bet
        # olingan edi va savol hududi bitta buzuq bo'lakka aylanib,
        # keyingi ustundagi chizma QA ko'rinmay qolgan edi.
        bolak_oxiri = bet * 100_000 + (100_000 if ong else 50_000)
        chegara = min(oxiri, bolak_oxiri)
        ygacha = (chegara % 50_000 if chegara < bolak_oxiri
                  else hujjat[bet].rect.y1)
        bolaklar.append({
            "bet": bet + 1, "ustun": "ong" if ong else "chap",
            "ydan": round(joriy % 50_000, 1), "ygacha": round(ygacha, 1),
        })
        joriy = bolak_oxiri
    return bolaklar


def kochir(raqam: int) -> dict:
    hujjat = fitz.open(MANBA)
    (boshi_orin, bet0, _), (oxir_orin, bet1, _) = mavzu_chegarasi(hujjat, raqam)
    chiqish = ILDIZ / "fanlar" / "fizika" / "asl" / f"{raqam:03d}"
    (chiqish / "rasm").mkdir(parents=True, exist_ok=True)

    barcha_matn: list[tuple[float, str]] = []
    barcha_rasm: list[dict] = []
    for bet in range(bet0, bet1 + 1):
        sahifa = hujjat[bet]
        barcha_matn += [q for q in qatorlab(sahifa, bet) if boshi_orin <= q[0] < oxir_orin]
        barcha_rasm += [r for r in chizmalar(sahifa, bet) if boshi_orin <= r["tartib"] < oxir_orin]
    barcha_matn.sort()
    barcha_rasm.sort(key=lambda r: r["tartib"])

    savollar = savollarga_bol(barcha_matn)

    # Chizma o'zidan oldingi savolga tegishli: INOVAda grafik savol
    # matnidan keyin turadi.
    for rasm in barcha_rasm:
        oldingi = [s for s in savollar if s["y"] <= rasm["tartib"]]
        egasi = oldingi[-1] if oldingi else None
        if egasi is None:
            continue
        tartib_raqam = len(egasi.get("rasmlar", [])) + 1
        nom = f"{raqam:03d}_s{egasi['raqam']:03d}_{tartib_raqam}.png"
        sahifa = hujjat[rasm["bet"]]
        metadata = chizma.saqla(sahifa, rasm["hudud"], chiqish / "rasm" / nom)
        egasi.setdefault("rasmlar", []).append(metadata)

    # Matn qatlamidan ishonchli tiklab bo'lmaydigan savollar (vektor
    # belgisi, ustma-ust kasr) asl ko'rinishida rasm sifatida olinadi:
    # matnni "tuzatish" savolni o'zgartirgan bo'lardi.
    for tartib, savol in enumerate(savollar):
        if not buzilganmi(savol["matn"]):
            continue
        bet = int(savol["y"] // 100_000)
        ustun = "ong" if savol["y"] % 100_000 >= 50_000 else "chap"
        keyingi = savollar[tartib + 1] if tartib + 1 < len(savollar) else None
        # Savol hududi keyingi savolgacha, lekin faqat shu ustun va shu bet.
        ygacha = 10_000.0
        if keyingi is not None and int(keyingi["y"] // 100_000) == bet and (
                ("ong" if keyingi["y"] % 100_000 >= 50_000 else "chap") == ustun):
            ygacha = keyingi["y"] % 50_000
        ydan = savol["y"] % 50_000
        hudud = chizma.savol_hududi(hujjat[bet], ustun, ydan, ygacha)
        if hudud is None:
            continue
        nom = f"{raqam:03d}_s{savol['raqam']:03d}_matn.png"
        savol["matn_rasmi"] = chizma.saqla(
            hujjat[bet], hudud, chiqish / "rasm" / nom,
            chegara_tekshir=False)
        savol["savol_rejimi"] = "MATN_RASM"

    # Savolning manbadagi hududi QA uchun saqlanadi: chizma to'liq
    # tushganini tekshirish uchun aynan shu hudud manba bilan
    # solishtiriladi (asset mavjudligi to'liqlikni isbotlamaydi).
    for tartib, savol in enumerate(savollar):
        keyingi = savollar[tartib + 1] if tartib + 1 < len(savollar) else None
        oxir = keyingi["y"] if keyingi is not None else oxir_orin
        savol["manba_hududi"] = hudud_boglamlari(hujjat, savol["y"], oxir)

    for savol in savollar:
        savol.pop("y", None)

    qator = mundarija_qatori(raqam)
    natija = {
        "mavzu_raqami": raqam,
        "bolim": qator["bolim"],
        "mavzu": qator["mavzu"],
        "betlar": [bet0 + 1, bet1 + 1],
        "savollar_soni": len(savollar),
        "savollar": savollar,
    }
    (chiqish / "asl.json").write_text(
        json.dumps(natija, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    return natija


if __name__ == "__main__":
    hisobot = kochir(int(sys.argv[1]))
    print(f"{hisobot['mavzu_raqami']}-mavzu: betlar {hisobot['betlar']}, "
          f"{hisobot['savollar_soni']} savol")
