import json, re, os, subprocess, html, datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

W = '/opt/claude-navbat/ish/onatili_ms'
N = W + '/natija'; os.makedirs(N, exist_ok=True)

# ---------- 1. Spetsifikatsiya bo'yicha 45 ta raqam ----------
# (bo'lim, tur, namunadagi ball, nima so'raladi, tipik tuzoqlar)
B = {
 'IM': 'Imlo qoidalari', 'LB': 'Lug‘at boyligi', 'US': 'Til birliklari uslubiyati', 'GR': 'Grammatika',
 'PU': 'Punktuatsiya', 'AD': 'Adabiyot nazariyasi va adabiyot tarixi', 'OQ': 'O‘qish savodxonligi',
 'MO': 'Moslashtirish (mavzular doirasida)', 'LT': 'Lingvistik va badiiy tahlil', 'YS': 'Yozma savodxonlik'}
S = [
 (1,'IM','Y-1','1,1','So‘zlar imlosi: arabiy-forsiy o‘zlashmalar (ta-, mu-, -iy), qo‘sh undosh, tutuq belgisi, baynalmilal so‘zlar.','Qatordagi uch so‘zdan bittasida mayda xato bo‘ladi (taasurot → taassurot, murojatnoma → murojaatnoma, minerall → mineral). Tutuq belgisi ortiqcha yoki tushib qolgan so‘zlar.'),
 (2,'IM','Y-1','1,1','Qo‘shib, ajratib va chiziqcha bilan yozish: juft va takroriy so‘zlar, -u/-yu, izofali birikmalar; ba’zan raqamlangan imlo bandlariga moslash.','«baxt-u saodat» va «tarjimayi hol» kabi izofa va juft so‘zlar; «o‘z-o‘zidan» – «o‘zidan-o‘zi» farqi; qoidaga o‘xshash, lekin lug‘atda boshqacha yoziladigan so‘zlar.'),
 (3,'LB','Y-1','1,1','So‘zning o‘z va ko‘chma ma’nosi, ko‘p ma’noli so‘z gap ichida.','Ko‘chma ma’no o‘z ma’noga o‘xshab ko‘rinadi («ochiq deraza» – o‘z ma’no; «ochiq qoldi», «ochiq ifoda» – ko‘chma). So‘zni gapdan uzib o‘qish xatoga olib keladi.'),
 (4,'LB','Y-1','1,7','Ma’nodoshlik qatori (sinonimlar), so‘zning leksik tahlili.','Uyadosh yoki zid ma’noli juftni sinonim deb tanlash; faqat bitta kontekstda almashadigan so‘zlar.'),
 (5,'US','Y-1','1,1','Qo‘shimcha qo‘llash bilan bog‘liq uslubiy xato (ortiqcha yoki noo‘rin qo‘shimcha).','Savol ko‘pincha inkor shaklida: «xatolik mavjud EMAS». Ortiqcha qo‘shimchali so‘zlar tabiiy eshitiladi: sersamaradorlik, bo‘yoqdorlilik, nopisandsizlik.'),
 (6,'US','Y-1','1,1','So‘zning kontekstual ma’nosi va uslubiy bo‘yog‘i, paronim va evfemizmlar.','Ijobiy va salbiy bo‘yoqni farqlamaslik (g‘urur – «iftixor» va «kibr» ma’nolari). Variantlarning hammasida so‘z bir xil, farq faqat kontekstda.'),
 (7,'GR','Y-1','1,7','So‘z tarkibi: so‘z yasovchi, lug‘aviy shakl yasovchi va sintaktik shakl yasovchi qo‘shimchalar; morfem tahlil.','Bir qo‘shimcha turli vazifada keladi (-chi, -lar, -dagi). «Nechta hukm to‘g‘ri?» formati – bitta hukmni noto‘g‘ri baholash butun javobni buzadi.'),
 (8,'GR','Y-1','2,5','Fe’l shakllari: mayl, sifatdosh, ko‘makchi fe’lli so‘z qo‘shilmasi, qo‘shma fe’l, sof fe’l; bir necha parchada umumiy shaklni topish.','Ko‘makchi fe’lli qo‘shilma bilan qo‘shma fe’lni adashtirish; otlashgan sifatdoshni ot deb olish; har uchala parchada bo‘lishi shartini unutish.'),
 (9,'GR','Y-1','1,7','Ko‘makchi va kelishikning mazmuniy munosabati (fikr mavzusi, vosita, yo‘nalish, tarz).','«xususida», «haqida» – fikr mavzusi; «bilan» – vosita yoki birgalik. Ma’nodosh ko‘makchilar chalg‘itadi.'),
 (10,'GR','Y-1','1,7','Gap bo‘laklari va tobelanish: hol turlari, to‘ldiruvchi, aniqlovchi, ot va fe’l kesim.','Maqsad holi bilan to‘ldiruvchini, ot kesim bilan fe’l kesimni farqlamaslik; «to‘g‘ridan to‘g‘ri tobelangan» degan nozik so‘z.'),
 (11,'GR','Y-1','1,7','So‘zlarning mazmun va grammatik bog‘lanishi (so‘z birikmasi).','Yonma-yon turgan, lekin grammatik bog‘lanmagan so‘zlar variantga kiritiladi («qadimiy Sharq»).'),
 (12,'PU','Y-1','2,5','Tinish belgilari: tire, vergul, ikki nuqta; bir xil qoida asosida qo‘yilgan belgilarni topish.','Ega–kesim orasidagi tire, ko‘chirma gapdagi tire, umumlashtiruvchi so‘zdan oldingi tire va izohlovchi tire bir-biriga o‘xshaydi.'),
 (13,'AD','Y-1','1,7','Mumtoz bayt qofiyasi: raviy, radif, mutlaq va muqayyad qofiya.','Radifni qofiya deb olish; raviyni noto‘g‘ri belgilash (radifdan oldingi oxirgi takrorlanuvchi tovush).'),
 (14,'AD','Y-1','1,7','She’riy san’atlar: tashbeh, tashxis, husni ta’lil, tardi aks, tazod va boshqalar.','Husni ta’lilni mubolag‘a deb o‘qish; tashbehda kim kimga qiyoslanganini almashtirish.'),
 (15,'AD','Y-1','1,7','Mustaqil o‘qish asari – asosiy g‘oya (namunada «Ot egasi»).','G‘oyani mavzu yoki syujet bilan almashtirish. 2026-yil 1-apreldan ro‘yxat yangilangan – eski ro‘yxatdagi asarlarga ham, yangisiga ham tayyor turish kerak.'),
 (16,'AD','Y-1','1,7','Roman voqealari va tarixiy fon (namunada «Kecha va kunduz»).','«Qalamga OLINMAGAN» degan inkor savol; boshqa romandagi voqeani aralashtirish.'),
 (17,'AD','Y-1','1,7','Asar voqealari to‘g‘ri yoki XATO izohlangan javob (namunada «Ikki eshik orasi»).','Davrlarni adashtirish (urush, zilzila, mustaqillik yillari); qisman to‘g‘ri izoh.'),
 (18,'OQ','Y-1','1,7','Ilmiy yoki publitsistik matn: mazmunga mos to‘g‘ri shakllantirilgan gap.','Variantda matndagi so‘zlar bor, lekin munosabat buzilgan (hajm o‘rniga massa, «barcha», «doimo» kabi kuchaytiruvchilar).'),
 (19,'OQ','Y-1','1,7','Raqamlangan gaplardan qaysi biri matnning mazmuniy tuzilishida uslubiy xato yuzaga keltirgan.','Mazmunan to‘g‘ri, lekin mantiqiy izchillikni buzgan (o‘rinsiz, takror yoki qarama-qarshi) gapni topish kerak – faktdagi xatoni emas.'),
 (20,'OQ','Y-1','1,7','Matn mazmunida aks etgan ma’lumot.','Umumiy bilimga ko‘ra to‘g‘ri, ammo matnda yo‘q ma’lumot; raqam va solishtirmalardagi kichik o‘zgartirishlar.'),
 (21,'OQ','Y-1','1,7','To‘g‘ri ifodalangan ma’lumot, sabab–oqibat munosabati.','Sabab va oqibat o‘rni almashtiriladi; matnda bog‘lanmagan ikki faktni bog‘lab ko‘rsatish.'),
 (22,'OQ','Y-1','1,7','Faraz, xulosa yoki muallif nuqtayi nazari (qaysi faraz isbotlangan).','«Taxmin qilingan», «aniqlangan», «noto‘g‘ri chiqqan» kabi so‘zlarga e’tibor bermaslik.'),
 (23,'OQ','Y-1','1,1','Badiiy matn (nasr yoki drama): asar nomi orqali ifodalangan badiiy maqsad.','Nomni so‘zma-so‘z talqin qilish; ramziy ma’noni bitta qahramonga bog‘lab qo‘yish.'),
 (24,'OQ','Y-1','1,1','Obrazga mos ta’rif (birinchi qahramon).','Ta’rifning bir qismi to‘g‘ri, ikkinchi qismi xato bo‘lgan variantlar («sadoqatli, lekin mehrsiz»).'),
 (25,'OQ','Y-1','1,1','Obrazga mos ta’rif (ikkinchi qahramon).','Qahramonning tashqi so‘ziga ishonib, ichki maqsadini e’tiborsiz qoldirish.'),
 (26,'OQ','Y-1','1,1','Raqam bilan ajratilgan qismda qahramon holati.','Remarka (qavs ichidagi izoh)ni o‘qimay javob berish; holatning sababini adashtirish.'),
 (27,'OQ','Y-1','1,1','Raqamlangan gapdagi uslubiy ma’no: kinoya, kesatiq, ta’na, qahr.','Kinoyani jahl yoki ta’na deb o‘qish. Muallif niyatiga oid savollar bahsli bo‘lishi mumkin (UzA, 07.05.2026).'),
 (28,'OQ','Y-1','2,5','Mumtoz g‘azal: matla’ haqidagi hukm (ko‘pincha NOTO‘G‘RI hukm).','Lug‘atdagi izohni o‘qimaslik; kimga (oshiq, yor, ko‘ngil) qiyoslanganini almashtirish.'),
 (29,'OQ','Y-1','2,5','Bayt mazmunida AKS ETMAGAN fikr.','Inkor savol: uchta variant baytda bor; qolgani baytga yaqin, lekin unda yo‘q.'),
 (30,'OQ','Y-1','2,5','Bayt mazmunining to‘g‘ri izohi.','Sabab–natijani teskari berish (xazon – barg qizarishi – qon tusi).'),
 (31,'OQ','Y-1','2,5','G‘azaldagi o‘xshatishlar: qaysi o‘xshatish mavjud EMAS.','Bir baytdagi obrazni boshqa baytdagi obraz bilan qo‘shib yuborish.'),
 (32,'OQ','Y-1','2,5','Hikmatli bayt (ko‘pincha 8-bayt yoki maqta’)da AKS ETMAGAN fikr.','Umumiy axloqiy to‘g‘ri fikr, lekin baytda aytilmagan («o‘zingga bino qo‘yma»).'),
 (33,'MO','Y-2','1,7','Gap va sintaktik tahlil izohini moslash (atov gap, to‘liqsiz gap, shaxsi umumlashgan/noma’lum gap, kiritmali gap, ikki bosh bo‘lakli gap).','Olti izohdan uchtasi ortiqcha. Undalmali atov gap va so‘z-gapni adashtirish.'),
 (34,'MO','Y-2','1,7','Moslash (davomi).','Ritorik so‘roq gapni oddiy so‘roq gap deb olish; egasi yashiringan gapni shaxsi noma’lum deb belgilash.'),
 (35,'MO','Y-2','1,7','Moslash (davomi).','Ko‘chirma gapli qo‘shma gap ichidagi to‘liqsiz gapni ko‘rmaslik («Vatandan!»).'),
 (36,'LT','O-1','1,7','Uch birikmaga mos keladigan bitta ko‘p ma’noli so‘zni yozish.','Imlo xatosi yoki ortiqcha so‘z yozilsa – 0 ball. So‘z uchala birikmaga ham mos kelishi shart.'),
 (37,'LT','O-1','2,5','Gapdagi tinish belgilarining ketma-ketligini yozish (ko‘chirma gap, asar nomi qo‘shtirnog‘i, ikki nuqta, vergul).','Asar nomi qo‘shtirnog‘ini va kirish so‘zdan keyingi vergulni tushirib qoldirish; tartibni buzish.'),
 (38,'LT','O-1','1,7','Gapdagi qo‘shimcha bilan bog‘liq uslubiy xatoni topib yozish.','Uyushiq qatordagi nisbat yoki shakl nomutanosibligini ko‘rmaslik («qalban ulg‘ayadigan»).'),
 (39,'LT','O-1','1,7','Sintaktik tahlil: qaysi gap bo‘lagi uyushganini yozish.','Izohlovchi va ajratilgan bo‘lakni uyushiq bo‘lak deb olish.'),
 (40,'LT','O-1','2,5 (1,2+1,3)','a) tobe bog‘langan so‘z; b) teng bog‘langan so‘z.','Ajratilgan so‘z qaysi so‘zga tobelanganini emas, unga tobelanganini yozish.'),
 (41,'LT','O-1','1,7 (0,8+0,9)','Gaplarni grammatik vosita bilan bog‘lash va hosil bo‘lgan qo‘shma gap turini aytish.','Bog‘lovchini to‘g‘ri tanlab, gap turini noto‘g‘ri atash (ergashgan / bog‘langan / bog‘lovchisiz).'),
 (42,'LT','O-1','1,7 (0,8+0,9)','Ajratilgan so‘z yordamida yuzaga kelgan ikki she’riy san’at (talmeh, tashbeh, tanosub va b.).','Bitta san’atni topib, ikkinchisini yozmaslik; nomini noto‘g‘ri yozish.'),
 (43,'LT','O-1','1,7 (0,8+0,9)','Qofiya tahlili: raviy va raviy o‘rniga ko‘ra qofiya turi.','Raviyni qofiyadosh so‘z oxiridagi har qanday tovush deb olish; mutlaq va muqayyadni adashtirish.'),
 (44,'LT','O-1','1,7 (0,8+0,9)','Qit’a, ruboiy yoki tuyuq: mazmuni (illat va fazilat) yoki janri va unga asos san’at (tuyuq – tajnis).','Janrni vazn va qofiyalanishdan emas, mavzudan aniqlashga urinish.'),
 (45,'YS','O-2','24','Esse: vaziyat yuzasidan ikki qarash va shaxsiy fikr, publitsistik uslubda; kirish, kamida 3 xatboshili asosiy qism, xulosa.','Mavzudan chetga chiqish, 100 so‘zdan kam yoki ko‘chirilgan matn – 2 ball. Reja va epigraf qo‘yilmaydi. Badiiy yoki so‘zlashuv uslubiga o‘tib ketish, bitta qarashni yoritmaslik, fikr takrori.'),
]

