import json, pathlib
P = pathlib.Path(__file__).parent
d = json.loads((P / 'yakuniy_xom.json').read_text())
idx = {q['asl_id']: q for q in d}

# 1) #089 — kontrakt to'lovini «qo'shimcha moliya manbai» deb talqin qilish darslikda yo'q
q = idx['trd_11_012#089']
q.update({
    "tur": "Sabab-oqibat", "ms_turi": "sabab_oqibat", "kognitiv": "baholash",
    "savol": "Qaysi sabab → oqibat juftliklari to‘g‘ri? 1) izchil islohotlar → xorijiy OTM filiallari ochildi; "
             "2) OTMga pullik xizmat vakolati berildi → 1996-yilgi kontrakt to‘lovi; 3) xorijiy OTMlar bilan tajriba "
             "almashish → yoshlar ta’limi rivojlandi; 4) sirtqi ta’lim tiklandi → ikki pog‘onali doktorantura.",
    "A": "1, 3", "B": "1, 2", "C": "3, 4", "D": "2, 4", "kalit": "A",
    "izoh": "Darslikda xorijiy universitet filiallari mustaqillik yillaridagi izchil islohotlar natijasida ochilgani, "
            "xorijiy ta’lim muassasalari bilan ikki tomonlama tajriba almashish yoshlar ta’limida muhim ahamiyat kasb etayotgani "
            "aytilgan — 1- va 3-fikr to‘g‘ri. 2-fikrda sabab oqibatdan keyin turibdi: pullik xizmat vakolati 2017-yil 7-fevraldagi "
            "farmonda belgilangan, kontrakt to‘lovi esa 1996-yilda joriy etilgan. 4-fikrda sabab noto‘g‘ri: ikki pog‘onali "
            "doktorantura 2013–2017-yillardagi 360 ga yaqin himoya oliy malakali kadrlarga ehtiyojni qondirmagani uchun joriy etilgan.",
    "distraktor_izoh": "2-fikr qatnashgan javoblar anaxronizmga tayanadi (2017-yilgi vakolat 1996-yilgi choraning sababi bo‘lolmaydi); "
                       "4-fikr qatnashganlari ikki pog‘onali doktoranturaning darslikdagi haqiqiy sababini (himoyalar kamligi) e’tiborsiz qoldiradi.",
    "bilim_elementi": "E12-21 — Toshkentdagi xorijiy universitetlar filiallari va ularning davlatlari",
    "be_idlar": ["E12-21", "E12-24", "E12-12", "E12-27", "E12-38", "E12-39"],
    "manba_bet": "76–79",
})

# 2) #050 — to'g'ri variant grammatik jihatdan chala
q = idx['trd_11_012#050']
q["B"] = "Test shaffof va haqqoniy o‘tishi, abituriyentlarga yengillik yaratish"

# 3) #075 — «iqtisodiyotga oid» menejmentni ham qamrab olishi mumkin (Singapur) — ikki ma'nolilik
q = idx['trd_11_012#075']
q["savol"] = ("Toshkentdagi xorijiy filiallardan yo‘nalishi nomida «iqtisodiyot» so‘zi bor filiallar "
              "qaysi davlatlarning oliy o‘quv yurtlariga tegishli?")
q["izoh"] = ("Yo‘nalishi nomida «iqtisodiyot» so‘zi bor filiallar ikkita: Xalqaro Vestminster universiteti (Buyuk Britaniya) — "
             "iqtisodiyot va biznes, G.V. Plexanov nomidagi Rossiya iqtisodiyot akademiyasi — iqtisodiyot. Savolni yechish uchun "
             "avval filialni yo‘nalishi bo‘yicha, so‘ng uning davlatini aniqlash kerak.")
q["distraktor_izoh"] = ("Singapur instituti — menejment, Turin (Italiya) — texnika va texnologiyalar, Inha (Janubiy Koreya) — "
                        "axborot texnologiyalari yo‘nalishida; ularning nomida «iqtisodiyot» so‘zi yo‘q.")

(P / 'yakuniy_xom.json').write_text(json.dumps(d, ensure_ascii=False, indent=1))

a = json.loads((P / 'audit.json').read_text())
for r in a:
    if r['asl_id'] == 'trd_11_012#089':
        r['sabab'] = ("Almashtirildi: o‘rniga 5-daraja sabab-oqibat savoli (xorijiy filiallar va hamkorlik; anaxronistik va "
                      "noto‘g‘ri sababni farqlash). Nazoratda: kontrakt to‘lovini «qo‘shimcha moliya manbai» deb talqin "
                      "qilgan dastlabki almashtirish darslikka tayanmagani uchun qayta yozildi.")
