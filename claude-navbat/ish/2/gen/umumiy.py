# -*- coding: utf-8 -*-
"""MS+ fizika masalalari uchun umumiy yordamchi: son formatlash, variantlarni joylash,
tekshiruv ifodasini hisoblash va to‘g‘ri variant bilan solishtirish, JSON yozish."""
import json, math, re, subprocess, sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parent.parent
CHIQ = ILDIZ / "natija" / "msplus" / "fizika" / "json"
MAT = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
MAT.update(ln=math.log, abs=abs, round=round, min=min, max=max)
_SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
_SUPR = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")


def hisob(ifoda):
    ifoda = str(ifoda).replace("^", "**").replace("·", "*").replace("×", "*").replace("−", "-")
    return float(eval(ifoda, {"__builtins__": {}}, MAT))


def sonlar(v):
    v = v.replace(" ", "").replace(" ", "").replace("−", "-").replace(",", ".")
    out = []
    for m in re.finditer(r"(-?\d+(?:\.\d+)?)(?:([·×*x]10)?([⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+|\^\(?-?\d+\)?))?", v):
        a, kop, d = m.groups()
        x = float(a); out.append(x)
        if d:
            n = int(d.translate(_SUPR).strip("^()"))
            try:
                out.append(x * 10 ** n if kop else x ** n)
            except OverflowError:
                pass
    return out


def _mantissa(x, r):
    s = f"{x:.{r}g}"
    if "e" in s:
        s = f"{x:.{r}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def f(x, r=3):
    """Sonni o‘zbekcha yozish: 12,5 · 1 250 · 2,4·10⁵ · −3,6."""
    if x == 0:
        return "0"
    ishora = "−" if x < 0 else ""
    x = abs(x)
    if x >= 1e5 or x < 1e-2:
        d = math.floor(math.log10(x))
        m = x / 10 ** d
        m = float(f"{m:.{r}g}")
        if m >= 10:
            m /= 10; d += 1
        ms = _mantissa(m, r).replace(".", ",")
        bosh = "" if ms == "1" else ms + "·"
        return ishora + bosh + "10" + str(d).translate(_SUP)
    s = _mantissa(float(f"{x:.{r}g}"), r)
    butun, _, kasr = s.partition(".")
    if len(butun) >= 4:
        b = int(butun)
        butun = f"{b:,}".replace(",", " ")
    return ishora + butun + ("," + kasr if kasr else "")


SAN = []


def M(savol, ifoda, xatolar, birlik, izoh, bet, mavzu, rasm=None, r=3, yoz=None):
    """ifoda — to‘g‘ri javob (tekshiruv); xatolar — 3 ta adashtiruvchi (ifoda yoki son);
    yoz — variant matni uchun funksiya (son → str), bo‘lmasa f(x, r) + birlik."""
    SAN.append(dict(savol=savol, ifoda=ifoda, xatolar=xatolar, birlik=birlik, izoh=izoh,
                    bet=bet, mavzu=mavzu, rasm=rasm, r=r, yoz=yoz))


def _qur(d, n):
    yoz = d["yoz"] or (lambda x: f(x, d["r"]) + (" " + d["birlik"] if d["birlik"] else ""))
    togri = hisob(d["ifoda"])
    vals = [togri] + [hisob(x) for x in d["xatolar"]]
    matn = [yoz(v) for v in vals]
    X = []
    if len(set(matn)) != 4:
        X.append(f"#{n}: variantlar takrorlanadi {matn}")
    for v in vals[1:]:
        if (abs(v - togri) <= abs(togri) * 0.03) if togri else abs(v) < 1e-12:
            X.append(f"#{n}: adashtiruvchi {v:g} to‘g‘ri javobga juda yaqin ({togri:g})")
    raqam = sonlar(matn[0])
    if not any(abs(q - togri) <= abs(togri) * 0.02 + 1e-9 for q in raqam):
        X.append(f"#{n}: tekshiruv {togri:g} variant matniga mos emas: {matn[0]}")
    juft = sorted(zip(vals, matn, [1, 0, 0, 0]), key=lambda z: z[0])
    return togri, juft, X


