import json
P='ish_mat/23/'
Y=json.load(open(P+'yakuniy_xom.json')); A=json.load(open(P+'audit.json'))
def q(aid): return next(x for x in Y if x['asl_id']==aid)
def a(aid): return next(x for x in A if x['asl_id']==aid)
# 1) #078 (3-daraja, faqat eslash) -> xronologik-taqqoslash konstruksiyasi
s=q('trd_11_023#078')
s.update({
 "tur":"Xronologiya","kognitiv":"qo‘llash","manba_bet":"139",
 "savol":"ShHT Kotibiyati ish boshlagan vaqt va bosh kotib lavozimi joriy etilgan sanani solishtiring. Bosh kotib lavozimi haqidagi qaysi ma’lumot to‘g‘ri?",
 "A":"Kotibiyatdan 3 yil keyin joriy etilgan; avval Qozog‘iston, so‘ng Tojikiston vakili egallagan",
 "B":"Kotibiyat bilan bir vaqtda joriy etilgan; avval Qozog‘iston, so‘ng Tojikiston vakili egallagan",
 "C":"Kotibiyatdan 3 yil keyin joriy etilgan; avval Tojikiston, so‘ng Qozog‘iston vakili egallagan",
 "D":"Kotibiyatdan 3 yil keyin joriy etilgan; avval Qirg‘iziston, so‘ng Tojikiston vakili egallagan",
 "kalit":"A",
 "izoh":"ShHT Kotibiyati 2004-yil yanvardan ish boshlagan, bosh kotib lavozimi esa 2007-yil 1-yanvardan joriy etilgan — oradagi farq 3 yil. Lavozimni avval Qozog‘iston vakili Bulat Nurgaliyev, 2016-yildan Tojikiston vakili Rashid Alimov egallagan.",
 "distraktor_izoh":"Lavozim Kotibiyat bilan bir vaqtda emas, undan keyin joriy etilgan; Tojikiston vakili lavozimni birinchi emas, 2016-yildan egallagan; Bulat Nurgaliyev Qirg‘iziston emas, Qozog‘iston vakili.",
 "bilim_elementi":"E23-44 — 2007-yil 1-yanvardan ShHT bosh kotibi lavozimi joriy etildi; birinchi bosh kotib — Bulat Nurgaliyev (Qozog‘iston)",
 "be_idlar":["E23-44","E23-43","E23-45"]})
r=a('trd_11_023#078'); r['sabab']+=' Nazoratda: 3-darajada faqat eslash qolmasligi uchun savol Kotibiyat va bosh kotib lavozimi sanalarini solishtirishga qayta tuzildi.'
r['be_idlar']=s['be_idlar']
# 2) #044 — bitta elementga tayangan 3-daraja savol, ikki element bilan boyitildi
s=q('trd_11_023#044')
s.update({"audit_holati":"tahrirlandi","be_idlar":["E23-36","E23-37"],
 "savol":"2005-yilda Hindiston, Eron va Pokiston ShHTda kuzatuvchi maqomini oldi, keyinroq Afg‘oniston va Mo‘g‘uliston ham kuzatuvchi bo‘ldi, Turkiya esa muloqot bo‘yicha sherikka aylandi. Bu o‘zgarishlar ShHT uchun qanday natija berdi?",
 "izoh":"Darslikka ko‘ra, 2005-yilgi qarordan so‘ng tashkilot geografik jihatdan kengaydi va bu ShHTning xalqaro mavqeyini yanada yuksaltirdi; Afg‘oniston, Mo‘g‘uliston va Turkiyaning qo‘shilishi ham shu kengayishni davom ettirdi."})
r=a('trd_11_023#044'); r.update({"qaror":"TAHRIRLASH","yakuniy_holat":"tahrirlandi","be_idlar":s['be_idlar'],
 "muammo":"3-darajada bitta elementga tayangan, mazmunan eslash","buzilgan_mezonlar":[6]})
r['sabab']+=' Nazoratda: savol shartiga keyingi kuzatuvchilar va muloqot sherigi qo‘shilib, ikki element bog‘landi.'
# 3) #038 — tur noto‘g‘ri
q('trd_11_023#038')['tur']='Fakt'
json.dump(Y,open(P+'yakuniy_xom.json','w'),ensure_ascii=False,indent=1)
json.dump(A,open(P+'audit.json','w'),ensure_ascii=False,indent=1)