(P / 'audit.json').write_text(json.dumps(a, ensure_ascii=False, indent=1))

n = {
 "mavzu": "trd_11_012", "tekshirildi": 100,
 "tuzatishlar": [
  {"id": "12-05-092", "asl_id": "trd_11_012#089", "turi": "fakt",
   "muammo": "Kalit «ikkalasi ham oliy ta’limni moliyalashtirishning qo‘shimcha manbalarini yaratish bilan bog‘liq» darslikka "
             "tayanmaydi: 76-betda kontrakt to‘lovi faqat «1996-yildan ta’lim olishda joriy etildi» deyilgan, «qo‘shimcha moliya "
             "manbai» iborasi faqat 2017-yilgi farmonga (78-bet) tegishli — bu muallif talqini. Bundan tashqari distraktorlar "
             "kuchsiz (test qabuli, doktorantura, anaxronizm) — javob tahlilsiz topiladi.",
   "tuzatish": "Savol darslikdagi aniq sabab-oqibat bog‘lanishlariga (filiallar — izchil islohotlar natijasi; tajriba almashish — "
               "yoshlar ta’limidagi ahamiyat) qurilgan yangi 5-daraja sabab_oqibat savoliga almashtirildi; kontrakt mavzusi "
               "anaxronistik sabab sifatida, ikki pog‘onali doktorantura noto‘g‘ri sabab sifatida adashtiruvchi fikrlarda qoldi. "
               "be_idlar E12-21, E12-24, E12-12, E12-27, E12-38, E12-39; izoh va audit sababi yangilandi."},
  {"id": "12-04-076", "asl_id": "trd_11_012#075", "turi": "bir_nechta_javob",
   "muammo": "«Iqtisodiyotga oid yo‘nalish» deyilgani uchun Singapur instituti (menejment) ham iqtisodiyotga oid deb "
             "hisoblanishi va «Buyuk Britaniya va Singapur» varianti ham asosli ko‘rinishi mumkin.",
   "tuzatish": "Mezon aniqlashtirildi: «yo‘nalishi nomida «iqtisodiyot» so‘zi bor filiallar»; izohlar moslashtirildi, kalit o‘zgarmadi."},
  {"id": "12-03-050", "asl_id": "trd_11_012#050", "turi": "til",
   "muammo": "To‘g‘ri variant grammatik jihatdan chala: «Test shaffof, haqqoniy o‘tishi va abituriyent, ota-onalarga yengillik».",
   "tuzatish": "«Test shaffof va haqqoniy o‘tishi, abituriyentlarga yengillik yaratish» deb tahrirlandi (uzunligi boshqa variantlarga yaqin)."}
 ],
 "xulosa": {
  "fakt": "100 savol darslik 74–80-betlari (80-bet kitob matni bilan) bo‘yicha yechib chiqildi: sana, raqam (8, 5, 6, 19/46, 15, 19/37/6/13/7, 360), filiallar yili va yo‘nalishi, tibbiyot muddatlari to‘g‘ri. Bitta asossiz talqin (#089, kontrakt = qo‘shimcha moliya manbai) bartaraf etildi. Tibbiyot muddatlari darslikda aniq sanasiz, 2017-yilgi islohotlar qismida berilgan — #026 shu kontekstga tayanadi.",
  "metodik": "Darajalar 5×20; ms_turi taqsimoti 5/5/4/3/3 saqlandi; 5-darajada eslash savoli qolmadi. 3-darajadagi bir nechta sabab-oqibat savollari (#048, #050, #051, #056, #060, #093) aslida tushunish darajasida — darslikda bevosita aytilgan sababni tanlash; kritik emas, saqlandi.",
  "qamrov": "45 elementning A/B qismi yakuniy testda qamralgan; #089 yangi savoli E12-24 (xalqaro hamkorlik) va E12-21 ni qo‘shimcha mustahkamladi.",
  "javob": "Barcha kalitlar to‘g‘ri; bitta ikki ma’noli mezon (#075 «iqtisodiyotga oid») aniqlashtirildi. Filiallar yili/yo‘nalishi va ijodiy imtihon faktlari bir necha darajada takrorlanadi, lekin har safar boshqa ko‘nikma bilan.",
  "texnik": "Tahrirlar ish_mat/12/nazorat_tuzat.py orqali kiritildi; yakunla.py va tekshir_mavzu.py qayta ishga tushirildi."
 }
}
(P / 'nazorat.json').write_text(json.dumps(n, ensure_ascii=False, indent=1))
print(len(idx['trd_11_012#089']['savol']), [len(idx['trd_11_012#050'][k]) for k in 'ABCD'], len(idx['trd_11_012#075']['savol']))