# ---------- 2. Savollar ----------
items = json.load(open(W + '/ochiq/savollar.json', encoding='utf-8'))
MANBA = {
 'r0': ('BMBA rasmiy namunaviy test', 'Rasmiy', 'https://api.infoedu.uz/wp-content/uploads/2026/03/ona_tili.pdf', 'Bilim va malakalarni baholash agentligi namunasi; nusxalari infoedu.uz (02.03.2026) va oliygoh.uz (24.02.2025) — fayllar aynan bir xil (md5 mos).'),
 'r2': ('«Oktabr imtihonida tushgan testlar»', 'Ochiq kanal (eslab tiklangan)', 'https://t.me/ONA_TILI_MILLIY_SERTIFIKAT_1/7644', 'Imtihondan keyin o‘quvchi va ustozlar xotirasidan tiklangan; rasmiy emas, kalit yo‘q.'),
 'r5': ('«Ona tili va adabiyot fani namunaviy testi» (BMBA T-151 belgili)', 'Ochiq kanal', 'https://t.me/Onatili_Izamov/10034', 'Kanal ustozi tayyorlagan/tarqatgan variant; rasmiyligi tasdiqlanmagan.'),
 'r8': ('«Aprel imtihonida tushgan savollar»', 'Ochiq kanal (eslab tiklangan)', 'https://t.me/milliy_setifikat_ona_tili/403', 'Eslab tiklangan; rasmiy emas, kalit yo‘q.'),
}
for it in items:
    m = it['matn'].strip()
    it['holat'] = 'OK' if len(m) >= 60 else ('Matn PDF’da (avtomatik ajratilmadi)' if len(m) < 15 else 'Qisqa — asl PDF bilan solishtiring')
