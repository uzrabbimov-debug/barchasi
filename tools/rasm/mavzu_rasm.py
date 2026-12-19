# -*- coding: utf-8 -*-
"""Tarix darsining kalit voqeasi uchun illyustratsiya yasaydi.

NEGA ALOHIDA PAPKA. `tools/qbank/gates.py` dagi `no_external_api`
darvozasi `tools/qbank/` va `migrations/` papkalarida `openai` importini
MAN QILADI — foydalanuvchining 2026-07-26 dagi talabi: savol bankasi
hech qanday API'ga ulanmaydi. Bu modul savol bankasiga tegmaydi, u
o'quv illyustratsiyasi yasaydi, shuning uchun `tools/rasm/` da turadi
va darvoza skanidan tashqarida qoladi. Bank pipeline'i API'siz qolaveradi.

QARORLAR (foydalanuvchi, 2026-08-27):
  * Uslub — realistik rassomlik (klassik tabloga o'xshash)
  * Rasm ichida MATN: faqat sanalar va raqamlar
  * Bo'linish — dars ichidagi KALIT VOQEA (bir darsdan 2-4 rasm)
  * Har «davom et» da BITTA yangi rasm

NEGA O'ZBEKCHA MATN RASM USTIGA QO'YILADI. Rasm modeli o'zbek lotin
yozuvini ishonchli chiqara olmaydi: `o'`/`g'` harflari va uzun so'zlar
buziladi, natijani faqat odam ko'zi payqaydi. Sana va raqam esa
ishonchli chiqadi (foydalanuvchi shuni tanladi). Shuning uchun
sarlavha va izoh Pillow bilan qo'shiladi — bepul, xatosiz, qayta
generatsiya talab qilmaydi.

    python tools/rasm/mavzu_rasm.py --holat
    python tools/rasm/mavzu_rasm.py --keyingi          # matnni ko'rsatadi
    python tools/rasm/mavzu_rasm.py --yasa promt.json
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

HOLAT = ILDIZ / "data" / "rasm_holat.json"
CHIQISH = ILDIZ / "data" / "mavzu_rasmlari"
MUNDARIJA = ILDIZ / "data" / "tarix_mundarija.json"

MODEL = "gpt-image-1"
OLCHAM = "1024x1024"
SIFAT = "medium"          # realistik uslub uchun eng mos narx/sifat nuqtasi

# Har promtga qo'shiladigan uslub qatori. Bir joyda turadi — uslub
# o'zgarsa hamma rasm bir xil o'zgaradi, promtlarni qayta yozish shart emas.
USLUBLAR = {
    # O'tmish sahnasi — zamonaviy buyum BO'LMASLIGI shart.
    "tarixiy": (
        "Classical oil painting style, museum quality historical tableau. "
        "Warm natural light, single clear focal point, uncluttered composition. "
        "Historically accurate clothing, architecture and objects. "
        "No modern objects, no anachronisms: show only what existed in the "
        "stated period. No lettering or words anywhere in the image"),
    # BUGUNGI ish sahnasi — arxeolog qazishmada, antropolog laboratoriyada.
    # Bunday darsda `no modern objects` cheklovi ZIDDIYAT tug'diradi:
    # sahnaning O'ZI zamonaviy (2026-08-27 da 1-qism mavzuda chiqdi).
    "zamonaviy": (
        "Realistic painterly illustration, documentary feel, museum quality. "
        "Natural daylight, single clear focal point, uncluttered composition. "
        "Present-day scientists at work with their real tools. "
        "No lettering or words anywhere in the image"),
}
USLUB = USLUBLAR["tarixiy"]


def _holat() -> dict:
    if HOLAT.exists():
        return json.loads(HOLAT.read_text(encoding="utf-8"))
    return {"kitob": "7-sinf Jahon tarixi - 2022.pdf", "dars": 1,
            "voqea": 1, "yasalgan": []}


def _saqla(h: dict) -> None:
    HOLAT.parent.mkdir(parents=True, exist_ok=True)
    HOLAT.write_text(json.dumps(h, ensure_ascii=False, indent=1),
                     encoding="utf-8")


def _mijoz():
    """OpenAI mijozi. Kalit `.env` dagi `AI_API_KEY` dan olinadi."""
    from openai import OpenAI                      # noqa: PLC0415
    kalit = os.environ.get("AI_API_KEY") or os.environ.get("OPENAI_API_KEY")
    if not kalit:
        # `.env` ni o'zimiz o'qiymiz — bot `pydantic-settings` ishlatadi,
        # bu vosita esa botdan mustaqil bo'lishi kerak.
        env = ILDIZ / ".env"
        if env.exists():
            for qator in env.read_text(encoding="utf-8").splitlines():
                if qator.startswith("AI_API_KEY="):
                    kalit = qator.split("=", 1)[1].strip().strip('"\'')
                    break
    if not kalit:
        raise SystemExit("AI_API_KEY topilmadi (.env)")
    return OpenAI(api_key=kalit)


def _shrift(olcham: int) -> ImageFont.FreeTypeFont:
    """O'zbekcha matn uchun shrift. Windowsda Arial har doim bor."""
    for nom in ("arialbd.ttf", "arial.ttf", "segoeuib.ttf"):
        yol = Path("C:/Windows/Fonts") / nom
        if yol.exists():
            return ImageFont.truetype(str(yol), olcham)
    return ImageFont.load_default()


