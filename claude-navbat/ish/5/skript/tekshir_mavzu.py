#!/usr/bin/env python3
"""Mavzuni to'liq tekshiradi: python3 skript/tekshir_mavzu.py NN  → OK yoki XATOLAR (+ OGOHLANTIRISHLAR)."""
import json, re, sys, subprocess, difflib, collections

ASOS = "/opt/claude-navbat/ish/5"
n = int(sys.argv[1])
kod = f"trd_11_{n:03d}"
p = f"{ASOS}/ish_mat/{n:02d}"
X, W = [], []
f = json.load(open(f"{ASOS}/natija/tarix/json/{kod}.json", encoding="utf-8"))
xar = json.load(open(f"{p}/xarita.json", encoding="utf-8"))
au = json.load(open(f"{p}/audit.json", encoding="utf-8"))
asl = json.load(open(f"{p}/asl.json", encoding="utf-8"))
T = f["testlar"]

# 1) umumiy tekshir.py
r = subprocess.run(["python3", "/opt/claude-navbat/manba/test/tekshir.py", f"{ASOS}/natija/tarix/json/{kod}.json"],
                   capture_output=True, text=True)
for line in r.stdout.splitlines():
    m = re.match(r"#(\d+): (.*)", line)
    if m:
        t = T[int(m.group(1)) - 1]
        if m.group(2) == "bazada bor savol":
            if t.get("audit_holati") not in ("saqlandi", "ko‘chirildi"):
                X.append(f"{t.get('id')}: yangi/tahrirlangan savol bazadagi savol bilan bir xil")
            continue
        X.append(f"{t.get('id')}: {m.group(2)}")
    elif line.strip() and line.strip() not in ("OK", "XATOLAR:"):
        X.append("tekshir.py: " + line.strip())

# 2) elementlar xaritasi
E = {e["id"]: e for e in xar.get("elementlar", [])}
if len(E) < 15:
    X.append(f"xaritada {len(E)} ta element — juda kam")
TOIFA = {"sana", "shaxs", "tashkilot", "voqea", "hujjat", "sabab-oqibat", "bosqich", "tushuncha", "raqam",
         "taqqoslash", "boglanish"}
for e in E.values():
    if not re.fullmatch(rf"E{n:02d}-\d{{2,3}}", e["id"]):
        X.append(f"element ID formati: {e['id']}")
    if e.get("toifa") not in TOIFA:
        X.append(f"{e['id']}: toifa '{e.get('toifa')}' noma'lum")
    if e.get("muhimlik") not in ("A", "B", "C"):
        X.append(f"{e['id']}: muhimlik A/B/C emas")
    if not e.get("bet"):
        X.append(f"{e['id']}: bet ko'rsatilmagan")

# 3) yakuniy testlar
KOG = {"eslash", "tushunish", "qo‘llash", "tahlil", "baholash"}
HOL = {"saqlandi", "tahrirlandi", "ko‘chirildi", "almashtirildi"}
TUR = {"Fakt", "Tushuncha", "Sabab-oqibat", "Xronologiya", "Taqqoslash", "Manba tahlili", "Grafik/jadval", "Qo‘llash"}
MST = {"manba", "kop_faktli", "sabab_oqibat", "xronologik", "ziddiyat"}
ids, asl_ids = set(), collections.Counter()
qamrov = collections.Counter()
for t in T:
    i = t.get("id", "?")
    if i in ids:
        X.append(f"{i}: ID takrorlangan")
    ids.add(i)
    for k in ("izoh", "manba_bet", "bilim_elementi", "kognitiv", "audit_holati", "tur"):
        if not t.get(k):
            X.append(f"{i}: '{k}' bo'sh")
    if t.get("kognitiv") not in KOG:
        X.append(f"{i}: kognitiv '{t.get('kognitiv')}'")
    if t.get("audit_holati") not in HOL:
        X.append(f"{i}: audit_holati '{t.get('audit_holati')}'")
    if t.get("tur") not in TUR:
        X.append(f"{i}: tur '{t.get('tur')}'")
    be = t.get("be_idlar") or []
    if not be:
        X.append(f"{i}: be_idlar bo'sh")
    for b in be:
        if b not in E:
            X.append(f"{i}: be_idlar da noma'lum element {b}")
        qamrov[b] += 1
    if not str(t.get("bilim_elementi", "")).startswith(be[0] if be else "§"):
        X.append(f"{i}: bilim_elementi be_idlar[0] bilan boshlanmaydi")
    if t["daraja"] == 5 and t.get("ms_turi") not in MST:
        X.append(f"{i}: ms_turi '{t.get('ms_turi')}'")
    if t["daraja"] >= 3 and len(be) < 2 and t.get("tur") != "Tushuncha":
        W.append(f"{i}: {t['daraja']}-daraja, lekin bitta bilim elementi")
    if t.get("asl_id"):
        asl_ids[t["asl_id"]] += 1
    else:
        X.append(f"{i}: asl_id yo'q (har yakuniy savol bitta asl savol o'rnini egallaydi)")
    matn = " ".join([t.get("izoh", ""), t.get("distraktor_izoh") or ""])
    if re.search(r"\b[ABCD][)\]]?\s+(variant|javob)|\(([ABCD])\)|\b[ABCD]-variant", matn):
        X.append(f"{i}: izohda variant harfi tilga olingan (harflar muvozanatda o'zgaradi)")
    if t["daraja"] == 5 and len(t.get("izoh", "")) < 120:
        W.append(f"{i}: MS+ izohi qisqa ({len(t.get('izoh',''))} belgi)")
    v = [t[h] for h in "ABCD"]
    L = [len(x) for x in v]
    if len(t[t["kalit"]]) == max(L) and max(L) > 1.6 * sorted(L)[2] and max(L) > 25:
        W.append(f"{i}: to'g'ri javob boshqalardan ancha uzun")