by_n = {}
for it in items: by_n.setdefault(it['n'], []).append(it)

# ---------- 3. Esse mavzulari (ochiq manba) ----------
et = open(W + '/ochiq/t1.txt', encoding='utf-8', errors='ignore').read().replace('\f', '\n')
et = re.sub(r'[ \t]+', ' ', et)
esse = []
for blk in re.split(r'(?m)^\s*\d{1,2}\.\s', et)[1:]:
    blk = ' '.join(x.strip() for x in blk.strip().splitlines() if x.strip())
    mm = re.match(r'(.{0,90}?(?:mavzusi|essesi)\s*:)\s*(.*)', blk)
    esse.append((mm.group(1)[:-1].strip(), mm.group(2)) if mm else ('', blk))

# ---------- 4. Manbalar ----------
SRC = [
 ('Rasmiy', 'Ona tili va adabiyot fanidan milliy test tizimi uchun test varianti tafsiloti (spetsifikatsiya)', 'gov.uz / BMBA, 12.12.2025', 'https://api-portal.gov.uz/uploads/165/2025/12/12/4c14ca4d-3a55-dea7-c097-e8b6d073f9b2_media_.pdf', '45 topshiriq, 180 daqiqa, bo‘limlar, turlar, Rash modeli, o‘qish ro‘yxati'),
 ('Rasmiy', 'Ona tili va adabiyot fanidan namunaviy test topshiriqlari', 'BMBA; nusxa infoedu.uz 02.03.2026', 'https://api.infoedu.uz/wp-content/uploads/2026/03/ona_tili.pdf', '45 ta savol, har biriga ball (jami 100)'),
 ('Rasmiy', 'O‘sha namunaning ikkinchi nusxasi', 'oliygoh.uz, 24.02.2025', 'https://static.oliygoh.uz/uploads/7/ona_tili.pdf', 'md5 bir xil — ikkinchi tasdiq'),
 ('Rasmiy', 'Yozma ish (esse)ni baholash mezoni', 'gov.uz / BMBA', 'https://api-portal.gov.uz/uploads/165/2025/09/29/20f52b2f-91dd-0fe0-d551-55af03471120_media_.pdf', '12 mezon × 2 ball = 24 ball'),
 ('Rasmiy', 'Yozma ishni baholashga qo‘yiladigan talablar (Ilmiy-metodik kengash, 21.11.2024)', 'gov.uz / BMBA', 'https://api-portal.gov.uz/uploads/165/2025/04/28/67c5d87f-b084-f1f5-751a-136dd1160aa0_media_.pdf', 'Esse talablari'),
 ('Rasmiy sahifa', 'BMBA «Yozma ishni baholash mezoni» bo‘limi', 'gov.uz', 'https://gov.uz/oz/uzbmb/sections/view/49487', 'Mezon fayllari ro‘yxati'),
 ('OAV', 'Talimxabarlari: barcha fanlar spetsifikatsiyalari (30.11.2026)', 'talimxabarlari.uz', 'https://talimxabarlari.uz/84338/', 'Ona tili tafsiloti t.me/talimxabarlari_fayllar/2663 da rasm ko‘rinishida — yangi tahrir ekanini tekshirib bo‘lmadi'),
 ('OAV', '«Test, talqin va adolat…» (UzA, 07.05.2026)', 'uza.uz', 'https://uza.uz/ar/posts/test-talqin-va-adolat-ona-tili-va-adabiyot-fanidan-milliy-sertifikat-sinovidagi-bahsli-zhihatlar_854835', '23–27 badiiy matn, 28–32 g‘azal — tuzilmaning ikkinchi tasdig‘i; bahsli savol turlari'),
 ('Ochiq kanal', '«Oktabr imtihonida tushgan testlar»', 'Telegram', 'https://t.me/ONA_TILI_MILLIY_SERTIFIKAT_1/7644', '45 ta savol (eslab tiklangan)'),
 ('Ochiq kanal', '«Ona tili va adabiyot fani namunaviy testi» (T-151)', 'Telegram', 'https://t.me/Onatili_Izamov/10034', '44 ta savol'),
 ('Ochiq kanal', '«Aprel imtihonida tushgan savollar»', 'Telegram', 'https://t.me/milliy_setifikat_ona_tili/403', '44 ta savol (eslab tiklangan)'),
 ('Ochiq kanal', '«Tushgan esselar ro‘yxati»', 'Telegram', 'https://t.me/ONA_TILI_MILLIY_SERTIFIKAT_1/7619', 'Esse mavzulari (2026)'),
 ('Ochiq kanal — kiritilmadi', '«Tushgan testlar aprel–may», «Tushgan badiiy matn 25-aprel», «Tushgan g‘azal (26.01.2026)»', 'Telegram', 'https://t.me/milliy_setifikat_ona_tili/442 ; /344 ; https://t.me/Ona_tili_Milliy_sertifikatlar/11107', 'Skan (rasm) PDF — OCR sifati yetarli emas, keyingi bosqichda qo‘lda kiritiladi'),
 ('Ochiq kanal — kiritilmadi', '«Yangi BMBA testi 1»', 'Telegram', 'https://t.me/Onatili_Izamov/9237', 'Eski blok-test (61–90) formati — MS raqamlariga mos emas'),
]