def matn_qosh(rasm: Image.Image, sarlavha: str, izoh: str) -> Image.Image:
    """Rasm ostiga o'zbekcha sarlavha va izoh qo'shadi.

    Matn rasm USTIGA emas, pastiga qo'shilgan lentaga yoziladi:
    sahnaning o'zi to'sib qo'yilmaydi va matn har doim o'qiladi.
    """
    kenglik = rasm.width
    s_shrift = _shrift(int(kenglik * 0.052))
    i_shrift = _shrift(int(kenglik * 0.032))

    s_qatorlar = textwrap.wrap(sarlavha, width=34) or [""]
    i_qatorlar = textwrap.wrap(izoh, width=58) if izoh else []

    chiziq_s = int(kenglik * 0.062)
    chiziq_i = int(kenglik * 0.042)
    lenta = int(kenglik * 0.045) * 2 + len(s_qatorlar) * chiziq_s \
        + len(i_qatorlar) * chiziq_i

    tuval = Image.new("RGB", (kenglik, rasm.height + lenta), (24, 22, 20))
    tuval.paste(rasm, (0, 0))
    chiz = ImageDraw.Draw(tuval)

    y = rasm.height + int(kenglik * 0.038)
    for q in s_qatorlar:
        w = chiz.textlength(q, font=s_shrift)
        chiz.text(((kenglik - w) / 2, y), q, font=s_shrift,
                  fill=(245, 232, 205))
        y += chiziq_s
    for q in i_qatorlar:
        w = chiz.textlength(q, font=i_shrift)
        chiz.text(((kenglik - w) / 2, y), q, font=i_shrift,
                  fill=(186, 176, 160))
        y += chiziq_i
    return tuval


XOM_PAPKA = CHIQISH / "xom"


def toliq_promt(promt: str, uslub: str = "tarixiy") -> str:
    """Modelga YUBORILADIGAN to'liq matn — uslub cheklovlari bilan.

    Darvoza aynan shuni tekshiradi: cheklovlar promtning o'zida emas,
    `USLUB` da turadi va faqat qisqa promtni tekshirish «cheklov yo'q»
    degan yolg'on signal berardi.
    """
    return "%s. %s" % (promt.rstrip(". "), USLUBLAR[uslub])


def yasa(promt: str, sarlavha: str, izoh: str, fayl_nomi: str,
         sifat: str = SIFAT, uslub: str = "tarixiy") -> Path:
    """XOM sahna rasmini yasaydi va `xom/` ga saqlaydi.

    Sarlavha BU YERDA qo'shilmaydi: darvoza sahnaning o'zini tekshirishi
    kerak. Sarlavha `tasdiqla()` da, tekshiruvdan keyin qo'shiladi.
    """
    mijoz = _mijoz()
    toliq = toliq_promt(promt, uslub)
    javob = mijoz.images.generate(model=MODEL, prompt=toliq, size=OLCHAM,
                                  quality=sifat, n=1)
    XOM_PAPKA.mkdir(parents=True, exist_ok=True)
    yol = XOM_PAPKA / (fayl_nomi + ".png")
    yol.write_bytes(base64.b64decode(javob.data[0].b64_json))

    # To'liq promt va sarlavha daftarga yoziladi — darvoza va keyingi
    # tasdiqlash ular bilan ishlaydi.
    daftar = ILDIZ / "data" / "rasm_daftar.json"
    d = json.loads(daftar.read_text(encoding="utf-8")) if daftar.exists() else {}
    d[yol.name] = {"holat": "kutmoqda", "sifat": sifat,
                   "promt": toliq, "sarlavha": sarlavha, "izoh": izoh}
    daftar.write_text(json.dumps(d, ensure_ascii=False, indent=1),
                      encoding="utf-8")
    return yol


