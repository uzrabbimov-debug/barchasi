import json, sys, collections
sys.path.insert(0, "/opt/claude-navbat/ish/5/ish_mat/18")
from saqlangan import K
from yangi import Y
from audit_malumot import A
P = "/opt/claude-navbat/ish/5/ish_mat/18/"
asl = {t["asl_id"]: t for t in json.load(open(P+"asl.json"))["testlar"]}
xar = json.load(open(P+"xarita.json"))
E = {e["id"]: e for e in xar["elementlar"]}
aid = lambda n: f"trd_11_018#{n:03d}"
out = []
for n,(d,tur,be,kog,bet,hol,iz,di,ch) in K.items():
    a = asl[aid(n)]
    t = {"daraja": d, "tur": tur, "ms_turi": None, "savol": ch.get("savol", a["savol"])}
    for h in "ABCD": t[h] = ch.get(h, a[h])
    t["kalit"] = ch.get("kalit", a["kalit"])
    t.update({"izoh": iz, "distraktor_izoh": di, "bilim_elementi": f"{be[0]} — {E[be[0]]['nom']}", "be_idlar": be,
              "kognitiv": kog, "manba_bet": bet, "audit_holati": hol, "asl_id": aid(n)})
    out.append(t)
for (n,d,tur,ms,s,a1,b1,c1,d1,k,iz,di,be,kog,bet,rasm) in Y:
    t = {"daraja": d, "tur": tur, "ms_turi": ms, "savol": s, "A": a1, "B": b1, "C": c1, "D": d1, "kalit": k, "izoh": iz,
         "distraktor_izoh": di, "bilim_elementi": f"{be[0]} — {E[be[0]]['nom']}", "be_idlar": be, "kognitiv": kog,
         "manba_bet": bet, "audit_holati": "almashtirildi", "asl_id": aid(n)}
    if rasm: t["rasm"] = rasm
    out.append(t)
assert len(out) == 100 and len({t["asl_id"] for t in out}) == 100, len(out)
out.sort(key=lambda t: t["daraja"])
c = collections.Counter(t["daraja"] for t in out); print("darajalar", dict(c))
for d in range(1,6):
    json.dump([t for t in out if t["daraja"]==d], open(P+f"qism_{d}.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(out, open(P+"yakuniy_xom.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
# audit
fin = {t["asl_id"]: t for t in out}
au = []
for n in range(1,101):
    a = asl[aid(n)]; r = A[n]; t = fin[aid(n)]
    haq,kog,mez,muam,fx,tk,qar,sab = r[:8]
    be = r[8] if len(r) > 8 else t["be_idlar"]
    bet = t["manba_bet"] if t["audit_holati"] != "almashtirildi" else ",".join(sorted({E[b]["bet"] for b in be}))
    au.append({"asl_id": aid(n), "eski_daraja": a["daraja"], "haqiqiy_daraja": haq,
               "bilim_elementi": f"{be[0]} — {E[be[0]]['nom']}", "be_idlar": be, "kognitiv_haqiqiy": kog,
               "buzilgan_mezonlar": mez, "muammo": muam, "fakt_xato": fx, "takror_bilan": tk, "qaror": qar,
               "sabab": sab, "manba": f"{bet}-bet", "yakuniy_holat": t["audit_holati"]})
json.dump(au, open(P+"audit.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
# qamrov
yaroq = [e for e in E.values() if e["testga_yaroqli"]]
dast = {b for r in au for b in r["be_idlar"]}
yak = {b for t in out for b in t["be_idlar"]}
def q(s, m=None):
    L = [e for e in yaroq if m is None or e["muhimlik"] == m]
    k = sum(1 for e in L if e["id"] in s); return f"{k}/{len(L)} ({100*k/len(L):.1f}%)"
bank = []
for e in E.values():
    e["istisno"] = None
    if e["id"] not in yak:
        e["istisno"] = "C toifa, kichik tafsilot (xarita izohi) — 100 talik limit; qo‘shimcha bankka" if e["muhimlik"]=="C" else "100 talik limit — qo‘shimcha bankka"
        bank.append({"element": e["id"], "tavsiya": "1–2-daraja: xaritadagi davlatlardan qaysi biri O‘zbekiston bilan chegaradosh emasligini aniqlash (xarita rasmi bilan)"})
xar["qoshimcha_bank"] = bank
qc = collections.Counter(t["tur"] for t in out)
xar["mavzu_xulosa"] = {
 "dastlabki_muammolar": "Asl 100 savolning 7 tasi tarixiy bilim talab qilmaydigan arifmetik «Masala» (yillar ayirmasi, yig‘indi, foiz). 30 dan ortiq savol bir faktni (Konsepsiya qoidalari, raqamlar, qulay/noqulay omillar, tamoyillar) turli darajalarda bir xil usulda takrorlaydi; 4–5-darajadagi savollarning deyarli barchasi eslash bilan yechiladi. Bitta savolda (063) ikki to‘g‘ri javob bor; manba_bet ko‘pincha bir bet kam yoki «Q» (qo‘llanma) deb ko‘rsatilgan, ammo tamoyillar darslikning 113-betida mavjud.",
 "hal_etilmagan": "Darslik (2018) ma’lumotlari keyin o‘zgargan bo‘lishi mumkin: 2023-yilgi Konstitutsiyada tashqi siyosat moddasining raqami, Qurolli Kuchlarning tinchlikparvarlik operatsiyalaridagi ishtiroki, diplomatik statistika — rasmiy manba bilan tekshirilmagan; savollarda «2012-yilgi Konsepsiyaga ko‘ra», «2018-yil holati» deb aniqlashtirildi. 5-darajadagi xronologik savollar 2 ta (tavsiya 3): mavzuda sanalar kam (1992, 1994, 1996, 2012, 2018), ortiqcha xronologik savol takrorga olib kelardi; o‘rniga 4 ta ziddiyat savoli berildi.",
 "qamrov": {"dastlabki": q(dast), "yakuniy": q(yak), "A": q(yak,"A"), "B": q(yak,"B"), "C": q(yak,"C"),
            "dastlabki_A": q(dast,"A"), "dastlabki_B": q(dast,"B"), "dastlabki_C": q(dast,"C"),
            "sabab_oqibat_savollar": qc["Sabab-oqibat"], "xronologiya_savollar": qc["Xronologiya"],
            "manba_tahlili_savollar": qc["Manba tahlili"], "jadval_savollar": qc["Grafik/jadval"]}}
json.dump(xar, open(P+"xarita.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(xar["mavzu_xulosa"]["qamrov"], ensure_ascii=False))
print("qamralmagan:", [e for e in E if e not in yak])
print("qarorlar", collections.Counter(r["qaror"] for r in au), "holat", collections.Counter(t["audit_holati"] for t in out))
