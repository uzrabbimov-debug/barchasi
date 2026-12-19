#!/usr/bin/env python3
"""Mavzuni yakunlaydi: python3 skript/yakunla.py NN
ish_mat/NN/yakuniy_xom.json (100 ta test ro'yxati) → natija/tarix/json/trd_11_0NN.json
- darajalar bo'yicha tartiblaydi (daraja ichidagi tartib saqlanadi);
- kalitlarni muvozanatlaydi: har darajada A/B/C/D 5 tadan (jami 25 tadan) — faqat variant o'rni almashadi;
- ID beradi: NN-0D-SSS (mavzu-daraja-tartib raqami);
- audit.json dagi yozuvlarga yangi_id va yangi_daraja ni bog'laydi.
"""
import json, sys, random

ASOS = "/opt/claude-navbat/ish/5"
n = int(sys.argv[1])
kod = f"trd_11_{n:03d}"
p = f"{ASOS}/ish_mat/{n:02d}"
asl = json.load(open(f"{p}/asl.json", encoding="utf-8"))
xom = json.load(open(f"{p}/yakuniy_xom.json", encoding="utf-8"))
T = xom["testlar"] if isinstance(xom, dict) else xom
T = sorted(T, key=lambda t: int(t["daraja"]))          # barqaror tartiblash
rnd = random.Random(1000 + n)

for d in range(1, 6):
    q = [t for t in T if int(t["daraja"]) == d]
    if len(q) != 20:
        continue
    # har harf 5 tadan bo'lishi kerak; ortiqchasini kamomadli harfga ko'chiramiz (faqat 2 variant o'rni almashadi)
    son = {h: sum(1 for t in q if t["kalit"] == h) for h in "ABCD"}
    kerak = [h for h in "ABCD" for _ in range(max(0, 5 - son[h]))]
    rnd.shuffle(kerak)
    ortiq = {h: max(0, son[h] - 5) for h in "ABCD"}
    idx = list(range(20)); rnd.shuffle(idx)
    for i in idx:
        t = q[i]
        if ortiq[t["kalit"]] > 0 and kerak:
            eski, yangi = t["kalit"], kerak.pop()
            t[eski], t[yangi] = t[yangi], t[eski]
            t["kalit"] = yangi
            ortiq[eski] -= 1

hisob = {}
for i, t in enumerate(T, 1):
    d = int(t["daraja"])
    t["daraja"] = d
    t["id"] = f"{n:02d}-{d:02d}-{i:03d}"
    t.setdefault("tekshiruv", None)
    if t.get("asl_id"):
        hisob[t["asl_id"]] = (t["id"], d)

tartib = ["id", "daraja", "tur", "ms_turi", "savol", "A", "B", "C", "D", "kalit", "izoh", "distraktor_izoh",
          "bilim_elementi", "be_idlar", "kognitiv", "manba_bet", "audit_holati", "asl_id", "tekshiruv", "rasm"]
T = [{k: t[k] for k in tartib if k in t} | {k: v for k, v in t.items() if k not in tartib} for t in T]
out = {"mavzu_id": asl["mavzu_id"], "mavzu_kodi": kod, "mavzu": asl["mavzu"], "bolim": asl["bolim"],
       "manba": "N. Jo‘rayev, A. Zamonov. O‘zbekiston tarixi (Mustaqillik davri). 11-sinf, 1-nashr. "
                "Toshkent: G‘afur G‘ulom NMIU, 2018 + UZZEHN premium qo‘llanma",
       "testlar": T}
json.dump(out, open(f"{ASOS}/natija/tarix/json/{kod}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

au = json.load(open(f"{p}/audit.json", encoding="utf-8"))
for a in au:
    yid, yd = hisob.get(a["asl_id"], (None, None))
    a["yangi_id"], a["yangi_daraja"] = yid, yd
json.dump(au, open(f"{p}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("yozildi:", f"natija/tarix/json/{kod}.json", len(T), "ta")