def bosmaga_moslash(fayl_nomi: str) -> tuple[float, float]:
    """Yorug'lik va kontrastni bosma chegarasiga keltiradi.

    G'or, tungi va muzlik sahnalari tabiatan qorong'i chiqadi va
    `yoruglik` darvozasidan o'tmaydi (2026-08-28: Teshiktosh 32/22,
    g'or rasmlari 27). Darvoza haq — bunday rasm bosmada loyqa bo'ladi.
    Chegarani pasaytirish o'rniga rasm O'ZI tuzatiladi: avval yorug'lik,
    keyin kontrast, har biri kerak bo'lgan darajada.
    """
    import numpy as np                                # noqa: PLC0415
    yol = XOM_PAPKA / (fayl_nomi + ".png")
    rasm = Image.open(yol).convert("RGB")

    def olcha(r):
        a = np.asarray(r.convert("L"), dtype=np.float32)
        return float(a.mean()), float(a.std())

    o, k = olcha(rasm)
    if o < 46:                       # 40 chegara + zaxira
        rasm = ImageEnhance.Brightness(rasm).enhance(min(46.0 / max(o, 1), 2.0))
        o, k = olcha(rasm)
    if k < 30:                       # 28 chegara + zaxira
        rasm = ImageEnhance.Contrast(rasm).enhance(min(30.0 / max(k, 1), 1.8))
        o, k = olcha(rasm)
    rasm.save(yol, "PNG")
    return o, k


def kontrast_kuchaytir(fayl_nomi: str, kuch: float = 1.15) -> float:
    """Xom rasmning kontrastini biroz oshiradi va yangi qiymatni qaytaradi.

    Klassik rassomlik uslubi ataylab yumshoq ohangda chiqadi va ba'zan
    `yoruglik` darvozasining kontrast chegarasidan (28) sal pastda
    qoladi. Chegarani pasaytirish noto'g'ri bo'lardi — u bosma sifatini
    qo'riqlaydi. To'g'ri yechim: rasmning O'ZINI tuzatish (2026-08-28).
    """
    import numpy as np                                # noqa: PLC0415
    yol = XOM_PAPKA / (fayl_nomi + ".png")
    rasm = Image.open(yol).convert("RGB")
    rasm = ImageEnhance.Contrast(rasm).enhance(kuch)
    rasm.save(yol, "PNG")
    return float(np.asarray(rasm.convert("L"), dtype=np.float32).std())


def tasdiqla(fayl_nomi: str) -> Path:
    """Tekshiruvdan o'tgan xom rasmga sarlavha qo'shib tayyor qiladi."""
    daftar = ILDIZ / "data" / "rasm_daftar.json"
    d = json.loads(daftar.read_text(encoding="utf-8"))
    yozuv = d[fayl_nomi + ".png"]
    rasm = Image.open(XOM_PAPKA / (fayl_nomi + ".png")).convert("RGB")
    tayyor = matn_qosh(rasm, yozuv["sarlavha"], yozuv.get("izoh", ""))
    yol = CHIQISH / (fayl_nomi + ".jpg")
    tayyor.save(yol, "JPEG", quality=92, optimize=True)
    return yol


def cmd_holat() -> None:
    h = _holat()
    print("Kitob : %s" % h["kitob"])
    print("Dars  : %d,  voqea: %d" % (h["dars"], h["voqea"]))
    print("Yasalgan rasm: %d" % len(h.get("yasalgan", [])))
    for x in h.get("yasalgan", [])[-6:]:
        print("   %s" % x)


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--holat", action="store_true")
    p.add_argument("--yasa", help="promt JSON fayli")
    p.add_argument("--sifat", default=SIFAT, choices=("low", "medium", "high"))
    a = p.parse_args(argv)

    if a.yasa:
        d = json.loads(Path(a.yasa).read_text(encoding="utf-8"))
        yol = yasa(d["promt"], d["sarlavha"], d.get("izoh", ""),
                   d["fayl"], a.sifat, d.get("uslub", "tarixiy"))
        print("XOM rasm:", yol)
        print("Endi darvozadan o'tkazing:")
        print("  python tools/rasm/rasm_darvoza.py %s" % yol.name)
        h = _holat()
        h.setdefault("yasalgan", []).append(d["fayl"])
        h["kitob"] = d.get("kitob", h["kitob"])
        h["dars"] = d.get("dars", h["dars"])
        h["voqea"] = d.get("voqea", h["voqea"]) + 1
        _saqla(h)
        print("Yasaldi:", yol)
        return 0

    cmd_holat()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
