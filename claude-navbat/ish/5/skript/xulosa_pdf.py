#!/usr/bin/env python3
"""Ekspert xulosasi: .venv/bin/python skript/xulosa_pdf.py → natija/hisobot/UZZEHN_Tarix_EKSPERT_XULOSA.pdf"""
import json, collections
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

ASOS = "/opt/claude-navbat/ish/5"
D = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", D + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", D + "DejaVuSans-Bold.ttf"))
from reportlab.lib.fonts import addMapping
addMapping("DV", 0, 0, "DV"); addMapping("DV", 1, 0, "DVB")
ASOSIY = colors.HexColor("#2B2E83")
st = {
    "h0": ParagraphStyle("h0", fontName="DVB", fontSize=17, leading=22, textColor=ASOSIY, spaceAfter=4),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=12.5, leading=16, textColor=ASOSIY, spaceBefore=9, spaceAfter=4),
    "p": ParagraphStyle("p", fontName="DV", fontSize=9.2, leading=12.6, spaceAfter=3),
    "li": ParagraphStyle("li", fontName="DV", fontSize=9.2, leading=12.6, leftIndent=10, bulletIndent=2, spaceAfter=1.5),
    "t": ParagraphStyle("t", fontName="DV", fontSize=7.6, leading=9.4),
    "tb": ParagraphStyle("tb", fontName="DVB", fontSize=7.6, leading=9.4, textColor=colors.white),
}
S = json.load(open(f"{ASOS}/natija/hisobot/statistika.json", encoding="utf-8"))["mavzular"]
A, X, N = [], [], []
for n in range(1, 24):
    A += json.load(open(f"{ASOS}/ish_mat/{n:02d}/audit.json", encoding="utf-8"))
    X.append(json.load(open(f"{ASOS}/ish_mat/{n:02d}/xarita.json", encoding="utf-8")))
    N += json.load(open(f"{ASOS}/ish_mat/{n:02d}/nazorat.json", encoding="utf-8")).get("tuzatishlar", [])
F = [t for n in range(1, 24) for t in json.load(open(f"{ASOS}/natija/tarix/json/trd_11_{n:03d}.json", encoding="utf-8"))["testlar"]]

q = collections.Counter(a["qaror"] for a in A)
h = collections.Counter(t["audit_holati"] for t in F)
mz = collections.Counter(m for a in A for m in a.get("buzilgan_mezonlar") or [])
alm = [a for a in A if a["qaror"] == "ALMASHTIRISH"]
fakt = sum(1 for a in A if a.get("fakt_xato"))
pastga = sum(1 for a in A if a["haqiqiy_daraja"] < a["eski_daraja"])
yuqori = sum(1 for a in A if a["haqiqiy_daraja"] > a["eski_daraja"])
kochdi = sum(1 for a in A if a.get("yangi_daraja") and a["yangi_daraja"] != a["eski_daraja"] and a["yakuniy_holat"] != "almashtirildi")
asl5 = sum(1 for a in A if a["eski_daraja"] == 5)
asl5_qoldi = sum(1 for a in A if a["eski_daraja"] == 5 and a.get("yangi_daraja") == 5 and a["yakuniy_holat"] != "almashtirildi")
asl5_past = sum(1 for a in A if a["eski_daraja"] == 5 and a["haqiqiy_daraja"] < 5)
masala = sum(1 for n in range(1, 24) for t in json.load(open(f"{ASOS}/ish_mat/{n:02d}/asl.json", encoding="utf-8"))["testlar"] if t.get("tur") == "Masala")
takror_juft = sum(1 for a in A if a.get("takror_bilan"))
takror_alm = sum(1 for a in alm if 7 in (a.get("buzilgan_mezonlar") or []))
arif_alm = sum(1 for a in alm if 9 in (a.get("buzilgan_mezonlar") or []))
konf = sum(len(x.get("manba_konflikt", [])) for x in X)
konf_tek = sum(1 for x in X for c in x.get("manba_konflikt", []) if "tekshirilmagan" in (c.get("holat") or ""))
bank = sum(len(x.get("qoshimcha_bank", [])) for x in X)
nz = collections.Counter(r.get("turi") for r in N)
kog = {d: collections.Counter(t["kognitiv"] for t in F if t["daraja"] == d) for d in range(1, 6)}
ms = collections.Counter(t.get("ms_turi") for t in F if t["daraja"] == 5)
be = {d: sum(len(t["be_idlar"]) for t in F if t["daraja"] == d) / 460 for d in range(1, 6)}
tur = collections.Counter(t["tur"] for t in F)
jadval = sum(1 for t in F if t.get("rasm"))


