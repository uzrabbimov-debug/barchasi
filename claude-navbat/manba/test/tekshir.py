#!/usr/bin/env python3
"""Bitta mavzu JSON faylini tekshiradi: python3 tekshir.py fayl.json  → OK yoki xatolar ro'yxati."""
import json, re, sqlite3, sys, unicodedata
import math
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chizma
MAT = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
MAT.update(ln=math.log, abs=abs, round=round, min=min, max=max)
_SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")


def sonlar(v):
    """Variantdagi sonlar: 0,177 · 2,5·10⁵ · 10⁻³ · 3·10^-4 → float ro'yxati."""
    v = v.replace(" ", "").replace("\u2009", "").replace("−", "-").replace(",", ".")
    out = []
    for m in re.finditer(r"(-?\d+(?:\.\d+)?)(?:([·×*x]10)?([⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+|\^\(?-?\d+\)?))?", v):
        a, kop, d = m.groups()
        x = float(a); out.append(x)
        if d:
            n = int(d.translate(_SUP).strip("^()"))
            try:
                out.append(x * 10 ** n if kop else x ** n)
            except OverflowError:
                pass
    return out


SNAP = "file:/opt/claude-navbat/manba/snapshot/current.db?mode=ro"
f = json.load(open(sys.argv[1], encoding="utf-8"))
X = []
T = f.get("testlar") or []
if len(T) != 100:
    X.append(f"jami {len(T)} ta (100 bo'lishi kerak)")
def norm(s):
    s = unicodedata.normalize("NFKC", s or "").lower()
    return re.sub(r"[\W_]+", " ", s.replace("‘", "").replace("’", "").replace("'", "")).strip()   # α/β/γ ham farqlanadi
mavjud = set()
try:
    c = sqlite3.connect(SNAP, uri=True)
    mavjud = {norm(q) for (q,) in c.execute("select question_text from tests where topic_id=?", (int(f["mavzu_id"]),))}
except Exception as e:
    X.append(f"bazaga ulanib bo'lmadi: {e}")
korildi = set()
for d in range(1, 6):
    q = [t for t in T if t.get("daraja") == d]
    if len(q) != 20:
        X.append(f"{d}-daraja: {len(q)} ta (20 bo'lishi kerak)")
    k = [t.get("kalit") for t in q]
    for h in "ABCD":
        if q and not 3 <= k.count(h) <= 7:
            X.append(f"{d}-daraja: '{h}' kaliti {k.count(h)} marta (3–7 bo'lsin)")
for n, t in enumerate(T, 1):
    s = t.get("savol") or ""
    v = [t.get(h) or "" for h in "ABCD"]
    if t.get("kalit") not in ("A", "B", "C", "D"):
        X.append(f"#{n}: kalit noto'g'ri")
    if not s.strip() or any(not x.strip() for x in v):
        X.append(f"#{n}: bo'sh savol yoki variant")
    if len(set(norm(x) for x in v)) < 4:
        X.append(f"#{n}: variantlar takrorlangan")
    if len(s) > 300 or any(len(x) > 120 for x in v):
        X.append(f"#{n}: savol >300 yoki variant >120 belgi")
    if len((t.get("izoh") or "").strip()) < 20:
        X.append(f"#{n}: izoh juda qisqa")
    hamma = " ".join([s, *v, t.get("izoh") or ""])
    if re.search(r"[А-Яа-яЁёЎўҚқҒғҲҳ]", hamma):
        X.append(f"#{n}: kirill harfi bor")
    if re.search(r"[oOgG]['`ʻʼ’]", hamma):
        X.append(f"#{n}: o‘/g‘ da noto'g'ri belgi (‘ U+2018 bo'lsin)")
    if re.search(r"(barcha javoblar|hech biri)", hamma.lower()):
        X.append(f"#{n}: 'barcha javoblar/hech biri' varianti")
    ns = norm(s)
    if ns in korildi:
        X.append(f"#{n}: savol shu faylda takrorlangan")
    if ns in mavjud:
        X.append(f"#{n}: bazada bor savol")
    korildi.add(ns)
    r = t.get("rasm")
    if r:
        try:
            if r.get("tur") == "grafik":
                assert float(r["x_max"]) > float(r.get("x_min", 0)) and float(r["y_max"]) > float(r.get("y_min", 0))
                assert r.get("chiziqlar") and all(len(c["nuqtalar"]) >= 2 for c in r["chiziqlar"])
                for c in r["chiziqlar"]:
                    for x, y in c["nuqtalar"]:
                        assert float(r.get("x_min", 0)) - 1e-9 <= float(x) <= float(r["x_max"]) + 1e-9, "nuqta chegaradan tashqarida"
                        assert float(r.get("y_min", 0)) - 1e-9 <= float(y) <= float(r["y_max"]) + 1e-9, "nuqta chegaradan tashqarida"
            elif r.get("tur") == "jadval":
                assert r.get("ustunlar") and r.get("qatorlar"), "jadval bo'sh"
                assert all(len(q) == len(r["ustunlar"]) for q in r["qatorlar"]), "ustun soni mos emas"
            elif r.get("tur") == "chizma":
                chizma.tozala_svg(r.get("svg", ""))
            else:
                raise AssertionError("tur grafik, jadval yoki chizma bo'lsin")
        except Exception as e:
            X.append(f"#{n}: rasm maydoni xato ({e})")
    elif re.search(r"(qo.llanmadagi|kitobdagi|darslikdagi|rasmda|chizmada|sxemada)", s.lower()) or \
            re.search(r"(grafik|jadval)\w*.{0,40}(berilgan|ko.rsatilgan|tasvirlangan|keltirilgan)", s.lower()):
        X.append(f"#{n}: ko'rinmaydigan rasm/grafikka tayangan (rasm maydoni yo'q)")
    if t.get("tekshiruv"):
        try:
            ifoda = str(t["tekshiruv"]).replace("^", "**").replace("·", "*").replace("×", "*").replace("−", "-")
            val = float(eval(ifoda, {"__builtins__": {}}, MAT))
            raqam = sonlar(t.get(t.get("kalit")) or "")
            if not raqam or not any(abs(r - val) <= abs(val) * 0.02 + 1e-9 for r in raqam):
                X.append(f"#{n}: tekshiruv {val:g} to'g'ri variant soniga mos emas")
        except Exception as e:
            X.append(f"#{n}: tekshiruv ifodasi xato ({e})")
print("OK" if not X else "XATOLAR:\n" + "\n".join(X[:80]))
sys.exit(0 if not X else 1)
