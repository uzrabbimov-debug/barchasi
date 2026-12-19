# -*- coding: utf-8 -*-
"""spec01 (rasmiy spetsifikatsiya) dan taksonomiyani AJRATADI.

MANBA — YAGONA: `fanlar/biologiya/05_taksonomiya/spec01.pdf`.
Bu skript hech narsa to'qimaydi va model bilimidan bir so'z ham
qo'shmaydi: har bir qator PDF ning ma'lum bir betidan olinadi va
bet raqami natijada saqlanadi.

QANDAY ISHLAYDI

PDF dagi «V. FAN MAZMUNINING TARKIBI» jadvali ikki ustunli:

    x < 229   — QALIN matn = katta bo'lim
                (masalan «HUJAYRA-BIR BUTUN BIOLOGIK TIZIM»)
    x >= 229  — QALIN matn = mavzu
                («Baholanadigan mazmun elementi», masalan «Genetika.»)
              — ODDIY matn = mavzu tavsifi; undagi har bir gap
                bitta QISMIY MAVZU

PyMuPDF spanlarni o'qish tartibida beradi, ya'ni bo'lim nomi o'z
mavzularidan oldin keladi — shu tartib ishlatiladi.

QISMIY MAVZUGA BO'LISH. Tavsif gaplarga ajratiladi. Bosh harfli
qisqartmalar (`G.Mendel`, `T.Morgan`, `N.I.Vavilov`) gap oxiri
DEB HISOBLANMAYDI, aks holda «G» va «Mendelning irsiyat qonunlari»
ikki qismiy mavzuga bo'linib ketardi.

`IV. TEST TOPSHIRIQLARINING TURLARI` jadvali ham ajratiladi —
imtihon matritsasi uchun.

    venv/Scripts/python.exe tools/biologiya/spec_parser.py
    venv/Scripts/python.exe tools/biologiya/spec_parser.py --json
"""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, field, asdict
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
SPEC = FAN / "05_taksonomiya" / "spec01.pdf"
CHIQISH = FAN / "05_taksonomiya" / "_spec_taksonomiya.json"

# Jadval ustunlari orasidagi chegara (PDF chizig'idan: x=228/229)
USTUN_X = 229.0

# Bosh harfli qisqartma: «G.Mendel», «N.I.Vavilov», «T.Morgan»
QISQARTMA = re.compile(r"\b[A-ZА-ЯO‘Oʻ]\.\s*$")


@dataclass
class Mavzu:
    nom: str
    bet: int
    tavsif: str = ""
    qismiy: list = field(default_factory=list)
    # Jadvalning oxirgi ikki bo'limida 2-ustun QALIN emas: u yerda
    # mavzu va tavsif tipografik jihatdan ajratilmagan. Bunday
    # qatorlar avtomatik ajratiladi, lekin inson tasdiqlashi kerak.
    qalinsiz: bool = False


@dataclass
class Bolim:
    nom: str
    bet: int
    mavzular: list = field(default_factory=list)


def _gaplar(matn: str) -> list[str]:
    """Tavsifni gaplarga ajratadi — qisqartmalarni buzmasdan."""
    matn = re.sub(r"\s+", " ", matn).strip()
    if not matn:
        return []
    natija, joriy = [], ""
    for bolak in re.split(r"(?<=\.)\s+", matn):
        joriy = (joriy + " " + bolak).strip() if joriy else bolak
        # Bo'lak bosh harfli qisqartma bilan tugasa — gap tugamagan
        if QISQARTMA.search(joriy):
            continue
        natija.append(joriy)
        joriy = ""
    if joriy:
        natija.append(joriy)

    # Nuqtasi yo'q, lekin ichida uzun ro'yxat bo'lgan gaplarni
    # bo'lmaymiz: rasmiy matnda qanday bo'lsa shunday qoladi.
    return [g.strip(" .;") for g in natija if len(g.strip(" .;")) >= 3]


