import json
P="/opt/claude-navbat/ish/5/ish_mat/13/"
T=json.load(open(P+"yakuniy_xom.json",encoding="utf-8"))
AU=json.load(open(P+"audit.json",encoding="utf-8"))
X={t["asl_id"]:t for t in T}; A={a["asl_id"]:a for a in AU}

# 1) #055 — #091 bilan takror (bir xil 4 voqea) → boshqa voqealar to'plami
t=X["trd_11_013#055"]
t.update({"tur":"Xronologiya","savol":"Voqealarni xronologik tartibda joylashtiring: 1) Innovatsion rivojlanish vazirligi tuzildi; 2) dissertatsiya himoyasining bir bosqichli tizimi joriy etildi; 3) FAning 2 ta instituti OTMlar qoshidagi markazlarga aylantirildi; 4) Fizika-texnika institutida ilmiy-o‘quv markazi ochildi.",
 "A":"4, 2, 3, 1","B":"2, 4, 3, 1","C":"4, 3, 2, 1","D":"4, 2, 1, 3","kalit":"A",
 "izoh":"Fizika-texnika institutidagi «Qayta tiklanadigan energiya manbalari» markazi — 2011-yil; bir bosqichli tizim — 2013-yil 1-yanvardan; 2 ta institut va 1 ta bo‘linmaning OTMlar qoshidagi markazlarga aylantirilishi — 2014-yil; Innovatsion rivojlanish vazirligi — 2017-yil.",
 "distraktor_izoh":"Noto‘g‘ri tartiblarda 2013-yilgi bir bosqichli tizim 2011-yilgi markazdan oldin, 2014-yilgi o‘zgarish 2013-yildan oldin yoki 2017-yilgi vazirlik 2014-yildan oldin qo‘yilgan.",
 "bilim_elementi":"E13-26 — 2012-yilgi farmon — 2013-yil 1-yanvardan bir bosqichli tizim","be_idlar":["E13-26","E13-22","E13-25","E13-36"],
 "kognitiv":"qo‘llash","manba_bet":"82–84"})
a=A["trd_11_013#055"]; a["be_idlar"]=t["be_idlar"]
a["sabab"]+=" Mustaqil nazorat: tahrirdan keyin savol #091 bilan bir xil to‘rt voqeani so‘rab qolgan edi (takror) — voqealar to‘plami 2011, 2013, 2014, 2017-yillarga almashtirildi."

# 2) #076 — 3-darajada faqat eslash, 13-05-082 (Harakatlar strategiyasi parchasi) javobini ochib qo'yadi → almashtirildi
t=X["trd_11_013#076"]
t.update({"tur":"Xronologiya","savol":"Darslikda 2016–2017-yillar O‘zbekiston ilm-fanida tub islohotlar davri deb baholanadi. Qaysi voqea bu davrga tegishli emas?",
 "A":"2 ta institutning OTMlar qoshidagi markazlarga aylantirilishi","B":"Prezidentning olimlar bilan ilk uchrashuvi",
 "C":"9 ta muassasaning FA tarkibiga qaytarilishi","D":"Innovatsion rivojlanish vazirligining tuzilishi","kalit":"A",
 "izoh":"Prezidentning yetakchi olimlar bilan ilk uchrashuvi 2016-yil 30-dekabrda, 9 ta muassasaning FAga qaytarilishi 2017-yil 17-fevraldagi qaror bilan, Innovatsion rivojlanish vazirligi 2017-yilda bo‘lgan — hammasi tub islohotlar davriga kiradi. 2 ta institut va 1 ta bo‘linmaning OTMlar qoshidagi markazlarga aylantirilishi esa 2014-yilda, bu davrdan oldin bo‘lgan.",
 "distraktor_izoh":"Ilk uchrashuv (2016-yil 30-dekabr), muassasalarni FAga qaytarish (2017-yil 17-fevral) va vazirlikning tuzilishi (2017) 2016–2017-yillar oralig‘ida.",
 "bilim_elementi":"E13-29 — 2016–2017-yillar — O‘zbekiston ilm-fanida tub islohotlar davri","be_idlar":["E13-29","E13-25","E13-30","E13-33","E13-36"],
 "kognitiv":"qo‘llash","manba_bet":"83–84","audit_holati":"almashtirildi"})