EIZ = [
 'Spetsifikatsiya jadvalida «Grammatika — 6 ta» deb yozilgan, lekin raqamlar 7–11 (5 ta), 12 – punktuatsiya. 5 deb olinganda jami 45 ga to‘g‘ri keladi; rasmiy namuna ham shunday (7–11 grammatika, 12 tire). Hujjatdagi xato bo‘lishi mumkin.',
 'Natija Rash modeli bilan hisoblanadi. Namunadagi ballar (1,1 / 1,7 / 2,5 / esse 24; jami 100) — taxminiy og‘irlik, yakuniy ball emas.',
 'Rasmiy test variantlari e’lon qilinmaydi. Ochiq kanallardagi «tushgan testlar» xotiradan tiklangan: matn va variantlar asl testdan farq qilishi mumkin, javob kalitlari yo‘q. Ular tahlil uchun, bazaga faqat ustoz tekshiruvidan keyin.',
 'uzbmb.uz serverlarimizdan ochilmadi (ulanish uzildi). Shu sababli savollar bo‘yicha rasmiy statistika (saytga_ms_ona_tili_klass*.pdf) olinmadi — keyingi bosqichda qo‘lda yuklab berish so‘raladi.',
 'Alifbo: 2025-12 tafsilot va 2026-03 namuna amaldagi lotin yozuvida (o‘, g‘, sh, ch). Yangi alifboda (Ö, Ğ, Ş, Ç) MS materiali rasmiy manbalarda topilmadi.',
 'Savollar PDF’dan avtomatik ajratilgan: matn ustunlari aralashgan joylar «Holat» ustunida belgilangan. Matnga asoslangan savollar (18–32) uchun umumiy matn ko‘pincha oldingi savol katagida turadi.',
]

