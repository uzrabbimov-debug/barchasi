# -*- coding: utf-8 -*-
"""Yasalgan o'quv rasmini QABUL QILISHDAN OLDIN tekshiradi.

NEGA KERAK. Rasm generatsiyasida eng xavfli nuqsonlar XATO BERMAYDI:
model muvaffaqiyatli javob qaytaradi, fayl yoziladi, hammasi «ishlagan»
ko'rinadi — nuqson faqat rasmni KO'RGANDA seziladi. Savol bankasida
aynan shu sinf uchun darvozalar yozilgan (`tools/qbank/gates.py`), bu
modul o'sha g'oyani rasmga qo'llaydi.

2026-08-27 da yasalgan birinchi rasmda uchtasi darhol chiqdi:
  * mil. avv. 4-mingyillik sahnasida PIRAMIDALAR (ular ~1000 yil keyin)
  * promtda so'ralmagan qo'shimcha obyektlar
  * yuz ifodasi g'ayritabiiy

DARVOZALAR IKKI TOIFA:

  AVTOMATIK — o'lcham, yorug'lik, kontrast, takrorlanish, sarlavha
              sig'ishi, promt cheklovlari. Kod tekshiradi.
  KO'Z BILAN — anaxronizm, mavzuga mosligi, rasmdagi yozuv, anatomiya.
              Buni kod ishonchli tekshira olmaydi (OCR ham yetarli
              emas), shuning uchun har rasm ODAM/AGENT tomonidan
              ko'riladi va `--tasdiq` bilan qabul qilinadi.

Tasdiqlanmagan rasm `xom/` papkasida qoladi va ishlatilmaydi.

    python tools/rasm/rasm_darvoza.py data/mavzu_rasmlari/xom/<fayl>.png
    python tools/rasm/rasm_darvoza.py <fayl> --tasdiq "ko'rildi, toza"
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ILDIZ = Path(__file__).resolve().parents[2]
XOM = ILDIZ / "data" / "mavzu_rasmlari" / "xom"
TAYYOR = ILDIZ / "data" / "mavzu_rasmlari"
DAFTAR = ILDIZ / "data" / "rasm_daftar.json"

KUTILGAN_EN = 1024

# Bosma va ekran uchun maqbul oraliq. Chegara o'lchov bilan emas,
# bosma amaliyotidan: 40 dan past rasm qorayib ketadi, 215 dan yuqorisi
# oqarib, tafsilot yo'qoladi.
YORUGLIK_PAST, YORUGLIK_YUQORI = 40, 215
# Standart chetlanish — kontrast o'lchovi. 28 dan past rasm «yuvilgan».
KONTRAST_PAST = 28
# Perseptual hash farqi. 6 bitdan kam farq — amalda bir xil rasm.
TAKROR_CHEGARA = 6

# Promtda BO'LISHI SHART cheklovlar — USLUBGA QARAB.
#
# `tarixiy` sahnada zamonaviy buyum anaxronizm bo'ladi va davr aniq
# ko'rsatilishi shart. `zamonaviy` sahnada esa (arxeolog qazishmada,
# antropolog laboratoriyada) buning teskarisi: u yerda «no modern»
# talab qilish ZIDDIYAT — sahnaning o'zi bugungi kunniki. Darvoza
# uslubni bilmaganda soxta signal berardi (2026-08-27, 1-qism mavzu).
CHEKLOVLAR = {
    "tarixiy": ("no lettering", "no modern"),
    "zamonaviy": ("no lettering",),
}
# Davr ko'rsatilganini bildiruvchi so'zlar. Ro'yxat TOR bo'lsa darvoza
# yolg'on signal beradi: «Palaeolithic, roughly 100 000 years ago»
# deb boshlanadigan promt «davr ko'rsatilmagan» deb rad etilgan edi
# (2026-08-28). Arxeologik davr nomlari ham sana kabi aniq belgidir.
DAVR_BELGISI = {
    "tarixiy": ("century", "millennium", " bc", " ad ", "dynastic",
                "years ago", "palaeolithic", "paleolithic", "mesolithic",
                "neolithic", "chalcolithic", "bronze age", "iron age",
                "stone age", "antiquity", "medieval", "middle ages"),
    "zamonaviy": ("present day", "present-day", "today", "modern",
                  "contemporary", "nowadays"),
}


class Natija:
    def __init__(self, nom: str, izoh: str):
        self.nom, self.izoh, self.buzilish = nom, izoh, []

    def buzildi(self, matn: str) -> None:
        self.buzilish.append(matn)


def _dhash(rasm: Image.Image, olcham: int = 8) -> int:
    """Perseptual hash — mazmuni bir xil rasmlarni topish uchun."""
    kul = rasm.convert("L").resize((olcham + 1, olcham), Image.LANCZOS)
    a = np.asarray(kul, dtype=np.int16)
    bitlar = a[:, 1:] > a[:, :-1]
    qiymat = 0
    for b in bitlar.flatten():
        qiymat = (qiymat << 1) | int(b)
    return qiymat


def _farq(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


def _daftar() -> dict:
    return json.loads(DAFTAR.read_text(encoding="utf-8")) if DAFTAR.exists() else {}


def _daftar_saqla(d: dict) -> None:
    DAFTAR.parent.mkdir(parents=True, exist_ok=True)
    DAFTAR.write_text(json.dumps(d, ensure_ascii=False, indent=1),
                      encoding="utf-8")


# ── darvozalar ──────────────────────────────────────────────────

def _g_olcham(rasm: Image.Image) -> Natija:
    n = Natija("olcham", "rasm o'lchami kutilganidek")
    if rasm.width != KUTILGAN_EN:
        n.buzildi("eni %d, kutilgani %d" % (rasm.width, KUTILGAN_EN))
    if rasm.height < rasm.width * 0.9:
        n.buzildi("bo'yi juda past: %dx%d" % (rasm.width, rasm.height))
    return n


def _g_yoruglik(rasm: Image.Image) -> Natija:
    n = Natija("yoruglik", "yorug'lik va kontrast bosmaga yaroqli")
    a = np.asarray(rasm.convert("L"), dtype=np.float32)
    o, s = float(a.mean()), float(a.std())
    if not YORUGLIK_PAST <= o <= YORUGLIK_YUQORI:
        n.buzildi("o'rtacha yorug'lik %.0f (maqbul %d-%d)"
                  % (o, YORUGLIK_PAST, YORUGLIK_YUQORI))
    if s < KONTRAST_PAST:
        n.buzildi("kontrast past: %.0f (eng kam %d)" % (s, KONTRAST_PAST))
    return n


def _g_takror(rasm: Image.Image, fayl: str) -> Natija:
    n = Natija("takror", "avvalgi rasmlarga o'xshamaydi")
    h = _dhash(rasm)
    for nom, yozuv in _daftar().items():
        if nom == fayl or "dhash" not in yozuv:
            continue
        # RAD ETILGAN rasm takror manbai bo'la olmaydi. Aks holda
        # nuqsoni tuzatilgan qayta generatsiya o'zining rad etilgan
        # nusxasiga «juda o'xshash» deb rad etilardi — sahna ataylab
        # bir xil (2026-08-28, matriarxat rasmi).
        if yozuv.get("holat") == "rad":
            continue
        f = _farq(h, int(yozuv["dhash"]))
        if f <= TAKROR_CHEGARA:
            n.buzildi("«%s» bilan deyarli bir xil (farq %d bit)" % (nom, f))
    return n


def _g_promt(promt: str, uslub: str = "tarixiy") -> Natija:
    n = Natija("promt", "promtda majburiy cheklovlar bor (uslub: %s)" % uslub)
    past = (promt or "").lower()
    for c in CHEKLOVLAR.get(uslub, CHEKLOVLAR["tarixiy"]):
        if c not in past:
            n.buzildi("cheklov yo'q: «%s»" % c)
    belgilar = DAVR_BELGISI.get(uslub, DAVR_BELGISI["tarixiy"])
    if not any(b in past for b in belgilar):
        n.buzildi("davr ko'rsatilmagan — model anaxronizm qo'shishi mumkin")
    return n


def _g_chekka(rasm: Image.Image) -> Natija:
    """Chekkasi kesilgan yoki bo'sh emasligini tekshiradi.

    Model ba'zan rasmni ramka ichiga soladi yoki bir chekkasini bo'sh
    qoldiradi — bu bosmada oq yo'l bo'lib ko'rinadi.
    """
    n = Natija("chekka", "chekkalar bo'sh emas")
    a = np.asarray(rasm.convert("L"), dtype=np.float32)
    for nom, bolak in (("tepa", a[:12, :]), ("past", a[-12:, :]),
                       ("chap", a[:, :12]), ("o'ng", a[:, -12:])):
        if float(bolak.std()) < 3:
            n.buzildi("%s chekka bir tekis (ramka yoki bo'sh joy)" % nom)
    return n


def tekshir(yol: Path, promt: str = "",
            uslub: str = "tarixiy") -> list[Natija]:
    rasm = Image.open(yol).convert("RGB")
    natijalar = [_g_olcham(rasm), _g_yoruglik(rasm), _g_chekka(rasm),
                 _g_takror(rasm, yol.name)]
    if promt:
        natijalar.append(_g_promt(promt, uslub))
    return natijalar


# ── ko'z bilan tekshiriladigan ro'yxat ──────────────────────────

KOZ_ROYXATI = [
    "Anaxronizm: sahnadagi hamma buyum shu davrga tegishlimi?",
    "Rasmda YOZUV bormi? (bo'lmasligi kerak - sana bundan mustasno)",
    "Mavzuga mos: rasm aynan shu qism mavzuni yoritayaptimi?",
    "Urg'u bitta: ko'z birinchi navbatda asosiy narsaga tushadimi?",
    "Anatomiya: yuz, qo'l va gavda tabiiy chiqqanmi?",
    "Kiyim va me'morchilik shu xalq va davrga mosmi?",
]


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("fayl")
    p.add_argument("--promt", default="")
    p.add_argument("--uslub", default="tarixiy",
                   choices=("tarixiy", "zamonaviy"))
    p.add_argument("--tasdiq", help="ko'z bilan ko'rilgach izoh bilan qabul qilish")
    p.add_argument("--rad", help="rad etish sababi")
    a = p.parse_args(argv)

    yol = Path(a.fayl)
    if not yol.exists():
        yol = XOM / a.fayl
    if not yol.exists():
        raise SystemExit("fayl topilmadi: " + a.fayl)

    natijalar = tekshir(yol, a.promt, a.uslub)
    buzuq = 0
    for n in natijalar:
        if n.buzilish:
            buzuq += 1
            print("FAIL  %-10s %s" % (n.nom, n.izoh))
            for b in n.buzilish:
                print("        %s" % b)
        else:
            print("OK    %-10s" % n.nom)

    d = _daftar()
    yozuv = d.get(yol.name, {})
    yozuv["dhash"] = str(_dhash(Image.open(yol).convert("RGB")))
    yozuv["avtomatik"] = "buzuq: %d" % buzuq if buzuq else "toza"

    if a.rad:
        yozuv["holat"] = "rad"
        yozuv["sabab"] = a.rad
        print("\nRAD ETILDI:", a.rad)
    elif a.tasdiq:
        if buzuq:
            print("\nAvtomatik darvoza buzuq — tasdiqlashdan oldin tuzating.")
            d[yol.name] = yozuv
            _daftar_saqla(d)
            return 1
        yozuv["holat"] = "tasdiqlandi"
        yozuv["koz_izohi"] = a.tasdiq
        tayyor = TAYYOR / yol.name
        TAYYOR.mkdir(parents=True, exist_ok=True)
        if yol.resolve() != tayyor.resolve():
            tayyor.write_bytes(yol.read_bytes())
        print("\nTASDIQLANDI ->", tayyor)
    else:
        yozuv["holat"] = yozuv.get("holat", "kutmoqda")
        print("\n--- KO'Z BILAN TEKSHIRISH RO'YXATI ---")
        for i, q in enumerate(KOZ_ROYXATI, start=1):
            print("  %d. %s" % (i, q))
        print("\nHammasi toza bo'lsa: --tasdiq \"izoh\"")

    d[yol.name] = yozuv
    _daftar_saqla(d)
    return 1 if buzuq else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
