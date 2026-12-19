import json, re, collections, sys
P = "/opt/claude-navbat/ish/5/ish_mat/16/"
sys.path.insert(0, P)
from eski import chiq
from yangi import Y
xar = json.load(open(P + "xarita.json")); xa = {e["id"]: e["nom"] for e in xar["elementlar"]}
T = chiq()
for y in Y:
    (n, d, tur, ms, kog, be, bet, sv, a, b, c, dd, k, iz, dz) = y[:15]
    bes = [f"E16-{i:02d}" for i in be]
    t = {"daraja": d, "tur": tur, "ms_turi": ms, "savol": sv, "A": a, "B": b, "C": c, "D": dd, "kalit": k, "izoh": iz,
         "distraktor_izoh": dz, "bilim_elementi": f"{bes[0]} — {xa[bes[0]]}", "be_idlar": bes, "kognitiv": kog,
         "manba_bet": bet, "audit_holati": "almashtirildi", "asl_id": f"trd_11_016#{n:03d}"}
    if len(y) > 15:
        t["rasm"] = y[15]
    T.append(t)
T.sort(key=lambda t: (t["daraja"], t["asl_id"]))
print(len(T), collections.Counter(t["daraja"] for t in T), collections.Counter(t["ms_turi"] for t in T if t["daraja"] == 5))
for d in range(1, 6):
    json.dump([t for t in T if t["daraja"] == d], open(P + f"qism_{d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(T, open(P + "yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# tekshiruvlar
for t in T:
    s = json.dumps(t, ensure_ascii=False)
    if re.search(r"[Ѐ-ӿ]", s): print(t["asl_id"], "kirill")
    if re.search(r"[A-Za-z]['`ʻʼ]", s): print(t["asl_id"], "apostrof")
    if re.search(r"[oOgG]’", s): print(t["asl_id"], "o’/g’")
    if re.search(r"[a-zA-Z]‘[aeiu]", s.replace("o‘", "").replace("g‘", "").replace("O‘", "").replace("G‘", "")): print(t["asl_id"], "‘ noto‘g‘ri joyda?")
    if len(t["savol"]) > 300: print(t["asl_id"], "savol uzun", len(t["savol"]))
    L = [len(t[h]) for h in "ABCD"]
    if max(L) > 120: print(t["asl_id"], "variant uzun")
    if len(t[t["kalit"]]) == max(L) and max(L) > 1.25 * sorted(L)[2] and max(L) > 20:
        print(t["asl_id"], "kalit eng uzun", L, t["kalit"])
    if re.search(r"darslikdagi|qo‘llanmadagi|rasmda", t["savol"].lower()): print(t["asl_id"], "taqiqlangan so‘z")
    if "jadval" in t["savol"].lower() and "rasm" not in t: print(t["asl_id"], "jadval rasmsiz")
    if len(set(t[h] for h in "ABCD")) < 4: print(t["asl_id"], "bir xil variant")
# qamrov
q = collections.Counter(b for t in T for b in t["be_idlar"])
bank = []
for e in xar["elementlar"]:
    if q[e["id"]] == 0:
        e["istisno"] = "100 talik limit — qo‘shimcha bankka" if e["muhimlik"] in "AB" else "C toifa; 100 talik limit — qo‘shimcha bankka"
        bank.append({"element": e["id"], "tavsiya": "Yakuniy testda qamralmagan; 2-darajada tushunish savoli (masalan, «darslikka ko‘ra bu jarayonning maqsadi nima?») tuzish mumkin."})
    else:
        e["istisno"] = None
print("qamralmagan:", [e["id"] for e in xar["elementlar"] if q[e["id"]] == 0])
bank += [
 {"element": "E16-14", "tavsiya": "Yakuniy testda faqat bitta 4-darajali savolda. 2-darajada: Imom Buxoriy (1225) va Imom Termiziy (1200) yubileylarini boshqa allomalar bilan juftlash."},
 {"element": "E16-08", "tavsiya": "3-darajada: «Temur tuzuklari» nashri, yodgorliklarning tiklanishi va yozma adabiyotlarning ilmiy muomalaga kiritilishini Amir Temur yili natijalari sifatida bog‘lash."},
 {"element": "E16-43", "tavsiya": "4-darajada: haj, hayit va diniy nashrlarni «Islom dini omilidan unumli foydalanish» siyosatining yo‘nalishlari bo‘yicha guruhlash."},
 {"element": "E16-61", "tavsiya": "Ochiq javobli (36–45-topshiriq turidagi) savol: 1990-yillar va 2017–2018-yillardagi xotira tadbirlarining farqini ikki dalil bilan tushuntirish."},
]
xar["qoshimcha_bank"] = bank
ab = [e for e in xar["elementlar"] if e["testga_yaroqli"]]
def foiz(f, qq=q):
    s = [e for e in ab if f(e)]; k = sum(1 for e in s if qq[e["id"]]); return f"{k}/{len(s)} ({100*k/max(1,len(s)):.0f}%)"
au = json.load(open(P + "audit.json"))
q0 = collections.Counter(b for a in au for b in a["be_idlar"])
xar["mavzu_xulosa"] = {
 "dastlabki_muammolar": "Asl 100 savolning 22 tasi tarixiy bilim talab qilmagan: 20 tasi arifmetik «Masala» yoki hisob-kitob (tavallud yilini ayirish, yubileylar farqi, kunlarni sanash, hojilar sonini bo‘lish), 2 tasi so‘z ma’nosi yoki variantlardagi sonlarni solishtirish; 18 tasi boshqa savollarni aynan yoki mazmunan takrorlagan (Komsomol ko‘li bog‘i, Qur’on tarjimalari, xotira kunlari tartibi, 2006-yilgi markazlar, Karimov majmualari va h.k.). 5-darajadagi savollarning hech biri haqiqiy MS+ talabiga javob bermagan (ko‘pi eslash yoki hisob), 3–4-darajadagilarning ko‘pi eslash edi; manba_bet deyarli hamma joyda 1 betga siljigan. Darslikka zid fakt topilmadi, lekin 3 savolda darslik asosida rad etib bo‘lmaydigan distraktor (yili ko‘rsatilmagan voqea) bor edi.",
 "hal_etilmagan": "Darslikdan (2018) keyingi o‘zgarishlar — haj kvotasi, ma’naviyat tuzilmalarining qayta tashkil etilishi, Toshkent Islom universitetining keyingi maqomi — rasmiy manba bilan tekshirilmagan; savollarda faqat darslik ma’lumoti va aniq yil ishlatildi. Darslikda allomalar yubileylari (Buxoriy, Termiziy, Kubro va b.) va Moturidiy, Marg‘inoniy qarorlarining yillari ko‘rsatilmagan, shuning uchun ular xronologik savollarda ishlatilmadi.",
 "qamrov": {"umumiy": foiz(lambda e: True), "A": foiz(lambda e: e["muhimlik"] == "A"), "B": foiz(lambda e: e["muhimlik"] == "B"),
            "C": foiz(lambda e: e["muhimlik"] == "C"), "sabab_oqibat": foiz(lambda e: e["toifa"] == "sabab-oqibat"),
            "xronologiya": foiz(lambda e: e["toifa"] in ("sana", "bosqich")),
            "manba_bilan_ishlash": "5-darajada 5 ta manba savoli (haj farmoni, Navro‘z, 2006-yilgi qaror, Islom omili, «izchil jarayon» parchalari) + 1 ta jadval tahlili (4-daraja)",
            "dastlabki": foiz(lambda e: True, q0), "dastlabki_A": foiz(lambda e: e["muhimlik"] == "A", q0), "dastlabki_B": foiz(lambda e: e["muhimlik"] == "B", q0)}}
json.dump(xar, open(P + "xarita.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(xar["mavzu_xulosa"]["qamrov"])
