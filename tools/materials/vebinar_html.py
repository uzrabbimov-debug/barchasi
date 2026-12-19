# -*- coding: utf-8 -*-
"""Vebinar slaydlari — siyoh-ko'k dizayn tizimi, bitta HTML fayl.

Har slayd alohida 1920x1080 `section`. CSS ichida, rasmlar base64 bilan
biriktiriladi — fayl mustaqil, internet kerak emas (shriftdan tashqari).

    python tools/materials/vebinar_html.py
"""
from __future__ import annotations

import base64
import mimetypes
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from vebinar_matematika import matn             # noqa: E402
from vebinar_matematika import olcha as _mat_olcha  # noqa: E402


def olcha():
    """Ma'lumot manbai — fan wrapper'i buni almashtiradi."""
    return _mat_olcha()


ILDIZ = Path(__file__).resolve().parents[2]
RENDER = ILDIZ / "brand" / "vebinar" / "render"
SERTIFIKAT = ILDIZ / "brand" / "vebinar" / "sertifikat" / "matematika"
CHIQISH = ILDIZ / "brand" / "vebinar" / "Matematika-vebinar.html"
JADVAL = ILDIZ / "brand" / "vebinar" / "SLAYD_JADVALI.md"

USTOZ = "Nodir Nasimov"
FAN = "MATEMATIKA"
ADMIN = "@nnadminnn"
NARX, NARX_ESKI, KURS_KUN = "100 000", "599 000", 55
MISOL_SONI = 20        # wrapper qayta yozadi

# ── silabus: rasmiy 45 savol mavzulari ──────────────────────────
XARITA_45 = [
    "Eng katta va eng kichik qiymat", "Kasrlar ustida amallar (davriy)",
    "Nisbatga oid matnli masala", "Foizga oid masala",
    "Murakkab ildizlar", "Sonlarni taqqoslash", "Ildizli ifodalar",
    "Arifmetik progressiya", "Geometrik progressiya",
    "O'rniga qo'yish, ifodalash", "Sonning darajasi, algebraik ifodalar",
    "Trigonometriya (sodda)", "Trigonometriya (murakkab)",
    "Ko'rsatkichli tenglama", "Logarifmik tenglama",
    "Kvadrat tenglama, Viet teoremasi", "Ratsional tenglama",
    "Irratsional tengsizlik", "Ratsional tengsizlik",
    "Funksiya (juft, toq)", "Murakkab funksiya", "Hosila",
    "Integral (boshlang'ich funksiya)", "Burchaklar",
    "Uchburchak (mediana, perimetr)", "Aylana va uchburchak",
    "Parallelogramm yuzi", "Muntazam ko'pburchak va aylanalar",
    "Stereometriya (masofa)", "Vektorlar",
    "To'plamlar nazariyasi", "Ehtimollar nazariyasi",
    "Moslashtirish: stereometriya (yuz)",
    "Moslashtirish: stereometriya (hajm)", "Moslashtirish: foiz",
    "Ochiq: tenglama (ildizlar soni)", "Ochiq: trigonometrik tenglama",
    "Ochiq: funksiya grafigi", "Ochiq: hosila grafigi",
    "Ochiq: integral (shakl yuzi)", "Ochiq: geometriya (aylana)",
    "Ochiq: geometriya (kvadrat)", "Ochiq: geometriya (koordinata)",
    "Ochiq: stereometriya (piramida)", "Ochiq: ekstremumga oid masala",
]

SERTIFIKATLAR = [
    ("isrofilov.jpg", "Isrofilov Shohrux", "A+", "77,72 ball · 100%"),
    ("nasimov.jpg", "Nasimov Sadriddinxon", "B+", "63,88 ball · 98,28%"),
    ("hikmatullayev.jpg", "Hikmatullayev Nodirbek", "B+",
     "62,48 ball · 96,12%"),
    ("eshmurodov.jpg", "Eshmurodov Diyorbek", "B+", "60,27 ball · 92,72%"),
]

