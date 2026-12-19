# -*- coding: utf-8 -*-
"""Rasmiy o'quv dasturlaridan BOB tuzilmasini ajratadi.

MANBA: `fanlar/biologiya/05_taksonomiya/dast{06,07,08,09,11}.pdf`
(«Umumiy o'rta ta'limning o'quv dasturi», Respublika ta'lim markazi).

NIMA OLINADI VA NEGA FAQAT SHU

Dasturda mavzu nomlari qalin shrift bilan belgilanishi kerak edi,
lekin amalda izchil emas: bir betda «Hujayra nazariyasi.» oddiy,
«Hujayrani o'rganish usullari.» qalin, «Mitoxondriya» esa «M» va
«itoxondriya» bo'lib ikkiga bo'lingan. Bunday matndan qismiy mavzu
ajratish — taxmin qilish demak, taxmin esa taqiqlangan.

Shuning uchun bu skript FAQAT ishonchli tuzilmani oladi:

    bob nomi + ajratilgan soat + sinf + bet

Bu ikki narsaga kerak:
  1. har bo'lim qaysi SINFDA o'qitilishini bilish (taksonomiyaning
     «Sinf» va «Darslik» ustunlari);
  2. soat ulushi orqali mavzu og'irligini baholash.

Qismiy mavzular spec01 dan olinadi (`spec_parser.py`) — u yerda
ustunli jadval, tuzilma toza.

MATN TUZOQLARI (haqiqiy fayllarda ko'rilgan, hammasi qoplangan)
  * raqamlash uch xil: «1-BOB.», «I BOB.» va «VIII-BOB.» — rim
    raqamdan keyin ham chiziqcha uchraydi (dast09, seleksiya bobi);
  * dast09 da rim raqami matnga chala tushgan — «IIBOB. SITOLOGIYA»
    aslida III bob. Shu sabab raqam MANBA BELGISI sifatida saqlanadi,
    tartib esa alohida sanaladi;
  * bob nomi ikki qatorga bo'linadi: «... MODDALAR VA ENERGIYA» +
    «ALMASHINUVI»;
  * soat keyingi qatorda: «(24 soat; shundan: ildiz - 4 soat; ...)»
    yoki «(2 soat, B1+: 3 soat)» — birinchi son asosiy soat.

NAZORAT
Bob soatlari yig'indisi dastur boshida e'lon qilingan yillik hajmga
(har sinfda 68 soat) solishtiriladi. 6, 8, 9, 11-sinf aniq mos keladi.
7-sinfda 10 soat farq bor va bu manbaning O'ZIDA izohlangan:
«Umumlashtiruvchi takrorlash uchun – 1 soat. Nazorat ishlari uchun –
8 soat» (dast07.pdf, 19-bet) va kirish darsi. Ya'ni o'tkazib
yuborilgan bob yo'q.

    venv/Scripts/python.exe tools/biologiya/dastur_parser.py
    venv/Scripts/python.exe tools/biologiya/dastur_parser.py --json
"""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, asdict, field
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
PAPKA = ILDIZ / "fanlar" / "biologiya" / "05_taksonomiya"
CHIQISH = PAPKA / "_dastur_boblar.json"

FAYLLAR = {"dast06": 6, "dast07": 7, "dast08": 8, "dast09": 9, "dast11": 11}

# «1-BOB. ...» yoki «I BOB. ...» / «IIBOB. ...» (probelsiz ham uchraydi)
SARLAVHA = re.compile(
    r"^\s*(\d{1,2}\s*[-–]\s*BOB|[IVX]{1,6}\s*[-–]?\s*BOB)\s*\.?\s*(.*)$")
KIRISH = re.compile(r"^\s*KIRISH\s*\.?\s*$", re.IGNORECASE)
# «(3 soat, A2+: 5 soat)» / «(6 sоаt)» — kirill «о»/«а» ham uchraydi
SOATLI = re.compile(r"^\s*\(.*?(\d{1,3})\s*s[oо][aа]t", re.IGNORECASE)
QOSHIMCHA = re.compile(r"([AB]\d\+)\s*:?\s*(\d{1,3})\s*s[oо][aа]t", re.IGNORECASE)

# «BIOLOGIYA (68 soat, haftasiga 2 soat...)» — sinf uchun e'lon qilingan jami
JAMI = re.compile(r"\(\s*(\d{2,3})\s*s[oо][aа]t\s*[,)]", re.IGNORECASE)

# Sarlavha nomi nechta qatorga cho'zilishi mumkin
MAKS_DAVOM = 3


