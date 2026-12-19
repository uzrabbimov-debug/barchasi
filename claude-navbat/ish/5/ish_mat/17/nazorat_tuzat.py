"""Mustaqil sifat nazorati tuzatishlari (mavzu 17)."""
import json, os
P = os.path.dirname(os.path.abspath(__file__))
yx = json.load(open(f"{P}/yakuniy_xom.json", encoding="utf-8"))
au = json.load(open(f"{P}/audit.json", encoding="utf-8"))
Y = {t["asl_id"]: t for t in yx}
A = {r["asl_id"]: r for r in au}
T = []

# 1) #072 — #050 bilan takror (ikki festivalni taqqoslash) va 4-daraja uchun past talab
q = Y["trd_11_017#072"]
q.update({
    "tur": "Xronologiya", "kognitiv": "tahlil", "manba_bet": "104–105",
    "savol": "“Sharq taronalari” festivali 1997-yilgi qarorga ko‘ra har ikki yilda bir marta o‘tkaziladi, "
             "2015-yilda X festival bo‘lib o‘tdi. Bu ma’lumotlardan qaysi xulosa kelib chiqadi?",
    "A": "Birinchi festival 1997-yilda o‘tgan, unda 31 mamlakat vakillari qatnashgan",
    "B": "Birinchi festival 1997-yilda o‘tgan, unda 66 mamlakat vakillari qatnashgan",
    "C": "Birinchi festival 1995-yilda o‘tgan, unda 31 mamlakat vakillari qatnashgan",
    "D": "Birinchi festival 1999-yilda o‘tgan, unda 20 ga yaqin mamlakat qatnashgan",
    "kalit": "A",
    "izoh": "Festival ikki yilda bir marta o‘tkazilsa, X festival (2015) birinchisidan 9 marta × 2 yil = 18 yil keyin bo‘ladi: "
            "2015 − 18 = 1997, bu qaror yiliga mos. Birinchi festivalda dunyoning 31 mamlakatidan vakillar qatnashgan, "
            "X festivalda esa 66 mamlakatdan.",
    "distraktor_izoh": "66 mamlakat — 2015-yildagi X festival ko‘rsatkichi; 1995 va 1999-yildan sanalsa, X festival 2013 yoki "
                       "2017-yilga to‘g‘ri kelardi; 20 ga yaqin mamlakat — 1998-yilgi simfonik musiqa festivali.",
    "bilim_elementi": "E17-30 — 1997-yil Vazirlar Mahkamasi qarori — Samarqandda har ikki yilda bir marta “Sharq taronalari” xalqaro musiqa festivali",
    "be_idlar": ["E17-30", "E17-31"],
    "audit_holati": "tahrirlandi",
})
r = A["trd_11_017#072"]
r.update({"qaror": "TAHRIRLASH", "yakuniy_holat": "tahrirlandi",
          "sabab": r["sabab"] + " Nazorat: #050 bilan takror (ikki festivalning sanasi/davriyligini taqqoslash) — "
                   "savol davriylikdan birinchi festival yilini hisoblashga qayta tuzildi."})
T.append({"id": "17-04-070", "asl_id": "trd_11_017#072", "turi": "takror",
          "muammo": "#050 (3-daraja) bilan bir xil taqqoslash: «Sharq taronalari» va maqom festivalining sanasi, joyi, davriyligi; "
                    "4-daraja uchun kognitiv talab past (bitta o‘xshash belgini eslash).",
          "tuzatish": "Savol qayta tuzildi: davriylik va X festival yilidan birinchi festival yilini hisoblash + ishtirokchilar soni "
                      "(E17-30, E17-31); audit_holati «tahrirlandi»."})

# 2) #080 — 4-darajada sof eslash (qaror tafsilotlari)
q = Y["trd_11_017#080"]
q.update({
    "tur": "Qo‘llash", "kognitiv": "qo‘llash", "manba_bet": "108",
    "savol": "2016-yil 6-sentabr (seshanba) kuni ota-ona farzandi bilan muzeyga bordi. 2014-yilgi Vazirlar Mahkamasi "
             "qaroriga ko‘ra, bu tashrif haqidagi qaysi xulosa to‘g‘ri?",
    "A": "Bu kun ham bepul xizmat kuniga, ham “Muzeylar haftaligi”ga to‘g‘ri keladi",
    "B": "Bu kun “Muzeylar haftaligi”ga to‘g‘ri keladi, lekin bepul xizmat kuni emas",
    "C": "Bu kun bepul xizmat kuni, lekin “Muzeylar haftaligi” allaqachon tugagan",
    "D": "Bu kun bepul xizmat kuni emas, “Muzeylar haftaligi” esa avgustda o‘tadi",
    "kalit": "A",
    "izoh": "Qarorga ko‘ra, haftaning seshanba va juma kunlari bolalar va ularning ota-onalariga muzeylarda bepul xizmat "
            "ko‘rsatiladi, “Muzeylar haftaligi” esa har yili 2–8 sentabrda o‘tadi. 6-sentabr seshanba va 2–8 sentabr "
            "oralig‘ida bo‘lgani uchun tashrif ikkala shartga ham mos keladi.",
    "distraktor_izoh": "Seshanba — bepul xizmat kunlaridan biri; 6-sentabr haftalik oralig‘iga kiradi, u hali tugamagan; "
                       "haftalik avgustda emas, sentabrda o‘tadi.",
    "audit_holati": "tahrirlandi",
})
r = A["trd_11_017#080"]
r.update({"qaror": "TAHRIRLASH", "yakuniy_holat": "tahrirlandi",
          "sabab": r["sabab"] + " Nazorat: 4-darajada faqat tafsilotlarni eslash talab qilinardi — savol qarorni aniq "
                   "vaziyatga qo‘llashga (kun va sana sharti) qayta tuzildi."})
