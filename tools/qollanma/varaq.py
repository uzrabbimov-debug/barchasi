# -*- coding: utf-8 -*-
"""Tarix mavzusi uchun QO'LLANMA VARAQASI yasaydi (HTML -> PNG/PDF).

NEGA RASM MODELI EMAS. Foydalanuvchi namunasi (Rufat Karimov qo'llanmasi,
2026-08-27) rasm emas — u A4 o'quv varaqasi: varaqning ~80 foizi
o'zbekcha matn, jadval, ta'rif qutisi va strelka. Rasm modeli buni
qila olmaydi: u o'zbek lotin yozuvini buzadi va jadval chegarasini
aniq chizmaydi. HTML/CSS esa matnni toza, jadvalni aniq beradi va
NARXI NOL.

SURATLAR avval darslikdan olinadi (`rasm_ajrat.py`), mos rasm
bo'lmagandagina AI bilan yasaladi (`tools/rasm/mavzu_rasm.py`).

BLOK TURLARI — namunadagi takrorlanuvchi 6 shakl:

    sarlavha   mavzu nomi
    tarif      yorliq -> strelka -> ta'rif qutisi
    rasmlar    ustida sarlavhali surat qatori
    jadval2    ikki ustunli rangli sarlavhali jadval (manbalar)
    bosqich    chap matn / o'ng rasm qatorlari
    taqqos     ikki ustunli taqqoslash, pastida rasmlar

    python tools/qollanma/varaq.py data/qollanma/1-mavzu.json
    python tools/qollanma/varaq.py data/qollanma/1-mavzu.json --pdf
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image

ILDIZ = Path(__file__).resolve().parents[2]
RASMLAR = ILDIZ / "data" / "qollanma_rasmlari"
# Tasdiqlangan AI illyustratsiyalari boshqa papkada turadi. Ular
# `rasm_darvoza.py` dan o'tgan bo'lishi shart — tasdiqlanmagani
# `xom/` da qoladi va bu yerga yetib kelmaydi.
AI_RASMLAR = ILDIZ / "data" / "mavzu_rasmlari"
CHIQISH = ILDIZ / "data" / "qollanma_varaqlari"

# ── brend suv belgisi ───────────────────────────────────────────
#
# Varaqlar PDF bo'lib tarqaladi va ularda hech qanday brend yo'q edi
# — manba ko'rinmasdi (foydalanuvchi talabi, 2026-09-04). Savol
# kartalarida bu masala allaqachon hal qilingan
# (`bot/services/kontent/latex_render._suv_belgisi`) va shu yerda AYNAN O'SHA
# yozuv ishlatiladi: `@uzzehn_bot`.
#
# NEGA SVG PLITKA, MARKAZDAGI BITTA YOZUV EMAS. Varaq bir necha
# betdan iborat va Chromium `position: fixed` elementni PDF da faqat
# BIRINCHI betga chizadi — qolgan betlar belgisiz qolardi. `body`
# ning takrorlanuvchi fon rasmi esa butun hujjat bo'ylab cho'ziladi
# va har betda ko'rinadi.
#
# NEGA JUDA OCH. Suv belgisi o'qishga xalaqit bermasligi kerak;
# `fill-opacity` 0.09 da yozuv sezilib turadi, lekin matn ustidan
# o'qishni qiyinlashtirmaydi. Rang — sarlavhalar bilan bir xil
# brend ko'ki (#1F4E79).
SUV_BELGI_MATNI = "@uzzehn_bot"
SUV_BELGI_RANGI = "%231F4E79"      # CSS ichida `#` -> `%23`
SUV_BELGI_SHAFFOFLIGI = "0.09"

SUV_BELGI = (
    "url(\"data:image/svg+xml;charset=utf-8,"
    "<svg xmlns='http://www.w3.org/2000/svg' width='320' height='210'>"
    "<text x='160' y='105' text-anchor='middle'"
    " font-family='Times New Roman, serif' font-size='23' font-weight='bold'"
    " fill='" + SUV_BELGI_RANGI + "' fill-opacity='" + SUV_BELGI_SHAFFOFLIGI + "'"
    " transform='rotate(-28 160 105)'>" + SUV_BELGI_MATNI + "</text>"
    "</svg>\")")

CSS = """
* { box-sizing: border-box; }
body {
  /* DIQQAT: `background` qisqartmasi bu ikki qatordan KEYIN yozilsa,
     u fon rasmini o'chirib yuboradi (2026-09-04 da aynan shu xato
     bo'lgan: suv belgisi PDF da umuman ko'rinmadi). Shu sababli
     pastda faqat `background-color` ishlatiladi. */
  background-color: #fff;
  background-image: %s;
  background-repeat: repeat;
""" % SUV_BELGI + """
  /* Pastki bo'shliq endi PDF chekkasidan keladi (BET_ALTI). */
  margin: 0; padding: 14mm 12mm 3mm 12mm;
  font-family: "Times New Roman", Georgia, serif;
  font-size: 13.2pt; line-height: 1.32; color: #111;
  width: 210mm;
}
h1.mavzu {
  text-align: center; font-size: 16pt; margin: 0 0 10px;
  font-weight: 700;
}
h2.bolim {
  text-align: center; color: #1F4E79; font-size: 13.5pt;
  letter-spacing: .3px; margin: 16px 0 7px; font-weight: 700;
}
p.kirish { margin: 0 0 10px; text-align: center; font-weight: 700; }

