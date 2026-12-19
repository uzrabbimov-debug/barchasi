
import json,os,collections,re
J="/opt/claude-navbat/ish/tarix_tezkor/natija/tarix/json"; W="/opt/claude-navbat/ish/tarix_audit_1206"
R=json.load(open(f"{W}/audit.json")); Q=json.load(open(f"{W}/qamrov.json"))
for r in R:
    p=f"{J}/{r['kod']}.json"
    if os.path.exists(p):
        T=json.load(open(p))["testlar"]; r["betlar_soni"]=len(set(str(t.get("manba_bet")) for t in T))
        r["turlar"]=", ".join(f"{k} {v}" for k,v in collections.Counter(t.get("tur") for t in T).most_common(4))
    else: r["betlar_soni"]=0; r["turlar"]=""
    q=Q.get(r["kod"],{}); nm=re.sub(r"[^\w ]"," ",r["nom"]).split()
    ok = q.get("qamrov") is not None and len(nm)>=4
    r["qamrov_bet"]=q.get("bet",""); r["qamrov_%"]=q.get("qamrov") if ok else None; r["qamralmagan"]=q.get("qamralmagan","") if ok else ""
print(json.dumps(R,ensure_ascii=False))
