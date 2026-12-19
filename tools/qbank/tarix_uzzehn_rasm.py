# -*- coding: utf-8 -*-
"""Pilot savollari uchun rasm: PDF'dan to'liq obyekt + UZZEHN ramkasi.

KESISH. Rasm PDF'dagi rasm obyektining TO'LIQ chegarasi (`get_image_info`
bbox) bo'yicha, obyektning o'z piksel zichligida render qilinadi — ya'ni
xarita yozuvlari va strelkalar asl sifatda qoladi, sun'iy «yaxshilash» yo'q.
Rasm ostidagi qo'llanma izohi (manba nomi yozilgan) ATAYLAB olinmaydi:
u talabaga ko'rinmasligi kerak, matni esa metadata'da saqlanadi.

VECTOR_REDRAW faqat xronologiya uchun: sanalar va nomlar manba betidan
aynan ko'chiriladi, savol uchun bitta katak «?» bilan yashiriladi.

BREND. Tepada to'q ko'k (#0B1F3A) chiziq — «UZZEHN · TARIX» va sinf/mavzu,
pastda och kulrang — uzzehn.uz va @uzzehn_bot. Gradient va 3D yo'q, oltin
rang faqat bitta ingichka urg'u. Savol matni va variantlar rasmga
QOTIRILMAYDI — ular bot/Mini App'da alohida matn bo'lib chiqadi.
"""
from __future__ import annotations

import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from tarix_uzzehn_pilot import ILDIZ, mavzu_kodi

NAVY, INDIGO, GOLD = (11, 31, 58), (42, 46, 122), (201, 162, 39)
OQ, KULRANG, MATN_KUL = (255, 255, 255), (242, 244, 247), (110, 118, 132)
ENG_KATTA = 1080
CHEGARA_KB = {"SOURCE_MAP": 700, "SOURCE_TABLE": 700, "SOURCE_TIMELINE": 700, "VECTOR_REDRAW": 700}


def _shrift(qalin: bool, o: int):
    for nom in (("segoeuib.ttf", "arialbd.ttf") if qalin else ("segoeui.ttf", "arial.ttf")):
        yol = Path("C:/Windows/Fonts") / nom
        if yol.exists():
            return ImageFont.truetype(str(yol), o)
    return ImageFont.truetype("DejaVuSans-Bold.ttf" if qalin else "DejaVuSans.ttf", o)


def pdf_kesma(pdf: str, bet: int, img: int, kes=None, belgi=None, izoh=None) -> tuple[Image.Image, dict]:
    """PDF ichidagi rastrning O'ZI (xref), sahifa klipi emas.

    Sahifa klipi rasm ustiga tushgan qo'llanma izohini ham olib kelardi
    (xarita pastidagi kulrang bo'laklar). Ichki rastr esa aynan darslikdan
    olingan obyekt — native pikselda, ustki matnsiz.

    kes   — [tepa, o'ng, past, chap] ulushlarda: rastr ichiga skanerda tushib
            qolgan begona matn qatori yoki manbada chala kesilgan yozuv.
    belgi — ESKI inpaint yo'li, endi xato beradi (pastdagi izohga qarang).
    """
    import fitz                                                 # noqa: PLC0415
    d = fitz.open(str(ILDIZ / pdf))
    pg = d[bet - 1]
    rasmlar = [i for i in pg.get_image_info(xrefs=True) if fitz.Rect(i["bbox"]).width > 60]
    info = rasmlar[img]
    r = fitz.Rect(info["bbox"])
    px = fitz.Pixmap(d, info["xref"])
    if px.n - px.alpha >= 4:
        px = fitz.Pixmap(fitz.csRGB, px)
    if px.alpha:
        rgba = Image.frombytes("RGBA", (px.width, px.height), px.samples)
        rasm = Image.new("RGB", rgba.size, OQ)
        rasm.paste(rgba, mask=rgba.split()[3])
    else:
        rasm = Image.frombytes("RGB", (px.width, px.height), px.samples)
    olingan = []
    if belgi:
        # 14.09.2026 dan TAQIQ: inpaint tarixiy foto ustida iz qoldirardi (4 ta
        # rasmda ko'rindi) — bu manba mazmunini sun'iy qayta chizish. Bet belgisi
        # obyektdan tashqarida bo'lsa `kes` bilan qirqiladi, aks holda savol
        # NO_IMAGE ga o'tadi.
        raise ValueError(f"{pdf} {bet}-bet: `belgi` (inpaint) taqiqlangan — kes yoki no_image ishlating")
    if kes:
        w, h = rasm.size
        rasm = rasm.crop((round(kes[3] * w), round(kes[0] * h), round(w - kes[1] * w), round(h - kes[2] * h)))
        olingan.append(f"chet qirqildi {kes}")
    if izoh:
        olingan.append(izoh)
    return rasm, {"source_region": [round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1)],
                  "native_px": [info["width"], info["height"]], "extraction": f"embedded_raster_xref_{info['xref']}",
                  "overlay_removed": "; ".join(olingan) or None, "inpaint": False}


