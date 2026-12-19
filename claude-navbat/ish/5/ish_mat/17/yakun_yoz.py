import json, collections
P = "/opt/claude-navbat/ish/5/ish_mat/17"
yak = json.load(open(f"{P}/yakuniy_tmp.json", encoding="utf-8"))
aud = json.load(open(f"{P}/audit_tmp.json", encoding="utf-8"))
xar = json.load(open(f"{P}/xarita.json", encoding="utf-8"))
for d in range(1, 6):
    json.dump([t for t in yak if t["daraja"] == d], open(f"{P}/qism_{d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(yak, open(f"{P}/yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(aud, open(f"{P}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# qamrov
yq = collections.Counter(b for t in yak for b in t["be_idlar"])
aq = collections.Counter()
asl_saq = {a["asl_id"] for a in aud if a["yakuniy_holat"] != "almashtirildi"}
for a in aud:
    for b in (a.get("be_idlar") or []): aq[b] += 1
bank = []
TAVSIYA = {"E17-62": "2–3-daraja: «Darslik xulosasiga ko‘ra davlat madaniy siyosati aholining qaysi qatlamiga yo‘naltirilgan?» (tushunish)"}
for e in xar["elementlar"]:
    if not yq[e["id"]]:
        e["istisno"] = "100 talik limit — qo‘shimcha bankka (C toifa, umumlashtiruvchi xulosa)"
        bank.append({"element": e["id"], "tavsiya": TAVSIYA.get(e["id"], "2–3-daraja tushunish savoli")})
    else:
        e["istisno"] = None
xar["qoshimcha_bank"] = bank
yaroq = [e for e in xar["elementlar"] if e["testga_yaroqli"]]
dast = sum(1 for e in yaroq if aq[e["id"]]); yak_q = sum(1 for e in yaroq if yq[e["id"]])
def toifa(m): 
    q = [e for e in yaroq if e["muhimlik"] == m]; return f"{sum(1 for e in q if yq[e['id']])}/{len(q)}"
xar["mavzu_xulosa"] = {
 "dastlabki_muammolar": "Asl 100 savolning 16 tasi arifmetik «Masala» (ayirish, bo‘lish, yillarni sanash) bo‘lib, tarixiy bilim talab qilmagan; 5-darajadagi savollarning deyarli barchasi oddiy eslash edi. Bir nechta aynan takrorlar bor edi (#041/#062, #051/#073, #055/#089, #056/#091, #060/#093, #029/#067, #053/#086), ayrim savollarda to‘g‘ri javob eng uzun variant bo‘lib qolgan, manba_bet esa ko‘p hollarda bir betga siljigan (101 → 102 va h.k.).",
 "hal_etilmagan": "Darslikda Termiz Arxeologiya muzeyining ochilgan yili bir ma’noli emas — savollarda ishlatilmadi. Darslikdan keyingi o‘zgarishlar (idoralarning qayta tashkil etilishi, YuNESKO ro‘yxatiga yangi unsurlar, muzeylar soni) rasmiy manba bilan tekshirilmagan. E17-62 (C) qo‘shimcha bankda.",
 "qamrov": {"dastlabki_%": round(100 * dast / len(yaroq), 1), "yakuniy_%": round(100 * yak_q / len(yaroq), 1),
            "A": toifa("A"), "B": toifa("B"), "C": toifa("C")}}
json.dump(xar, open(f"{P}/xarita.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(xar["mavzu_xulosa"]["qamrov"], bank)
print(collections.Counter(a["qaror"] for a in aud))
