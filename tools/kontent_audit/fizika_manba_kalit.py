# -*- coding: utf-8 -*-
"""FIZIKA — manba faylining O'Z kalit jadvalidan savol kalitini tiklash.

INOVA dan tashqari manbalarda ham kalit ko'pincha fayl ichida bor:
Ruziyev «Milliy sertifikat … (j.b.)» fayllari oxirida «JAVOBLAR» jadvali
(«1 | B | 2 | A …», ochiq savollar uchun «36 | a | b»), PDF variantlarda
har variantdan keyin jadval. Bu modul:

  1. fayl matnini (barcha betlar, hujjat tartibida) yig'adi;
  2. kalit tokenlarini topadi — FAQAT aniq shakllar:
       «N» qatori + yolg'iz «X» qatori (jadval katagi),
       «N-X», «N.X», «N)X» (qator ichida), «Nx» (faqat tokenli qatorda);
  3. tokenlarni jadvallarga yig'adi (raqam takrorlansa yoki 1 dan qayta
     boshlansa — yangi jadval);
  4. savol matnini faylda topib, oldidagi «N.» raqamini o'qiydi va
     undan KEYIN keladigan birinchi jadvaldan N ni oladi;
  5. harfni bank variantiga `kalit_moslash` (pozitsiya / matn / istisno)
     bilan o'tkazadi. Moslashmasa — kalit bankka BOG'LANMAYDI.

Hech narsa taxmin qilinmaydi: har natija fayl + bet + jadval joyi +
token bilan qaytadi.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.kontent_audit.fizika_inova_kalit2 import kalit_moslash, variant_ustma_ust  # noqa: E402
from tools.kontent_audit.fizika_tungi_moslik import norm, norm_xarita, xom_variantlar  # noqa: E402

KATAK = re.compile(r"(?m)^[ \t]*(\d{1,3})[ \t]*[.)\-–]?[ \t]*\r?\n[ \t]*([A-E])[ \t]*$")
QATOR_ICHI = re.compile(r"(?<![\w.,])(\d{1,3})[ \t]*[-–.)][ \t]*([A-E])(?![\w)])")
KICHIK = re.compile(r"(?<![\w)])(\d{1,3})\s?([a-e])(?![\w)])")
RAQAM_OLDIN = re.compile(r"(?:^|\n)[ \t]*(\d{1,3})[ \t]*\*?[ \t]*[.)]\s*"
                         r"(?:\[[\d,.\s]+ball\]\s*)?$")
ROYXAT_BOSHI = re.compile(r"(?m)^[ \t]*1[ \t]*[.)]\s")
OCHIQ_QATOR = re.compile(r"(?m)^[ \t]*(3[6-9]|4[0-5])[ \t]*\r?\n(.+)\r?\n(.+)$")
JADVAL_ORALIQ = 80      # jadval ichidagi ikki token orasidagi eng katta xom masofa
JADVAL_MIN = 5


def fayl_matni(sahifalar: list[dict]) -> tuple[str, list[tuple[int, int]]]:
    """Betlarni tartib bilan birlashtiradi: (xom, [(boshlanish, bet)])."""
    xom, betjoy = "", []
    for s in sorted(sahifalar, key=lambda s: s["bet"]):
        betjoy.append((len(xom), s["bet"]))
        xom += s["matn"] + "\n"
    return xom, betjoy


def kalit_tokenlari(xom: str) -> list[tuple[int, int, str, str]]:
    """[(joy, raqam, HARF, shakl)] — hujjat tartibida."""
    tok = [(m.start(), int(m.group(1)), m.group(2), "KATAK") for m in KATAK.finditer(xom)]
    tok += [(m.start(), int(m.group(1)), m.group(2), "QATOR_ICHI")
            for m in QATOR_ICHI.finditer(xom)]
    boshi = 0
    for q in xom.splitlines(keepends=True):
        t = KICHIK.findall(q)
        if t and not KICHIK.sub("", q).strip():
            for m in KICHIK.finditer(q):
                tok.append((boshi + m.start(), int(m.group(1)), m.group(2).upper(), "KICHIK"))
        boshi += len(q)
    tok.sort()
    # bir joyda ikki shakl — birinchisi
    out, oxirgi = [], -1
    for t in tok:
        if t[0] != oxirgi:
            out.append(t)
            oxirgi = t[0]
    return out


def jadvallar(xom: str) -> list[dict]:
    """Tokenlarni jadvallarga yig'adi. Jadval: ketma-ket tokenlar, orasi
    <= JADVAL_ORALIQ belgi, raqam takrorlanmaydi; >= JADVAL_MIN token."""
    out, joriy, oldingi = [], None, None
    for joy, n, h, shakl in kalit_tokenlari(xom):
        yangi = (joriy is None or joy - oldingi > JADVAL_ORALIQ or n in joriy["kalit"])
        if yangi:
            if joriy and len(joriy["kalit"]) >= JADVAL_MIN:
                out.append(joriy)
            joriy = {"joy": joy, "oxir": joy, "kalit": {}, "shakl": shakl}
        joriy["kalit"][n] = h
        joriy["oxir"] = joy
        oldingi = joy
    if joriy and len(joriy["kalit"]) >= JADVAL_MIN:
        out.append(joriy)
    return out


def ochiq_javoblar(xom: str, jadval: dict) -> dict[int, tuple[str, str]]:
    """Jadvaldan keyingi 36–45 qatorlari: «36 \\n a \\n b» (a, b javoblari)."""
    dum = xom[jadval["oxir"]: jadval["oxir"] + 3000]
    out = {}
    for m in OCHIQ_QATOR.finditer(dum):
        n = int(m.group(1))
        if n not in out:
            out[n] = (m.group(2).strip(), m.group(3).strip())
    return out


class ManbaKalit:
    """Bir necha faylning kalit jadvallari keshi."""

    def __init__(self, sahifalar_yoli: str = "data/rebuild/fizika_korpus/sahifalar.jsonl"):
        self.fayl_bet: dict[str, list[dict]] = {}
        for x in open(sahifalar_yoli, encoding="utf-8"):
            s = json.loads(x)
            self.fayl_bet.setdefault(s["fayl"], []).append(s)
        self._kesh: dict[str, tuple] = {}

    def fayl(self, fayl: str):
        if fayl not in self._kesh:
            s = self.fayl_bet.get(fayl)
            if not s:
                self._kesh[fayl] = None
            else:
                xom, betjoy = fayl_matni(s)
                nt, xar = norm_xarita(xom)
                self._kesh[fayl] = (xom, betjoy, nt, xar, jadvallar(xom))
        return self._kesh[fayl]

    def savol_kaliti(self, fayl: str, stem: str, bank_v: list[tuple[str, str]],
                     bank_kalit: str) -> dict:
        r = {"fayl": fayl, "bet": None, "raqam": None, "jadval_joy": None,
             "jadval_hajmi": None, "src_kalit": None, "src_variantlar": [],
             "bank_harfi": None, "moslash_usuli": "", "holat": "", "ochiq_javob": None,
             "jadval_tartibi": None}
        f = self.fayl(fayl)
        if f is None:
            r["holat"] = "FAYL_KORPUSDA_YOQ"
            return r
        xom, betjoy, nt, xar, jad = f
        ns = norm(stem)
        if len(ns) < 12:
            r["holat"] = "MATN_QISQA"
            return r
        pos = nt.find(ns)
        if pos < 0:
            r["holat"] = "MATN_FAYLDA_TOPILMADI"
            return r
        if nt.find(ns, pos + 1) >= 0:
            r["holat"] = "MATN_FAYLDA_BIR_NECHA_JOY"
            return r
        return self.joydan(fayl, xar[pos], xar[pos + len(ns) - 1] + 1, bank_v, bank_kalit, r)

    def bet_boshi(self, fayl: str, bet: int) -> int | None:
        """Faylning birlashtirilgan xom matnida `bet` boshlanish o'rni."""
        f = self.fayl(fayl)
        if f is None:
            return None
        for boshi, b in f[1]:
            if b == bet:
                return boshi
        return None

    def joydan(self, fayl: str, xb: int, oxir: int, bank_v: list[tuple[str, str]],
               bank_kalit: str | None, r: dict | None = None) -> dict:
        """Savol xom matnda [xb, oxir) da ekani MA'LUM bo'lganda (masalan
        OCR-bardosh moslikdan) — raqam, jadval va kalitni o'qiydi."""
        if r is None:
            r = {"fayl": fayl, "bet": None, "raqam": None, "jadval_joy": None,
                 "jadval_hajmi": None, "src_kalit": None, "src_variantlar": [],
                 "bank_harfi": None, "moslash_usuli": "", "holat": "",
                 "ochiq_javob": None, "jadval_tartibi": None}
        f = self.fayl(fayl)
        if f is None:
            r["holat"] = "FAYL_KORPUSDA_YOQ"
            return r
        xom, betjoy, nt, xar, jad = f
        r["bet"] = max((b for b in betjoy if b[0] <= xb), key=lambda b: b[0])[1]
        m = RAQAM_OLDIN.search(xom[max(0, xb - 40):xb])
        r["src_variantlar"] = xom_variantlar(xom[oxir: oxir + 900])
        if not jad:
            r["holat"] = "FAYLDA_KALIT_JADVALI_YOQ"
            return r
        if not m:
            r["holat"] = "RAQAM_OQILMADI"
            return r
        n = int(m.group(1))
        r["raqam"] = n
        keyingi = [t for t in jad if t["joy"] > xb]
        if not keyingi:
            r["holat"] = "KEYIN_JADVAL_YOQ"
            return r
        # Himoya: savol bilan jadval orasida BOSHQA savol ro'yxati (yana «1.»
        # dan) boshlansa — jadval boshqa variantniki bo'lishi mumkin. «R-chi
        # ro'yxat -> R-chi jadval» qoidasi sinaldi va RAD etildi: 106 holatdan
        # 72 tasida manba kalitiga zid chiqdi (ishonchsiz).
        R = len(ROYXAT_BOSHI.findall(xom[xb: keyingi[0]["joy"]]))
        if R:
            r["holat"] = "JADVAL_BOSHQA_ROYXATNIKI"
            return r
        t = keyingi[0]
        r["jadval_tartibi"] = 0
        r["jadval_joy"] = t["joy"]
        r["jadval_hajmi"] = len(t["kalit"])
        if bank_kalit is None or not bank_v:
            oj = ochiq_javoblar(xom, t)
            if n in oj:
                r["ochiq_javob"] = {"a": oj[n][0], "b": oj[n][1]}
                r["holat"] = "OCHIQ_JAVOB_MANBADA"
            else:
                r["holat"] = "OCHIQ_JAVOB_YOQ"
            return r
        sk = t["kalit"].get(n)
        r["src_kalit"] = sk
        if not sk:
            r["holat"] = "JADVALDA_RAQAM_YOQ"
            return r
        harf, usul = kalit_moslash(bank_v, r["src_variantlar"], sk)
        r["moslash_usuli"] = usul
        if not harf and len(bank_v) == len(r["src_variantlar"]) and \
                [h for h, _ in bank_v] == [h for h, _ in r["src_variantlar"]] and \
                variant_ustma_ust(bank_v, r["src_variantlar"]) >= len(bank_v) - 1:
            # n-1 variant o'z o'rnida teng (bittasi formula sabab o'qilmagan):
            # tartib saqlangan — harf bo'yicha
            harf, usul = sk, "POZITSIYA_N_MINUS_1"
            r["moslash_usuli"] = usul
        if not harf:
            r["holat"] = usul
            return r
        r["bank_harfi"] = harf
        r["holat"] = "KALIT_MANBAGA_MOS" if harf == bank_kalit else "KALIT_MANBADAN_FARQ"
        return r
