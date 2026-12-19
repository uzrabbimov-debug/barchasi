#!/usr/bin/env python3
"""s_savollar + s_yuqori + s_audit → qism_1..5.json, yakuniy_xom.json, audit.json; xarita.json ga qamrov/istisno."""
import json, os, sys, re, collections
P = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, P)
from s_savollar import Q
from s_yuqori import Q2
from s_audit import A, S, T, D, AL, M
Q = {**Q, **Q2}
def nm(s):  # imlo: ‘ faqat o/g dan keyin; qolganlari tutuq ’
    if not isinstance(s, str): return s
    s = re.sub(r"(?<![oOgG])‘", "’", s)
    return s.replace("'", "’")
asl = {t["asl_id"].split("#")[1]: t for t in json.load(open(f"{P}/asl.json", encoding="utf-8"))["testlar"]}
xar = json.load(open(f"{P}/xarita.json", encoding="utf-8")); E = {e["id"]: e for e in xar["elementlar"]}
HOL = {S: {"saqlandi"}, T: {"tahrirlandi"}, D: {"ko‘chirildi"}, AL: {"almashtirildi"}, M: {"tahrirlandi", "almashtirildi"}}
xato, yak = [], []
for d in range(1, 6):
    qism = []
    for k, v in Q.items():
        if v["daraja"] != d: continue
        a = asl[k]; t = {}
        for f in ("savol", "A", "B", "C", "D", "kalit"):
            t[f] = nm(a[f]) if v["holat"] in ("saqlandi", "ko‘chirildi") else nm(v.get(f, a[f]))
        if v["holat"] in ("saqlandi", "ko‘chirildi") and "savol" in v: xato.append(f"{k}: saqlandi, lekin savol berilgan")
        if v["holat"] in ("tahrirlandi", "almashtirildi") and "savol" not in v: xato.append(f"{k}: yangi savol matni yo‘q")
        if v["holat"] in ("saqlandi", "tahrirlandi") and int(a["daraja"]) != d: xato.append(f"{k}: daraja o‘zgargan, holat {v['holat']}")
        if v["holat"] == "ko‘chirildi" and int(a["daraja"]) == d: xato.append(f"{k}: ko‘chirildi, daraja o‘zgarmagan")
        if v["holat"] not in HOL[A[k][6]]: xato.append(f"{k}: audit {A[k][6]} ↔ {v['holat']}")
        if A[k][6] == D and A[k][0] != d: xato.append(f"{k}: audit haqiqiy_daraja {A[k][0]} ≠ {d}")
        o = {"daraja": d, "tur": v["tur"], "ms_turi": v["ms"] if d == 5 else None, "savol": t["savol"],
             "A": t["A"], "B": t["B"], "C": t["C"], "D": t["D"], "kalit": t["kalit"], "izoh": nm(v["izoh"]),
             "distraktor_izoh": nm(v["dz"]), "bilim_elementi": f"{v['be'][0]} — {E[v['be'][0]]['nom']}",
             "be_idlar": v["be"], "kognitiv": v["kog"], "manba_bet": v["bet"], "audit_holati": v["holat"], "asl_id": a["asl_id"]}
        if v.get("rasm"): o["rasm"] = v["rasm"]
        for b in v["be"]:
            if b not in E: xato.append(f"{k}: noma’lum element {b}")
        qism.append(o)
    if len(qism) != 20: xato.append(f"{d}-daraja: {len(qism)} ta")
    json.dump(qism, open(f"{P}/qism_{d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    yak += qism
# audit
juft = collections.defaultdict(set)
for k, v in A.items():
    if 7 in v[3]:
        for x in v[5]: juft[k].add(x); juft[x].add(k)
yh = {t["asl_id"]: t for t in yak}; aud = []
for k in sorted(asl):
    hd, kog, be, mez, muam, tak, qar, sab, fx = A[k]; t = yh[asl[k]["asl_id"]]
    for b in be:
        if b not in E: xato.append(f"audit {k}: {b}")
    bets = ", ".join(sorted({E[b]["bet"] for b in be}))
    aud.append({"asl_id": asl[k]["asl_id"], "eski_daraja": int(asl[k]["daraja"]), "haqiqiy_daraja": hd,
                "bilim_elementi": f"{be[0]} — {E[be[0]]['nom']}", "be_idlar": be, "kognitiv_haqiqiy": kog,
                "buzilgan_mezonlar": mez, "muammo": muam, "fakt_xato": fx,
                "takror_bilan": [f"trd_11_023#{x}" for x in sorted(juft[k])], "qaror": qar, "sabab": sab,
                "manba": (t["manba_bet"] if qar != AL else bets) + "-bet", "yakuniy_holat": t["audit_holati"]})
json.dump(aud, open(f"{P}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(yak, open(f"{P}/yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# qamrov
yar = [e for e in E.values() if e["testga_yaroqli"]]
dast = collections.Counter(b for a in aud for b in a["be_idlar"])
dast_sifat = collections.Counter(b for a in aud if a["qaror"] != AL for b in a["be_idlar"])
yaku = collections.Counter(b for t in yak for b in t["be_idlar"])
def foiz(c, m=None):
    s = [e for e in yar if m is None or e["muhimlik"] == m]; n = sum(1 for e in s if c[e["id"]])
    return f"{n}/{len(s)} ({100*n/len(s):.0f}%)"
for e in xar["elementlar"]:
    if e["testga_yaroqli"]:
        e["istisno"] = None if yaku[e["id"]] else "100 talik limit — qo‘shimcha bankka"
bank = []
for e in yar:
    if not yaku[e["id"]]:
        bank.append({"element": e["id"], "tavsiya": "Qamralmagan — 2–3-darajada sana/mazmun savoli"})
    elif yaku[e["id"]] == 1 and e["muhimlik"] in ("A", "B"):
        bank.append({"element": e["id"], "tavsiya": "Faqat bitta savolda tekshirilgan — qo‘shimcha bankka boshqa kognitiv usulda (3–4-daraja) savol tavsiya etiladi"})
xar["qoshimcha_bank"] = bank
xar["mavzu_xulosa"] = {
 "dastlabki_muammolar": "Asl 100 savolning 10 tasi tarixiy bilim talab qilmaydigan arifmetik «Masala» edi (049–056, 092, 094). 4–5-darajadagi savollarning ko‘pi 1–2-daraja savollarini (003, 025, 026, 028–030, 035, 044, 046, 057, 058) mazmunan takrorlagan yoki faqat eslash bilan yechilgan; manba betlari ko‘p hollarda noto‘g‘ri (MDHning 2004–2009-yil voqealari, ShHTning 2003–2017-yil voqealari 136/138-betga yozilgan). Fakt xatosi topilmadi, lekin ayrim izohlarda darslikda yo‘q da’volar bor edi.",
 "hal_etilmagan": "Darslik (2018) ma’lumotlari — MDH tarkibi (Ukraina), ShHT a’zolari va bosh kotibi, Ostona nomi — keyin o‘zgargan; savollar 2018-yil holati bilan cheklandi, hozirgi holat rasmiy manba bilan tekshirilmagan."}
json.dump(xar, open(f"{P}/xarita.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("dastlabki (asl savollar):", foiz(dast), "A", foiz(dast, "A"), "B", foiz(dast, "B"), "C", foiz(dast, "C"))
print("dastlabki (sifatli, almashtirilmagan):", foiz(dast_sifat), "A", foiz(dast_sifat, "A"), "B", foiz(dast_sifat, "B"), "C", foiz(dast_sifat, "C"))
print("yakuniy:", foiz(yaku), "A", foiz(yaku, "A"), "B", foiz(yaku, "B"), "C", foiz(yaku, "C"))
print("qamralmagan yakuniy:", [e["id"] for e in yar if not yaku[e["id"]]], " dastlabki:", [e["id"] for e in yar if not dast[e["id"]]])
print("ko‘p:", yaku.most_common(6))
print("qarorlar:", collections.Counter(a["qaror"] for a in aud), "holat:", collections.Counter(t["audit_holati"] for t in yak))
print("fakt_xato:", sum(a["fakt_xato"] for a in aud), " takrorli:", sum(1 for a in aud if a["takror_bilan"]))
for t in yak:
    m = " ".join([t["savol"], t["A"], t["B"], t["C"], t["D"], t["izoh"], t["distraktor_izoh"], json.dumps(t.get("rasm", ""), ensure_ascii=False)])
    if re.search(r"['`ʻʼ]", m) or re.search(r"[oOgG]’", m) or re.search(r"(?<![oOgG])‘", m): xato.append(f"{t['asl_id']}: apostrof")
    if re.search(r"[А-Яа-я]", m): xato.append(f"{t['asl_id']}: kirill")
    if len(t["savol"]) > 300 or max(len(t[h]) for h in "ABCD") > 120: xato.append(f"{t['asl_id']}: uzunlik {len(t['savol'])}/{max(len(t[h]) for h in 'ABCD')}")
    if re.search(r"\b[ABCD]\b(?!’)", t["izoh"] + " " + t["distraktor_izoh"]): xato.append(f"{t['asl_id']}: izohda harf")
    L = sorted(len(t[h]) for h in "ABCD")
    if len(t[t["kalit"]]) == L[3] and L[3] > 1.25 * L[2] and L[3] > 20: xato.append(f"{t['asl_id']}: kalit eng uzun {L}")
print("XATO:" if xato else "ichki tekshiruv OK", *xato, sep="\n")