a=A["trd_11_013#076"]; a.update({"qaror":"ALMASHTIRISH","yakuniy_holat":"almashtirildi","be_idlar":t["be_idlar"],
 "sabab":"Mustaqil nazorat: savol 3-darajada faqat eslashni talab qilardi va to‘g‘ri javobi 5-darajadagi Harakatlar strategiyasi parchasi (asl #073) javobini ochib qo‘yardi. O‘rniga 2016–2017-yillar tub islohotlar davrini boshqa voqealardan ajratish (qo‘llash) savoli yozildi; E13-31 asl #073 o‘rnidagi savolda qamralgan."})
a["buzilgan_mezonlar"]=sorted(set(a.get("buzilgan_mezonlar") or [])|{6})
a["muammo"]="Hujjat mazmunini eslash — 3-daraja talabi yo‘q; javobi boshqa savol (manba parchasi) javobini ochib qo‘yadi."

# 3) #074 — 3-darajada bitta chora↔maqsad bog'lanishi → 2012 va 2014 maqsadlarini taqqoslash
t=X["trd_11_013#074"]
t.update({"tur":"Taqqoslash","savol":"Fanlar akademiyasi tuzilmalarini OTMlarga o‘tkazishning 2012- va 2014-yillardagi maqsadlari qaysi javobda to‘g‘ri berilgan?",
 "A":"2012 – OTMda ilmiy sektor rivoji; 2014 – FA tuzilmalarini qisqartirish, integratsiyani kuchaytirish",
 "B":"2012 – FA tuzilmalarini qisqartirish, integratsiyani kuchaytirish; 2014 – OTMda ilmiy sektor rivoji",
 "C":"2012 – ilmiy mahsulot eksportini oshirish; 2014 – OTMda ilmiy sektor rivoji",
 "D":"2012 – OTMda ilmiy sektor rivoji; 2014 – bir bosqichli ilmiy darajalar tizimini joriy etish","kalit":"A",
 "izoh":"Darslikka ko‘ra, 2012-yildan 5 ta institut va 4 ta mintaqaviy markaz oliy ta’lim tizimida ilmiy sektor rivojini ta’minlash maqsadida OTMlarga o‘tkazilgan. 2014-yilda 2 ta institut va 1 ta bo‘linma FA tuzilmalarini qisqartirish hamda akademik fan va ta’lim integratsiyasini kuchaytirish maqsadida OTMlar qoshidagi markazlarga aylantirilgan.",
 "distraktor_izoh":"Maqsadlari o‘rni almashtirilgan javob ikki bosqichni chalkashtiradi; eksport o‘sishi mustaqillikning dastlabki yillariga oid; bir bosqichli tizim 2013-yildan joriy etilgan va tuzilmalarni o‘tkazishga aloqasi yo‘q.",
 "bilim_elementi":"E13-25 — 2014-yil — FA tuzilmalarini qisqartirish va integratsiyani kuchaytirish uchun 2 ta institut va 1 ta bo‘linma OTMlar qoshidagi markazlarga aylantirildi",
 "be_idlar":["E13-25","E13-24","E13-45"],"kognitiv":"tahlil","manba_bet":"83"})
a=A["trd_11_013#074"]; a["be_idlar"]=t["be_idlar"]; a["kognitiv_haqiqiy"]="tahlil"
a["sabab"]="3-darajaga ko‘chirildi. Mustaqil nazorat: bitta chora↔maqsad bog‘lanishi 3-daraja talabiga yetmagani uchun savol 2012 va 2014-yillardagi o‘tkazishlar maqsadini taqqoslashga aylantirildi (holat — ko‘chirildi)."

# 4) #071 — to'g'ri javob qavs ichidagi qo'shimcha izoh bilan eng uzun bo'lib ajralib turardi
t=X["trd_11_013#071"]; t["A"]="2006-yilgi qaror bilan Vazirlar Mahkamasi huzurida tuzilgan qo‘mitaga"

json.dump(T,open(P+"yakuniy_xom.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(AU,open(P+"audit.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("ok")
