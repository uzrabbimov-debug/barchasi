#!/usr/bin/env python3
"""s_past + s_yuqori + s_audit → qism_1..5.json, yakuniy_xom.json, audit.json; xarita.json ga qamrov/istisno."""
import json, os, sys, collections, re
P = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, P)
from s_past import L1, L2, L3
from s_yuqori import L4, L5
from s_audit import A, S, T, D, AL, M

asl = {t["asl_id"].split("#")[1]: t for t in json.load(open(f"{P}/asl.json", encoding="utf-8"))["testlar"]}
xar = json.load(open(f"{P}/xarita.json", encoding="utf-8"))
E = {e["id"]: e for e in xar["elementlar"]}

HOLAT = {S: "saqlandi", T: "tahrirlandi", D: "ko‘chirildi", AL: "almashtirildi", M: "almashtirildi"}
xato = []
yak = []
for daraja, L in enumerate([L1, L2, L3, L4, L5], 1):
    if len(L) != 20:
        xato.append(f"{daraja}-daraja: {len(L)} ta")
    qism = []
    for k, q in L.items():
        a = asl[k]
        t = {}
        if q["holat"] == "saqlandi":
            for f in ("savol", "A", "B", "C", "D", "kalit"):
                t[f] = a[f]
            if "savol" in q and q["savol"] != a["savol"]:
                xato.append(f"{k}: saqlandi/ko‘chirildi, lekin savol o‘zgargan")
        else:
            for f in ("savol", "A", "B", "C", "D", "kalit"):
                t[f] = q.get(f, a[f])
            if q["holat"] == "tahrirlandi" and t["savol"] == a["savol"]:
                xato.append(f"{k}: tahrirlandi, lekin savol matni asl bilan bir xil")
        out = {"daraja": daraja, "tur": q["tur"], "ms_turi": q.get("ms") if daraja == 5 else None,
               "savol": t["savol"], "A": t["A"], "B": t["B"], "C": t["C"], "D": t["D"], "kalit": t["kalit"],
               "izoh": q["izoh"], "distraktor_izoh": q["dz"],
               "bilim_elementi": f"{q['be'][0]} — {E[q['be'][0]]['nom']}", "be_idlar": q["be"],
               "kognitiv": q["kog"], "manba_bet": q["bet"], "audit_holati": q["holat"], "asl_id": a["asl_id"]}
        r = q.get("rasm") or (a.get("rasm") if q["holat"] in ("saqlandi",) else None)
        if r:
            out["rasm"] = r
        for b in q["be"]:
            if b not in E:
                xato.append(f"{k}: noma'lum element {b}")
        au = A[k]
        if HOLAT[au[6]] != q["holat"] and not (au[6] == T and q["holat"] == "tahrirlandi"):
            xato.append(f"{k}: audit qarori {au[6]} ↔ holat {q['holat']}")
        if q["holat"] in ("saqlandi", "tahrirlandi") and int(a["daraja"]) != daraja:
            xato.append(f"{k}: daraja o‘zgargan ({a['daraja']}→{daraja}), lekin holat {q['holat']}")
        if q["holat"] == "ko‘chirildi" and int(a["daraja"]) == daraja:
            xato.append(f"{k}: ko‘chirildi, lekin daraja o‘zgarmagan")
        qism.append(out)
    json.dump(qism, open(f"{P}/qism_{daraja}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    yak += qism

ids = [t["asl_id"] for t in yak]
if len(set(ids)) != 100 or len(ids) != 100:
    c = collections.Counter(ids)
    xato.append(f"asl_id: {len(set(ids))} noyob, takror: {[i for i, n in c.items() if n > 1]}, yo‘q: {sorted(set(asl) - {i.split('#')[1] for i in ids})}")

# audit.json — takror_bilan faqat haqiqiy takrorlar (7-mezon buzilgan savollar va ularning juftlari)
juft = collections.defaultdict(set)
for k, v in A.items():
    if 7 in v[3]:
        for x in v[5]:
            juft[k].add(x); juft[x].add(k)
A = {k: v[:5] + (sorted(juft[k]),) + v[6:] for k, v in A.items()}
yh = {t["asl_id"]: t for t in yak}
aud = []
for k in sorted(asl):
    hd, kog, be, mez, muam, tak, qar, sab, fx = A[k]
    t = yh[asl[k]["asl_id"]]
    bets = sorted({E[b]["bet"] for b in be})
    aud.append({"asl_id": asl[k]["asl_id"], "eski_daraja": int(asl[k]["daraja"]), "haqiqiy_daraja": hd,
                "bilim_elementi": f"{be[0]} — {E[be[0]]['nom']}", "be_idlar": be, "kognitiv_haqiqiy": kog,
                "buzilgan_mezonlar": mez, "muammo": muam, "fakt_xato": fx,
                "takror_bilan": [f"trd_11_001#{x}" for x in tak], "qaror": qar, "sabab": sab,
                "manba": t["manba_bet"] + "-bet" if qar != AL and qar != M else ", ".join(bets) + "-bet (asl savol elementi)",
                "yakuniy_holat": t["audit_holati"]})
json.dump(aud, open(f"{P}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(yak, open(f"{P}/yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# qamrov: dastlabki (asl savollar be_idlar) va yakuniy
yar = [e for e in E.values() if e["testga_yaroqli"]]
dast = collections.Counter(b for a in aud for b in a["be_idlar"])
yaku = collections.Counter(b for t in yak for b in t["be_idlar"])
def foiz(c, m=None):
    s = [e for e in yar if m is None or e["muhimlik"] == m]
    return f"{sum(1 for e in s if c[e['id']])}/{len(s)}"
print("dastlabki:", foiz(dast), "A", foiz(dast, "A"), "B", foiz(dast, "B"), "C", foiz(dast, "C"))
print("yakuniy:  ", foiz(yaku), "A", foiz(yaku, "A"), "B", foiz(yaku, "B"), "C", foiz(yaku, "C"))
print("qamralmagan (yakuniy):", [e["id"] for e in yar if not yaku[e["id"]]])
print("qamralmagan (dastlabki):", [e["id"] for e in yar if not dast[e["id"]]])
print("eng ko‘p ishlatilgan:", yaku.most_common(8))
print("qarorlar:", collections.Counter(a["qaror"] for a in aud))
print("holatlar:", collections.Counter(t["audit_holati"] for t in yak))
print("fakt_xato:", sum(a["fakt_xato"] for a in aud), " takrori bor:", sum(1 for a in aud if a["takror_bilan"]))
print("ms:", collections.Counter(t["ms_turi"] for t in yak if t["daraja"] == 5))

# imlo / uzunlik
for t in yak:
    matn = " ".join([t["savol"], t["A"], t["B"], t["C"], t["D"], t["izoh"], t["distraktor_izoh"], json.dumps(t.get("rasm", ""), ensure_ascii=False)])
    if re.search(r"['`ʻʼ]", matn) or re.search(r"[oOgG]’", matn):
        xato.append(f"{t['asl_id']}: apostrof belgisi")
    if re.search(r"[А-Яа-я]", matn):
        xato.append(f"{t['asl_id']}: kirill")
    if len(t["savol"]) > 300 or max(len(t[h]) for h in "ABCD") > 120:
        xato.append(f"{t['asl_id']}: uzunlik savol={len(t['savol'])} var={max(len(t[h]) for h in 'ABCD')}")
    if re.search(r"\b[ABCD]\b", t["izoh"] + " " + t["distraktor_izoh"]):
        xato.append(f"{t['asl_id']}: izohda yakka harf A/B/C/D")
print("XATO:" if xato else "ichki tekshiruv OK", *xato, sep="\n")