def xronologiya(qatorlar: list[tuple[str, str]], sarlavha: str) -> Image.Image:
    """Sana va voqea USTMA-UST (ikki qator), tor kenglikda.

    Avval sana va voqea yonma-yon, 1008 px kenglikda chizilardi. Mini App
    kartasida rasm ~330 px ga kichrayadi va matn ~10 px bo'lib qolardi —
    telefonda o'qilmaydi. Tor (≈640 px) kanvasda xuddi shu shrift ~15 px.
    """
    qator_h = 96
    f_sana, f_voqea, f_sarl = _shrift(True, 30), _shrift(False, 28), _shrift(True, 28)
    olchov = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    x_chiziq, x_matn = 40, 76
    eng_uzun = max(max(olchov.textlength(s, font=f_sana), olchov.textlength(v, font=f_voqea)) for s, v in qatorlar)
    en = int(max(600, x_matn + eng_uzun + 32, olchov.textlength(sarlavha.upper(), font=f_sarl) + 64))
    y0 = 96
    h = y0 + qator_h * len(qatorlar) + 8
    im = Image.new("RGB", (en, h), OQ)
    dr = ImageDraw.Draw(im)
    dr.text((32, 30), sarlavha.upper(), font=f_sarl, fill=NAVY)
    dr.line([(x_chiziq, y0 + 18), (x_chiziq, y0 + qator_h * (len(qatorlar) - 1) + 18)], fill=INDIGO, width=4)
    for i, (sana, voqea) in enumerate(qatorlar):
        y = y0 + i * qator_h
        yashirin = "?" in (sana, voqea)
        dr.ellipse([(x_chiziq - 11, y + 7), (x_chiziq + 11, y + 29)], fill=GOLD if yashirin else INDIGO)
        for matn, f, yy, rang in ((sana, f_sana, y, NAVY), (voqea, f_voqea, y + 40, (30, 36, 48))):
            if matn == "?":
                dr.rounded_rectangle([(x_matn, yy - 2), (x_matn + 200, yy + 40)], radius=9, outline=GOLD, width=4)
                dr.text((x_matn + 90, yy - 2), "?", font=_shrift(True, 34), fill=GOLD)
            else:
                dr.text((x_matn, yy), matn, font=f, fill=rang)
    return im


