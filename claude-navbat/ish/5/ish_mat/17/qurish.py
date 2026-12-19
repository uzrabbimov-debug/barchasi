import json, sys, collections
sys.path.insert(0, "/opt/claude-navbat/ish/5/ish_mat/17")
from d_saqla import S
from d_yangi import Y
P = "/opt/claude-navbat/ish/5/ish_mat/17"
asl = json.load(open(f"{P}/asl.json", encoding="utf-8"))
xar = json.load(open(f"{P}/xarita.json", encoding="utf-8"))
E = {e["id"]: e for e in xar["elementlar"]}
A = {int(t["asl_id"].split("#")[1]): t for t in asl["testlar"]}
assert set(S) | set(Y) == set(range(1, 101)) and not set(S) & set(Y)
ASL_BE = {21:["E17-02"],25:["E17-18"],30:["E17-31"],33:["E17-37"],39:["E17-61"],40:["E17-60"],42:["E17-13"],43:["E17-10","E17-11"],
 45:["E17-43","E17-18"],46:["E17-24","E17-26"],49:["E17-30"],52:["E17-39","E17-36"],62:["E17-06","E17-07","E17-08","E17-09"],64:["E17-18"],
 67:["E17-22"],73:["E17-32"],75:["E17-41"],81:["E17-30"],82:["E17-61"],83:["E17-37"],84:["E17-34"],85:["E17-52"],86:["E17-65"],87:["E17-63"],
 89:["E17-48"],91:["E17-47"],92:["E17-55","E17-56"],93:["E17-59"],94:["E17-44"],95:["E17-14"]}
for k_, v_ in ASL_BE.items(): Y[k_]["asl_be"] = v_
def be_nom(b): return f"{b[0]} — {E[b[0]]['nom']}"
KOGASL = {1: "eslash", 2: "tushunish", 3: "tahlil", 4: "tahlil", 5: "tahlil"}
yak, aud = [], []
for n in range(1, 101):
    a = A[n]; aid = a["asl_id"]
    if n in S:
        s = S[n]
        t = {h: a[h] for h in ("savol", "A", "B", "C", "D", "kalit", "izoh")}
        t.update(s["tahrir"])
        if s["izoh"]: t["izoh"] = s["izoh"]
        q = dict(daraja=s["d"], tur=s["tur"], ms_turi=None, **t, distraktor_izoh=s["dist"], bilim_elementi=be_nom(s["be"]),
                 be_idlar=s["be"], kognitiv=s["kog"], manba_bet=s["bet"], audit_holati=s["holat"], asl_id=aid)
        muammo = s["muammo"]
        if a["manba_bet"] != s["bet"]:
            muammo = (muammo if muammo != "—" else "") + ("; " if muammo != "—" else "") + f"manba_bet {a['manba_bet']} → {s['bet']} (darslik [bet] belgisi bo‘yicha)"
        aud.append(dict(asl_id=aid, eski_daraja=a["daraja"], haqiqiy_daraja=s["haq"], bilim_elementi=be_nom(s["be"]), be_idlar=s["be"],
                        kognitiv_haqiqiy=s["kog"] if s["holat"] == "saqlandi" else KOGASL.get(s["haq"], "tushunish"),
                        buzilgan_mezonlar=s["buz"], muammo=muammo, fakt_xato=False, takror_bilan=s["takror"], qaror=s["qaror"],
                        sabab=s["sabab"], manba=f"{s['bet']}-bet", yakuniy_holat=s["holat"]))
    else:
        y = Y[n]
        q = dict(daraja=y["d"], tur=y["tur"], ms_turi=y["ms"], savol=y["savol"], A=y["A"], B=y["B"], C=y["C"], D=y["D"], kalit=y["kalit"],
                 izoh=y["izoh"], distraktor_izoh=y["dist"], bilim_elementi=be_nom(y["be"]), be_idlar=y["be"], kognitiv=y["kog"],
                 manba_bet=y["bet"], audit_holati="almashtirildi", asl_id=aid)
        if y["rasm"]: q["rasm"] = y["rasm"]
        qaror = "MANBA BILAN TEKSHIRISH" if n == 92 else "ALMASHTIRISH"
        # asl savol tekshirgan element(lar)
        aud.append(dict(asl_id=aid, eski_daraja=a["daraja"], haqiqiy_daraja=y["haq"], bilim_elementi=be_nom(y["asl_be"]) if y.get("asl_be") else None,
                        be_idlar=y.get("asl_be"), kognitiv_haqiqiy=y["kog_asl"], buzilgan_mezonlar=y["buz"], muammo=y["muammo"],
                        fakt_xato=False, takror_bilan=y["takror"], qaror=qaror, sabab=y["sabab"],
                        manba=f"{y['bet']}-bet", yakuniy_holat="almashtirildi"))
    yak.append(q)
json.dump((aud), open(f"{P}/audit_tmp.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(yak, open(f"{P}/yakuniy_tmp.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(collections.Counter(q["daraja"] for q in yak))
