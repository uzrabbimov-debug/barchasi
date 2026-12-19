# -*- coding: utf-8 -*-
"""Savol kartasidagi matnni telefon eniga qayta teradi.

Muammo. Karta A4 betdan 200 dpi da kesiladi (eni ~1500 px). Telefonda u
~376 CSS px ga siqiladi va matn qatori 7–8 px bo'lib qoladi — o'qib
bo'lmaydi. Bo'laklash (`mock_rasm.bolaklar`) faqat tor bo'laklarni
cho'zadi; to'liq enli matn qatori baribir mayda.

Yechim — rasmning o'zidan «qayta terish» (reflow):
  1. Karta bo'sh satrlar bo'yicha bloklarga, blok qatorlarga, qator
     so'zlarga (siyoh oralig'i bo'yicha) ajratiladi. Matn tanilmaydi —
     so'z rasm bo'lagi sifatida ko'chiriladi, shuning uchun formula,
     indeks, kirill/lotin — hammasi asl ko'rinishida qoladi.
  2. So'zlar telefonga mos tor enga (TW) qaytadan qatorlarga teriladi.
     Telefonda qator ~15 CSS px bo'ladi (ikki barobar yirik).
  3. Chizma, jadval, xarita, juda baland formula — «rasm» blok: ular
     buzilmaydi, o'z holicha qoladi.
  4. Qisqa qator (paragraf oxiri), xatboshi va keng bo'shliq («A) …
     B) …» ustunlari) qattiq qator ko'chishi hisoblanadi — variantlar
     har biri alohida qatorda chiqadi.

Natija diskda keshlanadi: `<mock>/telefon_t/NN_i.png` + `NN.json`.
Yoqish: `data/mock_rasm/.qayta_terish` fayli bor bo'lsa (o'chirish uchun
faylni olib tashlash kifoya — qayta ishga tushirish shart emas).

⚠️ Faqat Pillow, numpy YO'Q — modul bot va webapp import zanjirida.
"""
from __future__ import annotations

import json
import os
import threading
from pathlib import Path
from statistics import median

from PIL import Image

VERSIYA = 1

SIYOH = 150             # shundan qorong'i piksel — mazmun
BLOK_BOSHLIQ = 22       # bloklarni ajratuvchi bo'sh satr (px, 200 dpi)
EKRAN_CSS = 376         # telefonda karta eni (CSS px)
MAQSAD_QATOR = 15.0     # telefonda matn qatori balandligi (CSS px)
MIN_TW = 420            # terish enining chegaralari (manba px)
KESH = "telefon_t"
BELGI = ".qayta_terish"


DARAJALAR = (1.0, 1.2, 1.4)   # «A+» bosqichlari: matn shuncha barobar yirik teriladi


def yoqilganmi(rasm_yoli: Path) -> bool:
    """Butun tizim (`data/mock_rasm/.qayta_terish`) yoki bitta mock
    (`data/mock_rasm/<mock>/.qayta_terish`) uchun yoqilganmi."""
    try:
        papka = Path(rasm_yoli).parent
        return (papka / BELGI).exists() or (papka.parent / BELGI).exists()
    except Exception:
        return False


def daraja(k) -> float:
    """Mijozdagi shrift ko'paytiruvchisi → eng yaqin kesh bosqichi."""
    try:
        k = float(k)
    except (TypeError, ValueError):
        return 1.0
    return min(DARAJALAR, key=lambda d: abs(d - k)) if k > 1.05 else 1.0


# ---------------------------------------------------------------- tahlil

def _niqob(rasm: Image.Image) -> Image.Image:
    return rasm.convert("L").point(lambda v: 255 if v < SIYOH else 0)


def _yugurishlar(proj, min_boshliq: int) -> list[tuple[int, int]]:
    """0/1 ketma-ketlikdagi mazmunli oraliqlar; `min_boshliq` dan qisqa
    bo'shliqlar oraliqni uzmaydi."""
    natija: list[list[int]] = []
    oxirgi = None
    for i, v in enumerate(proj):
        if not v:
            continue
        if oxirgi is None or i - oxirgi - 1 >= min_boshliq:
            natija.append([i, i + 1])
        else:
            natija[-1][1] = i + 1
        oxirgi = i
    return [(a, b) for a, b in natija]


def _tayanch(niqob: Image.Image, x0: int, y0: int, x1: int, y1: int) -> int:
    """Qator tayanch chizig'i (baseline): zichlik keskin tushgan oxirgi satr."""
    h = y1 - y0
    if h <= 2 or x1 <= x0:
        return y1
    zich = niqob.crop((x0, y0, x1, y1)).resize((1, h), Image.BOX).tobytes()
    eng = max(zich) or 1
    for y in range(h - 1, -1, -1):
        if zich[y] >= 0.4 * eng:
            return y0 + y + 1
    return y1