def qamrov(k):
    j = sum(m[k]["jami"] for m in S); o = sum(m[k]["oldin"] for m in S); y = sum(m[k]["keyin"] for m in S)
    return j, o, y, 100 * o / j, 100 * y / j


def f1(x): return f"{x:.1f}".replace(".", ",")
def P(s, k="p"): return Paragraph(s, st[k])
def L(items): return [Paragraph(s, st["li"], bulletText="•") for s in items]


def jadval_(qatorlar, kenglik, sarlavha=True):
    data = [[Paragraph(str(c), st["tb" if (i == 0 and sarlavha) else "t"]) for c in r] for i, r in enumerate(qatorlar)]
    t = Table(data, colWidths=[w * mm for w in kenglik], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), ASOSIY), ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#C9CCE0")),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F3FA")]),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    return t


E = []
E += [P("UZZEHN · Tarix · 11-sinf O‘zbekiston tarixi", "h1"),
      P("Testlar bazasining ekspert xulosasi", "h0"),
      P("23 mavzu · 2 300 test · 15.11.2026. Tayyorlovchi: Claude (AI agent) — mualliflik va mustaqil nazorat bosqichlari. "
        "Holat: <b>TEKSHIRUVDA</b> — botga import qilinmagan; yakuniy qaror metodist (Rufat aka) tekshiruvidan keyin egasi tomonidan qabul qilinadi."),
      Spacer(1, 3)]

E += [P("0. Manbalar va usul", "h1")]
E += L([
    "Asosiy manba: N. Jo‘rayev, A. Zamonov. «O‘zbekiston tarixi (Mustaqillik davri)». 11-sinf, 1-nashr. Toshkent: G‘afur G‘ulom NMIU, 2018 "
    "(darslik JSON + kitob matni, 144 bet). Qo‘shimcha manba: UZZEHN premium qo‘llanmasi (mavzu-627…649).",
    "Mavjud testlar: 23 ta JSON fayl (trd_11_001…023, jami 2 300 savol). Masterpromptda ko‘rsatilgan "
    "UZZEHN_Tarix_11_sinf_Ozbekiston_tarixi.pdf serverda topilmadi (papkada faqat fizika PDF lari bor). Shu PDF tuzilgan manba — bazadagi JSON fayllar deb hisoblanib, audit shu fayllar asosida o‘tkazildi; PDF bilan ularning aynan mosligi tekshirilmadi.",
    "Har mavzu ikki bosqichda ishlandi: (1) muallif-ekspert — bilim xaritasi, 100 savol auditi (12 mezon), qayta qurish; "
    "(2) muallifdan mustaqil nazoratchi — 100 savolni qayta yechish, fakt/kalit/daraja/til tekshiruvi va tuzatish. "
    "Har bosqichdan keyin avtomatik tekshiruv: tekshir.py (format) va tekshir_mavzu.py (ID, 1:1 bog‘lanish, kalit 25/25/25/25, A/B qamrov, audit mosligi) — 23/23 «OK».",
    "Qamrov formulasi: test bilan tekshirilgan noyob bilim elementlari / testga yaroqli elementlar × 100. "
    "Dastlabki qamrov — fakt xatosi bo‘lmagan asl savollar bilan bog‘langan elementlar bo‘yicha (elementlar asl savollarga audit paytida biriktirilgan)."])