for a, c in asl_ids.items():
    if c > 1:
        X.append(f"asl_id {a} {c} marta ishlatilgan")
aslar = {t["asl_id"] for t in asl["testlar"]}
if set(asl_ids) != aslar:
    X.append(f"asl_id lar to'plami asl 100 taga mos emas (yo'q: {sorted(aslar - set(asl_ids))[:5]}...)")

kal = collections.Counter(t["kalit"] for t in T)
if any(kal[h] != 25 for h in "ABCD"):
    X.append(f"kalitlar taqsimoti {dict(kal)} (25/25/25/25 bo'lsin)")
ms = collections.Counter(t.get("ms_turi") for t in T if t["daraja"] == 5)
reja = {"manba": 5, "kop_faktli": 5, "sabab_oqibat": 4, "xronologik": 3, "ziddiyat": 3}
if any(abs(ms[k] - v) > 1 for k, v in reja.items()):
    W.append(f"MS+ taqsimoti tavsiyadan farq qiladi: {dict(ms)}")

# 4) qamrov — A/B elementlar
for e in E.values():
    if e.get("testga_yaroqli", True) and e["muhimlik"] in ("A", "B") and not qamrov[e["id"]] and not e.get("istisno"):
        X.append(f"{e['id']} ({e['muhimlik']}) qamrab olinmagan va istisno sababi yozilmagan")

# 5) audit
if len(au) != 100 or {a["asl_id"] for a in au} != aslar:
    X.append(f"audit.json 100 ta asl savolni to'liq qamramaydi ({len(au)} ta)")
QAR = {"SAQLASH", "TAHRIRLASH", "DARAJANI O‘ZGARTIRISH", "ALMASHTIRISH", "MANBA BILAN TEKSHIRISH"}
holat = {t["asl_id"]: t for t in T}
for a in au:
    if a.get("qaror") not in QAR:
        X.append(f"audit {a['asl_id']}: qaror '{a.get('qaror')}'")
    for k in ("sabab", "bilim_elementi", "kognitiv_haqiqiy", "haqiqiy_daraja", "yakuniy_holat"):
        if a.get(k) in (None, ""):
            X.append(f"audit {a['asl_id']}: '{k}' bo'sh")
    for b in a.get("be_idlar") or []:
        if b not in E:
            X.append(f"audit {a['asl_id']}: noma'lum element {b}")
    t = holat.get(a["asl_id"])
    if t and a.get("yakuniy_holat") != t.get("audit_holati"):
        X.append(f"audit {a['asl_id']}: yakuniy_holat '{a.get('yakuniy_holat')}' ≠ testdagi '{t.get('audit_holati')}'")
    if t and a.get("qaror") == "SAQLASH" and t.get("audit_holati") != "saqlandi":
        W.append(f"audit {a['asl_id']}: qaror SAQLASH, lekin holat {t.get('audit_holati')}")

# 6) takroriylik (mavzu ichida, matn o'xshashligi)
def nm(s): return re.sub(r"\W+", " ", s.lower())
for a in range(len(T)):
    for b in range(a + 1, len(T)):
        if difflib.SequenceMatcher(None, nm(T[a]["savol"]), nm(T[b]["savol"])).ratio() > 0.85:
            W.append(f"{T[a]['id']} ~ {T[b]['id']}: savol matni juda o'xshash")

ab = [e for e in E.values() if e.get("testga_yaroqli", True)]
qam = sum(1 for e in ab if qamrov[e["id"]])
print(f"Elementlar: {len(ab)} ta testga yaroqli, qamrab olingan: {qam} ({100*qam/max(1,len(ab)):.1f}%)")
if W:
    print("OGOHLANTIRISHLAR:\n" + "\n".join(W[:60]))
print("OK" if not X else "XATOLAR:\n" + "\n".join(X[:100]))
sys.exit(0 if not X else 1)