class _Qator:
    __slots__ = ("y0", "y1", "x0", "x1", "tayanch", "birlik", "tab")

    def __init__(self, y0, y1):
        self.y0, self.y1 = y0, y1
        self.x0 = self.x1 = 0
        self.tayanch = y1
        self.birlik: list[tuple[int, int, int, int]] = []   # x0, y0, x1, y1
        self.tab: set[int] = set()       # shu indeksdan OLDIN keng bo'shliq

    @property
    def h(self):
        return self.y1 - self.y0


def _qatorlar(niqob: Image.Image, y0: int, y1: int) -> list[_Qator]:
    _, yp = niqob.crop((0, y0, niqob.width, y1)).getprojection()
    return [_Qator(y0 + a, y0 + b) for a, b in _yugurishlar(yp, 1)]


def _birlashtir(qatorlar: list[_Qator], med: float) -> list[_Qator]:
    """Nuqta, kasr chizig'i, surat/maxraj — qo'shni qator bilan bitta
    «murakkab qator» bo'ladi."""
    q = [(x.y0, x.y1) for x in qatorlar]
    ozgardi = True
    while ozgardi and len(q) > 1:
        ozgardi = False
        for i in range(len(q)):
            a0, a1 = q[i]
            ingichka = (a1 - a0) < 0.45 * med
            yaqin_keyin = i + 1 < len(q) and q[i + 1][0] - a1 < 0.22 * med
            if ingichka or yaqin_keyin:
                if i + 1 < len(q) and (yaqin_keyin or i == 0 or
                                       q[i + 1][0] - a1 <= a0 - q[i - 1][1]):
                    q[i:i + 2] = [(a0, q[i + 1][1])]
                elif i > 0:
                    q[i - 1:i + 1] = [(q[i - 1][0], a1)]
                else:
                    continue
                ozgardi = True
                break
    return [_Qator(a, b) for a, b in q]


def _sozlar(niqob: Image.Image, q: _Qator, soz_boshliq: int, tab_boshliq: int):
    xp, _ = niqob.crop((0, q.y0, niqob.width, q.y1)).getprojection()
    yugur = _yugurishlar(xp, soz_boshliq)
    if not yugur:
        return
    q.x0, q.x1 = yugur[0][0], yugur[-1][1]
    for i, (a, b) in enumerate(yugur):
        quti = niqob.crop((a, q.y0, b, q.y1)).getbbox()
        if quti is None:
            continue
        if q.birlik and a - q.birlik[-1][2] >= tab_boshliq:
            q.tab.add(len(q.birlik))
        q.birlik.append((a, q.y0 + quti[1], b, q.y0 + quti[3]))
    q.tayanch = _tayanch(niqob, q.x0, q.y0, q.x1, q.y1)


