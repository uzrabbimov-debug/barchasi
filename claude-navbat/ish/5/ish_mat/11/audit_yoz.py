import json
P="/opt/claude-navbat/ish/5/ish_mat/11/"
exec(open(P+"qism_saqlangan.py",encoding="utf-8").read())
asl={t["asl_id"]:t for t in json.load(open(P+"asl.json",encoding="utf-8"))["testlar"]}
E={e["id"]:e for e in json.load(open(P+"xarita.json",encoding="utf-8"))["elementlar"]}
aid=lambda n:f"trd_11_011#{n:03d}"
nom=lambda b:f"{b} — {E[b]['nom']}"
AU=[]
for (no,d,tur,be,kog,qaror,holat,mez,muammo,sabab,bet,takror,di,ov) in K:
    o=asl[aid(no)]
    AU.append({"asl_id":aid(no),"eski_daraja":o["daraja"],"haqiqiy_daraja":d,"bilim_elementi":nom(be[0]),"be_idlar":be,
      "kognitiv_haqiqiy":kog,"buzilgan_mezonlar":mez,"muammo":muammo,"fakt_xato":False,"takror_bilan":takror,
      "qaror":qaror,"sabab":sabab,"manba":bet+"-bet","yakuniy_holat":holat})
for no,(be,mez,muammo,sabab,takror,hd) in A.items():
    o=asl[aid(no)]
    AU.append({"asl_id":aid(no),"eski_daraja":o["daraja"],"haqiqiy_daraja":hd,"bilim_elementi":nom(be[0]),"be_idlar":be,
      "kognitiv_haqiqiy":"eslash" if hd==1 else "tushunish","buzilgan_mezonlar":mez,"muammo":muammo,"fakt_xato":False,
      "takror_bilan":takror,"qaror":"ALMASHTIRISH","sabab":sabab,
      "manba":E[be[0]]["bet"]+"-bet (asl: "+str(o.get("manba_bet"))+")","yakuniy_holat":"almashtirildi"})
AU.sort(key=lambda a:a["asl_id"])
json.dump(AU,open(P+"audit.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
import collections; print(len(AU), collections.Counter(a["qaror"] for a in AU))