/* ── yorliq -> ta'rif ─────────────────────────────── */
table.tarif { width: 100%; border-collapse: separate; border-spacing: 0 7px; }
table.tarif td.yorliq { width: 30%; vertical-align: middle; }
table.tarif td.strelka { width: 5%; text-align: center; vertical-align: middle;
  color: #4BA6C8; font-size: 20pt; line-height: 1; }
.quti {
  border: 1.4px solid #111; border-radius: 9px;
  padding: 7px 10px; text-align: center; font-weight: 700;
}
.tarifquti { border: 1.4px solid #111; padding: 7px 11px; text-align: justify; }
.tarifquti.qizil { border-color: #C0392B; text-align: center; }
.tarifquti b { font-style: italic; }

/* ── surat qatori ─────────────────────────────────── */
table.rasmlar { width: 100%; border-collapse: collapse; }
table.rasmlar th { font-size: 13pt; padding-bottom: 4px; font-weight: 700; }
table.rasmlar td { padding: 0 2px; vertical-align: top; }
table.rasmlar img { width: 100%; height: 150px; object-fit: cover; display: block; }

/* ── jadvallar ────────────────────────────────────── */
table.jadval { width: 100%; border-collapse: collapse; }
table.jadval td, table.jadval th { border: 1px solid #333; padding: 5px 7px;
  vertical-align: middle; }
table.jadval th { font-weight: 700; text-align: center; }
th.yashil { background: #DCE9D5; }
th.kok    { background: #CFE4F2; }
th small  { display: block; font-size: 10.5pt; font-style: italic;
            font-weight: 700; }
/* 15% qat'iy kenglik uzun matnni ustunga tiqishtirib, har so'zni
   alohida qatorga tushirardi. Endi mazmunga qarab kengayadi. */
td.nom { text-align: center; font-weight: 700; min-width: 90px; }
td.izoh { text-align: center; font-style: italic; font-weight: 700;
          font-size: 11.5pt; }
td.rasmkatak { width: 20%; text-align: center; padding: 3px; }
td.rasmkatak img { max-width: 100%; max-height: 95px; }

/* ── taqqoslash ───────────────────────────────────── */
th.pushti { background: #F2DCDC; }
td.taqqos { text-align: center; }

.asosiy { margin: 6px 0 12px; text-align: center; }
/* `cover` rasmni KESADI — birinchi urinishda dehqonning boshi
   kesilib qolgan edi. `contain` butun sahnani saqlaydi. */
/* 400px da bitta surat betning yarmini egallab, mazmunni keyingi
   betga surib yuborardi va oxirgi bet deyarli bo'sh chiqardi
   (2026-09-04). 330px sahna tanilishi uchun yetarli. */
.asosiy img { max-width: 100%; max-height: 330px; object-fit: contain;
  border: 1px solid #555; }
.asosiy_izoh { font-size: 11pt; font-style: italic; color: #444;
  margin-top: 4px; }
p.nazariya { margin: 0 0 8px; text-align: justify; }
p.nazariya b { color: #1F4E79; }
/* BET CHEGARASI. PDF da jadval bet o'rtasida bo'linib, oxirgi qatori
   keyingi betga yolg'iz o'tib qolardi (2026-08-27: 3-bet deyarli
   bo'sh chiqdi). Blok butunligicha ko'chiriladi. */
table.jadval, table.tarif, table.rasmlar, .asosiy {
  page-break-inside: avoid; break-inside: avoid;
}
table.jadval tr, table.tarif tr { page-break-inside: avoid;
  break-inside: avoid; }
h2.bolim { page-break-after: avoid; break-after: avoid; }
.izohli { font-style: italic; }
.footer { text-align: center; margin-top: 14px; color: #333; }
.footer span { border-left: 1px solid #555; border-right: 1px solid #555;
  padding: 0 9px; }
"""


def _b64(nom: str) -> str:
    """Rasmni HTML ichiga joylaydi — tashqi fayl bog'lanishi kerak emas."""
    yol = RASMLAR / nom
    if not yol.exists():
        yol = AI_RASMLAR / nom
    if not yol.exists():
        return ""
    return _kichraytir(yol)


# PDF ga joylashdan oldin rasm SHU kenglikka kichraytiriladi.
# 1024 px li PNG lar to'liq holda joylansa varaq 13,5 MB bo'lib ketdi
# va yuborishda vaqt tugadi (2026-08-28). A4 da rasm ~90 mm keladi,
# 900 px 250 dpi beradi — bosma uchun yetarli.
JOYLASH_KENGLIGI = 900


def _kichraytir(yol: Path) -> str:
    """Rasmni kichraytirib JPEG data-URI qaytaradi."""
    rasm = Image.open(yol).convert("RGB")
    if rasm.width > JOYLASH_KENGLIGI:
        nisbat = JOYLASH_KENGLIGI / rasm.width
        rasm = rasm.resize((JOYLASH_KENGLIGI, int(rasm.height * nisbat)),
                           Image.LANCZOS)
    xotira = BytesIO()
    rasm.save(xotira, "JPEG", quality=86, optimize=True)
    return "data:image/jpeg;base64,%s" % base64.b64encode(
        xotira.getvalue()).decode()


def _b64_xom(nom: str) -> str:
    """Sarlavhasiz xom sahna. Topilmasa sarlavhaliga qaytadi."""
    xom = AI_RASMLAR / "xom" / (Path(nom).stem + ".png")
    if xom.exists():
        return _kichraytir(xom)
    return _b64(nom)


def _q(s) -> str:
    return html.escape(str(s or ""))


def _blok(b: dict) -> str:
    t = b["tur"]
    if t == "kirish":
        return '<p class="kirish">%s</p>' % _q(b["matn"])
    if t == "bolim":
        return '<h2 class="bolim">%s</h2>' % _q(b["matn"])

    if t == "tarif":
        qatorlar = []
        for x in b["qatorlar"]:
            qizil = " qizil" if b.get("uslub") == "qizil" else ""
            qatorlar.append(
                '<tr><td class="yorliq"><div class="quti">%s</div></td>'
                '<td class="strelka">&#10230;</td>'
                '<td><div class="tarifquti%s">%s</div></td></tr>'
                % (_q(x["yorliq"]), qizil, x["matn"]))
        return '<table class="tarif">%s</table>' % "".join(qatorlar)

    if t == "asosiy_rasm":
        # Mavzuning VIZUAL LANGARI — varaq boshida turadi va o'quvchi
        # matnni o'qishdan oldin sahnani ko'radi.
        #
        # XOM sahna ishlatiladi, sarlavhalangan `.jpg` emas: unda
        # o'zbekcha sarlavha lentasi ALLAQACHON bor va varaqdagi izoh
        # bilan birga ikki marta takrorlanardi (2026-08-27). Sarlavhali
        # nusxa alohida tarqatish uchun qoladi.
        return ('<div class="asosiy"><img src="%s">'
                '<div class="asosiy_izoh">%s</div></div>'
                % (_b64_xom(b["fayl"]), b.get("izoh", "")))

    if t == "matn":
        return '<p class="nazariya">%s</p>' % b["matn"]

    if t == "rasmlar":
        th = "".join('<th>%s</th>' % _q(x["sarlavha"]) for x in b["qatorlar"])
        td = "".join('<td><img src="%s"></td>' % _b64(x["fayl"])
                     for x in b["qatorlar"])
        return ('<table class="rasmlar"><tr>%s</tr><tr>%s</tr></table>'
                % (th, td))

    if t == "jadval2":
        # BO'SH RASM KATAGI CHIZILMAYDI. Ilgari ustun har doim
        # chiqarilardi va rasmi yo'q qatorda varaqda oq quti bo'lib
        # turardi (2026-09-04 da foydalanuvchi shuni ko'rsatdi).
        # Endi ustun faqat o'sha tomonda hech bo'lmasa bitta rasm
        # bo'lsa qo'shiladi — matn qolgan kenglikni egallaydi.
        chap, ong = b["chap"], b["ong"]

        def _rasmli(s: dict) -> bool:
            return (not s.get("rasmsiz")
                    and any(x.get("fayl") for x in s["qatorlar"]))

        c_rasm, o_rasm = _rasmli(chap), _rasmli(ong)
        # BO'SH IZOH USTUNI HAM CHIZILMAYDI. Rasm katagi bilan aynan
        # bir xil nuqson: 22-mavzudagi «Sparta shahri» jadvalida
        # hech bir qatorda izoh yo'q edi va varaqda tor, bo'm-bo'sh
        # ustun turib qoldi (2026-09-04).
        o_izoh = any(x.get("izoh") for x in ong["qatorlar"])
        bosh = ('<tr><th class="yashil" colspan="%d">%s<small>%s</small></th>'
                '<th class="kok" colspan="%d">%s<small>%s</small></th></tr>'
                % (1 + c_rasm, _q(chap["sarlavha"]), _q(chap["izoh"]),
                   1 + o_izoh + o_rasm, _q(ong["sarlavha"]), _q(ong["izoh"])))
        qatorlar = []
        for i in range(max(len(chap["qatorlar"]), len(ong["qatorlar"]))):
            c = chap["qatorlar"][i] if i < len(chap["qatorlar"]) else {}
            o = ong["qatorlar"][i] if i < len(ong["qatorlar"]) else {}
            katak = ['<td class="nom">%s</td>' % _q(c.get("nom"))]
            if c_rasm:
                katak.append('<td class="rasmkatak">%s</td>'
                             % (('<img src="%s">' % _b64_xom(c["fayl"]))
                                if c.get("fayl") else ""))
            katak.append('<td class="nom">%s</td>' % _q(o.get("nom")))
            if o_izoh:
                katak.append('<td class="izoh">%s</td>' % o.get("izoh", ""))
            if o_rasm:
                katak.append('<td class="rasmkatak">%s</td>'
                             % (('<img src="%s">' % _b64_xom(o["fayl"]))
                                if o.get("fayl") else ""))
            qatorlar.append("<tr>%s</tr>" % "".join(katak))
        return '<table class="jadval">%s%s</table>' % (bosh, "".join(qatorlar))

    if t == "bosqich":
        # Rasmi yo'q qatorda matn IKKALA ustunni egallaydi — aks holda
        # o'ng tomonda bo'sh oq quti qolardi. Matnning o'zi hech qachon
        # qisqartirilmaydi, faqat kengayadi.
        qatorlar = []
        for x in b["qatorlar"]:
            if x.get("fayl"):
                qatorlar.append(
                    '<tr><td style="width:56%%">%s</td>'
                    '<td class="rasmkatak" style="width:44%%">'
                    '<img src="%s" style="max-height:150px"></td></tr>'
                    % (x["matn"], _b64_xom(x["fayl"])))
            else:
                qatorlar.append('<tr><td colspan="2">%s</td></tr>' % x["matn"])
        return '<table class="jadval">%s</table>' % "".join(qatorlar)

    if t == "taqqos":
        # RASM QATORI faqat kerak bo'lganda chiziladi. Ilgari u har
        # doim ikkita katak bilan chiqarilardi va bir tomonda rasm
        # bo'lmasa varaqda BO'SH OQ QUTI qolardi (2026-09-04). Endi:
        # ikkalasi ham bo'sh bo'lsa qator umuman chizilmaydi, bittasi
        # bo'lsa u ikkala ustunni egallaydi.
        c, o = b["chap"], b["ong"]
        c_r, o_r = bool(c.get("fayl")), bool(o.get("fayl"))
        surat = '<img src="%s" style="max-height:130px">'
        if c_r and o_r:
            rasm_qatori = ('<tr><td class="rasmkatak">%s</td>'
                           '<td class="rasmkatak">%s</td></tr>'
                           % (surat % _b64_xom(c["fayl"]),
                              surat % _b64_xom(o["fayl"])))
        elif c_r or o_r:
            yagona = c["fayl"] if c_r else o["fayl"]
            rasm_qatori = ('<tr><td class="rasmkatak" colspan="2">%s</td></tr>'
                           % (surat % _b64_xom(yagona)))
        else:
            rasm_qatori = ""
        return ('<table class="jadval">'
                '<tr><th class="pushti">%s</th><th class="kok">%s</th></tr>'
                '<tr><td class="taqqos">%s</td><td class="taqqos">%s</td></tr>'
                '%s</table>'
                % (_q(c["sarlavha"]), _q(o["sarlavha"]), c["matn"], o["matn"],
                   rasm_qatori))
    raise ValueError("noma'lum blok turi: " + t)


# Bet raqami CHOP ETISH kolontitulida chiziladi, matn oqimida emas.
#
# Ilgari u oddiy `<div class="footer">` edi va ikki nuqson berardi
# (2026-09-04 da foydalanuvchi ko'rsatdi):
#
#   * mazmun betning oxiriga to'g'ri kelganda kolontitul YOLG'IZ
#     keyingi betga o'tib, butunlay BO'SH varaq hosil qilardi
#     (4-mavzuning 3-beti aynan shunday chiqqan);
#   * raqam JSON dan olinardi va har varaqda «1» bo'lib qolardi —
#     3 betlik hujjatda betlar raqamlanmagan edi.
#
# Chromium kolontituli oqimdan tashqarida chiziladi va `pageNumber`
# / `totalPages` ni o'zi hisoblaydi, ya'ni ikkala nuqson ham
# manbasidan yo'qoladi.
BET_ALTI = (
    "<div style=\"font-family:'Times New Roman',serif;font-size:9pt;"
    "color:#333;width:100%;text-align:center;padding-top:3mm;\">"
    "<span style=\"border-left:1px solid #555;border-right:1px solid #555;"
    "padding:0 9px;\">"
    "<span class=\"pageNumber\"></span> / <span class=\"totalPages\"></span>"
    "</span></div>")

BOSH_QISM = "<div></div>"   # bo'sh sarlavha — Chromium ikkalasini talab qiladi


def html_yasa(d: dict) -> str:
    bloklar = "".join(_blok(b) for b in d["bloklar"])
    return ("<!doctype html><meta charset='utf-8'><style>%s</style>"
            "<h1 class='mavzu'>%s</h1>%s"
            % (CSS, _q(d["mavzu"]), bloklar))


def render(d: dict, pdf: bool = False) -> Path:
    from playwright.sync_api import sync_playwright     # noqa: PLC0415
    CHIQISH.mkdir(parents=True, exist_ok=True)
    matn = html_yasa(d)
    nom = d["fayl"]
    with sync_playwright() as p:
        b = p.chromium.launch()
        sahifa = b.new_page(viewport={"width": 794, "height": 1123})
        sahifa.set_content(matn, wait_until="load")
        if pdf:
            yol = CHIQISH / (nom + ".pdf")
            # Pastki chekka BO'SH BO'LMASLIGI kerak — Chromium
            # kolontitulni faqat chekka ichiga chizadi va 0 da uni
            # jimgina tashlab ketadi.
            sahifa.pdf(path=str(yol), format="A4", print_background=True,
                       display_header_footer=True,
                       header_template=BOSH_QISM, footer_template=BET_ALTI,
                       margin={"top": "0", "bottom": "11mm",
                               "left": "0", "right": "0"})
        else:
            yol = CHIQISH / (nom + ".png")
            sahifa.screenshot(path=str(yol), full_page=True)
        b.close()
    return yol


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("mazmun")
    p.add_argument("--pdf", action="store_true")
    a = p.parse_args(argv)
    # `utf-8-sig` — BOM bo'lsa yeydi, bo'lmasa hech narsa qilmaydi.
    # Windows muharrirlari va PowerShell `Set-Content` BOM qo'shib
    # qo'yadi va oddiy `utf-8` da JSON o'qilmay qoladi.
    d = json.loads(Path(a.mazmun).read_text(encoding="utf-8-sig"))
    print("Yasaldi:", render(d, a.pdf))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