def tahlil(rasm: Image.Image):
    """Karta → bloklar ro'yxati: ("matn", [qator…]) yoki ("rasm", quti)."""
    niqob = _niqob(rasm)
    _, yp = niqob.getprojection()
    bloklar = [(a, b) for a, b in _yugurishlar(yp, BLOK_BOSHLIQ) if b - a >= 6]
    if not bloklar:
        return None, []

    xom = {blk: _qatorlar(niqob, *blk) for blk in bloklar}
    bal = [q.h for qs in xom.values() for q in qs if q.h >= 8]
    if not bal:
        return None, []
    med = median(bal)
    # Odatiy matn qatori — eng ko'p uchraydigan balandliklar o'rtasi
    oddiy = [h for h in bal if 0.6 * med <= h <= 1.6 * med]
    med = median(oddiy) if oddiy else med

    soz_boshliq = max(4, min(10, round(0.19 * med)))
    tab_boshliq = max(4 * soz_boshliq, round(0.9 * med))

    natija = []
    for (b0, b1) in bloklar:
        qs = _birlashtir(xom[(b0, b1)], med)
        bx0, _, bx1, _ = niqob.crop((0, b0, niqob.width, b1)).getbbox() or (0, 0, niqob.width, 0)
        bw = bx1 - bx0
        rasmmi = False
        for q in qs:
            if q.h > 3.2 * med:
                rasmmi = True                     # chizma / murakkab formula
            if q.h <= max(4, 0.2 * med):
                qq = niqob.crop((0, q.y0, niqob.width, q.y1)).getbbox()
                if qq and qq[2] - qq[0] >= 0.5 * bw:
                    rasmmi = True                 # gorizontal chiziq — jadval
        if not rasmmi and b1 - b0 >= 2 * med and bw > 0:
            ust = niqob.crop((bx0, b0, bx1, b1)).resize((bw, 1), Image.BOX).tobytes()
            if any(v >= 0.85 * 255 for v in ust):
                rasmmi = True                     # vertikal chiziq — jadval
        if not rasmmi:
            for q in qs:
                _sozlar(niqob, q, soz_boshliq, tab_boshliq)
            qs = [q for q in qs if q.birlik]
            # Ko'p qatorda bir xil joyda keng bo'shliq — jadval ustunlari
            tabli = [q for q in qs if q.tab]
            if len(tabli) >= 3:
                joylar = {}
                for q in tabli:
                    for i in q.tab:
                        x = q.birlik[i][0] // 12
                        joylar[x] = joylar.get(x, 0) + 1
                if max(joylar.values()) >= 3 and len(qs) >= 4 and \
                        sum(1 for q in qs if len(q.tab) >= 2) >= 3:
                    rasmmi = True
        if rasmmi:
            natija.append(("rasm", (bx0, b0, bx1, b1)))
        else:
            natija.append(("matn", qs))
    oraliqlar = []
    for tur, ich in natija:
        if tur == "matn":
            for q in ich:
                for i in range(1, len(q.birlik)):
                    if i not in q.tab:
                        oraliqlar.append(q.birlik[i][0] - q.birlik[i - 1][2])
    bosh = median(oraliqlar) if oraliqlar else 0.3 * med
    bosh = max(0.25 * med, min(0.5 * med, bosh))
    matnlar = [q for tur, ich in natija if tur == "matn" for q in ich]
    ong = max((q.x1 for q in matnlar), default=niqob.width)
    chap = min((q.x0 for q in matnlar), default=0)
    return {"med": med, "soz": soz_boshliq, "bosh": bosh, "ong": ong, "chap": chap}, natija


# ---------------------------------------------------------------- terish

def _ter(bloklar, olchov: dict, tw: int):
    """Matn bloklarini `tw` enli qatorlarga teradi.

    Qaytaradi: qismlar ro'yxati — ("matn", [chiqish_qatori…]) (bitta blok)
    yoki ("rasm", quti). Chiqish qatori — [(birlik, tayanch, x, manba_qator)…].
    """
    med = olchov["med"]
    bosh = round(olchov["bosh"])
    ong, chap = olchov["ong"], olchov["chap"]
    toliq = ong - max(4 * med, 0.12 * (ong - chap))   # shundan o'ngda tugasa — to'liq qator
    qismlar = []
    for tur, ich in bloklar:
        if tur == "rasm":
            qismlar.append(("rasm", ich))
            continue
        qs = ich
        bx0 = min(q.x0 for q in qs)
        bx1 = max(q.x1 for q in qs)
        chiqish: list = []
        joriy: list = []
        eni = 0
        for k, q in enumerate(qs):
            if k > 0:
                oldingi = qs[k - 1]
                qisqa = oldingi.x1 < toliq          # paragraf oxiri yoki variant qatori
                ustunli = bool(oldingi.tab)          # «A) …   B) …» — o'zi alohida
                xatboshi = q.x0 > bx0 + 1.2 * med
                if (qisqa or ustunli or xatboshi) and joriy:
                    chiqish.append(joriy)
                    joriy, eni = [], 0
            for i, u in enumerate(q.birlik):
                uw = u[2] - u[0]
                if i in q.tab and joriy:
                    chiqish.append(joriy)
                    joriy, eni = [], 0
                if uw > tw:                       # juda keng formula — rasm
                    if joriy:
                        chiqish.append(joriy)
                        joriy, eni = [], 0
                    if chiqish:
                        qismlar.append(("matn", chiqish))
                        chiqish = []
                    qismlar.append(("rasm", (u[0], q.y0, u[2], q.y1)))
                    continue
                if joriy:
                    if i > 0 and i not in q.tab and joriy[-1][3] == k:
                        g = min(u[0] - q.birlik[i - 1][2], 2 * bosh)
                    else:
                        g = bosh
                    if eni + g + uw > tw:
                        chiqish.append(joriy)
                        joriy, eni, g = [], 0, 0
                else:
                    g = 0
                joriy.append((u, q.tayanch, eni + g, k))
                eni += g + uw
        if joriy:
            chiqish.append(joriy)
        if chiqish:
            qismlar.append(("matn", chiqish))
    return qismlar