E += [P("1. Dastlabki bazaning sifat holati", "h1"),
      P(f"Format jihatidan baza to‘liq edi (23 × 100, har darajada 20 ta, kalitlar muvozanatli), lekin mazmunan jiddiy nuqsonlar bor edi. "
        f"Auditda 2 300 savoldan faqat <b>{q['SAQLASH']}</b> tasi ({f1(100*q['SAQLASH']/2300)}%) o‘zgarishsiz saqlashga loyiq topildi. "
        f"Asosiy muammolar: deklaratsiya qilingan darajaning haqiqiy kognitiv talabga mos kelmasligi ({mz[6]} ta savol, 6-mezon), "
        f"mazmuniy takror ({mz[7]} ta, 7-mezon), tarixiy bilim talab qilmaydigan savollar ({mz[9]} ta, 9-mezon — asosan "
        f"«Masala» turidagi arifmetika: asl bazada {masala} ta), sun’iy murakkablik ({mz[10]} ta), sifatsiz distraktorlar ({mz[5]} ta)."),
      jadval_([["Mezon", "Buzilgan savollar"]] + [[f"{k}. {v}", mz[k]] for k, v in [
          (1, "Tarixiy fakt to‘g‘riligi"), (2, "Darslikka moslik"), (3, "Ilmiy va grammatik aniqlik"), (4, "Yagona to‘g‘ri javob"),
          (5, "Distraktorlar sifati"), (6, "Daraja mosligi"), (7, "Takror"), (8, "Alohida bilim elementi"),
          (9, "Tarixiy bilim talab etilishi"), (10, "Sun’iy murakkablik"), (11, "Izohning asoslanganligi"), (12, "MS talablariga moslik")]],
          [90, 35])]

E += [P("2. Aniqlangan faktologik va metodik xatolar", "h1")]
E += L([
    f"Faktologik xato yoki noto‘g‘ri/ikki ma’noli kalit (fakt_xato) — <b>{fakt}</b> ta asl savolda; «Manba bilan tekshirish» qarori — {q['MANBA BILAN TEKSHIRISH']} ta "
    "(darslik bo‘yicha hal qilindi). Misollar: 07-mavzu #059 xronologiyada noto‘g‘ri kalit; 13-mavzu #097 noto‘g‘ri kalit; 12-mavzu #086 «xato qator» teskari belgilangan; "
    "20-mavzu #096 «ikki baravardan ko‘p» (105:55≈1,9) noto‘g‘ri; 02-mavzu #095 izohida mavjud bo‘lmagan sana (1992-yil 31-noyabr); 21-mavzu #069 da 12 uchrashuv bitta rahbarga nisbat berilgan.",
    f"Manba betlari: asl testlarning aksariyatida manba_bet 1–2 bet siljigan yoki «Q» deb yozilgan — barcha yakuniy savollarda darslik betlari bo‘yicha qayta belgilandi.",
    f"Metodik: {pastga} ta savolning haqiqiy darajasi deklaratsiyadagidan past, {yuqori} tasiniki yuqori. Asl 5-darajadagi {asl5} savoldan {asl5_past} tasi "
    "aslida faqat eslash/tushunish bilan yechilardi.",
    "Ko‘rinmaydigan jadvalga tayangan savollar («jadvalda berilgan», lekin jadval yo‘q), javobi savol matnida berilgan savollar, mavzudan tashqari faktlar "
    "(masalan, 19-mavzuda 18-mavzu tamoyillari) aniqlandi va almashtirildi.",
    f"Mustaqil nazorat bosqichida muallif versiyasida yana <b>{len(N)}</b> ta tuzatish kiritildi: distraktor/uzunlik ishorasi {nz['distraktor']}, daraja {nz['daraja']}, "
    f"til {nz['til']}, takror {nz['takror']}, izoh {nz['izoh']}, bir nechta to‘g‘ri javob {nz['bir_nechta_javob']}, fakt {nz['fakt']}, kalit {nz['kalit']}, manba beti {nz['manba_bet']}."])

