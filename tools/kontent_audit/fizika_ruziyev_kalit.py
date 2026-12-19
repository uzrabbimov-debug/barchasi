# -*- coding: utf-8 -*-
"""Ruziyev «30 talik» mavzu testlari — manbaning O'Z kalit hujjatlari.

Har guruh papkasida bitta «... 2022 KALITLARI.docx» bor. Ichida har test
uchun sarlavha («2.1. Molekulyar ...») va 10x4 jadval: ustun sarlavhasi
0..9 (birlik), qator boshi 0..3 (o'nlik), katakda harf. DOCX matnida jadval
katak-katak ketma-ket chiqadi:

    0 1 2 ... 9          <- ustun sarlavhalari
    0 '' B A D ...       <- 0-qator: 00 katagi bo'sh, keyin 01..09
    1 C D B ...          <- 10..19
    3 B                  <- 30

Qator katagi soni kutilganidan farq qilsa (10 ta, 0-qatorda bo'sh
katak bilan 10 ta, oxirgi qator qisqa bo'lishi mumkin) — o'sha test
kaliti ISHONCHSIZ deb belgilanadi va ishlatilmaydi (taxmin yo'q).

Test kaliti DOCX fayliga sarlavha boshidagi raqam («2.1.») bilan,
FAQAT o'sha papka ichida bog'lanadi.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.kontent_audit.fizika_korpus import docx_matn  # noqa: E402

ILDIZ = Path("E:/soxb/testyangiloyiha")
TOMIR = ILDIZ / ("mavzularboyicha/fizika/Ruziyev Akram Fizika milliy sertifikat/"
                 "Fizika testlar/Mavzular bo'yicha testlar")
SARLAVHA = re.compile(r"^\s*(\d{1,2}\.\d{1,2})\s*\.?\s*\S")


def _jadval(qatorlar: list[str]) -> tuple[dict[int, str], bool]:
    """Bitta test jadvalini o'qiydi -> ({savol: harf}, ishonchli)."""
    i = 0
    # ustun sarlavhalari 0..9
    while i < len(qatorlar) and qatorlar[i].strip() == "":
        i += 1
    sarl = [q.strip() for q in qatorlar[i:i + 10]]
    if sarl != [str(k) for k in range(10)]:
        return {}, False
    i += 10
    kalit: dict[int, str] = {}
    ishonchli = True
    joriy, kataklar = None, []

    def yop():
        nonlocal ishonchli
        if joriy is None:
            return
        if joriy == 0:
            if len(kataklar) != 10 or kataklar[0] != "":
                ishonchli = False
            kat = kataklar[1:]
            bosh = 1
        else:
            kat = kataklar
            bosh = 0
            if len(kat) > 10:
                ishonchli = False
        for j, h in enumerate(kat):
            if h:
                if h not in "ABCDE":
                    ishonchli = False
                    continue
                kalit[joriy * 10 + bosh + j] = h

    for q in qatorlar[i:]:
        s = q.strip()
        if re.fullmatch(r"\d", s) and (joriy is None or int(s) == joriy + 1):
            yop()
            joriy, kataklar = int(s), []
        elif re.fullmatch(r"[A-Ea-e]?", s):
            kataklar.append(s.upper())
        else:
            break
    yop()
    # To'liq bo'lmagan qatorlar (oxirgisidan tashqari) — ishonchsiz
    return kalit, ishonchli


def _sarlavha_n(matn: str) -> str:
    from tools.kontent_audit.fizika_tungi_moslik import norm
    return norm(re.sub(r"^\s*\d{1,2}(?:\.\d{1,2})?\s*\.?", "", matn))


def ruziyev_kalitlari() -> dict[tuple[str, str], dict]:
    """{(papka, docx_nomi): {"kalit": {n: harf}, "ishonchli", "fayl", "usul"}}

    Jadval sarlavhasi = «0..9» ustun sarlavhasidan oldingi bo'sh bo'lmagan
    qatorlar. DOCX savol fayliga bog'lash (taxminsiz, ustuvorlik bilan):
      NOM_AYNAN     sarlavha nomi == fayl nomi (raqamsiz, normallashgan)
      RAQAM_TENG    sarlavhada «N.» va faylda «G.N.» (G = papka guruhi)
      NOM_PREFIKS   fayl nomi sarlavhaning boshi va bu YAGONA nomzod
    """
    natija = {}
    for kf in TOMIR.rglob("*KALITLARI*.docx"):
        if kf.name.startswith("~$"):
            continue
        q = docx_matn(kf).splitlines()
        bosh = [i for i in range(len(q) - 9)
                if [x.strip() for x in q[i:i + 10]] == [str(k) for k in range(10)]]
        bloklar = []
        oldingi_oxir = 0
        for h in bosh:
            sarl = " ".join(x.strip() for x in q[oldingi_oxir:h] if x.strip())
            kalit, ishonchli = _jadval(q[h:])
            # jadval oxiri: keyingi sarlavha boshlanadigan joy
            j = h + 10
            while j < len(q) and re.fullmatch(r"\s*(\d|[A-Ea-e])?\s*", q[j]):
                j += 1
            oldingi_oxir = j
            bloklar.append({"sarlavha": sarl, "kalit": kalit,
                            "ishonchli": ishonchli and bool(kalit)})
        papka = kf.parent
        fayllar = [f for f in papka.glob("*.docx")
                   if not f.name.startswith("~$") and "KALIT" not in f.name]
        for f in fayllar:
            m = re.match(r"^(\d{1,2})\.(\d{1,2})", f.name)
            fn = _sarlavha_n(Path(f.name).stem)
            tanlov, usul = None, ""
            aynan = [b for b in bloklar if _sarlavha_n(b["sarlavha"]) == fn]
            if len(aynan) == 1:
                tanlov, usul = aynan[0], "NOM_AYNAN"
            elif m:
                raqamli = [b for b in bloklar if re.match(
                    rf"^\s*{int(m.group(2))}\s*\.", b["sarlavha"])]
                if len(raqamli) == 1:
                    tanlov, usul = raqamli[0], "RAQAM_TENG"
            if tanlov is None and len(fn) >= 10:
                pref = [b for b in bloklar if _sarlavha_n(b["sarlavha"]).startswith(fn)]
                if len(pref) == 1:
                    tanlov, usul = pref[0], "NOM_PREFIKS"
            if tanlov:
                natija[(str(papka.relative_to(ILDIZ)).replace("\\", "/"), f.name)] = {
                    "kalit": tanlov["kalit"], "ishonchli": tanlov["ishonchli"],
                    "fayl": str(kf.relative_to(ILDIZ)).replace("\\", "/"),
                    "sarlavha": tanlov["sarlavha"], "usul": usul,
                }
    return natija


def test_kaliti(kalitlar: dict, docx_nisbiy: str) -> dict | None:
    """DOCX savol fayli uchun kalit jadvali (papka + fayl nomi)."""
    p = Path(docx_nisbiy.replace("\\", "/"))
    return kalitlar.get((str(p.parent).replace("\\", "/"), p.name))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    k = ruziyev_kalitlari()
    for (papka, nom), v in sorted(k.items()):
        print(papka.split("/")[-1][:12], nom[:40], len(v["kalit"]), v["ishonchli"], v["usul"], "|", v["sarlavha"][:50])