KURS_TARKIBI = [
    "Jonli darslar — har kuni, yozuvi bilan",
    "20 000+ test bazasi",
    "Mavzu qo'llanmalari (PDF)",
    "Mock imtihon — real format, real vaqt",
    "Zaif mavzu tahlili",
]


# ═══════════════════════════════════════════════════════════════
#  YORDAMCHILAR
# ═══════════════════════════════════════════════════════════════
def rasm(nom: str, papka: Path = RENDER, sinf: str = "render") -> str:
    """Rasmni base64 bilan biriktiradi; fayl yo'q bo'lsa — bo'sh joy."""
    yol = papka / nom
    if not yol.exists():
        return ('<div class="joy %s"><span>%s</span></div>' % (sinf, nom))
    tur = mimetypes.guess_type(yol.name)[0] or "image/png"
    b64 = base64.b64encode(yol.read_bytes()).decode()
    return '<img class="%s" src="data:%s;base64,%s" alt="">' % (sinf, tur, b64)


def slayd(n: int, sinf: str, ich: str, *, notiq: str = "") -> str:
    return ('<section class="s %s" id="s%d">\n%s\n</section>\n'
            '<aside class="notiq"><b>%02d</b> %s</aside>\n'
            % (sinf, n, ich, n, notiq))


def pill(txt: str, sinf: str = "") -> str:
    return '<span class="pill %s">%s</span>' % (sinf, txt)


# ═══════════════════════════════════════════════════════════════
#  SLAYDLAR
# ═══════════════════════════════════════════════════════════════
def s_muqova(n):
    ich = '''  <div class="mrk">
    <div class="katta">%s</div>
    <div class="orta">MILLIY SERTIFIKAT</div>
    <div class="orta">ONLAYN VEBINAR</div>
    <div class="ustoz">%s</div>
  </div>''' % (FAN, USTOZ)
    return slayd(n, "muqova", ich, notiq=(
        "Efirni shu slayddan boshlang. Salomlashing, ismingizni ayting va "
        "darrov qoidani belgilang: «Bugun nazariya yo'q — yigirmata real "
        "savolni birga yechamiz.» Chatdan ovoz tekshiruvini so'rang."))


def s_reja(n):
    band = [
        ("%d ta real savol" % MISOL_SONI,
         "Imtihon bazasidan — birga yechamiz"),
        ("Har savol imtihonning qayerida", "Rasmiy spetsifikatsiya bo'yicha"),
        ("55 kunlik tayyorgarlik tizimi", "C dan A+ gacha bosqichma-bosqich"),
        ("Efir oxirida maxsus taklif", "Faqat oxirigacha qolganlar uchun"),
    ]
    q = []
    for i, (b, t) in enumerate(band):
        oxirgi = " oxirgi" if i == len(band) - 1 else ""
        q.append('<li class="%s"><span class="bdg">%d</span>'
                 '<div><b>%s</b><i>%s</i></div></li>' % (oxirgi.strip(),
                                                         i + 1, b, t))
    ich = '''  <h1>BUGUN</h1>
  <ol class="reja">%s</ol>''' % "".join(q)
    return slayd(n, "reja", ich, notiq=(
        "Rejani sanab o'ting, lekin vaqt aytmang. To'rtinchi bandda "
        "to'xtang va ta'kidlang: «Maxsus taklif faqat efir oxirida "
        "bo'ladi.» Bu — odamlarni oxirigacha ushlab turadigan yagona "
        "sabab. Keyin darhol birinchi savolga o'ting."))


def s_ilmoq(n, sarl, past, rasm_nomi, notiq):
    ich = '''  <div class="ikki">
    <div class="chap"><h1>%s</h1><p>%s</p></div>
    <div class="ong">%s</div>
  </div>''' % (sarl, past, rasm(rasm_nomi))
    return slayd(n, "ilmoq", ich, notiq=notiq)