def brend(mazmun: Image.Image, yorliq: str) -> Image.Image:
    # Mayda manba rasmi (gerb 217 px) telefonda juda kichik ko'rinadi — 2 martagacha
    # kattalashtiramiz; undan ortig'i loyqa beradi.
    if mazmun.width < 560:
        k = min(2.0, 560 / mazmun.width)
        mazmun = mazmun.resize((round(mazmun.width * k), round(mazmun.height * k)), Image.LANCZOS)
    ichki = ENG_KATTA - 48
    if mazmun.width > ichki:
        k = ichki / mazmun.width
        mazmun = mazmun.resize((ichki, round(mazmun.height * k)), Image.LANCZOS)
    en = max(640, mazmun.width + 48)
    tepa, past = 76, 58
    h = tepa + 24 + mazmun.height + 24 + past
    im = Image.new("RGB", (en, h), OQ)
    dr = ImageDraw.Draw(im)
    dr.rectangle([(0, 0), (en, tepa)], fill=NAVY)
    dr.text((24, 20), "UZZEHN · TARIX", font=_shrift(True, 28), fill=OQ)
    dr.rectangle([(24, 58), (64, 61)], fill=GOLD)
    f = _shrift(True, 22)
    dr.text((en - 24 - dr.textlength(yorliq, font=f), 26), yorliq, font=f, fill=(205, 212, 226))
    im.paste(mazmun, ((en - mazmun.width) // 2, tepa + 24))
    dr.rectangle([(0, h - past), (en, h)], fill=KULRANG)
    f2 = _shrift(False, 22)
    dr.text((24, h - past + 16), "uzzehn.uz", font=f2, fill=NAVY)
    dr.text((en - 24 - dr.textlength("@uzzehn_bot", font=f2), h - past + 16), "@uzzehn_bot", font=f2, fill=INDIGO)
    return im


def webp(im: Image.Image, chegara_kb: int) -> bytes:
    for q in (86, 80, 74, 68, 60, 52):
        b = io.BytesIO()
        im.save(b, "WEBP", quality=q, method=6)
        if b.tell() <= chegara_kb * 1024:
            return b.getvalue()
    return b.getvalue()


def rasmlar(items: list[dict], chiq: Path, qa_papka: Path | None = None) -> list[dict]:
    """Har savol o'z mavzusi (`it["m"]`) bo'yicha; natija `<chiq>/assets/...` va `<chiq>/rasm_natija.json`."""
    natija = []
    for it in items:
        v = it.get("visual")
        if not v:
            continue
        m = it["m"]
        if v["type"] == "VECTOR_REDRAW":
            mazmun = xronologiya(v["qatorlar"], v["sarlavha"])
            meta = {"source_region": "page_text", "native_px": None, "render_scale": None, "redraw": True, "inpaint": False,
                    "redraw_reason": f"Savol uchun bitta katak yashirildi (#{v['yashir'] + 1}); sana va nomlar "
                                     f"{v['page']}-betdagi xronologiyadan aynan ko‘chirildi"}
        else:
            mazmun, meta = pdf_kesma(m["pdf"], v["page"], v["img"], v.get("kes"), v.get("belgi"), v.get("izoh"))
            meta.update(redraw=False, redraw_reason=None)
        yakun = brend(mazmun, m["yorliq"])
        chegara = CHEGARA_KB.get(v["type"], 300)
        bayt = webp(yakun, chegara)
        nisbiy = Path("assets/history") / f"grade_{m['sinf']:02d}" / f"topic_{mavzu_kodi(m)}" / f"{it['id']}_v1.webp"
        yol = chiq / nisbiy
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_bytes(bayt)
        if qa_papka:
            qa_papka.mkdir(parents=True, exist_ok=True)
            yakun.save(qa_papka / f"{it['id']}.png")
        natija.append({"id": it["id"], "asset_path": str(yol.relative_to(ILDIZ)).replace("\\", "/"),
                       "asset_type": v["type"], "source_pdf": m["pdf"], "source_page": v["page"],
                       "px": list(yakun.size), "bytes": len(bayt), "limit_kb": chegara, **meta})
    (chiq / "rasm_natija.json").write_text(json.dumps(natija, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in natija:
        print(r["id"], r["asset_type"], r["px"], f"{r['bytes'] // 1024} KB", r.get("native_px"))
    return natija