@dataclass
class Bob:
    sinf: int
    tartib: int          # faylda uchrash tartibi (ishonchli)
    belgi: str           # manbadagi raqam belgisi (chala bo'lishi mumkin)
    nom: str
    soat: int | None
    soat_kengaytirilgan: int | None
    bet: int
    manba: str
    izoh: list[str] = field(default_factory=list)


def _tozala(s: str) -> str:
    # Manba matni o'zgartirilmaydi, faqat ortiqcha bo'shliq yig'ishtiriladi
    return re.sub(r"\s+", " ", s).strip(" .·—-")


def elon_qilingan_jami(d) -> int | None:
    """Dastur boshida e'lon qilingan yillik soat (nazorat uchun)."""
    for i in range(min(d.page_count, 8)):
        for m in JAMI.finditer(d[i].get_text()):
            n = int(m.group(1))
            if n >= 30:          # bob soatlari emas, yillik hajm
                return n
    return None


def boblar(yol: Path, sinf: int) -> list[Bob]:
    import fitz

    d = fitz.open(yol)
    natija: list[Bob] = []
    tartib = 0
    for i in range(d.page_count):
        qatorlar = [q.strip() for q in d[i].get_text().splitlines()]
        for j, q in enumerate(qatorlar):
            m = SARLAVHA.match(q)
            kirishmi = bool(KIRISH.match(q))
            if not m and not kirishmi:
                continue
            belgi = _tozala(m.group(1)) if m else "Kirish"
            bolaklar = [_tozala(m.group(2))] if m else ["Kirish."]
            soat = kengaytirilgan = None
            izoh: list[str] = []
            # Nom davomi va soat qatorini oldinga qarab yig'amiz
            for k in range(j + 1, min(j + 1 + MAKS_DAVOM, len(qatorlar))):
                keyingi = qatorlar[k]
                ms = SOATLI.match(keyingi)
                if ms:
                    soat = int(ms.group(1))
                    mq = QOSHIMCHA.search(keyingi)
                    if mq:
                        kengaytirilgan = int(mq.group(2))
                    break
                if keyingi:
                    bolaklar.append(_tozala(keyingi))
            nom = _tozala(" ".join(x for x in bolaklar if x))
            if not nom:
                continue
            # «Kirish» so'zi jadval katakchasida ham uchraydi. Haqiqiy
            # bo'lim bo'lsa, yaqin qatorlarda soat ko'rsatiladi.
            if kirishmi and soat is None:
                continue
            if soat is None:
                izoh.append("NEEDS_REVIEW: soat topilmadi")
            tartib += 1
            natija.append(Bob(
                sinf=sinf, tartib=tartib, belgi=belgi, nom=nom, soat=soat,
                soat_kengaytirilgan=kengaytirilgan, bet=i + 1,
                manba=yol.name, izoh=izoh,
            ))
    d.close()
    return natija


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    hammasi: list[Bob] = []
    for nom, sinf in FAYLLAR.items():
        yol = PAPKA / f"{nom}.pdf"
        if not yol.exists():
            print(f"[!] topilmadi: {yol.name}")
            continue
        import fitz
        with fitz.open(yol) as d:
            elon = elon_qilingan_jami(d)
        b = boblar(yol, sinf)
        hammasi += b
        yigindi = sum(x.soat or 0 for x in b)
        # Bob soatlari yig'indisi e'lon qilingan yillik hajmga teng bo'lishi
        # kerak. Farq bo'lsa — bob o'tkazib yuborilgan bo'lishi mumkin.
        if elon is None:
            nazorat = "e'lon qilingan hajm topilmadi"
        elif elon == yigindi:
            nazorat = f"{elon} soat bilan mos"
        else:
            nazorat = f"E'LON {elon}, FARQ {elon - yigindi} soat — TEKSHIRILSIN"
        print(f"\n== {sinf}-sinf ({nom}.pdf) - {len(b)} bob, "
              f"{yigindi} soat [{nazorat}]")
        for x in b:
            s = f"{x.soat} soat" if x.soat else "SOAT YO'Q"
            print(f"   {x.belgi:8s} {x.nom[:64]:64s} {s:>10s}  bet {x.bet}")

    print(f"\nJami: {len(hammasi)} bob, "
          f"{sum(x.soat or 0 for x in hammasi)} soat, {len(FAYLLAR)} sinf")
    yoq = [x for x in hammasi if x.soat is None]
    if yoq:
        print(f"NEEDS_REVIEW (soat aniqlanmagan): {len(yoq)} ta")

    if a.json:
        CHIQISH.write_text(json.dumps([asdict(x) for x in hammasi],
                                      ensure_ascii=False, indent=2),
                           encoding="utf-8")
        print(f"JSON: {CHIQISH.relative_to(ILDIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