E += [P("3–5. Takror, daraja va almashtirish ko‘rsatkichlari", "h1"),
      jadval_([["Ko‘rsatkich", "Soni"],
               ["Takror bog‘lanishi qayd etilgan asl savollar (juftlikning har ikki tomoni)", takror_juft],
               ["Takror sababli almashtirilgan savollar (7-mezon)", takror_alm],
               ["Tarixiy bilim talab qilmagani uchun almashtirilgan (9-mezon)", arif_alm],
               ["Darajasi noto‘g‘ri belgilangan asl savollar (haqiqiy ≠ deklaratsiya)", pastga + yuqori],
               ["Darajasi o‘zgartirilib saqlangan savollar (ko‘chirildi)", h["ko‘chirildi"]],
               ["Qarorlar: SAQLASH / TAHRIRLASH / DARAJA / ALMASHTIRISH / MANBA",
                f"{q['SAQLASH']} / {q['TAHRIRLASH']} / {q['DARAJANI O‘ZGARTIRISH']} / {q['ALMASHTIRISH']} / {q['MANBA BILAN TEKSHIRISH']}"],
               ["Yakuniy holat: saqlandi / tahrirlandi / ko‘chirildi / almashtirildi",
                f"{h['saqlandi']} / {h['tahrirlandi']} / {h['ko‘chirildi']} / {h['almashtirildi']}"],
               ["Asl 5-darajadan 5-darajada qolgan savollar", f"{asl5_qoldi} / {asl5}"]], [125, 45]),
      P("Mavzular aro takror tekshiruvi: aynan bir xil yoki mazmunan bir xil savol topilmadi. 46 juft savolning o‘zagi umumiy shablonda "
        "(«Qaysi juftlikdagi ikkala voqea bir yilda sodir bo‘lgan?» kabi), lekin variantlari va faktlari turli — takror hisoblanmadi. "
        "12- va 13-mavzular oliy o‘quv yurtidan keyingi ta’lim tizimiga oid umumiy faktga ega (2013 va 2017-yillar), bu darslikning o‘zidagi kesishma.")]

j = {k: qamrov(k) for k in ["umumiy", "A", "B", "C", "sabab", "xronologiya", "manba"]}
E += [P("6. Mazmuniy qamrov: avval va keyin", "h1"),
      P(f"Bilim xaritasi: {sum(len(x['elementlar']) for x in X)} ta element, shundan {j['umumiy'][0]} tasi testga yaroqli "
        f"(A — {j['A'][0]}, B — {j['B'][0]}, C — {j['C'][0]}). Yakunda qamralmay qolgan yaroqli elementlar — {j['umumiy'][0]-j['umumiy'][2]} ta, "
        f"barchasi C toifa (istisno sababi yozilgan). QAMROV.xlsx dagi «Qo‘shimcha bank» varag‘ida {bank} ta element bo‘yicha savol tavsiyalari berilgan."),
      jadval_([["Qamrov turi", "Elementlar", "Avval", "Keyin", "Avval %", "Keyin %"]] +
              [[nom, j[k][0], j[k][1], j[k][2], f1(j[k][3]), f1(j[k][4])] for nom, k in [
                  ("Umumiy mazmuniy", "umumiy"), ("A toifa (majburiy)", "A"), ("B toifa (muhim)", "B"), ("C toifa (qo‘shimcha)", "C"),
                  ("Sabab-oqibat elementlari", "sabab"), ("Xronologiya (sana, bosqich)", "xronologiya"), ("Hujjat elementlari", "manba")]],
              [55, 22, 18, 18, 20, 20]),
      P(f"Muhim izoh: dastlabki qamrov raqamlari yuqori ko‘rinadi, lekin u sifatsiz qamrovni ham hisoblaydi — ko‘p element faqat takror, arifmetik "
        f"yoki darajasiga mos bo‘lmagan savol orqali «qamralgan» edi. Tarixiy manba bilan ishlash: asl bazada manba parchasi tahlili savollari amalda yo‘q edi; "
        f"yakuniy bazada «Manba tahlili» turidagi savollar — {tur['Manba tahlili']} ta, jadval tahlili — {jadval} ta. "
        "Yakuniy qamrov 100% bo‘lmagan mavzular: 03, 04, 06, 07, 17, 21, 22 (qamralmaganlari faqat C toifa)."),
      P("Mavzular bo‘yicha natijalar", "h1"),
      jadval_([["№", "Mavzu", "Qamrov avval→keyin, %", "Saql./Tahr./Dar./Alm./Manba", "Fakt xato", "Nazorat tuzat."]] +
              [[m["n"], m["mavzu"][:62], f"{f1(m['umumiy']['oldin_%'])} → {f1(m['umumiy']['keyin_%'])}",
                "/".join(str(m["qarorlar"].get(k, 0)) for k in ["SAQLASH", "TAHRIRLASH", "DARAJANI O‘ZGARTIRISH", "ALMASHTIRISH", "MANBA BILAN TEKSHIRISH"]),
                m["fakt_xato"], m["nazorat_tuzatish"]] for m in S], [8, 72, 28, 34, 13, 15])]

