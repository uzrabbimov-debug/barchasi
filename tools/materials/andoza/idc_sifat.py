# -*- coding: utf-8 -*-
"""IDC "Geometriya" boblari uchun sifat darvozasi.

Har bob AYNAN bir xil sakkiz tekshiruvdan o'tadi. Birortasi yiqilsa
skript nol bo'lmagan kod bilan tugaydi -- bob "tayyor" deb hisoblanmaydi.

Eng muhim tekshiruv -- 4-si: kitobning JAVOBLAR sahifasidan ko'chirilgan
kalit va mustaqil ishlangan yechimlarning javobi mashina bilan
solishtiriladi. Ikkalasi turli manbadan keladi, shuning uchun chizmani
noto'g'ri o'qish shu yerda darrov ko'rinadi.

Ishlatish:
    python tools/materials/andoza/idc_sifat.py --bob 2
    python tools/materials/andoza/idc_sifat.py --bob 1 --bob 2
"""
from __future__ import annotations

import argparse
import importlib.util
import io
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from idc_boblar import bob as bob_ol  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
MATN = ILDIZ / "oquv_materiallari" / "matematika"
XLS = (ILDIZ / "mavzularboyicha" / "matematika" /
       "Matematika_Milliy_Sertifikat_Mavzular_misol_turlari_2140++.xlsx")
Q = chr(92)


def _normal(s: str):
    """Javobni solishtiriladigan QIYMATga aylantiradi.

    Kalitda "40^\\circ;140^\\circ", yechimda esa
    "\\alpha=40^\\circ, \\beta=140^\\circ" turishi mumkin -- ikkalasi bir
    xil javob. Shuning uchun yozilishi emas, javobdagi SONLAR ketma-ketligi
    solishtiriladi. Sonsiz javoblar ("Yo'q", "b va c") matn sifatida
    taqqoslanadi.
    """
    s = s.replace(Q + "dfrac", "/").replace(Q + "frac", "/")
    sonlar = re.findall(r"\d+(?:[.,]\d+)?", s)
    if sonlar:
        return tuple(sonlar)
    s = s.lower()
    s = re.sub(r"\\[a-z]+", "", s)
    s = re.sub(r"[\$\{\}\\^~ ,;.]", "", s)
    return s.replace("’", "'").replace("yo'q", "yoq")


def kochirmani_oqi(yol: Path):
    """(raqamlar, javob kaliti) ni ko'chirma faylidan oladi."""
    s = io.open(yol, encoding="utf-8").read()
    tana = s.split("EXCEL MUNDARIJASINI")[0]
    raqam = [int(x) for x in
             re.findall(re.escape(Q + "masala") + r"\{(\d+)\}", tana)]
    kalit = {}
    m = re.search(r"JAVOBLAR(.*?)\\end\{multicols\}", s, re.S)
    if m:
        ichi = m.group(1)
        # Javob bir necha qatorga bo'lingan bo'lishi mumkin -- keyingi
        # `\item` (yoki ro'yxat oxiri) gacha hammasi bitta javob.
        bolaklar = re.split(r"\\item\s", ichi)[1:]
        for i, j in enumerate(bolaklar, 1):
            j = re.split(r"\\end\{enumerate\}", j)[0]
            kalit[i] = " ".join(j.split())
    chizma = len(re.findall(re.escape(Q + "chizma") + r"\{", tana))
    return raqam, kalit, chizma