def s_savol(n, m, tartib):
    var = "".join(
        '<li><span class="harf">%s</span><span class="jvb">%s</span></li>'
        % ("ABCD"[i], v) for i, v in enumerate(m["var"]))
    ich = '''  <div class="karta savol">
    <div class="tepa">%s%s</div>
    <div class="matn">%s</div>
    <ol class="var">%s</ol>
  </div>
  <div class="past">%d / %d-misol</div>''' % (
        pill("MS " + m["orin"]), pill(m["daraja"], "ikkilamchi"),
        m["sav"], var, tartib, MISOL_SONI)
    javob = re.sub("<[^>]+>", "", m["javob"]).replace("&nbsp;", " ")
    izoh = re.sub("<[^>]+>", "", m["izoh"] or "")
    return slayd(n, "test", ich, notiq=(
        "%s To'g'ri javob: %s) %s. 60 soniya bering, chatdagi javoblarni "
        "o'qing, keyin planshetda yeching."
        % (izoh, "ABCD"[m["togri"]], javob.strip())))


def s_cta(n, sarl, past, notiq):
    ich = '''  <div class="ikki">
    <div class="chap"><h1>%s</h1>
      <div class="pill katta-pill">%s</div></div>
    <div class="ong">%s</div>
  </div>''' % (sarl, past, rasm("kursor.png"))
    return slayd(n, "cta", ich, notiq=notiq)


def s_balki(n):
    bubble = [
        "«Vaqtim yo'q edi…»",
        "«O'zim mustaqil o'rganaman dedim…»",
        "«Keyingi yilga qoldiraman…»",
    ]
    q = "".join('<div class="bub b%d">%s</div>' % (i + 1, b)
                for i, b in enumerate(bubble))
    ich = '''  <h1>BALKI…</h1>
  <div class="bublar">%s%s</div>
  <div class="zarba">Vaqt ortga qaytmaydi.</div>''' % (
        q, rasm("savol-kichik.png", sinf="render kichik"))
    return slayd(n, "balki", ich, notiq=(
        "Bu slaydda sekin gapiring. Har jumlani o'qib, bir soniya pauza "
        "qiling. Odamlar o'z fikrini eshitadi — qarshilik shu yerda "
        "sinadi. Oxirgi jumlani qattiq aytmang, sokin ayting: «Vaqt "
        "ortga qaytmaydi.»"))


def s_silabus(n):
    ust = []
    for nom, a, b, kun in (("C, C+ DARAJA", 1, 15, "Birinchi 15 kun"),
                           ("B, B+ DARAJA", 16, 30, "Ikkinchi 15 kun"),
                           ("A, A+ DARAJA", 31, 45, "Oxirgi 15 kun")):
        li = "".join("<li><i>%d</i>%s</li>" % (k, XARITA_45[k - 1])
                     for k in range(a, b + 1))
        ust.append('<div class="ust"><h3>%s</h3>%s<ol>%s</ol></div>'
                   % (nom, pill(kun), li))
    ich = '''  <h1>45 SAVOL — UCH BOSQICH</h1>
  <div class="ustunlar">%s</div>
  %s''' % ("".join(ust), rasm("nishonlar.png", sinf="render nishon"))
    return slayd(n, "silabus", ich, notiq=(
        "Bu — vebinarning eng ishonchli slaydi. «Bu ro'yxatni men o'ylab "
        "topmadim — u rasmiy spetsifikatsiyadan olingan.» Har ustunni "
        "besh soniyada sanab o'ting, batafsil o'qimang. Asosiy gap: "
        "45 savolning hammasi qoplanadi."))


def s_mahsulot(n):
    li = "".join("<li>%s</li>" % x for x in KURS_TARKIBI)
    ich = '''  <div class="ikki">
    <div class="chap"><h1>KURSGA NIMA KIRADI</h1><ul class="belgi">%s</ul>
    </div>
    <div class="ong">%s</div>
  </div>''' % (li, rasm("kitob.png", sinf="render kitob"))
    return slayd(n, "mahsulot", ich, notiq=(
        "Har bandni bir jumlada ayting. Eng kuchlisi — zaif mavzu "
        "tahlili: «Bu sizning o'zingiz sezmagan bo'shliqni ko'rsatadi.» "
        "Unga ko'proq vaqt bering, qolganini tez o'ting."))