# ---------- XLSX ----------
wb = Workbook()
hdr = PatternFill('solid', fgColor='1F3A5F'); hf = Font(bold=True, color='FFFFFF')
thin = Side(style='thin', color='C8CED6'); brd = Border(left=thin, right=thin, top=thin, bottom=thin)
wrap = Alignment(wrap_text=True, vertical='top')
def sheet(ws, head, rows, widths):
    ws.append(head)
    for c in ws[1]: c.fill = hdr; c.font = hf; c.alignment = Alignment(wrap_text=True, vertical='center'); c.border = brd
    for r in rows: ws.append(list(r))
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment = wrap; c.border = brd
    for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = 'B2'; ws.auto_filter.ref = ws.dimensions

ws = wb.active; ws.title = 'Spetsifikatsiya'
cnt = lambda n, k: sum(1 for x in by_n.get(n, []) if x['manba'] == k)
sheet(ws, ['№', 'Bo‘lim', 'Test turi', 'Namunadagi ball', 'Nima so‘raladi', 'Tipik tuzoqlar', 'Rasmiy namuna', 'Ochiq manbalar', 'Jami savol'],
      [(n, B[b], t, bl, q, tz, cnt(n, 'r0'), sum(cnt(n, k) for k in ('r2', 'r5', 'r8')), len(by_n.get(n, []))) for n, b, t, bl, q, tz in S],
      [5, 22, 9, 11, 48, 60, 10, 10, 9])