def mazmun_tarkibi(hujjat) -> list[Bolim]:
    """«V. FAN MAZMUNINING TARKIBI» jadvalini ajratadi."""
    bolimlar: list[Bolim] = []
    joriy_bolim: Bolim | None = None
    joriy_mavzu: Mavzu | None = None
    bolim_bolagi: list[str] = []      # ko'p qatorli bo'lim nomi
    tavsif_bolagi: list[str] = []
    # Qalin sarlavhasiz bo'lim uchun: qatorlarni to'plab boramiz va
    # «...topshiriq(lar)» bilan tugagan joyda bitta mavzu yopamiz.
    qalinsiz_bolagi: list[str] = []
    bolimda_qalin_bormi = False

    boshlandi = False

    def mavzuni_yop():
        nonlocal joriy_mavzu, tavsif_bolagi
        if joriy_mavzu is not None:
            joriy_mavzu.tavsif = re.sub(
                r"\s+", " ", " ".join(tavsif_bolagi)).strip()
            joriy_mavzu.qismiy = _gaplar(joriy_mavzu.tavsif)
        tavsif_bolagi = []

    def bolimni_yop():
        nonlocal bolim_bolagi
        bolim_bolagi = []

    def qalinsizni_yop():
        """Qalin sarlavhasiz bo'lim qatorlarini mavzuga aylantiradi."""
        nonlocal qalinsiz_bolagi
        matn = re.sub(r"\s+", " ", " ".join(qalinsiz_bolagi)).strip()
        qalinsiz_bolagi = []
        if not matn or joriy_bolim is None:
            return
        # «topshiriq / topshiriqlar / topshiriqlari» so'zi element
        # chegarasini bildiradi — rasmiy matnda har band shu bilan
        # tugaydi. Boshqa naqsh topilmasa, hammasi bitta mavzu.
        bolaklar = re.findall(r".+?topshiriqlar[i]?(?=\s|$)|.+?topshirig[‘'‘]i(?=\s|$)",
                              matn)
        qoldiq = matn
        for b in bolaklar:
            qoldiq = qoldiq.replace(b, "", 1)
        if not bolaklar:
            bolaklar = [matn]
        elif qoldiq.strip():
            bolaklar.append(qoldiq.strip())
        for b in bolaklar:
            b = b.strip()
            if len(b) < 5:
                continue
            joriy_bolim.mavzular.append(
                Mavzu(nom=b, bet=joriy_bolim.bet, qalinsiz=True))

    for bet_no in range(hujjat.page_count):
        p = hujjat[bet_no]
        for b in p.get_text("dict")["blocks"]:
            if b["type"] != 0:
                continue
            for l in b["lines"]:
                for s in l["spans"]:
                    t = s["text"].strip()
                    if not t:
                        continue
                    qalin = "Bold" in s["font"]
                    x = s["bbox"][0]

                    if not boshlandi:
                        if "FAN MAZMUNINING TARKIBI" in t:
                            boshlandi = True
                        continue
                    # VI bo'lim boshlansa — jadval tugadi
                    if "KOGNITIV KO" in t.upper():
                        mavzuni_yop()
                        qalinsizni_yop()
                        return bolimlar
                    if t in ("№", "Baholanadigan mazmun elementi"):
                        continue

                    if x < USTUN_X:
                        # 1-ustun: katta bo'lim nomi (bir necha qatorda)
                        if not qalin:
                            continue
                        mavzuni_yop()
                        qalinsizni_yop()
                        joriy_mavzu = None
                        bolimda_qalin_bormi = False
                        bolim_bolagi.append(t)
                        # Bo'lim nomi tugaganini keyingi 2-ustun
                        # qalin matni bildiradi — shu yerda yopamiz
                        continue

                    # 2-ustun
                    if bolim_bolagi:
                        joriy_bolim = Bolim(
                            nom=" ".join(bolim_bolagi), bet=bet_no + 1)
                        bolimlar.append(joriy_bolim)
                        bolimni_yop()

                    if qalin:
                        bolimda_qalin_bormi = True
                        # Yangi mavzu — yoki oldingi mavzu nomining
                        # davomi (nom ikki qatorga bo'lingan bo'lsa)
                        if tavsif_bolagi or joriy_mavzu is None:
                            mavzuni_yop()
                            joriy_mavzu = Mavzu(nom=t, bet=bet_no + 1)
                            if joriy_bolim is not None:
                                joriy_bolim.mavzular.append(joriy_mavzu)
                        else:
                            joriy_mavzu.nom = (joriy_mavzu.nom + " " + t).strip()
                    elif joriy_mavzu is not None and bolimda_qalin_bormi:
                        tavsif_bolagi.append(t)
                    else:
                        # Qalin sarlavhasiz bo'lim (jadvalning oxirgi
                        # ikki qatori) — matn to'planadi, keyin
                        # NEEDS_REVIEW bilan mavzuga aylanadi.
                        qalinsiz_bolagi.append(t)

    mavzuni_yop()
    qalinsizni_yop()
    return bolimlar