def yoz(bolim_no, test_soni=30):
    mv = json.loads(subprocess.run([sys.executable, "/opt/claude-navbat/manba/test/mavzular.py", "fizika"],
                                   capture_output=True, text=True).stdout)
    kodlar = {m["mavzu_kodi"] for m in mv}      # boshqa bo‘lim mavzusi ham bo‘lishi mumkin (kesishma)
    mv = [m for m in mv if m["bolim_no"] == bolim_no]
    bolim, mavzu_idlar = mv[0]["bolim"], [m["mavzu_id"] for m in mv]
    xato = [f"#{i}: begona mavzu {k}" for i, d in enumerate(SAN, 1)
            for k in (d["mavzu"] if isinstance(d["mavzu"], list) else [d["mavzu"]]) if k not in kodlar]
    qurilgan = [_qur(d, i) for i, d in enumerate(SAN, 1)]
    for _, _, X in qurilgan:
        xato += X
    if len(SAN) != test_soni:
        xato.append(f"jami {len(SAN)} ta ({test_soni} bo‘lishi kerak)")
    # kalitni tenglashtirish: o‘sish yoki kamayish tartibini tanlash
    son = {h: 0 for h in "ABCD"}
    testlar = []
    for d, (togri, juft, _) in zip(SAN, qurilgan):
        k = [z[2] for z in juft].index(1)
        a, b = "ABCD"[k], "ABCD"[3 - k]
        if son[b] < son[a]:
            juft = juft[::-1]; a = b
        chegara = -(-test_soni // 4)          # har harf ko‘pi bilan shuncha (30 → 8)
        if son[a] >= chegara:                  # o‘sish tartibida joyi band — eng kam ishlatilgan harfga qo‘yamiz
            a = min("ABCD", key=lambda h: son[h])
            tog = [z for z in juft if z[2]][0]
            qol = [z for z in juft if not z[2]]
            i = "ABCD".index(a)
            juft = qol[:i] + [tog] + qol[i:]
        son[a] += 1
        t = {"daraja": 6, "tur": "MS+", "savol": d["savol"]}
        for h, z in zip("ABCD", juft):
            t[h] = z[1]
        t.update(kalit=a, izoh=d["izoh"], manba_bet=d["bet"], tekshiruv=d["ifoda"],
                 mavzular=d["mavzu"] if isinstance(d["mavzu"], list) else [d["mavzu"]])
        if d["rasm"]:
            t["rasm"] = d["rasm"]
        testlar.append(t)
    for i, t in enumerate(testlar, 1):
        if len(t["savol"]) > 700:
            xato.append(f"#{i}: savol juda uzun ({len(t['savol'])})")
        jum = len(re.findall(r"[.!?](\s|$)", t["izoh"]))
        if not 3 <= jum <= 6:
            xato.append(f"#{i}: izohda {jum} jumla")
        if re.search(r"[oOgG]['`ʻʼ’]", t["savol"] + t["izoh"]) or re.search(r"[А-Яа-яЁё]", t["savol"] + t["izoh"]):
            xato.append(f"#{i}: imlo belgisi xato")
        if re.search(r"(qo.llanmadagi|kitobdagi|darslikdagi|rasmda|chizmada|sxemada)", t["savol"].lower()) and not t.get("rasm"):
            xato.append(f"#{i}: ko‘rinmaydigan rasmga tayangan")
    nom = "".join(ch if ch.isalnum() else "_" for ch in bolim)
    out = {"mavzu_id": None, "mavzu_idlar": mavzu_idlar, "mavzu_kodi": f"MSP_{bolim_no:02d}",
           "mavzu": f"{bolim} — MS+ masalalar", "bolim": bolim, "bolim_no": bolim_no,
           "manba": "UZZEHN Fizika Premium qo‘llanma", "testlar": testlar}
    if xato:
        print("XATOLAR:\n" + "\n".join(xato)); sys.exit(1)
    CHIQ.mkdir(parents=True, exist_ok=True)
    p = CHIQ / f"{nom}.json"
    json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("OK", p.name, len(testlar), "kalitlar:", son)