ws = wb.create_sheet('Savollar')
rows = []
for n, b, t, bl, *_ in S:
    for it in sorted(by_n.get(n, []), key=lambda x: x['manba']):
        nm, tur, url, _ = MANBA[it['manba']]
        rows.append((n, B[b], t, it['ball'] or (bl if it['manba'] == 'r0' else ''), it['matn'], nm, tur, url, it['holat'], '', ''))
sheet(ws, ['№', 'Bo‘lim', 'Tur', 'Ball (namuna)', 'Savol matni (variantlar bilan)', 'Manba', 'Manba turi', 'Havola', 'Holat', 'To‘g‘ri javob (ustoz)', 'Izoh / tahlil'],
      rows, [5, 18, 7, 9, 80, 26, 16, 30, 18, 14, 30])

ws = wb.create_sheet('Esse')
er = [('Mezon', 'Esse baholash mezoni: 12 band × 2 ball = 24 ball. Bloklar: topshiriq talablari (1–3), matn yaxlitligi (4–6), savodxonlik (7–8), til birliklari uslubiyati (9–10), lug‘at boyligi (11–12). Mavzuga mos bo‘lmasa, 100 so‘zdan kam bo‘lsa yoki ko‘chirilgan bo‘lsa — 2 ball; yozilmasa — 0.', 'Rasmiy', SRC[3][3])]
er.append(('Rasmiy namuna', 'Televideniyedagi reklamalarga salbiy va ijobiy munosabat (publitsistik uslubda).', 'Rasmiy', SRC[1][3]))
for when, txt in esse: er.append((when or 'Tushgan mavzu', txt, 'Ochiq kanal (eslab tiklangan)', SRC[11][3]))
sheet(ws, ['Qachon', 'Mavzu / mazmun', 'Manba turi', 'Havola'], er, [32, 90, 22, 36])

