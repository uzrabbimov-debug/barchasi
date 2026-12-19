# -*- coding: utf-8 -*-
"""PHASE 1 — biologiya manbalarini yig'ish va QA qilish.

Bu skript MANBA TOPMAYDI. Nomzodlar ro'yxati `nomzodlar.json` da
turadi va uni ODAM (yoki qidiruv bosqichi) to'ldiradi. Skript
faqat quyidagilarni qiladi:

  1. Har nomzodni YUKLAB KO'RADI (`09_import/` ga).
  2. Faylni tekshiradi: hajm, turi, PDF bo'lsa bet soni va
     matn chiqishi (skanerlangan rasm PDF matn bermaydi).
  3. SHA-256 bo'yicha DUBLIKATNI topadi.
  4. QA ballini hisoblaydi va qaror beradi: approved / rejected.
  5. `Biologiya_materiallar_bazasi.xlsx` katalogini yozadi.

NEGA YUKLASH SHART. Havolaning o'zi material emas: `.pdf` bilan
tugagan manzil 403, HTML xato sahifasi yoki 4 betlik reklama
bo'lishi mumkin. Katalogda «bor» deb turgan, aslida esa yo'q
material — eng yomon holat, chunki uni keyin hech kim
tekshirmaydi.

SERTIFIKAT. Ba'zi .uz saytlari (jumladan uzbmb.uz) to'liq
sertifikat zanjirini bermaydi va tekshiruv yiqiladi. Ochiq,
autentifikatsiyasiz hujjat yuklashda `--nosert` bilan tekshiruvni
o'tkazib yuborish mumkin; hech qanday maxfiy ma'lumot
yuborilmaydi. Sukut bo'yicha tekshiruv YOQILGAN.

    venv/Scripts/python.exe tools/biologiya/manba_yigish.py            # quruq
    venv/Scripts/python.exe tools/biologiya/manba_yigish.py --yukla --nosert
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import ssl
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
IMPORT = FAN / "09_import"
NOMZODLAR = Path(__file__).with_name("nomzodlar.json")
KATALOG = FAN / "Biologiya_materiallar_bazasi.xlsx"
MANIFEST = IMPORT / "_manifest.json"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

# QA chegaralari
MIN_BAYT = 50_000          # bundan kichik PDF — deyarli har doim xato sahifa
MIN_BET = 4
MIN_MATN_BELGI = 400       # betiga o'rtacha; bundan kam — skanerlangan rasm


@dataclass
class Nomzod:
    """Nomzod manba — `nomzodlar.json` dagi bitta qator."""
    id: str
    nom: str
    url: str
    tur: str                    # rasmiy_spec | namunaviy_test | darslik |
                                # test_baza | mock | nazariya | telegram
    manba: str                  # sayt/kanal nomi
    rasmiy: bool = False
    yil: str = ""
    izoh: str = ""
    nishon: str = ""            # tasdiqlangach qaysi papkaga


@dataclass
class Natija:
    nomzod: Nomzod
    holat: str = "tekshirilmagan"    # approved | rejected | duplicate
    fayl: str = ""
    bayt: int = 0
    turi: str = ""
    bet: int = 0
    matn_belgi: int = 0
    sha256: str = ""
    ball: int = 0
    sabab: list = field(default_factory=list)
    yuklandi: str = ""
    tanlangan: bool = False
    javob_kaliti: bool = False


def _ctx(nosert: bool):
    if not nosert:
        return None
    c = ssl.create_default_context()
    c.check_hostname = False
    c.verify_mode = ssl.CERT_NONE
    return c


def yukla(url: str, nishon: Path, *, nosert: bool, timeout: int = 60) -> tuple[bytes, str]:
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "*/*",
        "Referer": re.sub(r"^(https?://[^/]+).*$", r"\1/", url),
    })
    with urllib.request.urlopen(req, context=_ctx(nosert), timeout=timeout) as r:
        return r.read(), (r.headers.get("Content-Type") or "").split(";")[0].strip()


def pdf_tahlil(yol: Path) -> tuple[int, int, str, str]:
    """(bet soni, o'rtacha matn belgisi, namuna matni, to'liq matn).

    Uchinchi qiymat YAQIN-DUBLIKAT uchun: bir xil hujjatning ikki
    nusxasi (masalan `Biologiya_MS_(Spetsifikatsiya yangi).pdf` va
    `Biologiya-MS2025.pdf`) bir necha bayt bilan farq qilishi
    mumkin — SHA-256 ularni boshqa-boshqa deb ko'rsatadi, matn esa
    bir xil bo'ladi.
    """
    try:
        import fitz  # PyMuPDF
        d = fitz.open(yol)
        bet = d.page_count
        namuna = min(bet, 8)
        matnlar = [d[i].get_text() or "" for i in range(namuna)]
        # Javob kaliti odatda OXIRGI betlarda bo'ladi — namunaga
        # kirmaydi, shuning uchun butun hujjat alohida o'qiladi.
        hammasi = " ".join(d[i].get_text() or "" for i in range(bet))
        d.close()
        belgi = sum(len(m) for m in matnlar)
        toza = re.sub(r"\s+", " ", " ".join(matnlar)).strip().lower()
        return bet, (belgi // namuna if namuna else 0), toza, hammasi
    except Exception:
        return 0, 0, "", ""


# Javob kaliti bor-yo'qligi — test to'plami uchun ENG MUHIM belgi.
# Kalitsiz test bankka kira olmaydi: savolni import qilib bo'ladi,
# lekin to'g'ri javobni hech kim bilmaydi va o'quvchi tasodifiy
# «xato» oladi.
KALIT_NAQSHI = re.compile(
    r"javob(lar)?\s*(kalit|varaq)|to‘g‘ri\s+javob|javoblar", re.I)


def kalit_bormi(matn: str) -> bool:
    return bool(KALIT_NAQSHI.search(matn or ""))


def _oxshashlik(a: str, b: str) -> float:
    """0..1 — ikki matnning o'xshashligi (so'z to'plami bo'yicha)."""
    if not a or not b:
        return 0.0
    A, B = set(a.split()), set(b.split())
    if not A or not B:
        return 0.0
    return len(A & B) / len(A | B)


def qa(n: Natija) -> None:
    """QA ballini hisoblaydi va qaror beradi.

    Ball — 0..100. Rad qilish sabablari alohida yoziladi: keyin
    «nega bu material olinmadi» degan savolga javob bo'lsin.
    """
    ball = 0
    s = n.sabab

    # Telegram kanali FAYL EMAS — u yo'nalish (lead). Uni «PDF emas»
    # deb rad qilish noto'g'ri bo'lardi: kanal ichidagi hujjatlarni
    # olish uchun alohida qadam kerak (Telegram API), va bu qaror
    # odamniki. Shuning uchun kanal alohida holatda saqlanadi.
    if n.nomzod.tur == "telegram":
        n.holat = "lead"
        n.ball = 60 if "hujjatli postlar bor" in n.nomzod.izoh else 30
        if n.turi and "html" not in n.turi:
            s.append(f"kutilmagan javob turi: {n.turi}")
        if n.bayt < 1000:
            s.append("kanal sahifasi ochilmadi yoki bo'sh")
            n.holat = "rejected"
        return

    if n.nomzod.rasmiy:
        ball += 40          # rasmiy manba — eng og'ir omil
    elif "t.me" in n.nomzod.url:
        ball += 10
    else:
        ball += 20

    if n.bayt < MIN_BAYT:
        s.append(f"hajm juda kichik ({n.bayt} bayt) — xato sahifa ehtimoli")
    else:
        ball += 10

    if n.turi == "application/pdf":
        ball += 10
        if n.bet < MIN_BET:
            s.append(f"bet soni kam ({n.bet})")
        else:
            ball += 10
        if n.matn_belgi < MIN_MATN_BELGI:
            # Skanerlangan PDF savol import qilish uchun yaroqsiz:
            # undan matn ham, javob kaliti ham chiqmaydi.
            s.append(f"matn chiqmadi ({n.matn_belgi} belgi/bet) — "
                     "skanerlangan rasm bo'lishi mumkin")
        else:
            ball += 20
    else:
        s.append(f"PDF emas ({n.turi or 'nomaʼlum'})")

    if n.nomzod.yil:
        ball += 10

    # Test/mock uchun javob kaliti — shart. Kalitsiz to'plamdan
    # savol import qilib bo'lmaydi.
    if n.nomzod.tur in ("namunaviy_test", "mock", "test_baza"):
        if n.javob_kaliti:
            ball += 10
        else:
            s.append("javob kaliti topilmadi — savol import uchun yaroqsiz")
            ball -= 20

    n.ball = min(max(ball, 0), 100)
    if n.holat == "duplicate":
        return
    # Rasmiy manba matnsiz bo'lsa ham SAQLANADI (spetsifikatsiya
    # sifatida qimmatli), qolgani chegaradan o'tishi kerak.
    n.holat = "approved" if (n.ball >= 60 or (n.nomzod.rasmiy and n.ball >= 50)) else "rejected"


# MS ga bevosita aloqadorlik — tanlovda ball bilan BIRGA ishlatiladi.
# Sabab: 272 betlik 1990-yilgi darslik ham QA dan o'tadi, lekin
# «Milliy sertifikat nima so'raydi» degan savolga javob bermaydi.
# Imtihonni TA'RIFLAYDIGAN hujjat har doim oldinroq turadi.
MUHIMLIK = {
    "rasmiy_spec": 100,
    "namunaviy_test": 90,
    "taksonomiya": 70,
    "mock": 65,
    "test_baza": 60,
    "darslik": 40,
    "nazariya": 35,
    "telegram": 10,
}


# Tur bo'yicha kvota — TANLOV XILMA-XIL bo'lishi uchun.
#
# Sof reyting bilan tanlansa, top-10 ni faqat rasmiy hujjatlar
# egallaydi va guruhga birorta DARSLIK tushmaydi. Holbuki
# spetsifikatsiya «nima so'raladi» ni aytadi, darslik esa «javob
# qayerdan olinadi» ni — ikkalasisiz taksonomiya qurib bo'lmaydi.
#
# `o'quv dasturi` beshta sinf uchun deyarli bir xil tuzilmada:
# guruh ko'rib chiqishi uchun ikkitasi yetadi, qolgani papkada
# turaveradi.
KVOTA = {
    "rasmiy_spec": 3,
    "namunaviy_test": 3,
    "taksonomiya": 2,
    "darslik": 2,
    "test_baza": 2,
    "mock": 2,
}


def tanla(natijalar: list[Natija], soni: int) -> None:
    """Eng yaxshi N materialni belgilaydi (`tanlangan = True`).

    Tartib: muhimlik → QA balli → bet soni, tur kvotasi bilan.
    Faqat `approved` materiallar tanlanadi.
    """
    # 99_archive ga ketadigan material TANLOVGA KIRMAYDI: uni
    # «eng yaxshi 10 talik» ga qo'yib, keyin arxivga tashlash
    # o'zi bilan o'zi ziddiyat bo'lardi (drs1011 — 1990-yilgi
    # darslik aynan shunday tushib qolgan edi).
    nomzod = [n for n in natijalar
              if n.holat == "approved" and n.nomzod.nishon != "99_archive"]
    nomzod.sort(
        key=lambda n: (MUHIMLIK.get(n.nomzod.tur, 0), n.ball, n.bet),
        reverse=True,
    )
    olingan: dict[str, int] = {}
    jami = 0
    for n in nomzod:
        if jami >= soni:
            break
        t = n.nomzod.tur
        if olingan.get(t, 0) >= KVOTA.get(t, 99):
            continue
        n.tanlangan = True
        olingan[t] = olingan.get(t, 0) + 1
        jami += 1

    # Kvota tufayli joy qolsa — qolganidan reyting bo'yicha to'ldiramiz
    if jami < soni:
        for n in nomzod:
            if jami >= soni:
                break
            if not n.tanlangan:
                n.tanlangan = True
                jami += 1


def tartibla(natijalar: list[Natija]) -> list[str]:
    """Tasdiqlangan fayllarni kanonik papkalarga ko'chiradi.

    `09_import/` — kirish darvozasi, omborxona emas: material
    tekshiruvdan o'tgach o'z joyiga o'tishi kerak, aks holda
    keyingi yig'ish bosqichi eskisini yangi deb qayta ko'radi.
    """
    qadamlar = []
    for n in natijalar:
        if n.holat != "approved" or not n.fayl:
            continue
        manba = ILDIZ / n.fayl
        if not manba.exists():
            continue
        papka = n.nomzod.nishon or "01_pdf"
        nishon = FAN / papka / manba.name
        nishon.parent.mkdir(parents=True, exist_ok=True)
        if nishon.exists():
            # Ayni fayl allaqachon o'z joyida. Import nusxasini
            # QOLDIRISH kerak emas: keyingi yig'ish uni yangi
            # material deb qayta ko'rardi.
            if nishon.stat().st_size == manba.stat().st_size:
                manba.unlink()
                n.fayl = str(nishon.relative_to(ILDIZ))
                qadamlar.append(f"{manba.name}: joyida bor — import nusxasi o'chirildi")
            else:
                qadamlar.append(f"{manba.name}: nishonda BOSHQA fayl bor — tegilmadi")
            continue
        manba.replace(nishon)
        n.fayl = str(nishon.relative_to(ILDIZ))
        qadamlar.append(f"{manba.name} → {papka}/")
    return qadamlar


def ishla(nomzodlar: list[Nomzod], *, yukla_qil: bool, nosert: bool) -> list[Natija]:
    IMPORT.mkdir(parents=True, exist_ok=True)
    natijalar: list[Natija] = []
    hashlar: dict[str, str] = {}
    matnlar: dict[str, str] = {}

    for nz in nomzodlar:
        n = Natija(nomzod=nz)
        try:
            data, turi = yukla(nz.url, IMPORT, nosert=nosert)
        except (urllib.error.HTTPError, urllib.error.URLError, OSError) as e:
            n.holat = "rejected"
            n.sabab.append(f"yuklab bo'lmadi: {e}")
            natijalar.append(n)
            continue

        n.bayt = len(data)
        n.turi = turi
        n.sha256 = hashlib.sha256(data).hexdigest()

        if n.sha256 in hashlar:
            n.holat = "duplicate"
            n.sabab.append(f"aynan shu fayl allaqachon bor: {hashlar[n.sha256]}")
        else:
            hashlar[n.sha256] = nz.id

        kengaytma = ".pdf" if turi == "application/pdf" else (
            ".html" if "html" in turi else ".bin")
        nom = f"{nz.id}{kengaytma}"
        yol = IMPORT / nom

        matn = ""
        if yukla_qil and n.holat != "duplicate":
            yol.write_bytes(data)
            n.fayl = str(yol.relative_to(ILDIZ))
            n.yuklandi = datetime.now().isoformat(timespec="seconds")
            if kengaytma == ".pdf":
                n.bet, n.matn_belgi, matn, toliq = pdf_tahlil(yol)
                n.javob_kaliti = kalit_bormi(toliq)
        elif kengaytma == ".pdf":
            # Quruq yugurishda ham PDF tahlil qilinadi — vaqtinchalik faylda
            vaqt = IMPORT / f".{nz.id}.tmp.pdf"
            vaqt.write_bytes(data)
            n.bet, n.matn_belgi, matn, toliq = pdf_tahlil(vaqt)
            n.javob_kaliti = kalit_bormi(toliq)
            vaqt.unlink(missing_ok=True)

        # Yaqin-dublikat: bayt darajasida farq qilsa ham matn bir xil
        if matn and n.holat != "duplicate":
            for oldingi_id, oldingi_matn in matnlar.items():
                o = _oxshashlik(matn, oldingi_matn)
                if o >= 0.92:
                    n.holat = "duplicate"
                    n.sabab.append(
                        f"matni «{oldingi_id}» bilan bir xil ({o:.0%})")
                    break
            else:
                matnlar[nz.id] = matn

        qa(n)
        natijalar.append(n)

    return natijalar


def excel_yoz(natijalar: list[Natija]) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    wb = Workbook()
    sarlavha = Font(bold=True, color="FFFFFF")
    fon = PatternFill("solid", fgColor="2F5597")

    def varaq(nom, ustunlar, qatorlar, kenglik=None):
        ws = wb.create_sheet(nom)
        ws.append(ustunlar)
        for c in ws[1]:
            c.font, c.fill = sarlavha, fon
            c.alignment = Alignment(vertical="center")
        for q in qatorlar:
            ws.append(q)
        for i, w in enumerate(kenglik or [], start=1):
            ws.column_dimensions[ws.cell(1, i).column_letter].width = w
        ws.freeze_panes = "A2"
        return ws

    # ── Materiallar ──
    varaq("Materiallar",
          ["ID", "Nom", "Tur", "Manba", "Rasmiy", "Yil", "Holat", "TOP",
           "Ball", "Kalit", "Bet", "Matn/bet", "Hajm (KB)", "Fayl turi",
           "SHA-256", "Fayl", "URL", "Sabab"],
          [[n.nomzod.id, n.nomzod.nom, n.nomzod.tur, n.nomzod.manba,
            "ha" if n.nomzod.rasmiy else "yo'q", n.nomzod.yil, n.holat,
            "★" if n.tanlangan else "",
            n.ball, "ha" if n.javob_kaliti else "", n.bet, n.matn_belgi,
            round(n.bayt / 1024), n.turi, n.sha256[:16], n.fayl,
            n.nomzod.url, "; ".join(n.sabab)] for n in natijalar],
          [10, 46, 16, 20, 8, 8, 11, 5, 6, 7, 6, 9, 10, 18, 20, 34, 60, 50])

    # ── Rasmiy_manbalar ──
    varaq("Rasmiy_manbalar",
          ["ID", "Nom", "Tashkilot", "Yil", "Holat", "Bet", "URL"],
          [[n.nomzod.id, n.nomzod.nom, n.nomzod.manba, n.nomzod.yil,
            n.holat, n.bet, n.nomzod.url]
           for n in natijalar if n.nomzod.rasmiy],
          [10, 50, 22, 8, 11, 6, 60])

    # ── Telegram_manbalar ──
    varaq("Telegram_manbalar",
          ["ID", "Kanal", "Nom", "Holat", "Izoh", "URL"],
          [[n.nomzod.id, n.nomzod.manba, n.nomzod.nom, n.holat,
            n.nomzod.izoh, n.nomzod.url]
           for n in natijalar if n.nomzod.tur == "telegram"],
          [10, 28, 46, 11, 50, 50])

    # ── Mocklar ──
    varaq("Mocklar",
          ["ID", "Nom", "Manba", "Yil", "Holat", "Javob kaliti", "Bet", "URL"],
          [[n.nomzod.id, n.nomzod.nom, n.nomzod.manba, n.nomzod.yil,
            n.holat, "ha" if n.javob_kaliti else "YO'Q", n.bet, n.nomzod.url]
           for n in natijalar if n.nomzod.tur in ("mock", "namunaviy_test")],
          [10, 50, 22, 8, 11, 12, 6, 60])

    # ── Test_bazalar ──
    varaq("Test_bazalar",
          ["ID", "Nom", "Manba", "Javob kaliti", "Holat", "Bet", "URL"],
          [[n.nomzod.id, n.nomzod.nom, n.nomzod.manba,
            "ha" if n.javob_kaliti else "YO'Q", n.holat, n.bet, n.nomzod.url]
           for n in natijalar if n.nomzod.tur == "test_baza"],
          [10, 50, 22, 24, 11, 6, 60])

    # ── Coverage ──
    turlar = {}
    for n in natijalar:
        k = n.nomzod.tur
        t = turlar.setdefault(k, [0, 0, 0])
        t[0] += 1
        if n.holat == "approved":
            t[1] += 1
        elif n.holat == "duplicate":
            t[2] += 1
    varaq("Coverage",
          ["Tur", "Nomzod", "Approved", "Duplicate", "TOP tanlov", "Izoh"],
          [[k, v[0], v[1], v[2],
            sum(1 for n in natijalar if n.nomzod.tur == k and n.tanlangan), ""]
           for k, v in sorted(turlar.items())]
          + [["JAMI", len(natijalar),
              sum(1 for n in natijalar if n.holat == "approved"),
              sum(1 for n in natijalar if n.holat == "duplicate"),
              sum(1 for n in natijalar if n.tanlangan), ""]],
          [20, 10, 10, 11, 11, 60])

    # ── Rejectlar ──
    varaq("Rejectlar",
          ["ID", "Nom", "Tur", "Ball", "Sabab", "URL"],
          [[n.nomzod.id, n.nomzod.nom, n.nomzod.tur, n.ball,
            "; ".join(n.sabab), n.nomzod.url]
           for n in natijalar if n.holat in ("rejected", "duplicate")],
          [10, 50, 16, 6, 70, 60])

    wb.remove(wb["Sheet"])
    KATALOG.parent.mkdir(parents=True, exist_ok=True)
    wb.save(KATALOG)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yukla", action="store_true",
                   help="fayllarni 09_import/ ga saqlaydi")
    p.add_argument("--nosert", action="store_true",
                   help="TLS sertifikat tekshiruvini o'tkazib yuboradi "
                        "(ba'zi .uz saytlari to'liq zanjir bermaydi)")
    p.add_argument("--excel", action="store_true", help="katalogni yozadi")
    p.add_argument("--tanla", type=int, default=10,
                   help="eng yaxshi nechta material belgilansin (sukut 10)")
    p.add_argument("--tartibla", action="store_true",
                   help="tasdiqlanganlarni kanonik papkalarga ko'chiradi")
    a = p.parse_args()

    if not NOMZODLAR.exists():
        print(f"Nomzodlar ro'yxati yo'q: {NOMZODLAR}")
        return 1

    xom = json.loads(NOMZODLAR.read_text(encoding="utf-8"))
    nomzodlar = [Nomzod(**q) for q in xom]
    print(f"Nomzod: {len(nomzodlar)}\n")

    natijalar = ishla(nomzodlar, yukla_qil=a.yukla, nosert=a.nosert)
    tanla(natijalar, a.tanla)

    for n in natijalar:
        belgi = {"approved": "✅", "rejected": "❌", "duplicate": "♻️",
                 "lead": "📡"}.get(n.holat, "?")
        yulduz = "★" if n.tanlangan else " "
        print(f"{belgi}{yulduz} {n.nomzod.id:6s} {n.ball:3d}  "
              f"{n.nomzod.nom[:50]:50s} {n.bet:4d} bet")
        for s in n.sabab:
            print(f"          {s}")

    ok = sum(1 for n in natijalar if n.holat == "approved")
    rad = sum(1 for n in natijalar if n.holat == "rejected")
    dub = sum(1 for n in natijalar if n.holat == "duplicate")
    print(f"\nApproved: {ok} · Rejected: {rad} · Duplicate: {dub}")

    if a.yukla:
        MANIFEST.write_text(json.dumps(
            [{**asdict(n), "nomzod": asdict(n.nomzod)} for n in natijalar],
            ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Manifest: {MANIFEST.relative_to(ILDIZ)}")

    if a.tartibla:
        if not a.yukla:
            print("\n--tartibla faqat --yukla bilan ishlaydi")
        else:
            print()
            for q in tartibla(natijalar):
                print(f"  {q}")

    if a.excel:
        excel_yoz(natijalar)
        print(f"Katalog: {KATALOG.relative_to(ILDIZ)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
