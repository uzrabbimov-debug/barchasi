import json
P='ish_mat/04/'
T=json.load(open(P+'yakuniy_xom.json')); A=json.load(open(P+'audit.json'))
by={t['asl_id']:t for t in T}; ab={a['asl_id']:a for a in A}
X=json.load(open(P+'xarita.json')); nom={e['id']:e['nom'] for e in X['elementlar']}
k=lambda n:'trd_11_004#%03d'%n

# 1) #086 — «posyolka» = «shaharcha»: A variant ham to‘g‘ri bo‘lib qolardi
q=by[k(86)]
for L in 'ABCD':
    if q[L]=='ovul va posyolka': q[L]='qishloq va viloyat'
q['izoh']='105-moddada shaharcha, qishloq, ovul, ular tarkibidagi mahallalar hamda shaharlardagi mahallalar sanalgan. Juftlikdagi ikkala hudud ham shu ro‘yxatda bo‘lishi kerak — bu shart faqat shaharcha va shahardagi mahallaga mos keladi.'
q['distraktor_izoh']='Viloyat, tuman va shahar tumani 105-moddada o‘zini o‘zi boshqarish hududi sifatida sanalmagan — ularda davlat hokimiyati organlari ishlaydi.'

# 2) #049 — 3-daraja, lekin bitta element va sof eslash: ikki elementli tahlilga aylantirildi
q=by[k(49)]
q.update({'savol':'Ko‘ppartiyaviylik nima uchun demokratik yo‘lga kirgan jamiyatlarga xos hisoblanadi va bunday sharoitda partiyaning jamiyatdagi mavqei nima bilan belgilanadi?',
 'A':'Taraqqiyot yagona g‘oyaga asoslanadi; mavqe partiya a’zolari soni bilan belgilanadi',
 'B':'Taraqqiyot fikrlar xilma-xilligiga asoslanadi; mavqe partiya tuzilgan yil bilan belgilanadi',
 'C':'Taraqqiyot yagona g‘oyaga asoslanadi; mavqe vakillik organlariga saylov natijasi bilan belgilanadi',
 'D':'Taraqqiyot fikrlar xilma-xilligiga asoslanadi; mavqe vakillik organlariga saylov natijasi bilan belgilanadi',
 'kalit':'D','tur':'Sabab-oqibat','kognitiv':'tahlil','be_idlar':['E04-40','E04-50'],'manba_bet':'26–29','audit_holati':'tahrirlandi',
 'izoh':'Darslikka ko‘ra, ko‘ppartiyaviylik demokratik jamiyatlarga xos, chunki jamiyat taraqqiyoti fikrlar xilma-xilligiga asoslanadi. Partiyaning jamiyatdagi mavqeini belgilovchi asosiy mezon esa davlat hokimiyati vakillik organlariga saylovlarda erishgan natijasidir.',
 'distraktor_izoh':'Yagona g‘oya ustuvorligi ko‘ppartiyaviylikka zid; partiya a’zolari soni yoki tuzilgan yili darslikda mavqe mezoni sifatida ko‘rsatilmagan.'})
q['bilim_elementi']='E04-40 — '+nom['E04-40']
a=ab[k(49)]
a.update({'qaror':'TAHRIRLASH','yakuniy_holat':'tahrirlandi','buzilgan_mezonlar':[6,8],
 'muammo':'Mustaqil nazorat: 3-darajada bitta element, javob bitta faktni eslash bilan topiladi',
 'sabab':'Nazoratda savol ikki elementli (ko‘ppartiyaviylik sababi + partiya mavqei mezoni) tahlilga aylantirildi; 26–29-betlar.',
 'be_idlar':['E04-40','E04-50']})

# 3) #017 — bema’ni distraktor
q=by[k(17)]
for L in 'ABCD':
    if q[L]=='Saylovlarning faqat nomzodsiz o‘tkazilishi': q[L]='Bir partiya ichida bir nechta fraksiyaning faoliyat yuritishi'
q['audit_holati']='tahrirlandi'
q['distraktor_izoh']='Bitta partiya yetakchiligi — ko‘ppartiyaviylikning aksi; bir partiya ichidagi fraksiyalar partiyalar sonini ko‘paytirmaydi; hokimiyatning ikki organga bo‘linishi mahalliy hokimiyatga oid tushuncha.'
a=ab[k(17)]
a.update({'qaror':'TAHRIRLASH','yakuniy_holat':'tahrirlandi','buzilgan_mezonlar':[5],
 'muammo':'Mustaqil nazorat: «saylovlarning nomzodsiz o‘tkazilishi» — bema’ni distraktor',
 'sabab':'Distraktor mavzu ichidagi ishonarli variant bilan almashtirildi; 26-bet.'})

# 4) #029 — savolda «Darslikda keltirilgan» iborasi
q=by[k(29)]
q['savol']='1992-yilgi Konstitutsiyaga ko‘ra (2018-yil holati) Prezident va Qonunchilik palatasi saylovi vakolat muddati tugaydigan yilda qachon o‘tkaziladi?'

# 5) #014 — tur noto‘g‘ri (xronologiya emas, hujjat fakti)
by[k(14)]['tur']='Fakt'

json.dump(T,open(P+'yakuniy_xom.json','w'),ensure_ascii=False,indent=1)
json.dump(A,open(P+'audit.json','w'),ensure_ascii=False,indent=1)