def s_isbot(n):
    q = []
    for fayl, ism, daraja, ball in SERTIFIKATLAR:
        q.append('<figure>%s<figcaption><b>%s</b>'
                 '<span class="dar">%s</span><i>%s</i></figcaption></figure>'
                 % (rasm(fayl, SERTIFIKAT, "sert"), ism, daraja, ball))
    ich = '''  <h1>SHOGIRDLARIM NATIJALARI</h1>
  <div class="sertlar">%s</div>''' % "".join(q)
    return slayd(n, "isbot", ich, notiq=(
        "Sertifikat raqamlarini ovoz chiqarib o'qing — ularni har kim "
        "tekshira oladi. «Bular o'tgan yilgi shogirdlarim. Ular sizdan "
        "aqlliroq emas — shunchaki oldinroq boshlashdi.» Ekranni uzoq "
        "ushlang."))


def s_narx(n):
    kunlik = int(round(int(NARX.replace(" ", "")) / KURS_KUN))
    ich = '''  <div class="ikki">
    <div class="chap">
      <h1>KUNIGA QANCHA?</h1>
      <div class="muz">
        <div class="hisob">%s so'm : %d kun</div>
        <div class="katta-son">%s</div>
        <div class="birlik">so'm / kuniga</div>
      </div>
      <p class="izoh">Bir piyola choy pulicha.</p>
    </div>
    <div class="ong">%s</div>
  </div>''' % (NARX, KURS_KUN, "{:,}".format(kunlik).replace(",", " "),
               rasm("choy.png", sinf="render choy"))
    return slayd(n, "narx", ich, notiq=(
        "Hisobni ekranda ovoz chiqarib bajaring — tayyor natijani "
        "ko'rsatmang. Katta raqamni kunlik chiqimga aylantirish narxni "
        "qabul qilishning eng oson yo'li. Shoshmang, pauza qiling."))


def s_qaror(n):
    ich = '''  <div class="ikki">
    <div class="chap">
      <div class="ustki">Bugungi darajani o'zgartirish uchun</div>
      <h1>BUGUN YANGI<br>QAROR KERAK</h1>
      <p>Bugun qaror qilmasangiz, bir yildan keyin ham shu joyda
         bo'lasiz. Tanlov sizniki.</p>
    </div>
    <div class="ong">%s</div>
  </div>''' % rasm("zinapoya.png")
    return slayd(n, "qaror", ich, notiq=(
        "Ovozni pasaytiring va sekin gapiring. Bu slayd bosim o'tkazish "
        "uchun emas — mas'uliyatni odamning o'ziga qaytarish uchun. "
        "Oxirgi jumladan keyin uch soniya jim turing."))


def s_oferta(n):
    ich = '''  <div class="ikki">
    <div class="chap">
      <div class="muz oferta">
        <h2>EFIR TUGAGUNCHA JOYINI BAND QILGANLAR UCHUN</h2>
        <div class="eski">%s so'm</div>
        <div class="yangi">%s <span>so'm</span></div>
      </div>
      <div class="pill katta-pill">Izohlarda «5» raqamini qoldiring!</div>
    </div>
    <div class="ong">%s</div>
  </div>''' % (NARX_ESKI, NARX, rasm("savol-katta.png"))
    return slayd(n, "oferta", ich, notiq=(
        "Chegirmani aniq ayting: «Odatdagi narx %s so'm. Bugun efirda "
        "bo'lganlar uchun %s so'm.» Keyin izohga «5» yozishni so'rang va "
        "sanab turing — bu jonli harakatni ko'rsatadi."
        % (NARX_ESKI, NARX)))


def s_tolov(n):
    qadam = ["Adminga yozing", "To'lovni amalga oshirasiz",
             "Yopiq kanalga qo'shilasiz"]
    li = "".join('<li><span class="bdg">%d</span>%s</li>' % (i + 1, q)
                 for i, q in enumerate(qadam))
    ich = '''  <div class="karta tolov">
    <h2>RO'YXATDAN O'TISH</h2>
    <ol class="qadamlar">%s</ol>
    <div class="admin">%s</div>
    <p class="izoh">To'lov ma'lumotlarini admin shaxsan yuboradi.</p>
  </div>''' % (li, ADMIN)
    return slayd(n, "tolov", ich, notiq=(
        "Admin manzilini ovoz chiqarib ikki marta o'qing va ekranni "
        "uzoq ushlang — odamlar skrinshot oladi. To'lov tafsilotlarini "
        "adminning o'zi yuboradi, siz raqam aytmaysiz."))


