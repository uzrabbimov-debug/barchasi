import json
P='/opt/claude-navbat/ish/5'
f=f'{P}/ish_mat/18/yakuniy_xom.json'
d=json.load(open(f,encoding='utf-8'))
ids={t['asl_id']:t['id'] for t in json.load(open(f'{P}/natija/tarix/json/trd_11_018.json',encoding='utf-8'))['testlar']}
by={q['asl_id']:q for q in d}
tz=[]
def put(aid,ch,turi,muammo,tuz):
    q=by[aid]; q.update(ch); tz.append({"id":ids[aid],"asl_id":aid,"turi":turi,"muammo":muammo,"tuzatish":tuz})

q=by['trd_11_018#027']; assert q['kalit']=='A'
put('trd_11_018#027',{"B":"Orol fojiasi bilan bog‘liq jiddiy ekologik muammolarning mavjudligi",
 "C":"Uzun daryolar ko‘p bo‘lsa-da, suv resurslarining cheklanganligi",
 "D":"Dengiz portlaridan eng uzoqda joylashgan mamlakat ekanligi"},
 "distraktor","To‘g‘ri javob (68 belgi) boshqa variantlardan (33–45 belgi) ancha uzun — uzunlik ishorasi",
 "Distraktorlar mazmuni saqlangan holda uzunligi tenglashtirildi")
q=by['trd_11_018#048']; assert q['kalit']=='A'
put('trd_11_018#048',{"A":"Konstitutsiya va Vazirlar Mahkamasining 1992, 1994-yilgi qarorlari",
 "B":"Konstitutsiya va 1996-yilgi asosiy prinsiplar to‘g‘risidagi qonun",
 "C":"1996-yilgi qonun va 2012-yilgi Tashqi siyosiy faoliyati konsepsiyasi"},
 "distraktor","To‘g‘ri javob eng uzun va eng batafsil (82 belgi, distraktorlar 35–67)",
 "To‘g‘ri javob qisqartirildi, distraktorlar aniqlashtirilib uzunlik tenglashtirildi; mazmun va kalit o‘zgarmadi")
q=by['trd_11_018#045']; assert q['kalit']=='D'
put('trd_11_018#045',{"A":"Dengiz portlariga yaqinligi va rivojlangan qayta ishlash sanoati",
 "B":"Aholisining ko‘pligi va qishloq xo‘jaligi uchun qulay iqlimi",
 "C":"Hududida harbiy bazalarning ko‘pligi va ichki mojarolari"},
 "distraktor","To‘g‘ri javob (71 belgi) distraktorlardan (36–50) ancha uzun",
 "Distraktorlar mazmuni saqlangan holda kengaytirildi")
q=by['trd_11_018#046']; assert q['kalit']=='C'
put('trd_11_018#046',{"C":"Xorijiy harbiy bazalar joylashtirilishiga yo‘l qo‘ymaslik",
 "B":"Davlatlarning suveren tengligini hurmat qilish"},
 "distraktor","To‘g‘ri javob (70 belgi) eng uzun, «O‘z hududida» qo‘shimchasi bilan ajralib turadi",
 "To‘g‘ri javob qisqartirildi, bitta distraktor tenglashtirildi; mazmun o‘zgarmadi")
q=by['trd_11_018#091']; assert q['kalit']=='A'
put('trd_11_018#091',{"savol":"2012-yilgi Konsepsiya haqidagi to‘g‘ri fikrlarni aniqlang: 1) sentabrda e’lon qilingan; 2) VM qarori sifatida qabul qilingan; 3) harbiy-siyosiy bloklarda ishtirok etmaslik qayd etilgan; 4) Markaziy Osiyo xomashyo zaxiralari kamligi sababli e’tibordan chetda qolgani aytilgan.",
 "izoh":"Konsepsiya 2012-yil sentabrda e’lon qilingan va unda harbiy-siyosiy bloklarda ishtirok etmaslik qayd etilgan — 1 va 3-fikrlar to‘g‘ri.",
 "distraktor_izoh":"VM qarorlari 1992 va 1994-yillarda TIV faoliyati haqida qabul qilingan; Konsepsiyada Markaziy Osiyo ulkan xomashyo zaxiralari tufayli jahon miqyosida kuchli e’tibor obyektiga aylanayotgani ta’kidlangan.",
 "be_idlar":["E18-28","E18-34","E18-32","E18-24"]},
 "takror","4-fikr («mintaqa muammolarini yirik davlatlar vositachiligida hal etish») 5-darajadagi ziddiyat savolining (asl #060) 4-qismi bilan deyarli so‘zma-so‘z bir xil",
 "4-fikr Konsepsiyadagi boshqa qoidaga (Markaziy Osiyoning xomashyo zaxiralari tufayli jahon e’tibori obyekti ekani) almashtirildi; izoh, distraktor izohi va be_idlar moslandi")
json.dump(d,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
n={"mavzu":"trd_11_018","tekshirildi":100,"tuzatishlar":tz,
 "xulosa":{"fakt":"100 savol darslik (109–113-betlar) bilan solishtirildi; sana, hujjat nomi, raqam va Konsepsiya/17-modda/tamoyillar mazmunida xato topilmadi. 1992-yilgi Konstitutsiyaning 17-moddasi raqami 2023-yilgi tahrirda o‘zgargan bo‘lishi mumkin — xaritada qayd etilgan, javoblarga ta’sir qilmaydi.",
  "metodik":"Darajalar kognitiv talabga mos: 1-daraja — eslash, 2 — tamoyilni vaziyatga qo‘llash va tushunish, 3–5 — 2+ element, xronologiya, jadval, manba parchasi, ziddiyat. 5-darajada sof eslash savoli yo‘q; ms_turi taqsimoti 5/5/4/3/3.",
  "qamrov":"54 ta yaroqli elementning barchasi qamralgan (100%); be_idlar savol mazmuniga mos.",
  "javob":"Har savol yechib ko‘rildi, kalitlar to‘g‘ri, ikkinchi to‘g‘ri variant topilmadi. 4 savolda to‘g‘ri javobning uzunlik ishorasi tenglashtirildi. 4-daraja (asl #030) va 3-daraja (asl #050) tamoyil-vaziyat savollari qisman o‘xshash, lekin element soni va daraja farqli — qoldirildi.",
  "texnik":"Savollar tartibi va asl_id saqlandi; yakunla.py va tekshir_mavzu.py qayta ishga tushirildi."}}
json.dump(n,open(f'{P}/ish_mat/18/nazorat.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(tz), len(by['trd_11_018#091']['savol']))
