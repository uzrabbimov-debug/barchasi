# -*- coding: utf-8 -*-
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# Birinchi 300 ta so'z (Türkçe - O'zbekcha)
words = [
    ("Acaba", "ajablanmoq"), ("Açık", "ochiq"), ("Ad", "ism, nom"), ("Açmak", "ochmoq"),
    ("Adam, Erkek", "erkak"), ("Adres", "manzil"), ("Affetmek", "kechirmoq"), ("Ağaç", "daraxt"),
    ("Alfabe", "alifbo"), ("Anahtar", "kalit"), ("Araba", "mashina"), ("Anne", "ona"),
    ("Arkadaş, Dost", "do'st"), ("Akraba", "qarindosh"), ("Abla", "opa"), ("Ağabey", "aka"),
    ("Baba", "dada"), ("Dede", "bobo"), ("Babaanne, Nine", "dadasining onasi (buvi)"),
    ("Anneanne, Nine", "oyisining onasi (buvi)"), ("Kız kardeş", "singil"), ("Erkek kardeş", "uka"),
    ("Teyze", "hola"), ("Amca", "amaki"), ("Dayı", "tog'a"), ("Hala", "amma"),
    ("Torun", "nabira"), ("Yeğen", "jiyan"), ("Kuzen", "amakivachcha"), ("Askı", "kiyim ilgich"),
    ("At", "ot"), ("Ayakkabı", "poyabzal"), ("Bahçıvan", "bog'bon"), ("Bahçe", "bog'"),
    ("Balık", "baliq"), ("Bardak", "stakan"), ("Basit", "oddiy"), ("Başka", "boshqa"),
    ("Başkent", "poytaht"), ("Bavul, Valiz", "chamadon"), ("Bebek", "chaqaloq"), ("Beceri", "mahorat"),
    ("Beyaz", "oq"), ("Siyah", "qora"), ("Sarı", "sariq"), ("Mavi", "moviy"),
    ("Kırmızı", "qizil"), ("Yeşil", "yashil"), ("Turuncu", "to'q sariq"), ("Mor", "binafsha rang"),
    ("Kahverengi", "jigarrang"), ("Gri", "kulrang"), ("Lacivert", "ko'k"), ("Pembe", "pushti"),
    ("Beyefendi, efendi", "janob"), ("Bilet", "chipta"), ("Bilgi", "malumot"), ("Bilgisayar", "kompyuter"),
    ("Bilmek", "bilmoq"), ("Bin", "ming"), ("Boş", "bo'sh"), ("Boyacı", "rassom"),
    ("Bölüm", "qism"), ("Bulmak", "topmoq"), ("Burada", "bu yerda"), ("Şurada", "shu yerda"),
    ("Orada", "u yerda"), ("Burası", "bu yer"), ("Şurası", "shu yer"), ("Orası", "u yer"),
    ("Neresi", "qayer"), ("Nerede", "qayerda"), ("Büyük", "katta, yirik"),
    ("Cadde", "katta ko'cha"), ("Sokak", "kichkina ko'cha"), ("Cam", "shisha"), ("Cami", "masjid"),
    ("Cep", "cho'ntak"), ("Cüzdan", "hamyon"), ("Çanta", "sumka"), ("Çatal", "sanchqi"),
    ("Çay", "choy"), ("Çıkmak", "chiqmoq"), ("Çiçek", "gul"), ("Çilek", "qulupnay"),
    ("Elma", "olma"), ("Armut", "nok"), ("İncir", "anjir"), ("Portakal", "apelsin"),
    ("Mandalina", "mandarin"), ("Limon", "limon"), ("Üzüm", "uzum"), ("Kayısı", "o'rik"),
    ("Çocuk", "bola"), ("Çok", "ko'p"), ("Az", "oz, kam"), ("Çorap", "paypoq"),
    ("Defter", "daftar"), ("Değer", "qiymat, baho"),
    ("Değerlendirmek", "qadrlamoq, baholamoq"), ("Değil", "emas"), ("Ders", "dars"), ("Dil", "til"),
    ("Dil bilgisi", "grammatika"), ("Dinlemek", "tinglamoq, eshitmoq"), ("Dinlenmek", "dam olmoq"),
    ("Diyalog", "dialog"), ("Doğru", "to'g'ri"), ("Doğum tarihi", "tug'ilgan sana"),
    ("Doğum yeri", "tug'ilgan joyi"), ("Doktor, hekim", "shifokor"), ("Domates", "pomidor"),
    ("Durak", "bekat"), ("Durum", "ahvol, vaziyat"), ("Duvar", "devor"), ("Dünya", "dunyo"),
    ("Ekmek", "non"), ("Elbise", "kiyim, kiyim-kechak"), ("Elveda", "alvido"),
    ("Günaydın", "hayrli tong"), ("İyi günler", "hayrli kun"), ("İyi akşamlar", "hayrli kech"),
    ("İyi geceler", "hayrli tun"), ("Güle güle", "hayr"), ("Hoşça kal", "yaxshi qol"),
    ("Görüşmek üzere", "ko'rishguncha"), ("Afiyet olsun", "yoqimli ishtaha"),
    ("Hoş geldiniz", "xush keldingiz"), ("Hoş bulduk", "xush ko'rdik"), ("Buyurun", "marhamat"),
    ("Emekli", "pensioner"), ("Eşleştirmek", "moslashtirmoq"), ("Et", "go'sht"), ("Ev", "uy"),
    ("Evet", "ha"), ("Hayır, yok", "yo'q"), ("Fındık", "yeryong'oq"), ("Fıstık", "pista"),
    ("Fırın", "nonvoyxona, pech"), ("Fil", "fil"), ("Form", "shakl"), ("Fotoğraf", "fotosurat"),
    ("Fotoğraf makinesi", "fotoaparat"), ("Gazete", "gazeta"), ("Gemi", "kema"), ("Gömlek", "ko'ylak"),
    ("Görev", "vazifa, burch"), ("Görevli", "xizmatchi"), ("Görsel", "tasviriy sanat"),
    ("Görüşmek", "ko'rishmoq, uchrashmoq"), ("Gözlük", "ko'zoynak"), ("Gün", "kun"),
    ("Güneş", "quyosh"), ("Hastane", "kasalxona"), ("Havlu", "sochiq"), ("Haydi", "qani"),
    ("Hazırlık", "tayyorgarlik"), ("Hemşire", "hamshira"), ("Herkes", "har kishi, har kim"),
    ("Hep", "doimo, hamisha"), ("Horoz", "xo'roz"), ("Irmak, nehir", "daryo"),
    ("Ispanak", "ismaloq"), ("Işık", "yorug'lik, nur"), ("Izgara", "panjara"),
    ("İlkbahar", "bahor"), ("İmza", "imzo"), ("İnce", "ingichka, yupqa"),
    ("İncelemek", "o'rganmoq"), ("İnsan", "inson"), ("İnternet", "internet"),
    ("İşaret", "ishora, ishorat"), ("İşaretlemek", "belgilamoq"), ("İyi", "yaxshi"),
    ("Kötü", "yomon"), ("Kadın", "ayol"), ("Kahvaltı", "nonushta"), ("Kalem", "qalam, ruchka"),
    ("Kalın", "qalin, yo'g'on"), ("Kalıp", "qolib"), ("Kanepe", "divan"), ("Koltuk", "kreslo"),
    ("Kapalı", "yopiq"), ("Kapatmak", "yopmoq"), ("Kapı", "eshik"), ("Karpuz", "tarvuz"),
    ("Karşılaşmak", "tasodifan uchrashmoq"), ("Karşılamak", "kutib olmoq"), ("Kaşık", "qoshiq"),
    ("Kayıt", "qayd"), ("Üye", "azo"), ("Kedi", "mushuk"), ("Kelime", "so'z"),
    ("Kendi", "o'zi"), ("Kısa", "qisqa, kalta"), ("Kızarmak", "qizarmoq"), ("Kim", "kim"),
    ("Kişi", "kishi"), ("Kişisel", "shaxsiy"), ("Kitap", "kitob"), ("Konuşma", "nutq"),
    ("Konuşmak", "gapirmoq, so'zlashmoq"), ("Kullanmak", "foydalanmoq"), ("Kurmak", "qurmoq"),
    ("Kuş", "qush"), ("Küçük", "kichik, mayda"), ("Kümes", "tovuq katagi"),
    ("Kütüphane", "kutubxona"), ("Lamba", "lampa"), ("Leylek", "laylak"), ("Lokanta", "restoran"),
    ("Lokum", "luqma"), ("Lütfen", "iltimos"), ("Maalesef", "afsuski"), ("Mahalle", "mahalla"),
    ("Makas", "qaychi"), ("Market, dükkan, mağaza", "dukon"), ("Masa", "stol"),
    ("Memnun olmak", "xursand bo'lmoq"), ("Memur", "xizmatchi"), ("Meslek", "kasb, ixtisos"),
    ("Metin", "matn"), ("Meyve", "meva"), ("Millet", "millat"), ("Mutfak", "oshxona"),
    ("Muz", "banan"), ("Müşteri", "haridor"), ("Müzik", "musiqa"), ("Nar", "anor"),
    ("Nasıl", "qanday"), ("Ne", "nima"), ("Nezle", "tumov"), ("Nokta", "nuqta"),
    ("Oda", "hona"), ("Ofis", "idora"), ("Okul", "maktab"), ("Okumak", "o'qimoq"),
    ("Olmak", "bo'lmoq"), ("Otel", "mehmonxona"), ("Otobüs", "avtobus"),
    ("Ödev", "vazifa, topshiriq"), ("Öğrenci", "o'quvchi"), ("Öğrenmek", "o'rganmoq"),
    ("Önemli", "muhim, ahamiyatli"), ("Önlük", "halat"), ("Ördek", "o'rdak"),
    ("Örnek", "o'rnak, namuna"), ("Örümcek", "o'rgimchak"), ("Özür dilemek", "uzr so'ramoq"),
    ("Park", "park"), ("Pasta", "tort"), ("Peki", "yaxshi, mayli"), ("Pencere", "deraza"),
    ("Peynir", "pishloq"), ("Pilav", "palov"), ("Radyo", "radio"), ("Ray", "rels"),
    ("Reçel", "murabbo, qiyom"), ("Renk", "rang"), ("Roman", "roman"), ("Saat", "soat"),
    ("Sağ", "o'ng"), ("Sol", "chap"), ("Sağlık", "sog'lik"), ("Sandalye", "kursi, stul"),
    ("Sayı", "son"), ("Selamlaşmak", "salomlashmoq"), ("Sepet", "savat"), ("Ses", "tovush, ovoz"),
    ("Sıfır", "nol"), ("Sınıf", "sinf"), ("Sıra", "qator, navbat"),
    ("Sıralamak", "safga tizmoq"), ("Silgi", "o'chirg'ich"), ("Simit", "kulcha"),
    ("Sokak", "kichkina ko'cha"), ("Sormak", "so'ramoq"), ("Soyad", "familiya"), ("Söz", "so'z"),
    ("Su", "suv"), ("Şapka", "shapka"), ("Şeftali", "shaftoli"), ("Şehir", "shahar"),
    ("Şeker", "shakar"), ("Şişe, cam", "shisha"), ("Şoför, sürücü", "haydovchi"),
    ("Tabak", "tovoq"), ("Taksi", "taksi"), ("Tamam", "ho'p, bo'pti"), ("Tanışmak", "tanishmoq"),
    ("Tanıtmak", "tanishtirmoq"), ("Tarih", "sana"), ("Tavşan", "quyon"), ("Tavuk", "tovuq"),
    ("Tekrar", "takror"), ("Tekrarlamak", "takrorlamoq"), ("Telaffuz etmek", "talaffuz qilmoq"),
    ("Telefon numarası", "telefon nomeri"), ("Televizyon", "televizor"),
    ("Tenis", "tennis"),
]