ws = wb.create_sheet('Manbalar')
sheet(ws, ['Turi', 'Hujjat', 'Nashr / sana', 'Havola', 'Nima olindi'], SRC, [20, 50, 24, 60, 45])
ws = wb.create_sheet('Eslatmalar')
sheet(ws, ['#', 'Eslatma'], [(i + 1, e) for i, e in enumerate(EIZ)], [4, 120])

xl = N + '/OnaTili_MS_spetsifikatsiya_mock_tahlil.xlsx'; wb.save(xl)

# ---------- PDF (HTML -> LibreOffice) ----------
e = lambda s: html.escape(str(s)).replace('\n', '<br>')
H = ['''<html><head><meta charset="utf-8"><style>
body{font-family:'DejaVu Sans';font-size:9pt;color:#1b2430}
h1,h2,h3{font-family:'DejaVu Sans'} h1{font-size:17pt;color:#1F3A5F;margin:0 0 4px} h2{font-size:12.5pt;color:#1F3A5F;border-bottom:2px solid #1F3A5F;margin-top:16px}
h3{font-size:10.5pt;color:#1F3A5F;margin:12px 0 4px}
table{border-collapse:collapse;width:100%} td,th{border:1px solid #b9c2cc;padding:3px 4px;vertical-align:top}
th{background:#1F3A5F;color:#fff} .q{font-size:8.3pt} .m{color:#5b6b7c;font-size:8pt} .box{background:#eef3f8;padding:6px;border:1px solid #c9d6e3}
</style></head><body>''']
H.append('<h1>Ona tili va adabiyot — Milliy sertifikat</h1><p class="m">Spetsifikatsiya bo‘yicha savollar xaritasi va mock savollar to‘plami · tayyorlandi: ' + datetime.date.today().strftime('%d.%m.%Y') + ' · UZZEHN</p>')
tot = len(items); off = cnt_all = sum(1 for x in items if x['manba'] == 'r0')
H.append('<div class="box"><b>Qisqacha.</b> Test 45 topshiriqdan iborat, vaqt 180 daqiqa. 1–32 – bitta javobli yopiq test, 33–35 – moslashtirish, 36–44 – qisqa yozma javob (a/b), 45 – esse. Natija Rash modeli bilan hisoblanadi. To‘plamda ' + str(tot) + ' ta savol: ' + str(off) + ' tasi BMBA rasmiy namunasidan, qolgani ochiq kanallardagi uchta variantdan, har biri MS raqamiga biriktirilgan.</div>')
H.append('<h2>1. Savol raqamlari xaritasi</h2><table><tr><th>№</th><th>Bo‘lim</th><th>Tur</th><th>Ball*</th><th>Nima so‘raladi</th><th>Tipik tuzoqlar</th><th>Savol</th></tr>')
for n, b, t, bl, q, tz in S:
    H.append(f'<tr><td valign="top"><b>{n}</b></td><td valign="top">{e(B[b])}</td><td>{t}</td><td>{e(bl)}</td><td>{e(q)}</td><td>{e(tz)}</td><td>{len(by_n.get(n, []))}</td></tr>')