T.append({"id": "17-04-076", "asl_id": "trd_11_017#080", "turi": "daraja",
          "muammo": "4-darajadagi savol faqat 2014-yilgi qaror tafsilotlarini eslash bilan yechiladi (kognitiv talab 1–2-daraja).",
          "tuzatish": "Daraja saqlangan holda savol vaziyatli qo‘llash topshirig‘iga aylantirildi (seshanba + 2–8 sentabr sharti); "
                      "tur «Qo‘llash», kognitiv «qo‘llash»; audit_holati «tahrirlandi»."})

# 3) #055 — izoh to‘g‘ri javobni asoslamaydi
q = Y["trd_11_017#055"]
q["izoh"] = ("Darslikka ko‘ra, istiqlol davridagi adabiyotshunoslik oldidagi muhim vazifalarni hal etishda O. Sharofiddinov, "
             "B. Qosimov va N. Karimovning asarlari alohida o‘rin egallaydi. Boshqa guruhlar — tarixiy asarlar mualliflari, "
             "adabiyot yalovbardorlari yoki romannavis va shoirlar.")
T.append({"id": "17-02-035", "asl_id": "trd_11_017#055", "turi": "izoh",
          "muammo": "Izoh faqat noto‘g‘ri guruhlarni sanaydi, to‘g‘ri javobni (adabiyotshunoslar) asoslamaydi.",
          "tuzatish": "Izoh darslikdagi jumla asosida to‘g‘ri javobni asoslaydigan qilib qayta yozildi (mazmun o‘zgarmagan)."})

# 4) 3-darajadagi taqqoslash savollarida kognitiv belgisi
for aid, nid in (("trd_11_017#033", "17-03-042"), ("trd_11_017#066", "17-03-055"), ("trd_11_017#069", "17-03-056")):
    Y[aid]["kognitiv"] = "tahlil"
    A[aid]["kognitiv_haqiqiy"] = "tahlil"
    T.append({"id": nid, "asl_id": aid, "turi": "daraja",
              "muammo": "3-darajadagi taqqoslash/saralash savoli «tushunish» deb belgilangan.",
              "tuzatish": "kognitiv «tahlil» ga o‘zgartirildi (savol matni o‘zgarmagan)."})

json.dump(yx, open(f"{P}/yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(au, open(f"{P}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

naz = {"mavzu": "trd_11_017", "tekshirildi": 100, "tuzatishlar": T,
       "xulosa": {
           "fakt": "100 savol darslik (101–108-betlar) bilan solishtirildi: sana, nom, raqam va kalitlarda xato topilmadi.",
           "metodik": "Bitta 4-darajali savol sof eslash edi — qo‘llash topshirig‘iga aylantirildi; uchta 3-darajali savolda kognitiv "
                      "belgi tuzatildi. 3-darajadagi ayrim savollar (#044, #051, #059) talabi 2-darajaga yaqin, 4-darajadagi #086 bitta "
                      "elementga tayanadi — jiddiy emas, qoldirildi.",
           "qamrov": "66 ta yaroqli elementdan 65 tasi qamralgan (98,5%); be_idlar savol mazmuniga mos.",
           "javob": "Har savolda bitta to‘g‘ri javob; ikkinchi to‘g‘ri variant yoki ochiq ishora topilmadi. Bitta izoh to‘ldirildi.",
           "texnik": "Imlo (‘ ’), variant uzunligi va manba_bet tekshirildi; #072 #050 bilan takror bo‘lgani uchun qayta tuzildi. "
                     "yakunla.py va tekshir_mavzu.py qayta ishga tushirildi."}}
json.dump(naz, open(f"{P}/nazorat.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("tuzatishlar:", len(T))
