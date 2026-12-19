import json, collections
P = "/opt/claude-navbat/ish/5/ish_mat/02/"
xar = json.load(open(P + "xarita.json", encoding="utf-8"))
au = json.load(open(P + "audit.json", encoding="utf-8"))
T = json.load(open(P + "yakuniy_xom.json", encoding="utf-8"))["testlar"]
dast = collections.Counter(b for a in au for b in a["be_idlar"])
yak = collections.Counter(b for t in T for b in t["be_idlar"])
yar = [e for e in xar["elementlar"] if e["testga_yaroqli"]]
def foiz(c, f=lambda e: True):
    s = [e for e in yar if f(e)]
    return f"{sum(1 for e in s if c[e['id']])}/{len(s)} ({100*sum(1 for e in s if c[e['id']])/max(1,len(s)):.1f}%)"
bank = []
for e in xar["elementlar"]:
    e["savollar_soni"] = yak[e["id"]]
    if e["testga_yaroqli"] and not yak[e["id"]]:
        e["istisno"] = "100 talik limit — qo‘shimcha bankka"
    if not yak[e["id"]] or not e["testga_yaroqli"]:
        bank.append({"element": e["id"], "tavsiya": "Testga yaroqsiz; zarur bo‘lsa, madhiyaning milliy ahamiyati haqida ochiq (O) mulohaza topshirig‘i sifatida ishlatish mumkin, test uchun emas." if not e["testga_yaroqli"] else "2–3-darajada yopiq test"})
xar["qoshimcha_bank"] = bank + [
 {"element": "E02-40", "tavsiya": "1-darajada alohida savol: 1992-yilgi Konstitutsiya tuzilishi (6 bo‘lim, 26 bob, 128 modda) — hozir faqat 083 va 041 da bilvosita."},
 {"element": "E02-07", "tavsiya": "2-darajada: to‘ntarish sanasi (19–21-avgust) va favqulodda holat joriy etilishi — hozir xronologik savollarda bilvosita."},
 {"element": "E02-33", "tavsiya": "Moslashtirish (Y-2) formatida: 64 — komissiya, 2,5 yil — ish muddati, 6 mingdan ortiq — takliflar, 80 ga yaqin — o‘zgartirishlar."}]
A = lambda m: (lambda e: e["muhimlik"] == m)
TO = lambda *ts: (lambda e: e["toifa"] in ts)
xar["qamrov"] = {
 "dastlabki": {"umumiy": foiz(dast), "A": foiz(dast, A("A")), "B": foiz(dast, A("B")), "C": foiz(dast, A("C")),
               "sabab_oqibat": foiz(dast, TO("sabab-oqibat")), "xronologiya": foiz(dast, TO("sana", "bosqich", "boglanish")),
               "manba_hujjat": foiz(dast, TO("hujjat"))},
 "yakuniy": {"umumiy": foiz(yak), "A": foiz(yak, A("A")), "B": foiz(yak, A("B")), "C": foiz(yak, A("C")),
             "sabab_oqibat": foiz(yak, TO("sabab-oqibat")), "xronologiya": foiz(yak, TO("sana", "bosqich", "boglanish")),
             "manba_hujjat": foiz(yak, TO("hujjat"))},
 "izoh": "Dastlabki qamrov asl 100 savolning audit.json dagi be_idlar bo‘yicha; yakuniy — yakuniy_xom.json bo‘yicha. Testga yaroqsiz E02-50 hisobga olinmagan. Manba (parcha) bilan ishlovchi savollar: dastlab 0 ta, yakunda 5 ta MS+ manba savoli va 1 ta jadval savoli.",
 "eng_kop_takrorlangan": [f"{k}: {v}" for k, v in yak.most_common(6)]}
xar["mavzu_xulosa"] = {
 "dastlabki_muammolar": "Asl bazada 10 ta arifmetik «Masala» (kun/oy/modda ayirmasi) tarixiy bilim o‘rniga hisobni tekshirgan; 5-darajadagi 20 savolning 18 tasi oddiy eslash yoki ikki faktni juftlash bo‘lib, MS+ talabiga javob bermagan. Bir xil fakt bir xil usulda ko‘p takrorlangan (045=077, 036=097, 018=087, 040=066, 023=100 va b.), manba parchasi bilan ishlash umuman yo‘q edi. 095-savol izohida mavjud bo‘lmagan sana («31-noyabr») bor edi; 019 mavzudan tashqari (Turkiya).",
 "hal_etilmagan": "Darslik (2018) ma’lumotlari 2023-yilgi yangi tahrirdagi Konstitutsiya bilan rasmiy manba asosida solishtirilmadi — savollarda «1992-yilgi Konstitutsiya» deb vaqt aniqlashtirildi. Darslikdagi «O‘zbekiston Respublikasi Oliy Kengashi» anaxronizmi (1990-iyun, 1991-yil 26-avgust) qayd etildi. Qamralmagan yaroqli elementlar yo‘q; ayrim C elementlar (E02-33, E02-44) faqat bitta savolda."}
json.dump(xar, open(P + "xarita.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(xar["qamrov"], ensure_ascii=False, indent=1))
print([e["id"] for e in yar if not yak[e["id"]]], [e["id"] for e in yar if not dast[e["id"]]])