H.append('</table><p class="m">* Ball — rasmiy namunadagi og‘irlik (jami 100). Yakuniy ball Rash modeli bilan hisoblanadi.</p>')
H.append('<h2>2. Esse (45-topshiriq)</h2><p>' + e(er[0][1]) + '</p><h3>Tushgan mavzular (ochiq manba)</h3><ol>' + ''.join(f'<li><b>{e(w)}</b> {e(x)}</li>' for w, x in esse) + '</ol>')
H.append('<h2>3. Eslatmalar</h2><ol>' + ''.join(f'<li>{e(x)}</li>' for x in EIZ) + '</ol>')
H.append('<h2>4. Manbalar</h2><table><tr><th>Turi</th><th>Hujjat</th><th>Havola</th><th>Nima olindi</th></tr>' + ''.join(f'<tr><td>{e(a)}</td><td>{e(b_)}<br><span class="m">{e(c)}</span></td><td class="m">{e(d)}</td><td>{e(f)}</td></tr>' for a, b_, c, d, f in SRC) + '</table>')
H.append('<h2 style="page-break-before:always">5. Savollar raqamlar bo‘yicha</h2><p class="m">R – BMBA rasmiy namunasi; O1 – «Oktabr imtihonida tushgan»; O2 – «T-151 namunaviy»; O3 – «Aprel imtihonida tushgan». Ochiq manbalar eslab tiklangan, kalitsiz.</p>')
TAG = {'r0': 'R', 'r2': 'O1', 'r5': 'O2', 'r8': 'O3'}
for n, b, t, bl, q, tz in S:
    H.append(f'<h3>{n}-savol · {e(B[b])} · {t}</h3><p class="m">{e(q)}</p><table>')
    for it in sorted(by_n.get(n, []), key=lambda x: x['manba']):
        H.append(f'<tr><td style="width:28px"><b>{TAG[it["manba"]]}</b></td><td class="q">{e(it["matn"][:1800])}' + (f'<br><span class="m">[{e(it["holat"])}]</span>' if it['holat'] != 'OK' else '') + '</td></tr>')
    H.append('</table>')
H.append('</body></html>')
hp = N + '/OnaTili_MS_spetsifikatsiya_mock_tahlil.html'; open(hp, 'w', encoding='utf-8').write(''.join(H))
r = subprocess.run(['soffice', '--headless', '--convert-to', 'pdf:writer_web_pdf_Export', '--outdir', N, hp], capture_output=True, text=True, timeout=150)
print(r.stdout[-300:], r.stderr[-300:])
print(subprocess.run(f'ls -la {N}; pdfinfo {N}/*.pdf | grep Pages', shell=True, capture_output=True, text=True).stdout)
print('savollar', tot, 'esse', len(esse), 'holat!=OK', sum(1 for x in items if x['holat'] != 'OK'))
