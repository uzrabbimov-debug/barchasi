#!/usr/bin/env python3
# Mustaqil nazorat tuzatishlari (trd_11_005)
import json, os
P = os.path.dirname(os.path.abspath(__file__))
YF = os.path.join(P, "yakuniy_xom.json"); AF = os.path.join(P, "audit.json")
d = json.load(open(YF, encoding="utf-8"))
a = json.load(open(AF, encoding="utf-8"))
X = {q["asl_id"]: q for q in d}
AU = {r["asl_id"]: r for r in a}
T = []

# 1) #022 — #078 bilan takror (vazifa: davlatchilik + bosqichma-bosqich) qolgan edi
q = X["trd_11_005#022"]
q.update({
    "tur": "Sabab-oqibat", "kognitiv": "qo‘llash", "manba_bet": "30; 32",
    "savol": "2000-yildan boshlangan bosqich axborotlashtirish sohasini isloh etish va so‘z erkinligini ta’minlashga ham qaratilgan edi. 2010-yilgi Konsepsiya asosida bu yo‘nalishda qanday natijaga erishildi?",
    "A": "Axborot va so‘z erkinligi sohasiga oid 10 ga yaqin qonun hujjati qabul qilindi",
    "B": "Sanksiya berish huquqi sudlarga o‘tkazilib, jinoyatlar tasnifi o‘zgartirildi",
    "C": "Muddatidan oldin ovoz berish muammosini hal etish vazifasi belgilab olindi",
    "D": "Mamlakatda 9 mingdan ortiq nodavlat notijorat tashkiloti faoliyat yurita boshladi",
    "kalit": "A",
    "izoh": "Darslikda bosqich yo‘nalishlari qatorida axborotlashtirish sohasini isloh etish va so‘z erkinligini ta’minlash ko‘rsatilgan. Konsepsiya doirasida davlat organlari faoliyatining ochiqligi, teleradioeshittirishlar va ommaviy axborot vositalari haqidagi qonunlarni qabul qilish belgilanib, natijada bu sohaga oid 10 ga yaqin qonun hujjati qabul qilingan.",
    "distraktor_izoh": "Sanksiya berish huquqi va jinoyatlar tasnifi — sud-huquq tizimini isloh qilishga, muddatidan oldin ovoz berish — saylov qonunchiligiga oid; NNT lar soni axborot sohasining emas, fuqarolik jamiyati institutlari rivojining ko‘rsatkichi.",
    "bilim_elementi": "E05-05 — Bosqich yo‘nalishlari: hokimiyat va boshqaruvni demokratlashtirish, sud-huquq tizimi, axborotlashtirishni isloh etish, so‘z erkinligi, saylov qonunchiligi, iqtisodiyotni liberallashtirish",
    "be_idlar": ["E05-05", "E05-21", "E05-20"],
})
r = AU["trd_11_005#022"]
r["sabab"] = "O‘rniga bosqich yo‘nalishini (axborot va so‘z erkinligi) Konsepsiya doirasidagi amaliy natija bilan bog‘lovchi 3-darajali savol yozildi (nazoratda: dastlabki almashtirma ham 078 ni takrorlagani uchun qayta yozildi)."
T.append({"id": "05-03-041", "asl_id": "trd_11_005#022", "turi": "takror",
          "muammo": "Almashtirma savol #078 (05-03-055) bilan bir faktni — vazifa «davlatchilik asoslarini mustahkamlab, bosqichma-bosqich o‘tish» ekanini — yana so‘rardi; asl savol aynan shu takror uchun almashtirilgan edi.",
          "tuzatish": "Yangi 3-darajali savol: bosqichdagi axborot va so‘z erkinligi yo‘nalishi → Konsepsiya natijasi (10 ga yaqin qonun hujjati); be_idlar E05-05, E05-21, E05-20; holat «almashtirildi» o‘zgarmadi."})

# 2) #075 — C distraktor mantiqan to‘g‘ri bo‘lib qolardi
q = X["trd_11_005#075"]
eski = q["C"]
q["C"] = "Xalq hokimiyatini amalda joriy qilishni; mamlakatda 29 ta xorijiy tashkilot filiali ochilganini"
q["distraktor_izoh"] = (q.get("distraktor_izoh") or "").strip()
q["distraktor_izoh"] = "Maqsad to‘g‘ri berilgan, lekin xorijiy tashkilotlar filiallari soni BMT minbarida dalil sifatida keltirilmagan; sud mustaqilligi va diniy bag‘rikenglik bu nutqda global maqsad deb atalmagan."
T.append({"id": "05-03-053", "asl_id": "trd_11_005#075", "turi": "bir_nechta_javob",
          "muammo": f"Distraktor «{eski}» mantiqan to‘g‘ri bo‘lib qolardi: milliondan ortiq fuqaro muammosi hal etilgan bo‘lsa, yuz mingdan ortiq murojaat ham ko‘rilgan bo‘ladi.",
          "tuzatish": "Dalil qismi mavzudagi boshqa faktga (29 ta xorijiy tashkilot filiali) almashtirildi; holat «ko‘chirildi» saqlandi."})

# 3) #058 — 5-darajada kognitiv «qo‘llash»
X["trd_11_005#058"]["kognitiv"] = "tahlil"
T.append({"id": "05-05-091", "asl_id": "trd_11_005#058", "turi": "daraja",
          "muammo": "5-darajali xronologik savolda kognitiv «qo‘llash» belgilangan (5-daraja — tahlil/baholash).",
          "tuzatish": "kognitiv «tahlil» qilindi; savol matni o‘zgarmadi."})

# 4) #035 — o‘zak g‘aliz
q = X["trd_11_005#035"]
q["savol"] = "Mavzudagi 2016–2017-yillarga oid faktlarni umumlashtiring. Shu davr islohotlarining eng muhim o‘ziga xos jihati nimada?"
T.append({"id": "05-05-085", "asl_id": "trd_11_005#035", "turi": "til",
          "muammo": "O‘zak g‘aliz: «islohotlarga oid mavzudagi faktlarni umumlashtirib, ularning … jihatini aniqlang» — «ularning» kimga qaytishi noaniq.",
          "tuzatish": "O‘zak ikki aniq gapga ajratildi; variantlar va kalit o‘zgarmadi."})

json.dump(d, open(YF, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(a, open(AF, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(T, open(os.path.join(P, "nazorat_tuzatishlar.tmp.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(T), "tuzatish")