# ═══════════════════════════════════════════════════════════════
#  CSS
# ═══════════════════════════════════════════════════════════════
CSS = """
:root{
  --fon:#0B2447; --fon2:#10315C; --oq:#FFFFFF; --muz:#E0F2FE;
  --aks:#38BDF8; --aks2:#7DD3FC; --kumush:#CBD5E1; --qizil:#E23A2E;
  --matn:#FFFFFF; --matn2:#BFD3EA; --qora:#0F172A;
  --sar:'Montserrat',system-ui,sans-serif;
}
*{box-sizing:border-box;margin:0;padding:0}
body{background:#05101F;font-family:var(--sar);
  -webkit-font-smoothing:antialiased}
.s{position:relative;width:1920px;height:1080px;overflow:hidden;
  background:var(--fon);color:var(--matn);padding:80px 96px;
  display:flex;flex-direction:column;justify-content:center;
  margin:0 auto 28px}
h1{font-size:96px;font-weight:800;line-height:1.06;letter-spacing:-.5px}
h2{font-size:58px;font-weight:800;line-height:1.1}
h3{font-size:40px;font-weight:800;letter-spacing:.02em}
p{font-size:34px;line-height:1.35;color:var(--matn2)}
.notiq{max-width:1920px;margin:0 auto 56px;color:#7C93B4;font-size:15px;
  line-height:1.5;font-family:var(--sar);padding:0 96px}
.notiq b{color:var(--aks);margin-right:10px}

/* ── pill ── */
.pill{display:inline-block;background:var(--aks);color:#06243B;
  font-weight:700;font-size:24px;padding:10px 26px;border-radius:999px;
  letter-spacing:.02em}
.pill.ikkilamchi{background:rgba(125,211,252,.18);color:var(--aks2)}
.katta-pill{font-size:32px;padding:18px 40px;margin-top:44px}

/* ── ikki ustun ── */
.ikki{display:grid;grid-template-columns:1fr 640px;gap:72px;
  align-items:center;height:100%}
.ong{display:flex;align-items:center;justify-content:center;height:100%}
.render{max-width:100%;max-height:720px;object-fit:contain;
  filter:drop-shadow(0 30px 60px rgba(56,189,248,.22))}
.joy{width:520px;height:520px;border:2px dashed rgba(125,211,252,.35);
  border-radius:24px;display:flex;align-items:center;justify-content:center;
  color:rgba(125,211,252,.55);font-size:22px;letter-spacing:.04em}
.joy.kichik{width:360px;height:360px}

/* ── muqova ── */
.muqova{background:linear-gradient(160deg,#060E1C,#123057);
  align-items:center;text-align:center}
.muqova .katta{font-size:150px;font-weight:800;letter-spacing:-2px}
.muqova .orta{font-size:66px;font-weight:800;color:var(--aks2);
  letter-spacing:.02em;line-height:1.18}
.muqova .ustoz{margin-top:56px;font-size:34px;color:var(--matn2);
  letter-spacing:.16em;text-transform:uppercase}

/* ── reja ── */
.reja{list-style:none;margin-top:56px;display:grid;gap:26px}
.reja li{display:flex;gap:30px;align-items:center;background:rgba(255,255,255,.05);
  border:1px solid rgba(125,211,252,.16);border-radius:24px;padding:26px 34px}
.reja b{display:block;font-size:44px;font-weight:800}
.reja i{display:block;font-style:normal;font-size:26px;color:var(--matn2);
  margin-top:6px}
.reja .oxirgi b{color:var(--qizil);font-style:italic}
.bdg{flex:0 0 auto;width:64px;height:64px;border-radius:999px;
  background:var(--aks);color:#06243B;font-weight:800;font-size:30px;
  display:flex;align-items:center;justify-content:center}

/* ── test savoli ── */
.test{background:var(--fon)}
.karta{background:var(--oq);color:var(--qora);border-radius:24px;
  padding:56px 64px;box-shadow:0 34px 80px rgba(4,20,44,.55)}
.savol .tepa{display:flex;gap:14px;margin-bottom:34px}
.savol .matn{font-size:46px;line-height:1.34;font-family:Georgia,serif}
.var{list-style:none;display:grid;grid-template-columns:1fr 1fr;
  gap:22px 40px;margin-top:46px}
.var li{display:flex;align-items:center;gap:22px;font-size:40px;
  font-family:Georgia,serif}
.harf{flex:0 0 auto;width:60px;height:60px;border-radius:999px;
  background:var(--fon);color:#fff;font-family:var(--sar);font-weight:800;
  font-size:26px;display:flex;align-items:center;justify-content:center}
.past{margin-top:30px;text-align:center;color:var(--matn2);font-size:22px;
  letter-spacing:.18em;text-transform:uppercase}

/* ── balki ── */
.balki{background:var(--fon2)}
.bublar{position:relative;margin-top:48px;display:grid;gap:26px;
  max-width:1180px}
.bub{background:rgba(56,189,248,.14);border:1px solid rgba(125,211,252,.3);
  border-radius:18px;padding:28px 36px;font-size:38px;color:#DCEBFA;
  width:fit-content}
.bub.b2{margin-left:180px}
.bub.b3{margin-left:360px}
.zarba{margin-top:56px;font-size:64px;font-weight:800;color:var(--aks2)}
.balki .render.kichik{position:absolute;right:120px;top:300px;
  max-height:420px}

/* ── silabus ── */
.silabus{background:var(--fon)}
.silabus h1{font-size:66px}
.ustunlar{display:grid;grid-template-columns:repeat(3,1fr);gap:34px;
  margin-top:40px}
.ust{background:var(--oq);color:var(--qora);border-radius:24px;padding:30px 30px}
.ust h3{font-size:32px}
.ust .pill{font-size:17px;padding:7px 18px;margin-top:12px}
.ust ol{list-style:none;margin-top:20px}
.ust li{display:flex;gap:14px;font-size:20px;padding:7px 0;
  border-bottom:1px solid #E8EEF6}
.ust li:last-child{border:0}
.ust li i{font-style:normal;color:var(--aks);font-weight:700;min-width:28px}
.silabus .render.nishon{position:absolute;right:60px;bottom:40px;
  max-height:240px;opacity:.95}

/* ── mahsulot ── */
.belgi{list-style:none;margin-top:44px;display:grid;gap:22px}
.belgi li{font-size:38px;padding-left:56px;position:relative;color:#E6F1FB}
.belgi li:before{content:"";position:absolute;left:0;top:14px;width:26px;
  height:26px;border-radius:999px;background:var(--aks)}
.render.kitob{max-height:760px}

/* ── ijtimoiy isbot ── */
.isbot{background:var(--fon2)}
.sertlar{display:grid;grid-template-columns:repeat(4,1fr);gap:30px;
  margin-top:48px}
.sertlar figure{background:var(--oq);border-radius:24px;padding:20px;
  color:var(--qora);text-align:center}
.sert{width:100%;border-radius:12px;display:block}
.sertlar figcaption{margin-top:18px}
.sertlar b{display:block;font-size:24px}
.sertlar .dar{display:block;font-size:46px;font-weight:800;color:var(--fon);
  line-height:1.15}
.sertlar i{font-style:normal;font-size:20px;color:#5B6B80}

/* ── narx ── */
.muz{background:var(--muz);color:var(--qora);border-radius:24px;
  padding:44px 52px;margin-top:44px;width:fit-content}
.hisob{font-size:34px;color:#43607F}
.katta-son{font-size:132px;font-weight:800;line-height:1.05;
  color:var(--fon)}
.birlik{font-size:32px;font-weight:700;color:#43607F}
.narx .izoh{margin-top:30px;font-size:30px}
.render.choy{max-height:640px}

/* ── qaror ── */
.qaror{background:linear-gradient(160deg,#060E1C,#123057)}
.ustki{font-size:30px;color:var(--matn2);margin-bottom:20px}
.qaror h1{font-size:104px}
.qaror p{margin-top:34px;max-width:900px}

/* ── oferta ── */
.oferta{padding:44px 52px}
.oferta h2{font-size:34px;color:#2A4A6B;line-height:1.24}
.oferta .eski{margin-top:26px;font-size:44px;color:#7C8EA3;
  text-decoration:line-through}
.oferta .yangi{font-size:124px;font-weight:800;color:var(--fon);
  line-height:1.05}
.oferta .yangi span{font-size:40px}

/* ── to'lov ── */
.tolov{max-width:1180px;margin:0 auto;text-align:center}
.tolov h2{font-size:44px;color:var(--fon)}
.qadamlar{list-style:none;display:grid;gap:20px;margin:40px 0 44px;
  text-align:left}
.qadamlar li{display:flex;align-items:center;gap:24px;font-size:36px;
  font-weight:600;background:#F1F6FC;border-radius:18px;padding:22px 28px}
.admin{font-size:88px;font-weight:800;color:var(--fon);letter-spacing:-1px}
.tolov .izoh{font-size:26px;color:#5B6B80;margin-top:18px}

/* ── cta ── */
.cta{background:var(--fon2)}
.cta h1{font-size:88px}

/* ── formula ── */
.fr{display:inline-flex;flex-direction:column;vertical-align:-0.52em;
  text-align:center;margin:0 .18em;line-height:1.12}
.fr-s{padding:0 .22em;border-bottom:1.4px solid currentColor}
.fr-m{padding:0 .22em}
.rd{display:inline-flex;align-items:flex-start;margin:0 .06em}
.rd-i{border-top:1.4px solid currentColor;padding:.09em .16em 0 .1em;
  margin-top:.12em}
.rd-d{font-size:.66em;vertical-align:.85em;margin-right:-.34em}
sup{font-size:.72em;line-height:0}
sub{font-size:.72em;line-height:0}
.fn{font-style:normal;font-family:var(--sar);font-size:.9em}
.tx{font-family:var(--sar);font-size:.86em}
"""


