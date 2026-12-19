#!/usr/bin/env python3
"""s_audit + s_yangi → audit.json, qism_1..5.json, yakuniy_xom.json; xarita.json ga qamrov/bank/xulosa."""
import json, os, sys, collections
P = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, P)
from s_audit import A, TAHRIR, S, T, D, AL, M
from s_yangi import YANGI

asl = {int(t["asl_id"].split("#")[1]): t for t in json.load(open(f"{P}/asl.json", encoding="utf-8"))["testlar"]}
xar = json.load(open(f"{P}/xarita.json", encoding="utf-8"))
E = {e["id"]: e for e in xar["elementlar"]}
eid = lambda s: f"E05-{s}"
nom = lambda b: f"{b} — {E[b]['nom']}"

yakuniy, audit = [], []
yangi = {y["asl"]: y for y in YANGI}
assert len(yangi) == len(YANGI)
for n in range(1, 101):
    qaror, hd, kog, be, mez, muammo, fx, takror, sabab, yd, bet = A[n]
    t0 = asl[n]
    aid = t0["asl_id"]
    if yd is None:
        y = yangi[n]
        b = [eid(x) for x in y["be"]]
        t = {"daraja": y["daraja"], "tur": y["tur"], "ms_turi": y["ms_turi"], "savol": y["savol"],
             "A": y["A"], "B": y["B"], "C": y["C"], "D": y["D"], "kalit": y["kalit"], "izoh": y["izoh"],
             "distraktor_izoh": y["distraktor_izoh"], "bilim_elementi": nom(b[0]), "be_idlar": b,
             "kognitiv": y["kognitiv"], "manba_bet": y["manba_bet"], "audit_holati": "almashtirildi", "asl_id": aid}
        if "rasm" in y:
            t["rasm"] = y["rasm"]
        holat = "almashtirildi"
    else:
        assert n not in yangi, n
        b = [eid(x) for x in be]
        tah = TAHRIR.get(n, {})
        if yd != t0["daraja"]:
            holat = "ko‘chirildi"
        elif qaror == T:
            holat = "tahrirlandi"
        else:
            holat = "saqlandi"
        t = {"daraja": yd, "tur": t0["tur"], "ms_turi": ("xronologik" if n == 95 else None),
             "savol": t0["savol"], "A": t0["A"], "B": t0["B"], "C": t0["C"], "D": t0["D"], "kalit": t0["kalit"],
             "izoh": t0["izoh"], "distraktor_izoh": "", "bilim_elementi": nom(b[0]), "be_idlar": b,
             "kognitiv": kog, "manba_bet": bet, "audit_holati": holat, "asl_id": aid}
        if t0.get("tekshiruv"):
            t["tekshiruv"] = t0["tekshiruv"]
        for k, v in tah.items():
            t[k] = v
        if n == 95:
            t["tur"] = "Xronologiya"
    yakuniy.append(t)
    audit.append({"asl_id": aid, "eski_daraja": t0["daraja"], "haqiqiy_daraja": hd,
                  "bilim_elementi": nom(eid(be[0])), "be_idlar": [eid(x) for x in be], "kognitiv_haqiqiy": kog,
                  "buzilgan_mezonlar": mez, "muammo": muammo, "fakt_xato": fx, "takror_bilan": takror,
                  "qaror": qaror, "sabab": sabab, "manba": f"{bet}-bet", "yakuniy_holat": holat})

# daraja nazorati
c = collections.Counter(t["daraja"] for t in yakuniy)
assert all(c[d] == 20 for d in range(1, 6)), c

# qamrov
qam = collections.Counter(b for t in yakuniy for b in t["be_idlar"])
dastlab = collections.Counter(eid(b) for n in range(1, 101) for b in A[n][3])
bank = []
for e in xar["elementlar"]:
    e["istisno"] = None
    k = qam[e["id"]]
    if k == 0:
        e["istisno"] = "100 talik limit — qo‘shimcha bankka"
        bank.append({"element": e["id"], "tavsiya": "Qamralmagan — 2–3-darajada savol tuzish tavsiya etiladi."})
    elif k >= 6:
        bank.append({"element": e["id"], "tavsiya": f"Yakuniy testda {k} ta savolda (turli darajada va ko‘nikmada) — yangi savollar uchun kamroq ustuvor; mavzuning markaziy elementi."})
xar["qoshimcha_bank"] = bank or [{"element": "—", "tavsiya": "Barcha 56 element yakuniy testda qamrab olingan; qo‘shimcha bank uchun alohida element qolmadi. Rang ramzlari (E05-44…48) va atamalar (E05-49…51) bo‘yicha qo‘shimcha 2-darajali variantlar tuzish mumkin."}]
ab = [e for e in xar["elementlar"] if e["testga_yaroqli"]]
d_q = sum(1 for e in ab if dastlab[e["id"]])
y_q = sum(1 for e in ab if qam[e["id"]])
xar["mavzu_xulosa"] = {
    "dastlabki_muammolar": "Asl 100 savol 2010-yil Konsepsiyasi, Bosh vazir nomzodi tartibi, qabulxonalar va strategiya ranglari atrofida takrorlanadi: bir fakt bir xil usulda 3–8 martagacha so‘ralgan (masalan, ranglar 8 ta, Bosh vazir nomzodi 6 ta, Milliy komissiya 3 ta savolda). 4–5-darajadagi savollarning aksariyati faqat eslash bilan yechiladi; ayrim savollarda javob savol matnida berilgan (040) yoki distraktorlar bema’ni. Asl manba_bet deyarli hammasida bir betga siljigan, atamalar uchun «Q» (qo‘llanma) ko‘rsatilgan. "
                          f"Dastlabki qamrov: {d_q}/{len(ab)} element ({100*d_q/len(ab):.0f}%).",
    "hal_etilmagan": "Mavzu matni qisqa (5 bet) — 100 savol uchun markaziy A elementlar (E05-02, E05-30, E05-39, E05-53) turli darajalarda va turli ko‘nikma bilan bir necha marta ishlatildi. 2018-yildan keyingi o‘zgarishlar (2023-yilgi Konstitutsiya, Taraqqiyot strategiyasi, agentlik va NNT statistikasi) rasmiy manba bilan tekshirilmagan; savollar darslik ma’lumoti doirasida tuzilgan. "
                     f"Yakuniy qamrov: {y_q}/{len(ab)} element ({100*y_q/len(ab):.0f}%).",
}
json.dump(xar, open(f"{P}/xarita.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(audit, open(f"{P}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for d in range(1, 6):
    json.dump([t for t in yakuniy if t["daraja"] == d], open(f"{P}/qism_{d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(yakuniy, open(f"{P}/yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("daraja:", dict(c), "| qamrov dastlab", d_q, "yakuniy", y_q, "/", len(ab))
print("qarorlar:", collections.Counter(a["qaror"] for a in audit))
print("holat:", collections.Counter(a["yakuniy_holat"] for a in audit))