E += [P("7. Besh darajaning kognitiv sifat ko‘rsatkichlari", "h1"),
      jadval_([["Daraja", "Kognitiv ko‘nikma taqsimoti (460 savol)", "O‘rtacha element / savol"]] +
              [[d, ", ".join(f"{k} {v}" for k, v in kog[d].most_common()), f1(be[d])] for d in range(1, 6)], [18, 115, 37]),
      P(f"5-daraja (MS+) konstruksiyalari: manba tahlili {ms['manba']}, ko‘p faktli xulosa {ms['kop_faktli']}, sabab-oqibat {ms['sabab_oqibat']}, "
        f"xronologik bog‘lanish {ms['xronologik']}, ziddiyat/xatoni aniqlash {ms['ziddiyat']} (tavsiya: 115/115/92/69/69). "
        f"MS+ savollarining izohlari dalildan xulosagacha mulohaza zanjirini beradi. Savol turlari bo‘yicha: "
        + ", ".join(f"{k} {v}" for k, v in tur.most_common()) + "."),
      P("Ochiq qayd: nazoratchilar 2-darajadagi ayrim savollar (≈39 ta «eslash» belgili) va 3-darajadagi ≈50 ta savol amalda «tushunish» "
        "chegarasida ekanini qayd etgan; ular xato emas, lekin keyingi tahrirda kuchaytirish tavsiya etiladi (AUDIT.xlsx, «Mustaqil nazorat» varag‘i va nazorat.json xulosalari).")]

E += [P("8. Milliy sertifikat spetsifikatsiyasiga moslik", "h1")]
E += L([
    "Rasmiy spetsifikatsiya olinmadi: uzbmb.uz sahifasi 403 xatosi qaytardi, gov.uz/oz/uzbmb da tarix spetsifikatsiyasi hujjati topilmadi, lex.uz qidiruvi natija bermadi. "
    "Shu sababli moslik rasmiy hujjat bilan TASDIQLANMAGAN.",
    "Ikkilamchi manba (infoedu.uz, 12.11.2026 yangilangan maqola): 45 topshiriq, 90 daqiqa; 1–20 siyosiy, 21–26 ijtimoiy-iqtisodiy, 27–32 madaniy tarix "
    "(yopiq, bitta to‘g‘ri javob); 33–35 moslashtirish; 36–45 ochiq (a/b bandli); Rasch modeli, 75 ball. Mustaqillik davri, fuqarolik jamiyati va tashqi siyosat mavzulari dasturda bor.",
    "Moslik (ikkilamchi manba bo‘yicha): baza yopiq 4 variantli bitta to‘g‘ri javobli formatga (1–32-topshiriqlar) mos; siyosiy, ijtimoiy-iqtisodiy va madaniy "
    "mavzular qamralgan. Moslashtirish (33–35) va ochiq javobli (36–45) formatlar bu bazada yo‘q — moslashtirish mazmuni faqat «juftlikni tanlang» ko‘rinishidagi "
    "yopiq savollar orqali qisman beriladi. Bu cheklov qo‘shimcha bank uchun tavsiya qilinadi."])