def log_tekshir(papka: Path, nom: str) -> tuple[int, int, int] | None:
    """(xato, overfull, bet) -- kerak bo'lsa qayta kompilyatsiya qiladi."""
    tex = papka / (nom + ".tex")
    if not tex.exists():
        return None
    log = papka / (nom + ".log")
    if not log.exists() or log.stat().st_mtime < tex.stat().st_mtime:
        subprocess.run(["xelatex", "-interaction=nonstopmode", tex.name],
                       cwd=papka, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
    if not log.exists():
        return None
    t = io.open(log, encoding="utf-8", errors="replace").read()
    bet = 0
    m = re.findall(r"\((\d+) pages?", t) or re.findall(r"(\d+) pages", t)
    if m:
        bet = int(m[-1])
    return len(re.findall(r"^! ", t, re.M)), t.count("Overfull"), bet


def import_skript(raqam: int):
    yol = (Path(__file__).resolve().parent
           / ("idc_geo_bob%d_kitob.py" % raqam))
    if not yol.exists():
        return None
    spec = importlib.util.spec_from_file_location("bob%d" % raqam, yol)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tekshir(raqam: int) -> list[tuple[str, bool, str]]:
    b = bob_ol(raqam)
    natija = []

    def qay(nom, shart, izoh=""):
        natija.append((nom, bool(shart), izoh))

    # 1) Ko'chirma fayli: masalalar soni va uzluksiz tartib
    kfayl = MATN / b.kochirma
    if not kfayl.exists():
        qay("1. Ko'chirma fayli", False, "topilmadi: " + b.kochirma)
        return natija
    raqamlar, kalit, chizma = kochirmani_oqi(kfayl)
    qay("1. Ko'chirmada masala soni", len(raqamlar) == b.savol,
        "%d / kitobda %d" % (len(raqamlar), b.savol))
    qay("2. Tartib 1..N uzluksiz",
        raqamlar == list(range(1, b.savol + 1)),
        "1..%d" % b.savol)

    # 3) Kitob javob kaliti ko'chirilganmi
    qay("3. Kitob javob kaliti", len(kalit) == b.savol,
        "%d ta javob" % len(kalit))

    # 4) ENG MUHIM: kalit va mustaqil yechimlar javobi mos keladimi
    mod = import_skript(raqam)
    if mod is None:
        qay("4. Kalit = yechim javobi", False, "import skripti yo'q")
    else:
        xato_kalit = getattr(mod, "KALIT_XATO", {})
        farq, solishtirildi, kechirilgan = [], 0, []
        for n, (_, javob) in sorted(mod.YECHIMLAR.items()):
            k = kalit.get(n)
            if k is None:
                continue
            solishtirildi += 1
            if _normal(k) != _normal(javob):
                # Kitob kalitida xato deb belgilangan bo'lsa, sabab
                # yozilgan bo'lishi shart.
                if xato_kalit.get(n):
                    kechirilgan.append(n)
                else:
                    farq.append(n)
        # Kalit bo'lmasa tekshiruv bo'sh o'tib ketmasin -- bu yolg'on
        # xotirjamlik beradi.
        qay("4. Kalit = yechim javobi",
            not farq and solishtirildi == b.savol,
            "%d/%d solishtirildi, farq: %s"
            % (solishtirildi, b.savol, farq[:8] if farq else "yo'q"))
        if kechirilgan:
            for n in kechirilgan:
                qay("4b. Kitob kalitida xato (%d-masala)" % n, True,
                    xato_kalit[n][:70])
        yoq = [n for n in range(1, b.savol + 1) if n not in mod.YECHIMLAR]
        qay("5. Har masalada yechim", not yoq, "yechimsiz: %s" % (yoq[:8] or "yo'q"))
        yoq = [n for n in range(1, b.savol + 1) if n not in mod.USUL]
        qay("6. Har masalada usul", not yoq, "usulsiz: %s" % (yoq[:8] or "yo'q"))

    # 7) LaTeX toza: ko'chirma va yaratilgan hujjatlar
    yomon = []
    k = log_tekshir(MATN, kfayl.stem)
    if k:
        yomon += [] if (k[0] == 0 and k[1] == 0) else ["ko'chirma"]
    papka = MATN / b.papka if b.papka else None
    betlar = {}
    if papka and papka.exists():
        for tex in sorted(papka.glob("*.tex")):
            if tex.stem.startswith("qoidalar"):
                continue
            r = log_tekshir(papka, tex.stem)
            if r:
                betlar[tex.stem] = r[2]
                if r[0] or r[1]:
                    yomon.append(tex.stem)
    else:
        yomon.append("hujjat papkasi yo'q")
    qay("7. LaTeX: 0 xato, 0 overfull", not yomon,
        "muammo: %s" % (yomon or "yo'q"))

    # 7b) Yaratilgan qo'llanmada kitobdagi barcha masala bormi?
    #     Generator filtri savolni tushirib qoldirsa, faqat shu ko'rsatadi.
    hujjat = None
    if papka and papka.exists():
        for tex in sorted(papka.glob("*.tex")):
            if tex.stem.startswith("qoidalar") or "yechim" in tex.stem:
                continue
            hujjat = tex
            break
    if hujjat is None:
        qay("7b. Hujjatda masala soni", False, "qo'llanma topilmadi")
    else:
        t = io.open(hujjat, encoding="utf-8").read()
        n_hujjat = len(re.findall(re.escape(Q + "misol") + r"\{(\d+)\}", t))
        # Bir nechta bob bitta qism mavzuni baham ko'rsa (masalan 10 va
        # 11-bob), hujjatda ularning hammasi bo'ladi -- yig'indi
        # solishtiriladi, aks holda tekshiruv yolg'on xato beradi.
        from idc_boblar import BOBLAR as _BB
        kutilgan = sum(x.savol for x in _BB.values() if x.papka == b.papka)
        qay("7b. Hujjatda masala soni", n_hujjat == kutilgan,
            "%d / kitobda %d%s" % (n_hujjat, kutilgan,
                                   " (papka umumiy)"
                                   if kutilgan != b.savol else ""))

    # 12) Umumiy TikZ kutubxonasi joyidami?
    kut = ILDIZ / "materials" / "tikz" / "asosiy.tex"
    kn = kut.stat().st_size if kut.exists() else 0
    n_mak = (io.open(kut, encoding="utf-8").read().count("\\newcommand")
             if kn else 0)
    qay("12. Umumiy TikZ kutubxonasi", kn > 10000 and n_mak >= 100,
        "%d KB, %d makros" % (kn // 1024, n_mak))

    # 11) Gradus yozuvi burchak yoyi ustiga tushmasinmi?
    #     Yozuvning oq foni yoyni o'chirsa, burchak belgisi ko'rinmaydi.
    try:
        import idc_burchak_yozuv as byoz
        _, ust = byoz.tuzat_matn(io.open(kfayl, encoding="utf-8").read())
        qay("11. Gradus yozuvi yoy ustida emas", not ust,
            "%d ta yozuv yoy ustida" % len(ust) if ust else "toza")
    except Exception as x:                        # noqa: BLE001
        qay("11. Gradus yozuvi yoy ustida emas", False, "tekshirib bo'lmadi: %s" % x)

    # 7c) Hujjatda misol turi sarlavhalari bormi?
    #     Kitob tartibida ham har bir tur nomi ko'rinishi shart --
    #     o'quvchi misol qaysi turga tegishli ekanini bilishi kerak.
    if hujjat is None:
        qay("7c. Hujjatda misol turi nomi", False, "qo'llanma topilmadi")
    else:
        t = io.open(hujjat, encoding="utf-8").read()
        n_usul = len(re.findall(re.escape(Q + "usul") + r"\{", t))
        qay("7c. Hujjatda misol turi nomi", n_usul > 0,
            "%d ta sarlavha" % n_usul)

    # 8) Baza va Excel
    db = sqlite3.connect("file:%s?mode=ro" % BAZA, uri=True)
    db.text_factory = lambda x: x.decode("utf-8", "replace")
    n = db.execute("SELECT COUNT(*) FROM question_bank_v2 WHERE dedup_key "
                   "LIKE ?", (b.prefiks + "%",)).fetchone()[0]
    ch = db.execute("SELECT COUNT(*) FROM question_bank_v2 WHERE dedup_key "
                    "LIKE ? AND figure_kind='tikz'",
                    (b.prefiks + "%",)).fetchone()[0]
    usul_db = {r[0] for r in db.execute(
        "SELECT name FROM method_types WHERE subtopic_id=?", (b.subtopic,))}
    qay("8. Bazada masala soni", n == b.savol, "%d / %d" % (n, b.savol))
    qay("9. Bazadagi chizma = ko'chirma", ch == chizma,
        "%d / %d" % (ch, chizma))

    try:
        import openpyxl
        ws = openpyxl.load_workbook(XLS, read_only=True)["Misol turlari"]
        usul_xls = {r[5] for r in ws.iter_rows(min_row=2, values_only=True)
                    if r[1] == b.subtopic}
        qay("10. Excel = baza usullari", usul_db == usul_xls,
            "baza %d / Excel %d" % (len(usul_db), len(usul_xls)))
    except Exception as e:                      # noqa: BLE001
        qay("10. Excel = baza usullari", False, str(e)[:60])

    db.close()
    return natija


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--bob", type=int, action="append", required=True)
    a = p.parse_args()
    hammasi_ok = True
    for raqam in a.bob:
        b = bob_ol(raqam)
        print("\n=== %d-bob: %s (%d-%d bet, %d masala) ==="
              % (raqam, b.nom, b.bet_bosh, b.bet_oxir, b.savol))
        for nom, ok, izoh in tekshir(raqam):
            hammasi_ok &= ok
            print("  %s %-32s %s" % ("OK  " if ok else "XATO", nom, izoh))
    print("\nNATIJA:", "HAMMASI SIFAT DARVOZASIDAN O'TDI" if hammasi_ok
          else "MUAMMO BOR -- yuqoridagi XATO qatorlariga qarang")
    sys.exit(0 if hammasi_ok else 1)


if __name__ == "__main__":
    main()
