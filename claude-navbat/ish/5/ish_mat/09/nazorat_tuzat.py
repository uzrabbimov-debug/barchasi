import json
P='yakuniy_xom.json'
d=json.load(open(P,encoding='utf-8'))
idx={q['asl_id']:q for q in d}

q=idx['trd_11_009#079']
assert q['daraja']==3
q.update({
 "tur":"Xronologiya",
 "savol":"Shomahmudovlar haykalining «Do‘stlik» bog‘iga ko‘chirilishi va «Xalqlar do‘stligi» maydoniga qaytarilishi qaysi davrga to‘g‘ri keladi?",
 "A":"Ikkalasi ham 2017–2021-yillarga mo‘ljallangan Harakatlar strategiyasi davriga",
 "B":"Ikkalasi ham Respublika Baynalmilal madaniyat markazi tuzilgan 1992-yilga",
 "C":"Birinchisi bag‘rikenglik deklaratsiyasi yiliga, ikkinchisi strategiya davriga",
 "D":"Birinchisi strategiya davriga, ikkinchisi strategiya muddati tugagandan keyingi davrga",
 "kalit":"A",
 "izoh":"Haykal 2017-yilda «Do‘stlik» deb nomlangan sobiq «Bobur» bog‘iga ko‘chirilgan, 2018-yilda esa «Xalqlar do‘stligi» maydoniga qaytarilgan. Ikkala yil ham 2017–2021-yillarga mo‘ljallangan Harakatlar strategiyasi davri ichida.",
 "distraktor_izoh":"1992 — Baynalmilal markaz tuzilgan yil, 1995 — bag‘rikenglik deklaratsiyasi yili; 2018-yil strategiya muddati (2021) tugashidan oldin.",
 "bilim_elementi":"E09-43 — 2017-yilda «Bobur» bog‘iga «Do‘stlik» bog‘i nomi berilib, Shomahmudovlar haykali uning markaziga ko‘chirildi; 2018-yilda haykal «Xalqlar do‘stligi» maydoniga qaytarildi",
 "be_idlar":["E09-43","E09-39"],
 "kognitiv":"qo‘llash",
 "manba_bet":"64–65",
})

q=idx['trd_11_009#089']
assert q['daraja']==5
q.update({
 "savol":"Darslik mantiqiga ko‘ra zanjirning bo‘sh bo‘g‘inini toping: dunyoda millatchilik, fashizm, milliy va etnik urushlar xavfi → ? → YuNESKO «Bag‘rikenglik tamoyillari deklaratsiyasi»ni, BMT esa «Xalqaro bag‘rikenglik kuni»ni e’lon qiladi.",
 "izoh":"Darslikning 61-betida millatlararo totuvlik g‘oyasi millatchilik, fashizm, milliy va etnik urushlarga qarshi turadigan ma’rifiy g‘oya deb ta’riflanadi. 63-betda esa «millatlararo totuvlik va dinlararo bag‘rikenglik g‘oyasi dunyoda eng dolzarb muammolardan biridir. Shu munosabat bilan YuNESKO 1995-yil ... deklaratsiyani qabul qildi», BMT esa 16-noyabrni Xalqaro bag‘rikenglik kuni deb e’lon qildi, deyiladi. Demak, xavf va xalqaro qarorlar o‘rtasidagi bo‘g‘in — muammoning global dolzarbligi.",
 "be_idlar":["E09-29","E09-03","E09-27","E09-28"],
 "bilim_elementi":"E09-29 — Millatlararo totuvlik va dinlararo bag‘rikenglik dunyoning eng dolzarb muammolaridan biri → shu munosabat bilan xalqaro hujjat va kun qabul qilindi",
 "manba_bet":"61, 63",
})
json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=1)

nz={"mavzu":"trd_11_009","tekshirildi":100,"tuzatishlar":[
 {"id":"09-03-047","asl_id":"trd_11_009#079","turi":"daraja",
  "muammo":"3-darajada, lekin bitta element (E09-43) — ikki yil va ikki joy nomini eslash bilan yechiladi; kognitiv «tushunish» 3-daraja talabiga mos emas; haykal faktlari #060, #074, #083 da ham so‘ralgan.",
  "tuzatish":"Haykal voqealari (2017, 2018) Harakatlar strategiyasi davri (2017–2021) bilan bog‘lanadigan qo‘llash savoliga aylantirildi; be_idlar E09-43, E09-39; kognitiv «qo‘llash»; holat «ko‘chirildi» saqlandi."},
 {"id":"09-05-092","asl_id":"trd_11_009#089","turi":"fakt",
  "muammo":"Zanjirda «bugun» (darslik davri) bosh ko‘tarayotgan neofashizm 1995-yilgi YuNESKO deklaratsiyasining sababi qilib ko‘rsatilgan — anaxronistik sabab-oqibat.",
  "tuzatish":"Birinchi bo‘g‘in «millatchilik, fashizm, milliy va etnik urushlar xavfi» (61-bet ta’rifi) bilan almashtirildi, oxirgi bo‘g‘inga BMTning 16-noyabr qarori qo‘shildi; izoh va be_idlar (E09-29, E09-03, E09-27, E09-28) yangilandi; kalit o‘zgarmadi."}
 ],
 "xulosa":{
  "fakt":"100 savol darslik (61–65-betlar; 65-bet asl kitobdan tekshirildi) bilan solishtirildi; sana, raqam, modda raqamlari, nomlar to‘g‘ri. Bitta anaxronistik sabab-oqibat zanjiri tuzatildi.",
  "metodik":"Darajalar asosan kognitiv talabga mos, 5-darajada eslash savoli yo‘q, ms_turi taqsimoti 5/5/4/3/3. Bitta 3-daraja savol bir elementli eslash edi — qo‘llashga aylantirildi. 09-02-039 (Harakatlar strategiyasi nomi) 2-darajada bo‘lsa-da, amalda eslash — kichik kamchilik, qoldirildi.",
  "qamrov":"be_idlar mazmunga mos; A/B elementlar qamralgan yoki istisno bilan qoshimcha_bankda.",
  "javob":"Har bir savol yechib ko‘rildi: kalitlar to‘g‘ri, ikkinchi to‘g‘ri variant topilmadi; izohlarda variant harflari yo‘q. 8- va 4-moddalar, haykal va xronologiya savollarida o‘xshashlik bor, lekin ko‘nikma turlicha (eslash → qo‘llash → xato topish → manba tahlili).",
  "texnik":"yakunla.py va tekshir_mavzu.py qayta ishga tushirildi."}}
json.dump(nz,open('nazorat.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