E += [P("9. Qolgan cheklovlar va tekshirilmagan masalalar", "h1")]
E += L([
    f"Darslik (2018) va hozirgi holat o‘rtasidagi {konf} ta farq/ziddiyat qayd etildi, ulardan {konf_tek} tasi «rasmiy manba bilan tekshirilmagan» "
    "(2023-yilgi yangi tahrirdagi Konstitutsiya va modda raqamlari, vazirlik va qo‘mitalarning qayta tashkil etilishi, Harakatlar strategiyasidan keyingi "
    "Taraqqiyot strategiyasi, statistik ma’lumotlar, MDH/ShHT tarkibi, Ostona nomi va h.k.). Savollarda faqat darslik ma’lumoti ishlatilib, vaqt "
    "aniqlashtirildi («1992-yilgi Konstitutsiyaga ko‘ra», «2018-yil holatiga ko‘ra»). Ro‘yxat: QAMROV.xlsx, «Manba ziddiyatlari».",
    "Darslikning o‘zidagi nomuvofiqliklar (masalan, 1990-yil uchun «O‘zbekiston Respublikasi Oliy Kengashi» anaxronizmi; parlament birinchi davri 1990/1991; "
    "4-sinfning ikki bosqichga kiritilishi; nafaqa tartibining ikki xil berilishi; 1992-yil uchun «Oliy Majlis IX sessiyasi»; 801,5 «ming» dollar) savollarda chetlab o‘tildi.",
    "Tekshir.py «bazada bor savol» ogohlantirishi saqlangan va ko‘chirilgan asl savollar uchun chiqadi (botga yashirin import qilingan asl savollar) — "
    "bu kutilgan holat; yangi va tahrirlangan savollarda bunday moslik yo‘q (tekshir_mavzu.py buni alohida tekshiradi).",
    "Darslik matnining ikki joyida (07 — 52-bet, 09 — 65-bet) JSON manbasi oxirgi betni kesib qo‘ygan; bu betlar kitob matnidan o‘qildi.",
    "Faktlarni tekshirish darslik va qo‘llanma doirasida bajarildi; tashqi rasmiy tarixiy-huquqiy manbalar bilan solishtirish o‘tkazilmadi (tarmoq cheklovi).",
    "Qayta ishlash va nazoratni AI agentlar bajardi; inson metodistining tanlab tekshiruvi hali o‘tkazilmagan."])

E += [P("10. Yakuniy foydalanish bo‘yicha tavsiya", "h1")]
E += L([
    "Baza (natija/tarix/json, 23 fayl) texnik jihatdan tayyor va avtomatik tekshiruvlardan o‘tgan. Botga importdan oldin metodist tomonidan tanlab tekshirish "
    "tavsiya etiladi: har mavzudan kamida 5-darajadagi 5 ta va «almashtirildi» holatidagi 5 ta savol.",
    "Importda asl savollarni yangilari bilan almashtirish (asl_id orqali 1:1 bog‘lanish bor) — bazada ikki nusxa qolmasligi kerak.",
    "Keyingi bosqich: rasmiy UZBMB spetsifikatsiyasini olib moslikni tasdiqlash; moslashtirish va ochiq javobli topshiriqlar bankini tuzish; "
    "QAMROV.xlsx dagi qo‘shimcha bank elementlari bo‘yicha savollar yozish; 2018-yildan keyingi o‘zgarishlarni rasmiy manba bilan tekshirib, darslik yangilansa — savollarni moslash.",
    "Fayllar: UZZEHN_Tarix_11_sinf_MSplus_FINAL.pdf (testlar, javob kaliti, izohlar), UZZEHN_Tarix_AUDIT.xlsx (2 300 asl savol auditi + yakuniy testlar + nazorat), "
    "UZZEHN_Tarix_QAMROV.xlsx (bilim elementlari, qamrov, qo‘shimcha bank, manba ziddiyatlari)."])


def sahifa(c, d):
    c.saveState(); c.setFont("DV", 7.5); c.setFillColor(colors.HexColor("#6B6F99"))
    c.drawString(18 * mm, 10 * mm, "UZZEHN · Tarix 11-sinf · Ekspert xulosasi · 15.11.2026")
    c.drawRightString(192 * mm, 10 * mm, str(d.page)); c.restoreState()


doc = SimpleDocTemplate(f"{ASOS}/natija/hisobot/UZZEHN_Tarix_EKSPERT_XULOSA.pdf", pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                        topMargin=15 * mm, bottomMargin=16 * mm, title="UZZEHN Tarix 11-sinf — ekspert xulosasi", author="UZZEHN")
doc.build(E, onFirstPage=sahifa, onLaterPages=sahifa)
print("ok")
