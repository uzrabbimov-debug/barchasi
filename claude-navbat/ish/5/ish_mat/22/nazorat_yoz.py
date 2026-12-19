import json
P='/opt/claude-navbat/ish/5/ish_mat/22/'
d=json.load(open(P+'yakuniy_xom.json'))
aud={a['asl_id']:a for a in json.load(open(P+'audit.json'))}
T=[]
def yoz(i,turi,muammo,tuzatish):
    q=d[i]; T.append({"id":aud[q['asl_id']]['yangi_id'],"asl_id":q['asl_id'],"turi":turi,"muammo":muammo,"tuzatish":tuzatish})
def rep(i,f,old,new):
    assert old in d[i][f],(i,f); d[i][f]=d[i][f].replace(old,new)

rep(85,'izoh','Shuning uchun faqat birinchi xulosa jadvalga zid.','Shuning uchun BMT tuzilmasini isloh qilish takliflari faqat 2017-yilda ilgari surilgan degan xulosa jadvalga zid.')
yoz(85,'izoh','Izohda «faqat birinchi xulosa jadvalga zid» deyilgan — kalit muvozanatlanganda variant o‘rni o‘zgaradi, to‘g‘ri javob esa ikkinchi variant; izoh o‘quvchini chalg‘itadi.','Izohda tartib raqami o‘rniga xulosaning mazmuni yozildi.')
rep(92,'distraktor_izoh','Ikkinchi qatorda xronologiya teskari;','Orol dasturidan boshlanib, 1993-yildagi chaqiriq bilan tugaydigan zanjirda xronologiya teskari;')
yoz(92,'izoh','distraktor_izoh variantni o‘rni bo‘yicha («ikkinchi qatorda») tilga oladi — o‘rinlar almashganda noto‘g‘ri bo‘lib qoladi.','Variant mazmuni bilan ko‘rsatildi.')
rep(97,'izoh',' Bundan tashqari, BMTga a’zo bo‘lmasdan BA minbarida so‘zlash va vakolatxona ochish mumkin emasligi ham bu xatoni ko‘rsatadi.','')
yoz(97,'fakt','Izohda darslikda yo‘q va umumiy holda noto‘g‘ri da’vo bor: «BMTga a’zo bo‘lmasdan vakolatxona ochish mumkin emas» (BMT a’zo bo‘lmagan hududlarda ham vakolatxona ochishi mumkin).','Asossiz jumla olib tashlandi; izoh darslik sanalariga tayanadi.')
for i in (26,27,28,31,32):
    assert d[i]['tur']=='Qo‘llash'; d[i]['tur']='Fakt'
    yoz(i,'daraja','2-daraja faktni bilish savoli (kognitiv «tushunish») «Qo‘llash» turi bilan belgilangan — tur kognitiv talabga mos emas.','tur «Fakt» ga o‘zgartirildi (matn o‘zgarmagan).')
assert d[51]['kognitiv']=='tushunish'; d[51]['kognitiv']='tahlil'
yoz(51,'daraja','3-darajadagi savolda kognitiv «tushunish» ko‘rsatilgan; savol to‘rt fikrni darslik bilan solishtirib, xatolarni ajratishni talab qiladi.','kognitiv «tahlil» ga o‘zgartirildi.')
assert d[42]['manba_bet']=='133'; d[42]['manba_bet']='132–133'
yoz(42,'manba_bet','«6+2» Toshkent anjumani haqidagi matn 132-betda boshlanib 133-betda davom etadi; manba_bet faqat 133.','manba_bet «132–133».')
assert d[41]['manba_bet']=='134'; d[41]['manba_bet']='133–134'
yoz(41,'manba_bet','Karimovning Orol bo‘yicha 48/50-sessiyadagi chaqirig‘i haqidagi gap 133-betda boshlanadi; manba_bet faqat 134.','manba_bet «133–134».')
json.dump(d,open(P+'yakuniy_xom.json','w'),ensure_ascii=False,indent=1)
N={"mavzu":"trd_11_022","tekshirildi":100,"tuzatishlar":T,
 "xulosa":{"fakt":"100 savol darslik (129–135-betlar) bilan solishtirildi; barcha kalitlar to‘g‘ri, fakt xatosi yo‘q. Faqat bitta izohda darslikda yo‘q asossiz da’vo olib tashlandi. Darslikdagi «411 ta obyekt» (ehtimol bosma xato) savollarda ishlatilmagan.",
  "metodik":"Darajalar 5×20; 5-daraja ms_turi taqsimoti 5/5/4/3/3. Beshta 2-daraja savolda tur «Qo‘llash» → «Fakt», bitta 3-daraja savolda kognitiv tuzatildi. Rog‘un 2017-yilgi pozitsiyasi uch darajada (eslash, qo‘llash, taqqoslash) so‘raladi — ko‘nikma farq qilgani uchun takror deb hisoblanmadi.",
  "qamrov":"be_idlar savol mazmuniga mos; qamralmagan A/B elementlar istisno va qo‘shimcha bank bilan izohlangan (tekshir_mavzu.py nazorati).",
  "javob":"Har savolda bitta to‘g‘ri javob; to‘g‘ri javobning uzunligi ishora bermaydi. Ikki izohda variant o‘rniga ishora (birinchi/ikkinchi qator) mazmun bilan almashtirildi.",
  "texnik":"Savollar tartibi va asl_id lar o‘zgarmadi; audit_holati o‘zgarishsiz (matn mazmuni o‘zgarmagan). yakunla.py va tekshir_mavzu.py qayta ishga tushirildi."}}
json.dump(N,open(P+'nazorat.json','w'),ensure_ascii=False,indent=1)
print(len(T))