def _chiz(rasm: Image.Image, bloklar, med: float, tw: int) -> Image.Image:
    """Terilgan matn bloklarini bitta oq kanvasga chizadi."""
    oraliq = round(0.42 * med)
    blok_oraliq = round(0.95 * med)
    reja = []
    y = 2
    for bi, qatorlar in enumerate(bloklar):
        if bi:
            y += blok_oraliq - oraliq
        for qt in qatorlar:
            yuqori = max(0, max(t - u[1] for u, t, _x, _k in qt))
            past = max(0, max(u[3] - t for u, t, _x, _k in qt))
            reja.append((qt, y, yuqori))
            y += yuqori + past + oraliq
    kanva = Image.new("RGB", (tw + 4, max(1, y - oraliq + 2)), "white")
    for qt, y0, yuqori in reja:
        for u, t, x, _k in qt:
            bolak = rasm.crop((u[0] - 1, u[1] - 1, u[2] + 1, u[3] + 1))
            kanva.paste(bolak, (x + 1, y0 + yuqori - (t - u[1]) - 1))
    # Matn uchun 32 rang yetarli: fayl ~3 barobar yengil, ko'rinish o'zgarmaydi
    return kanva.quantize(colors=32, method=2)


def qayta_ter(rasm_yoli: Path, ekran_css: int = EKRAN_CSS, maqsad: float = MAQSAD_QATOR):
    """Karta → [(Image, ulush%)…] yoki None (terish shart emas / mumkin emas)."""
    rasm = Image.open(rasm_yoli).convert("RGB")
    olchov, bloklar = tahlil(rasm)
    if not olchov:
        return None
    matn_enlari = [max(q.x1 for q in ich) - min(q.x0 for q in ich)
                   for t, ich in bloklar if t == "matn"]
    if not matn_enlari:
        return None
    med = olchov["med"]
    tw = int(max(MIN_TW, ekran_css * med / maqsad))
    if max(matn_enlari) <= tw:
        return None                              # karta allaqachon tor
    natija = []
    matnlar: list = []

    def matn_tugat():
        if matnlar:
            natija.append((_chiz(rasm, list(matnlar), med, tw), 100.0))
            matnlar.clear()

    for tur, ich in _ter(bloklar, olchov, tw):
        if tur == "matn":
            matnlar.append(ich)
            continue
        matn_tugat()
        x0, y0, x1, y1 = ich
        h = 8
        bolak = rasm.crop((max(0, x0 - h), max(0, y0 - h),
                           min(rasm.width, x1 + h), min(rasm.height, y1 + h)))
        natija.append((bolak, round(min(100.0, bolak.width / (tw + 4) * 100), 1)))
    matn_tugat()
    return natija


# ---------------------------------------------------------------- kesh

def terilgan(rasm_yoli: Path, k: float = 1.0):
    """Keshdan (yoki yasab) qismlar: [(fayl, eni, bo'yi, ulush)…] yoki None."""
    rasm_yoli = Path(rasm_yoli)
    papka = rasm_yoli.parent / KESH
    d = daraja(k)
    nom = f"{rasm_yoli.stem}_k{round(d * 10)}"
    manifest = papka / f"{nom}.json"
    mt = int(rasm_yoli.stat().st_mtime)
    try:
        m = json.loads(manifest.read_text())
        if m.get("v") == VERSIYA and m.get("mtime") == mt:
            if not m.get("qismlar"):
                return None
            return [(papka / f, w, h, u) for f, w, h, u in m["qismlar"]]
    except Exception:
        pass

    qismlar = qayta_ter(rasm_yoli, maqsad=MAQSAD_QATOR * d)
    papka.mkdir(parents=True, exist_ok=True)
    # Imtihon boshida bir kartani bir necha so'rov birdan yasashi mumkin:
    # har biri o'z vaqtinchalik faylini yozadi va atomar almashtiradi —
    # yarim yozilgan fayl hech qachon o'qilmaydi.
    belgi = f"{os.getpid()}_{threading.get_ident()}"
    yozuv = []
    for i, (im, ulush) in enumerate(qismlar or []):
        f = f"{nom}_{i}.png"
        vaqtincha = papka / f".{f}.{belgi}.tmp"
        im.save(vaqtincha, format="PNG", optimize=True)
        vaqtincha.replace(papka / f)
        yozuv.append([f, im.width, im.height, ulush])
    vaqtincha = papka / f".{nom}.json.{belgi}.tmp"
    vaqtincha.write_text(json.dumps({"v": VERSIYA, "mtime": mt, "qismlar": yozuv}))
    vaqtincha.replace(manifest)
    if not yozuv:
        return None
    return [(papka / f, w, h, u) for f, w, h, u in yozuv]
