# -*- coding: utf-8 -*-
"""Terilgan bo'limlarga AYNAN tushgan savollarni tekshiradi.

`qollanma_nazorat.py` butun bankni ko'radi, `quvur_nazorat.py` esa
quvurni. Bu skript uchinchi savolga javob beradi: FALON BO'LIMGA
tushgan savollarning o'zi tozami?

Savol ro'yxati har bo'lim papkasidagi `manbalar.md` dan olinadi --
u qaysi savol qayerdan kelganini yozib boradi, ya'ni hujjatda
haqiqatan nima borligining aniq ro'yxati.

Har savol uchun uchta tekshiruv:
  * matn nuqsonlari  -- `kochirma_nuqsonlari()` (bank tomoni);
  * chizma nuqsonlari -- `chizma_nuqsonlari()` (ip, blok, o'lcham);
  * quvur nuqsonlari  -- `tana_tozala()` dan keyingi qavs/`$` muvozanati.

Ishlatish:
    venv/Scripts/python.exe tools/materials/bolim_nazorat.py 1 20
    venv/Scripts/python.exe tools/materials/bolim_nazorat.py 1 20 --toliq
"""
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import qollanma as q
from qollanma_nazorat import chizma_nuqsonlari, kochirma_nuqsonlari
from quvur_nazorat import nuqsonlar as quvur_nuqsonlari

INNOVA = Path("oquv_materiallari/fizika/innova")
SAVOL_ID = re.compile(r"^- `(\d+)`", re.M)
# FAQAT hujjatga chiqadigan maydonlar. `stem_text` umuman
# ishlatilmaydi, `options_json` esa faqat filtr uchun o'qiladi
# (to'rt variantlimi, variantlar farqlimi) -- bosmaga tushmaydi.
# Ularni tekshirish ro'yxatni yolg'on bayroq bilan to'ldiradi.
MAYDON = ("latex_body", "answer_explanation")
# Savolni bazadan o'qishda kerak bo'ladigan to'liq ro'yxat.
USTUN = ("latex_body", "stem_text", "options_json", "answer_explanation")


def bolim_savollari(bolim: int):
    """`manbalar.md` dan shu bo'limga tushgan savol id larini oladi."""
    papka = sorted(INNOVA.glob("%02d-mavzu_*" % bolim))
    if not papka:
        return None, []
    manba = papka[0] / "manbalar.md"
    if not manba.exists():
        return papka[0].name, []
    matn = manba.read_text(encoding="utf-8", errors="replace")
    # Tartib saqlanadi, takror tashlanadi.
    korilgan, idlar = set(), []
    for m in SAVOL_ID.finditer(matn):
        i = int(m.group(1))
        if i not in korilgan:
            korilgan.add(i)
            idlar.append(i)
    return papka[0].name, idlar


def savol_tekshir(r):
    """Bitta savolning uch tomonlama nuqsonlari."""
    top = []
    for nom in MAYDON:
        xom = r[nom]
        if not xom:
            continue
        # DIQQAT. Tekshiruv XOM matnga emas, QUVURDAN CHIQQAN matnga
        # qo'llanadi. Sabab: bankda `m/s2` deb yozilgan bo'lishi
        # mumkin, lekin `daraja_tikla()` uni `m/s^{2}` ga aylantiradi
        # va o'quvchi to'g'ri yozuvni ko'radi. Xom matnni tekshirsak,
        # quvur hal qilgan 196 ta «nuqson» ro'yxatni to'ldirib,
        # HAQIQIYSINI ko'rinmas qilib qo'yadi (2026-09-05).
        chiq = q.tana_tozala(xom)
        # Bo'g'in belgisi OLIB TASHLANADI. `tana_tozala()` so'zlarni
        # bo'g'inlaydi (`mu\-so\-ba\-qa`), bo'g'in belgisi esa so'z
        # chegarasini buzadi: yunon harfi qoidasi «musobaqasida» ni
        # `mu` deb o'qib yolg'on bayroq ko'taradi. Belgi bosmada
        # ko'rinmaydi, shuning uchun tekshiruvdan chiqariladi.
        soz = chiq.replace("\\-", "")
        for n in kochirma_nuqsonlari(soz):
            top.append("%s: %s" % (nom, n))
        # Quvur nuqsoni FAQAT quvur tug'dirgan bo'lsa ayb quvurda.
        if quvur_nuqsonlari(chiq) and not quvur_nuqsonlari(xom):
            top.append("%s: quvur -- %s"
                       % (nom, "; ".join(quvur_nuqsonlari(chiq))))
    if r["latex_body"] and "tikzpicture" in r["latex_body"]:
        for n in chizma_nuqsonlari(r["latex_body"]):
            top.append("chizma: %s" % n)
    return top


def main():
    sonlar = [int(a) for a in sys.argv[1:] if a.isdigit()]
    dan, gacha = (sonlar + [sonlar[0] if sonlar else 1])[:2] if sonlar \
        else (1, 20)
    toliq = "--toliq" in sys.argv

    db = sqlite3.connect("data/ai_ustoz.db")
    db.row_factory = sqlite3.Row
    jami_savol = jami_nuqson = jami_chizma = 0
    print("%-6s%-46s%7s%7s%8s" % ("BO'LIM", "NOM", "SAVOL", "CHIZMA", "NUQSON"))
    print("-" * 76)
    for b in range(dan, gacha + 1):
        nom, idlar = bolim_savollari(b)
        if nom is None:
            print("%-6d(papka yo'q)" % b)
            continue
        n_chizma = n_nuqson = 0
        xabar = []
        for i in idlar:
            r = db.execute(
                "SELECT %s FROM question_bank_v2 WHERE id = ?"
                % ", ".join(USTUN), (i,)).fetchone()
            if r is None:
                xabar.append("      %d: bazada yo'q" % i)
                n_nuqson += 1
                continue
            if r["latex_body"] and "tikzpicture" in r["latex_body"]:
                n_chizma += 1
            for t in savol_tekshir(r):
                n_nuqson += 1
                xabar.append("      %d: %s" % (i, t))
        jami_savol += len(idlar)
        jami_chizma += n_chizma
        jami_nuqson += n_nuqson
        belgi = "!" if n_nuqson else " "
        print("%s%-5d%-46s%7d%7d%8d"
              % (belgi, b, nom.split("_", 1)[-1][:46], len(idlar),
                 n_chizma, n_nuqson))
        for x in (xabar if toliq else xabar[:4]):
            print(x)
    print("-" * 76)
    print("JAMI: %d savol, %d chizma, %d nuqson"
          % (jami_savol, jami_chizma, jami_nuqson))
    return 1 if jami_nuqson else 0


if __name__ == "__main__":
    sys.exit(main())