# ═══════════════════════════════════════════════════════════════
#  YIG'ISH
# ═══════════════════════════════════════════════════════════════
def qur():
    ms = olcha()
    misol_soni = len(ms)
    q, jadval = [], []
    n = [0]

    def keyingi():
        n[0] += 1
        return n[0]

    q.append(s_muqova(keyingi()))
    q.append(s_reja(keyingi()))
    q.append(s_ilmoq(
        keyingi(), "45 SAVOLNING YARMI QAYERGA YO'QOLADI?",
        "Bilim yetmagani uchun emas — usul yetmagani uchun.",
        "chaqmoq.png",
        "Auditoriyaning og'rig'ini nomlang. «Ko'pchilik nazariyani biladi, "
        "lekin imtihonda vaqt yetmaydi.» Bu jumla butun vebinarning "
        "va'dasi — keyingi yigirma savol ayni shu muammoni yopadi."))

    # 20 savol, orasida CTA va ilmoq
    for i, m in enumerate(ms):
        q.append(s_savol(keyingi(), m, i + 1))
        if i == 4:
            q.append(s_cta(keyingi(), "YECHA OLDINGIZMI?",
                           "Chatga + qoldiring",
                           "Chatdagi javoblarni ovoz chiqarib o'qing va "
                           "ikki-uch kishini ism bilan maqtang. Bu "
                           "qolganlarni ham yozishga undaydi."))
        elif i == 9:
            q.append(s_cta(keyingi(), "QIYINLASHDIMI?",
                           "Chatga + qoldiring",
                           "«Endi qiyinroq bo'ladi» deb ogohlantiring. "
                           "Qiyinlik — qiymat belgisi: odam qiyin savolni "
                           "yechganda o'ziga ishonchi ortadi."))
        elif i == 14:
            q.append(s_ilmoq(
                keyingi(), "KO'PCHILIK AYNAN SHU YERDA TO'XTAYDI",
                "Qolgan savollar A darajani hal qiladi.", "soat.png",
                "Bu — ikkinchi ilmoq. «Shu yergacha yechganlar allaqachon "
                "B darajada. Keyingi beshtasi A uchun.» Chatdan kim "
                "davom etayotganini so'rang."))

    q.append(s_balki(keyingi()))
    q.append(s_silabus(keyingi()))
    q.append(s_mahsulot(keyingi()))
    if SERTIFIKATLAR:        # sertifikat yo'q bo'lsa slayd tushiriladi
        q.append(s_isbot(keyingi()))
    q.append(s_narx(keyingi()))
    q.append(s_qaror(keyingi()))
    q.append(s_oferta(keyingi()))
    q.append(s_tolov(keyingi()))
    q.append(s_cta(keyingi(), "SHUNDAY NATIJA XOHLAYDIGANLAR BORMI?",
                   "Chatga + qoldiring",
                   "Yakuniy chaqiriq. Plyuslarni sanab turing va har "
                   "beshtasidan keyin adminni eslating. Efirni shu "
                   "slaydda ushlab turing."))

    html = """<!doctype html>
<html lang="uz"><head><meta charset="utf-8">
<title>%s — Milliy sertifikat · onlayn vebinar</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>%s</style></head><body>
%s
</body></html>""" % (FAN, CSS, "".join(q))

    CHIQISH.write_text(html, "utf-8")
    print("%s — %d slayd, %.0f KB"
          % (CHIQISH.name, n[0], len(html.encode()) / 1024))

    # slayd jadvali (markdown)
    qator = ["| № | Arxetip | Sarlavha | Fon |", "|---|---|---|---|"]
    k = 0

    def qo(arx, sarl, fon):
        nonlocal k
        k += 1
        qator.append("| %d | %s | %s | %s |" % (k, arx, sarl, fon))

    qo("Muqova", "%s · MILLIY SERTIFIKAT · ONLAYN VEBINAR" % FAN,
       "gradient")
    qo("1 · Kun rejasi", "BUGUN", "#0B2447")
    qo("4 · Emotsional ilmoq", "45 savolning yarmi qayerga yo'qoladi?",
       "#0B2447")
    for t, m in enumerate(ms, 1):
        qo("2 · Test savoli", "%d-misol · MS %s · %s"
           % (t, m["orin"], m["daraja"]), "#0B2447")
        if t == 5:
            qo("13 · CTA bait", "Yecha oldingizmi?", "#10315C")
        elif t == 10:
            qo("13 · CTA bait", "Qiyinlashdimi?", "#10315C")
        elif t == 15:
            qo("4 · Emotsional ilmoq", "Ko'pchilik aynan shu yerda "
               "to'xtaydi", "#0B2447")
    qo("5 · BALKI…", "Balki…", "#10315C")
    qo("6 · Silabus", "45 savol — uch bosqich", "#0B2447")
    qo("12 · Mahsulot", "Kursga nima kiradi", "#0B2447")
    if SERTIFIKATLAR:
        qo("7 · Ijtimoiy isbot", "Shogirdlarim natijalari",
           "#10315C")
    qo("8 · Narx-anchoring", "Kuniga qancha?", "#0B2447")
    qo("9 · Qaror", "Bugun yangi qaror kerak", "gradient")
    qo("10 · Oferta", "Efir tugaguncha joyini band qilganlar", "#0B2447")
    qo("11 · To'lov", "Ro'yxatdan o'tish", "#0B2447")
    qo("13 · CTA bait", "Shunday natija xohlaydiganlar bormi?", "#10315C")

    bosh = "# Slayd jadvali — %s vebinari" % FAN
    oxir = ("Notiq gaplari HTML fayldagi har slayd tagida "
            "(`aside`) turadi.")
    JADVAL.write_text(bosh + chr(10) * 2 + chr(10).join(qator)
                      + chr(10) * 2 + oxir + chr(10), "utf-8")
    print("%s — %d qator" % (JADVAL.name, k))

    return html


if __name__ == "__main__":
    qur()