assert len(words) == 300, f"So'zlar soni: {len(words)}"

# Ranglar
DARK = RGBColor(0x1F, 0x3A, 0x5F)
ACCENT = RGBColor(0xC0, 0x39, 0x2B)
LIGHT = RGBColor(0xF5, 0xF7, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREY = RGBColor(0x55, 0x55, 0x55)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
blank = prs.slide_layouts[6]

# ---- Sarlavha slaydi ----
s = prs.slides.add_slide(blank)
bg = s.background.fill
bg.solid()
bg.fore_color.rgb = DARK

tb = s.shapes.add_textbox(Inches(1), Inches(2.4), Inches(11.33), Inches(1.6))
tf = tb.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run(); r.text = "Türkçe – O'zbekcha LUG'AT"
r.font.size = Pt(48); r.font.bold = True; r.font.color.rgb = WHITE

tb2 = s.shapes.add_textbox(Inches(1), Inches(4.1), Inches(11.33), Inches(1.5))
tf2 = tb2.text_frame; tf2.word_wrap = True
for txt, sz in [("Birinchi 300 ta so'z", 26), ("Yedi İklim Ders Kitabı II", 20),
                ("O'qituvchi: Guljahon Otaboyeva", 18)]:
    pp = tf2.add_paragraph(); pp.alignment = PP_ALIGN.CENTER
    rr = pp.add_run(); rr.text = txt
    rr.font.size = Pt(sz); rr.font.color.rgb = RGBColor(0xD0, 0xD8, 0xE0)

# ---- So'z slaydlari ----
PER = 10  # har slaydda 10 ta so'z
total_slides = (len(words) + PER - 1) // PER

for idx in range(total_slides):
    chunk = words[idx*PER:(idx+1)*PER]
    start_no = idx*PER + 1
    end_no = start_no + len(chunk) - 1

    s = prs.slides.add_slide(blank)
    bg = s.background.fill; bg.solid(); bg.fore_color.rgb = LIGHT

    # Sarlavha paneli
    hdr = s.shapes.add_textbox(Inches(0), Inches(0.25), SW, Inches(0.8))
    htf = hdr.text_frame; hp = htf.paragraphs[0]; hp.alignment = PP_ALIGN.CENTER
    hr = hp.add_run(); hr.text = f"So'zlar  {start_no}–{end_no}"
    hr.font.size = Pt(30); hr.font.bold = True; hr.font.color.rgb = DARK

    # Ustun sarlavhalari
    rows = len(chunk) + 1
    table_left = Inches(1.0)
    table_top = Inches(1.25)
    table_w = Inches(11.33)
    table_h = Inches(5.7)
    gtab = s.shapes.add_table(rows, 3, table_left, table_top, table_w, table_h).table
    gtab.columns[0].width = Inches(1.3)
    gtab.columns[1].width = Inches(5.0)
    gtab.columns[2].width = Inches(5.03)

    headers = ["№", "Türkçe", "O'zbekcha"]
    for c, htxt in enumerate(headers):
        cell = gtab.cell(0, c)
        cell.fill.solid(); cell.fill.fore_color.rgb = DARK
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tp = cell.text_frame.paragraphs[0]; tp.alignment = PP_ALIGN.CENTER
        tr = tp.add_run(); tr.text = htxt
        tr.font.size = Pt(18); tr.font.bold = True; tr.font.color.rgb = WHITE

    for i, (tr_w, uz_w) in enumerate(chunk, start=1):
        rownum = start_no + i - 1
        rowcolor = WHITE if i % 2 == 1 else RGBColor(0xE8, 0xED, 0xF2)
        vals = [str(rownum), tr_w, uz_w]
        aligns = [PP_ALIGN.CENTER, PP_ALIGN.LEFT, PP_ALIGN.LEFT]
        for c in range(3):
            cell = gtab.cell(i, c)
            cell.fill.solid(); cell.fill.fore_color.rgb = rowcolor
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.15); cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            tp = cell.text_frame.paragraphs[0]; tp.alignment = aligns[c]
            run = tp.add_run(); run.text = vals[c]
            run.font.size = Pt(17)
            run.font.color.rgb = GREY if c == 0 else DARK
            if c == 1:
                run.font.bold = True

out = r"d:\soxb\testyangiloyiha\Turkche-Ozbekcha_300_soz.pptx"
prs.save(out)
print("Saqlandi:", out)
print("Jami slaydlar:", len(prs.slides._sldIdLst))
