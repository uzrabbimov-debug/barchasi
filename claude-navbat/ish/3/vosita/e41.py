p='/opt/claude-navbat/ish/3/vosita/src/trd_7_041.txt'
s=open(p).read()
ADD2='''## 2 | Fakt | yangi nashr 70
S: Bag‘dod egallangach, mo‘g‘ullar Yaqin Sharqqa bostirib kirib, qaysi mamlakatni egallagan?
+ Suriyani
- Misrni
- Arabistonni
- Kichik Osiyoni
I: Yangi nashr, 70-bet: mo‘g‘ullar Yaqin Sharqqa bostirib kirib, Suriyani egallagan, Halab shahrini vayron qilgan; Misrni egallay olmagan.

## 3 | Xronologiya | yangi nashr 68–70'''
s=s.replace("## 3 | Xronologiya | yangi nashr 68–70",ADD2,1)
s=s.rstrip('\n')+'''

## 5 | Taqqoslash | yangi nashr 70; maktab 128
S: Botuxonning kelib chiqishi haqida nashrlardagi ma’lumotlardan qaysi xulosa to‘g‘ri?
+ yangi nashrda — Chingizxon nabirasi, maktabda — Jo‘jixonning o‘g‘li; bular mos
- yangi nashrda — Chingizxon nabirasi, maktabda — Tuluning o‘g‘li; bular zid
- yangi nashrda — O‘qtoyning o‘g‘li, maktabda — Jo‘jixonning o‘g‘li; bular zid
- ikkala nashrda ham Chingizxonning kenja o‘g‘li deb berilgan
I: Yangi nashr, 70-bet: Botuxon — Chingizxonning nabirasi; maktab darsligi, 128-bet: Jo‘jixonning o‘g‘li Botuxon — ya’ni ma’lumotlar bir-biriga mos.
'''
R=[
("+ Janubiy Sibir, Manchjuriya va Mo‘g‘uliston","+ Janubiy Sibir, Manchjuriya, Mo‘g‘uliston"),
("- Dashti Qipchoq, Volgabo‘yi va Sibir","- Dashti Qipchoq, Volgabo‘yi va G‘arbiy Sibir"),
("- Pekin\n- O‘tror\n- Urganch","- Pekin\n- O‘tror\n- Ko‘hna Urganch"),
("- Xuloku\n- O‘qtoy\n- Jo‘ji\nI: Yangi nashr, 70-bet: Chingizxonning nabirasi Botuxon","- Xuloku\n- O‘qtoy\n- Chig‘atoy\nI: Yangi nashr, 70-bet: Chingizxonning nabirasi Botuxon"),
("+ har bir ayl o‘z chorvasining egasiga aylangan","+ har bir ayl o‘z chorvasi egasi bo‘lgan"),
("+ ko‘chmanchi chorvachilik bilan hayot kechirish","+ ko‘chmanchi chorvachilik turmushi"),
("+ o‘nlik tizimdan iborat muntazam qo‘shinga","+ o‘nlik tizimdagi muntazam qo‘shinga"),
("- yollanma piyoda qo‘shinga","- yollanma piyoda va otliq qo‘shinga"),
("- o‘t sochadigan qurol\n- uzoqqa otadigan kamon","- o‘t sochadigan Xitoy quroli\n- uzoqqa otadigan katta kamon"),
("- no‘yon, navkar va bosqoqlar","- no‘yon, navkar va bosqoqlar kengashi"),
("+ favqulodda vaziyatlar uchun doimo jangovar shay","+ doimo jangovar shay holatda"),
("- karvon savdosi","- uzoq yo‘lli karvon savdosi"),
("- Xorazmshohlarning ittifoqchi qo‘shini","- Xorazmshohlarning ittifoqchi turkiy qo‘shini"),
("+ Rus knyazliklarini\n- Polshani","+ Rus knyazliklarini\n- Polsha qirolligini"),
("+ uch haftadan ko‘proq\n- uch kun davomida","+ uch haftadan ko‘proq\n- uch kun-u uch kecha davomida"),
("+ Xitoy harbiy uskunalarini o‘zlashtirish imkonini","+ Xitoy harbiy uskunalarini o‘zlashtirishni"),
("+ turmush tarzi istalgan vaqtda otni egarlab yo‘lga chiqishga mos edi","+ turmushi istalgan payt otlanib yo‘lga chiqishga mos edi"),
("+ ularni yengib bo‘lmaydi, to‘xtatib bo‘lmaydi","+ ular yengilmas, ularni to‘xtatib bo‘lmaydi"),
("- ular Qoraqurumga qaytib ketmoqda","- ular tez orada Qoraqurumga qaytib ketmoqda"),
("+ Ayn-Jalutda; mo‘g‘ullarning Yaqin Sharq va Afrikaga yurishi to‘xtagan","+ Ayn-Jalutda; mo‘g‘ullarning Afrikaga yurishi to‘xtagan"),
("+ no‘yon — urug‘ boshlig‘i, navkar — uning harbiy bo‘linmasidagi jangchi","+ no‘yon — urug‘ boshlig‘i, navkar — uning bo‘linmasi jangchisi"),
("- no‘yon — tumanboshi, navkar — keshik boshlig‘i","- no‘yon — tumanboshi, navkar — keshik gvardiyasining boshlig‘i"),
("- Afg‘oniston va Sharqiy Eronga\n- Dashti Qipchoq va Kavkazga","- Afg‘oniston va Sharqiy Eronga\n- Dashti Qipchoq va Shimoliy Kavkazga"),
("- Halab va Dajla daryosi","- Halab va Dajla daryosi bo‘yi"),
("- ukasi\n- o‘g‘li\n- nabirasi","- ukasi\n- o‘g‘li\n- singlisining nabirasi"),
("+ 15 yoshli Al-Mansur Ali taxtga o‘tirgach, uning vasiysi sifatida","+ yosh Al-Mansur Ali taxtga o‘tirgach, uning vasiysi sifatida"),
("- har bir ko‘chmanchida arqon bo‘lishi lozim edi","- har bir ko‘chmanchida arqon bo‘lishi shart edi"),
("+ jang boshlanganda qanotlar yolg‘ondan chekingan","+ jangda qanotlar yolg‘ondan chekingan"),
("+ mo‘g‘ullar saljuqiylarni zaiflashtirgan; O‘qtoy vafot etgan","+ mo‘g‘ullar saljuqiylarga zarba bergan; O‘qtoy vafot etgan"),
("- Xuloku Bag‘dodni olgan; O‘qtoy taxtga chiqqan","- Xuloku Bag‘dodni olgan; O‘qtoy ulug‘ xon taxtiga chiqqan"),
("+ xonni saylash qurultoy ishi bo‘lgani uchun Temuchin qurultoyda e’lon qilingan","+ xonni qurultoy saylagani uchun Temuchin ham qurultoyda e’lon qilingan"),
("- Temuchin qurultoyni tugatib, o‘zini xon deb e’lon qilgan","- Temuchin qurultoyni butunlay tugatib, o‘zini o‘zi xon deb e’lon qilgan"),
("+ otasi mulk qilib bergan, bosib olingan hudud","+ otasi mulk qilib bergan bosib olingan yer"),
("+ gunohkor deb topilgan xonlarni ham sud qilgan","+ gunohkor xonlarni ham sud qilgan"),
("+ o‘tovni o‘rnatishga nari borsa bir soat ketgan","+ o‘tovni o‘rnatishga bir soat ketgan"),
("+ 1223-yil sanasi faqat maktab darsligida berilgan","+ 1223-yil faqat maktab darsligida bor"),
("- ikkala nashrda ham sana ko‘rsatilmagan","- ikkala nashrda ham aniq sana ko‘rsatilmagan"),
("+ yovuz va ezgu ruhlarning inson hayotiga ta’siriga ishonish","+ yovuz va ezgu ruhlar ta’siriga ishonish"),
("+ yangi nashrda 1237–1242-yillar, maktabda 1237-yil kuzi va 1238–1240-yillar","+ yangi nashrda 1237–1242, maktabda 1237-yil kuzi va 1238–1240"),
("- ikkala nashrda ham 1235–1242-yillar","- ikkala nashrda ham 1235–1242-yillar oralig‘i ko‘rsatilgan"),
("- yangi nashrda 1238–1240-yillar, maktabda 1237–1242-yillar","- yangi nashrda 1238–1240, maktabda 1237–1242-yillar"),
("+ Xuloku Misrni bosib olib, Afrikaga yo‘l ochgan","+ Xuloku Misrni bosib olgan"),
("+ misrlik qul savdogari uni As-Solih II qo‘shini uchun sotib olgan","+ qul savdogari uni As-Solih II qo‘shini uchun sotib olgan"),
("+ Ayn-Jalutdagi g‘alaba; Jaloliddin yaqinlarini daryoga cho‘ktirishiga guvoh bo‘lgani","+ Ayn-Jalutdagi g‘alaba; Jaloliddin fojiasiga guvoh bo‘lgani"),
("+ urug‘chilik hali kuchli edi, asrning ikkinchi yarmidan tabaqalanish kuchaydi","+ urug‘chilik kuchli edi, ikkinchi yarmidan tabaqalanish kuchaydi"),
]
for a,b in R:
    assert s.count(a)==1,a
    s=s.replace(a,b)
open(p,'w').write(s)