def imtihon_matritsasi(hujjat) -> list[dict]:
    """«IV. TEST TOPSHIRIQLARINING TURLARI VA VAQT TAQSIMOTI».

    Jadval: bo'lim nomi · topshiriqlar soni · savol raqamlari · turi.
    Matn oqimidan ajratamiz: bo'lim nomidan keyin SON keladi, so'ng
    raqam+tur juftliklari.
    """
    matn = "\n".join(hujjat[i].get_text() for i in range(min(4, hujjat.page_count)))
    bosh = matn.find("TEST TOPSHIRIQLARINING TURLARI VA VAQT")
    oxir = matn.find("V. FAN MAZMUNINING TARKIBI")
    if bosh < 0:
        return []
    blok = matn[bosh:oxir if oxir > bosh else len(matn)]

    qatorlar = [q.strip() for q in blok.split("\n") if q.strip()]
    natija: list[dict] = []
    nom_bolagi: list[str] = []
    soni: int | None = None
    raqamlar: list[int] = []
    turlar: list[str] = []

    def yop():
        nonlocal nom_bolagi, soni, raqamlar, turlar
        if nom_bolagi and soni:
            nom = re.sub(r"\s+", " ", " ".join(nom_bolagi)).strip()
            # Jadval sarlavhasi va vaqt izohi bo'lim nomiga
            # yopishib qolmasin.
            nom = re.sub(
                r"^.*?TAQSIMOTI\s*soni\s*|^.*?daqiqa\.\s*", "", nom).strip()
            natija.append({
                "bolim": nom,
                "savol_soni": soni,
                "raqamlar": sorted(set(raqamlar)),
                "turi": sorted(set(turlar))[0] if turlar else "",
            })
        nom_bolagi, soni, raqamlar, turlar = [], None, [], []

    for q in qatorlar:
        if q.startswith(("IV.", "Bo‘lim", "Topshiriqlar", "№", "Test turi")):
            continue
        if q.startswith("Test topshiriqlarini bajarish") or q.startswith(
                "Kengaytirilgan javobni"):
            yop()
            continue
        if q in ("Y1", "Y2", "O1", "O2"):
            turlar.append(q)
            continue
        if re.fullmatch(r"\d{1,3}", q):
            n = int(q)
            # Birinchi son — «topshiriqlar soni», keyingilari — raqamlar
            if soni is None:
                soni = n
            else:
                raqamlar.append(n)
            continue
        # Matn qatori: yangi bo'lim boshlanishi (agar oldingisi to'lgan)
        if soni is not None and raqamlar:
            yop()
        nom_bolagi.append(q)
    yop()
    return natija


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--json", action="store_true", help="natijani JSON qilib yozadi")
    a = p.parse_args()

    if not SPEC.exists():
        print(f"Spetsifikatsiya topilmadi: {SPEC}")
        return 1

    import fitz
    d = fitz.open(SPEC)

    matritsa = imtihon_matritsasi(d)
    bolimlar = mazmun_tarkibi(d)
    d.close()

    print("═══ IMTIHON MATRITSASI (IV bo'lim) ═══\n")
    jami = 0
    for m in matritsa:
        r = m["raqamlar"]
        oraliq = f"{r[0]}–{r[-1]}" if len(r) > 1 else (str(r[0]) if r else "—")
        jami += m["savol_soni"]
        print(f"  {m['savol_soni']:2d} ta · {m['turi']:2s} · №{oraliq:7s} "
              f"{m['bolim'][:60]}")
    print(f"\n  JAMI: {jami} topshiriq\n")

    print("═══ TAKSONOMIYA (V bo'lim) ═══\n")
    q_jami = 0
    for b in bolimlar:
        print(f"■ {b.nom}  (bet {b.bet})")
        for mv in b.mavzular:
            q_jami += len(mv.qismiy)
            print(f"    ▸ {mv.nom}  — {len(mv.qismiy)} qismiy mavzu")
        print()
    print(f"Bo'lim: {len(bolimlar)} · "
          f"Mavzu: {sum(len(b.mavzular) for b in bolimlar)} · "
          f"Qismiy mavzu: {q_jami}")

    if a.json:
        CHIQISH.write_text(json.dumps({
            "manba": str(SPEC.relative_to(ILDIZ)),
            "imtihon_matritsasi": matritsa,
            "taksonomiya": [asdict(b) for b in bolimlar],
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nJSON: {CHIQISH.relative_to(ILDIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
