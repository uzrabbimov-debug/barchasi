import json, sys
P = "/opt/claude-navbat/ish/5/ish_mat/10"
sys.path.insert(0, P)
from data_saqla import K
from data_yangi import Y
asl = {int(t["asl_id"].split("#")[1]): t for t in json.load(open(f"{P}/asl.json"))["testlar"]}
xar = json.load(open(f"{P}/xarita.json"))
E = {e["id"]: e["nom"] for e in xar["elementlar"]}
def be_nom(be): return f"{be[0]} — {E[be[0]]}"
TUR_ASL = lambda t: t["tur"] if t["tur"] != "Masala" else "Qo‘llash"
yak, aud = [], []
for n in range(1, 101):
    a = asl[n]; aid = a["asl_id"]
    if n in K:
        r = K[n]
        t = {"daraja": r["d"], "tur": r.get("tur", TUR_ASL(a)), "ms_turi": r.get("ms"),
             "savol": r.get("savol", a["savol"])}
        for h in "ABCD": t[h] = r.get(h, a[h])
        t["kalit"] = r.get("kalit", a["kalit"])
        t["izoh"] = r.get("izoh", a["izoh"]); t["distraktor_izoh"] = r["di"]
        t["bilim_elementi"] = be_nom(r["be"]); t["be_idlar"] = r["be"]; t["kognitiv"] = r["kog"]
        t["manba_bet"] = r["bet"]; t["audit_holati"] = r["h"]; t["asl_id"] = aid
        if "rasm" in r: t["rasm"] = r["rasm"]
        if r["h"] in ("tahrirlandi",) and t["savol"] == a["savol"]:
            print("DIQQAT: tahrirlangan savol matni o‘zgarmagan", aid)
        aud.append({"asl_id": aid, "eski_daraja": a["daraja"], "haqiqiy_daraja": r["hd"], "bilim_elementi": be_nom(r["be"]),
                    "be_idlar": r["be"], "kognitiv_haqiqiy": r["kog"], "buzilgan_mezonlar": r["mez"], "muammo": r["mu"],
                    "fakt_xato": False, "takror_bilan": r.get("takror", []), "qaror": r["q"], "sabab": r["sab"],
                    "manba": f"{r['bet']}-bet", "yakuniy_holat": r["h"]})
    else:
        au, r = Y[n]
        t = {"daraja": r["d"], "tur": r["tur"], "ms_turi": r.get("ms"), "savol": r["savol"]}
        for h in "ABCD": t[h] = r[h]
        t["kalit"] = r["kalit"]; t["izoh"] = r["izoh"]; t["distraktor_izoh"] = r["di"]
        t["bilim_elementi"] = be_nom(r["be"]); t["be_idlar"] = r["be"]; t["kognitiv"] = r["kog"]
        t["manba_bet"] = r["bet"]; t["audit_holati"] = "almashtirildi"; t["asl_id"] = aid
        aud.append({"asl_id": aid, "eski_daraja": a["daraja"], "haqiqiy_daraja": au["hd"], "bilim_elementi": be_nom(au["be"]),
                    "be_idlar": au["be"], "kognitiv_haqiqiy": au["kog"], "buzilgan_mezonlar": au["mez"], "muammo": au["mu"],
                    "fakt_xato": au["fx"], "takror_bilan": au["takror"], "qaror": au["q"], "sabab": au["sab"],
                    "manba": (a.get("manba_bet") and f"asl: {a['manba_bet']}-bet; yangi savol: {r['bet']}-bet"),
                    "yakuniy_holat": "almashtirildi"})
    yak.append(t)
yak.sort(key=lambda t: t["daraja"])
for d in range(1, 6):
    q = [t for t in yak if t["daraja"] == d]
    json.dump(q, open(f"{P}/qism_{d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(d, len(q))
json.dump(aud, open(f"{P}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(yak, open(f"{P}/yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
# qamrov va xarita yangilash
from collections import Counter
dq = Counter(b for x in aud if x["qaror"] != "ALMASHTIRISH" for b in x["be_idlar"])
dq0 = Counter(b for x in aud for b in x["be_idlar"])
yq = Counter(b for t in yak for b in t["be_idlar"])
ok = [e for e in xar["elementlar"] if e["testga_yaroqli"]]
print("dastlabki qamrov (asl savollar tekshirgan):", sum(1 for e in ok if dq0[e["id"]]), "/", len(ok))
print("yakuniy:", sum(1 for e in ok if yq[e["id"]]), "/", len(ok))
for e in ok:
    if not yq[e["id"]]: print("QAMRALMAGAN", e["id"], e["muhimlik"], e["nom"][:60])
