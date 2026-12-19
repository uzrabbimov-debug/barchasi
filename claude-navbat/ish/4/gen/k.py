# -*- coding: utf-8 -*-
"""UZZEHN Fizika MS+ — audit va takomillashtirish kutubxonasi.

Har bo‘lim fayli (gen/bNN.py):
    B = Bolim(1)
    B.asl(7, holat="saqlandi", daraja=5, km="fzi_005", komp=["K1","K3"], t2="...", y=Y(...), xato={...}, rasm=...)
    B.yangi(savol=..., ifoda=..., xatolar=[(ifoda, sabab), ...], birlik=..., ...)
    B.yoz()
Asl savollar /opt/claude-navbat/ish/2/natija/msplus/fizika/json dan o‘qiladi (o‘zgartirilmaydi).
"""
import json, math, re, sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parent.parent
ASL = Path("/opt/claude-navbat/ish/2/natija/msplus/fizika/json")
CHIQ = ILDIZ / "natija" / "msplus" / "fizika" / "json"
AUD = ILDIZ / "natija" / "audit"
sys.path.insert(0, "/opt/claude-navbat/manba/test")
import chizma as _chizma  # noqa: E402

MAT = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
MAT.update(ln=math.log, abs=abs, round=round, min=min, max=max)

KOMP = {
    "K1": "Fizik qonunni tushunish",
    "K2": "Matematik hisoblash",
    "K3": "Fizik hodisani modellashtirish",
    "K4": "Grafik va jadvalni tahlil qilish",
    "K5": "Eksperimental vaziyatni izohlash",
    "K6": "Bir nechta fizik qonunni birlashtirish",
    "K7": "Nostandart masalani yechish",
    "K8": "Natijaning fizik mantiqini tekshirish",
}
HOLATLAR = {"saqlandi", "tahrirlandi", "murakkablashtirildi", "ko‘chirildi", "almashtirildi", "yangi"}
BLOKLAR = {"asosiy", "qoshimcha", "diagnostik"}


def mavzular():
    import subprocess
    out = subprocess.run([sys.executable, "/opt/claude-navbat/manba/test/mavzular.py", "fizika"],
                         capture_output=True, text=True).stdout
    return json.loads(out)


MV = {m["mavzu_kodi"]: m for m in mavzular()}


def hisob(ifoda):
    s = str(ifoda).replace("^", "**").replace("·", "*").replace("×", "*").replace("−", "-")
    return float(eval(s, {"__builtins__": {}}, MAT))


_SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
_SUPR = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")


def sonlar(v):
    v = v.replace(" ", "").replace(" ", "").replace("−", "-").replace(",", ".")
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


def _mant(x, r):
    s = f"{x:.{r}g}"
    if "e" in s:
        s = f"{x:.{r}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def f(x, r=3):
    """O‘zbekcha son: 12,5 · 1 250 · 2,4·10⁵ · −3,6."""
    if x == 0:
        return "0"
    ish = "−" if x < 0 else ""
    x = abs(x)
    if x >= 1e5 or x < 1e-2:
        d = math.floor(math.log10(x)); m = float(f"{x / 10 ** d:.{r}g}")
        if m >= 10:
            m /= 10; d += 1
        ms = _mant(m, r).replace(".", ",")
        return ish + ("" if ms == "1" else ms + "·") + "10" + str(d).translate(_SUP)
    s = _mant(float(f"{x:.{r}g}"), r)
    b, _, k = s.partition(".")
    if len(b) >= 4:
        b = f"{int(b):,}".replace(",", " ")
    return ish + b + ("," + k if k else "")


def Y(berilgan, topish, model, formula, yechim, ekspert):
    """8 qismli yechimning qo‘lda yoziladigan 6 qismi (javob va adashtiruvchilar avtomatik)."""
    return dict(berilgan=berilgan, topish=topish, model=model, formula=formula, yechim=yechim, ekspert=ekspert)


def _togri_son(t):
    return sonlar(t[t["kalit"]])


class Bolim:
    def __init__(self, no):
        self.no = no
        p = [x for x in ASL.glob("*.json") if json.load(open(x, encoding="utf-8"))["bolim_no"] == no][0]
        self.asl_fayl = p
        self.A = json.load(open(p, encoding="utf-8"))
        self.bolim = self.A["bolim"]
        self.kodlar = [m["mavzu_kodi"] for m in MV.values() if m["bolim_no"] == no]
        self.T, self.chiq, self.X = [], [], []
        self.ish = set()
        self.yn = 0

    # ---------------------------------------------------------------- asl savol
    def asl(self, n, holat, daraja, km, komp, y, xato=None, t2=None, asl_daraja=None, fizik="", mat="", sabab="",
            blok="asosiy", integ="", rasm=None, savol=None, var=None, kalit=None, tekshiruv=None,
            ifoda=None, xatolar=None, birlik="", r=3, yoz=None, bet=None, chizma_izoh=""):
        a = self.A["testlar"][n - 1]
        if n in self.ish:
            self.X.append(f"asl #{n} ikki marta")
        self.ish.add(n)
        t = dict(id=f"F{self.no:02d}-{n:02d}", asl_id=f"MSP_{self.no:02d}-{n:02d}", holat=holat, blok=blok,
                 daraja=daraja, kichik_mavzu=km, kompetensiya=komp, integratsiya=integ,
                 savol=savol or a["savol"], manba_bet=bet or a.get("manba_bet", "—"))
        if ifoda is not None:          # sonli variantlar qayta quriladi
            self._variant_qur(t, ifoda, xatolar, birlik, r, yoz, kalit)
            t["tekshiruv"] = ifoda
        else:
            for h in "ABCD":
                t[h] = (var or {}).get(h, a[h])
            t["kalit"] = kalit or a["kalit"]
            t["tekshiruv"] = tekshiruv or a.get("tekshiruv")
        t["tekshiruv2"] = t2
        if rasm is None and a.get("rasm"):
            rasm = a["rasm"]
        if rasm:
            t["rasm"] = rasm
        t["_xato"] = xato
        t["_y"] = y
        t["audit"] = dict(asl_savol=a["savol"], asl_variantlar={h: a[h] for h in "ABCD"}, asl_kalit=a["kalit"],
                          asl_izoh=a.get("izoh", ""), asl_tekshiruv=a.get("tekshiruv"), asl_daraja=asl_daraja,
                          asl_rasm=(a.get("rasm") or {}).get("tur"), fizik_tekshiruv=fizik, matematik_tekshiruv=mat,
                          sabab=sabab, chizma=chizma_izoh or ("qo‘shildi" if rasm and rasm.get("tur") == "chizma"
                                                             and (a.get("rasm") or {}).get("tur") != "chizma" else ""))
        self.T.append(t)
        return t

    def chiqar(self, n, sabab, asl_daraja, fizik, mat):
        a = self.A["testlar"][n - 1]
        self.ish.add(n)
        self.chiq.append(dict(asl_id=f"MSP_{self.no:02d}-{n:02d}", holat="chiqarib tashlandi", asl_savol=a["savol"],
                              asl_variantlar={h: a[h] for h in "ABCD"}, asl_kalit=a["kalit"], asl_daraja=asl_daraja,
                              fizik_tekshiruv=fizik, matematik_tekshiruv=mat, sabab=sabab))

    # ---------------------------------------------------------------- yangi savol
    def yangi(self, savol, km, komp, y, t2, ifoda=None, xatolar=None, birlik="", daraja=5, blok="qoshimcha",
              integ="", rasm=None, r=3, yoz=None, var=None, kalit=None, xato=None, bet="—", sabab=""):
        self.yn += 1
        t = dict(id=f"F{self.no:02d}-N{self.yn:02d}", asl_id=None, holat="yangi", blok=blok, daraja=daraja,
                 kichik_mavzu=km, kompetensiya=komp, integratsiya=integ, savol=savol, manba_bet=bet)
        if ifoda is not None:
            self._variant_qur(t, ifoda, xatolar, birlik, r, yoz, kalit)
            t["tekshiruv"] = ifoda
        else:                          # sifat (sonsiz) savol: var + kalit + xato
            for h in "ABCD":
                t[h] = var[h]
            t["kalit"] = kalit
            t["tekshiruv"] = None
            t["_xato"] = xato
        t["tekshiruv2"] = t2
        if rasm:
            t["rasm"] = rasm
        t["_y"] = y
        t["audit"] = dict(asl_savol="", asl_daraja=None, fizik_tekshiruv="Yangi savol: fizik model tekshirildi",
                          matematik_tekshiruv="tekshiruv va tekshiruv2 mos", sabab=sabab,
                          chizma="yangi" if rasm and rasm.get("tur") == "chizma" else "")
        self.T.append(t)
        return t

    def _variant_qur(self, t, ifoda, xatolar, birlik, r, yoz, kalit):
        yz = yoz or (lambda x: f(x, r) + (" " + birlik if birlik else ""))
        tg = hisob(ifoda)
        vals = [(tg, None)] + [(hisob(e), s) for e, s in xatolar]
        if len(xatolar) != 3:
            self.X.append(f"{t['id']}: 3 ta adashtiruvchi kerak")
        for v, s in vals[1:]:
            if abs(v - tg) <= abs(tg) * 0.03 + 1e-15:
                self.X.append(f"{t['id']}: adashtiruvchi {v:g} to‘g‘ri javobga juda yaqin ({tg:g})")
        tart = sorted(vals, key=lambda z: z[0])
        matn = [yz(v) for v, _ in tart]
        if len(set(matn)) != 4:
            self.X.append(f"{t['id']}: variantlar takrorlanadi {matn}")
        k = [i for i, z in enumerate(tart) if z[1] is None][0]
        t["_tart"] = (tart, matn, k, kalit)

    # ---------------------------------------------------------------- yig‘ish
    def _joyla(self):
        son = {h: 0 for h in "ABCD"}
        for t in self.T:
            if "_tart" not in t:
                son[t["kalit"]] += 1
        for t in self.T:
            if "_tart" not in t:
                continue
            tart, matn, k, kalit = t.pop("_tart")
            if kalit is None:
                # o‘sish yoki kamayish tartibida to‘g‘ri javob tushgan harflardan eng kam ishlatilgani
                nomz = ["ABCD"[k], "ABCD"[3 - k]]
                kalit = min(nomz, key=lambda h: son[h])
                if son[kalit] > min(son.values()) + 1:
                    kalit = min("ABCD", key=lambda h: son[h])
            i = "ABCD".index(kalit)
            if i == k:
                tt, mm = tart, matn
            elif i == 3 - k:
                tt, mm = tart[::-1], matn[::-1]
            else:
                qol = [(z, m) for j, (z, m) in enumerate(zip(tart, matn)) if j != k]
                tg = (tart[k], matn[k])
                juft = qol[:i] + [tg] + qol[i:]
                tt, mm = [z for z, _ in juft], [m for _, m in juft]
            for h, m in zip("ABCD", mm):
                t[h] = m
            t["kalit"] = kalit
            son[kalit] += 1
            t["_xato"] = {h: z[1] for h, z in zip("ABCD", tt) if z[1] is not None}
        return son

    def _tekshir(self, t):
        X = []
        i = t["id"]
        for h in "ABCD":
            if not str(t.get(h, "")).strip():
                X.append(f"{i}: {h} variant bo‘sh")
        if len({t[h] for h in "ABCD"}) != 4:
            X.append(f"{i}: variantlar takror")
        xato = t.get("_xato") or {}
        if set(xato) != set("ABCD") - {t["kalit"]}:
            X.append(f"{i}: adashtiruvchi izohlari {sorted(xato)} ≠ {sorted(set('ABCD') - {t['kalit']})}")
        for ifo in ("tekshiruv", "tekshiruv2"):
            e = t.get(ifo)
            if e is None:
                continue
            try:
                v = hisob(e)
            except Exception as ex:
                X.append(f"{i}: {ifo} hisoblanmadi ({ex})"); continue
            sn = _togri_son(t)
            if not any(abs(q - v) <= abs(v) * 0.02 + 1e-12 for q in sn):
                X.append(f"{i}: {ifo} = {v:g} kalit variantiga mos emas: {t[t['kalit']]}")
            # bitta to‘g‘ri javob: boshqa variantning asosiy soni to‘g‘ri qiymatga teng chiqmasin
            for h in "ABCD":
                s2 = sonlar(t[h])
                if h != t["kalit"] and s2 and abs(s2[-1] - v) <= abs(v) * 0.01 + 1e-12 and t[h] != t[t["kalit"]] \
                        and len(s2) == len(sn) and all(abs(a - b) <= abs(b) * 0.01 + 1e-12 for a, b in zip(s2, sn)):
                    X.append(f"{i}: {h} variant ham to‘g‘ri javobga teng ({t[h]})")
        if t.get("tekshiruv2") is None and t.get("tekshiruv") is not None:
            X.append(f"{i}: tekshiruv2 (mustaqil hisob) yo‘q")
        if t["holat"] not in HOLATLAR or t["blok"] not in BLOKLAR:
            X.append(f"{i}: holat/blok noto‘g‘ri")
        if t["daraja"] not in (4, 5) and t["blok"] != "diagnostik":
            X.append(f"{i}: daraja {t['daraja']}")
        if t["kichik_mavzu"] not in MV:
            X.append(f"{i}: kichik mavzu {t['kichik_mavzu']} yo‘q")
        for k in t["kompetensiya"]:
            if k not in KOMP:
                X.append(f"{i}: kompetensiya {k}")
        y = t["_y"]
        for k in ("berilgan", "topish", "model", "formula", "yechim", "ekspert"):
            if not (y.get(k) or "").strip():
                X.append(f"{i}: yechim.{k} bo‘sh")
        matn = " ".join([t["savol"], *[t[h] for h in "ABCD"], *y.values(), *xato.values()])
        if re.search(r"[oOgG]['`ʻʼ’]", matn) or re.search(r"[А-Яа-яЁё]", matn):
            X.append(f"{i}: imlo belgisi (o‘/g‘ yoki kirill)")
        if re.search(r"[a-zA-Z]'[a-z]", matn):
            X.append(f"{i}: ASCII apostrof")
        if re.search(r"(rasmda|chizmada|sxemada|grafikda|jadvalda)", t["savol"].lower()) and not t.get("rasm"):
            X.append(f"{i}: ko‘rinmaydigan rasmga tayangan")
        r = t.get("rasm")
        if r and r.get("tur") == "chizma":
            try:
                _chizma.tozala_svg(r["svg"])
            except ValueError as e:
                X.append(f"{i}: chizma xato ({e})")
        return X

    def yoz(self):
        son = self._joyla()
        X = list(self.X)
        q = set(range(1, len(self.A["testlar"]) + 1)) - self.ish
        if q:
            X.append(f"ko‘rilmagan asl savollar: {sorted(q)}")
        for t in self.T:
            X += self._tekshir(t)
        asosiy = [t for t in self.T if t["blok"] == "asosiy"]
        if len(asosiy) != 30:
            X.append(f"asosiy blokda {len(asosiy)} ta (30 bo‘lishi kerak)")
        idlar = [t["id"] for t in self.T]
        if len(set(idlar)) != len(idlar):
            X.append("id takror")
        if X:
            print("XATOLAR:\n" + "\n".join(X)); sys.exit(1)
        # tartib: blok → kichik mavzu → daraja
        tb = {"asosiy": 0, "qoshimcha": 1, "diagnostik": 2}
        self.T.sort(key=lambda t: (tb[t["blok"]], self.kodlar.index(t["kichik_mavzu"])
                                   if t["kichik_mavzu"] in self.kodlar else 99, t["daraja"], t["id"]))
        testlar = []
        for t in self.T:
            y, xato = t.pop("_y"), t.pop("_xato")
            k = t["kalit"]
            yech = dict(berilgan=y["berilgan"], topish=y["topish"], model=y["model"], formula=y["formula"],
                        yechim=y["yechim"], javob=f"{k}) {t[k]}",
                        variantlar_tahlili={h: f"{t[h]} — {xato[h]}" for h in "ABCD" if h != k},
                        ekspert=y["ekspert"])
            izoh = (f"{y['model']} {y['yechim']} Javob: {t[k]}. "
                    + " ".join(f"{h}) {t[h]} — {xato[h]}" + ("" if xato[h].endswith(".") else ".")
                               for h in "ABCD" if h != k))
            izoh = izoh.replace("\u20d7", "")
            bl = {"asosiy": "Asosiy", "qoshimcha": "Qo‘shimcha MS+", "diagnostik": "Diagnostik"}[t["blok"]]
            o = dict(daraja=t["daraja"], tur=f"{t['id']} · {bl}", savol=t["savol"],
                     A=t["A"], B=t["B"], C=t["C"], D=t["D"], kalit=k, izoh=izoh, manba_bet=t["manba_bet"],
                     tekshiruv=t["tekshiruv"], tekshiruv2=t["tekshiruv2"], id=t["id"], asl_id=t["asl_id"],
                     holat=t["holat"], blok=t["blok"], kichik_mavzu=t["kichik_mavzu"],
                     kichik_mavzu_nomi=MV[t["kichik_mavzu"]]["mavzu"],
                     kompetensiya=[f"{c} {KOMP[c]}" for c in t["kompetensiya"]],
                     integratsiya=t["integratsiya"], yechim=yech, mavzular=[t["kichik_mavzu"]])
            if t.get("rasm"):
                o["rasm"] = t["rasm"]
            o["audit"] = t["audit"]
            testlar.append(o)
        nom = "".join(ch if ch.isalnum() else "_" for ch in self.bolim)
        out = {"mavzu_id": None, "mavzu_idlar": [MV[k]["mavzu_id"] for k in self.kodlar],
               "mavzu_kodi": f"MSP_{self.no:02d}", "mavzu": f"{self.bolim} — MS+ (audit, 2-tahrir)",
               "bolim": f"{self.no:02d}. {self.bolim}", "bolim_no": self.no,
               "manba": "UZZEHN Fizika MS+ · ekspert audit 15.11.2026", "testlar": testlar}
        CHIQ.mkdir(parents=True, exist_ok=True); AUD.mkdir(parents=True, exist_ok=True)
        p = CHIQ / f"{self.no:02d}_{nom}.json"
        json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump(self.chiq, open(AUD / f"{self.no:02d}_chiqarilgan.json", "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        from collections import Counter
        print("OK", p.name, "jami", len(testlar), dict(Counter(t["blok"] for t in testlar)),
              "kalit", son, "daraja", dict(Counter(t["daraja"] for t in testlar)),
              "chizma", sum(1 for t in testlar if (t.get("rasm") or {}).get("tur") == "chizma"))


# =================================================================== SVG chizma primitivlari
S = "#1C1F3A"; U1 = "#2B2E83"; U2 = "#D99B1F"; FON = "#E8ECF8"
# Rangli uslub (TEST_SPEC, 15.11): kuch, tezlik, tezlanish, tok, B, E, nur
KUCH = "#D64545"; TEZ = "#1F6FD1"; TEZL = "#1E9E5A"; TOK = "#D99B1F"; BM = "#7A4DD8"; EM = "#0E8C8C"; NUR = "#E8590C"
_MRK = {U1: "ok", U2: "os", S: "oq", KUCH: "m1", TEZ: "m2", TEZL: "m3", BM: "m4", EM: "m5", NUR: "m6"}


def svg(w, h, *qism):
    d = ("<defs><marker id='o' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' "
         "orient='auto-start-reverse'><path d='M0 0 L10 5 L0 10 z' fill='context-stroke'/></marker>"
         f"<marker id='ok' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'>"
         f"<path d='M0 0 L10 5 L0 10 z' fill='{U1}'/></marker>"
         f"<marker id='os' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'>"
         f"<path d='M0 0 L10 5 L0 10 z' fill='{U2}'/></marker>"
         f"<marker id='oq' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'>"
         f"<path d='M0 0 L10 5 L0 10 z' fill='{S}'/></marker>"
         + "".join(f"<marker id='{m}' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' "
                   f"orient='auto-start-reverse'><path d='M0 0 L10 5 L0 10 z' fill='{r}'/></marker>"
                   for r, m in ((KUCH, "m1"), (TEZ, "m2"), (TEZL, "m3"), (BM, "m4"), (EM, "m5"), (NUR, "m6"))) +
         f"<pattern id='sht' width='8' height='8' patternUnits='userSpaceOnUse' patternTransform='rotate(45)'>"
         f"<line x1='0' y1='0' x2='0' y2='8' stroke='{S}' stroke-width='1.2'/></pattern></defs>")
    return (f"<svg viewBox='0 0 {w} {h}' font-family='Inter, sans-serif' font-size='15'>"
            f"<rect x='0' y='0' width='{w}' height='{h}' fill='#fff'/>{d}{''.join(qism)}</svg>")


def ch(svg_matn, nom="1-rasm"):
    return {"tur": "chizma", "nom": nom, "svg": svg_matn}


def T(x, y, s, anc="middle", fs=15, rang=S, b=False, it=False):
    s = str(s).replace("\u20d7", "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return (f"<text x='{x:g}' y='{y:g}' text-anchor='{anc}' font-size='{fs}' fill='{rang}'"
            + (" font-weight='700'" if b else "") + (" font-style='italic'" if it else "") + f">{s}</text>")


def L(x1, y1, x2, y2, rang=S, w=2, dash=None):
    return (f"<line x1='{x1:g}' y1='{y1:g}' x2='{x2:g}' y2='{y2:g}' stroke='{rang}' stroke-width='{w}'"
            + (f" stroke-dasharray='{dash}'" if dash else "") + "/>")


def P(d, rang=S, w=2, fill="none", dash=None):
    return (f"<path d='{d}' stroke='{rang}' stroke-width='{w}' fill='{fill}'"
            + (f" stroke-dasharray='{dash}'" if dash else "") + "/>")


def PL(pts, rang=S, w=2, fill="none", dash=None):
    s = " ".join(f"{x:g},{y:g}" for x, y in pts)
    return (f"<polyline points='{s}' stroke='{rang}' stroke-width='{w}' fill='{fill}'"
            + (f" stroke-dasharray='{dash}'" if dash else "") + "/>")


def PG(pts, rang=S, w=2, fill=FON):
    s = " ".join(f"{x:g},{y:g}" for x, y in pts)
    return f"<polygon points='{s}' stroke='{rang}' stroke-width='{w}' fill='{fill}'/>"


def R(x, y, w, h, rang=S, fill="#fff", sw=2, rx=0):
    return f"<rect x='{x:g}' y='{y:g}' width='{w:g}' height='{h:g}' rx='{rx}' stroke='{rang}' stroke-width='{sw}' fill='{fill}'/>"


def C(x, y, r, rang=S, fill="#fff", w=2):
    return f"<circle cx='{x:g}' cy='{y:g}' r='{r:g}' stroke='{rang}' stroke-width='{w}' fill='{fill}'/>"


def A(x1, y1, x2, y2, rang=TEZ, w=2, matn=None, dx=0, dy=-8, anc="middle", dash=None):
    """Strelka (vektor). rang: U1 (ko‘k), U2 (sariq), S (qora)."""
    m = _MRK.get(rang, "ok")
    s = (f"<line x1='{x1:g}' y1='{y1:g}' x2='{x2:g}' y2='{y2:g}' stroke='{rang}' stroke-width='{w}' "
         f"marker-end='url(#{m})'" + (f" stroke-dasharray='{dash}'" if dash else "") + "/>")
    if matn:
        s += T(x2 + dx, y2 + dy, matn, anc=anc, rang=rang)
    return s


def zamin(x1, x2, y, h=10):
    """Gorizontal tayanch (shtrixlangan)."""
    return f"<rect x='{x1:g}' y='{y:g}' width='{x2 - x1:g}' height='{h}' fill='url(#sht)' stroke='none'/>" + L(x1, y, x2, y)


def devor(x, y1, y2, w=10, chap=True):
    xx = x - w if chap else x
    return f"<rect x='{xx:g}' y='{y1:g}' width='{w}' height='{y2 - y1:g}' fill='url(#sht)' stroke='none'/>" + L(x, y1, x, y2)


def shift(x1, x2, y, h=10):
    """Shift (tepadagi tayanch)."""
    return f"<rect x='{x1:g}' y='{y - h:g}' width='{x2 - x1:g}' height='{h}' fill='url(#sht)' stroke='none'/>" + L(x1, y, x2, y)


def prujina(x1, y1, x2, y2, n=8, a=8, rang=S):
    """Ikki nuqta orasida prujina (zigzag)."""
    dx, dy = x2 - x1, y2 - y1
    Ln = math.hypot(dx, dy); ux, uy = dx / Ln, dy / Ln; px, py = -uy, ux
    pts = [(x1, y1)]
    q = Ln * 0.12
    pts.append((x1 + ux * q, y1 + uy * q))
    for i in range(n):
        s = q + (Ln - 2 * q) * (i + 0.5) / n
        sg = a if i % 2 == 0 else -a
        pts.append((x1 + ux * s + px * sg, y1 + uy * s + py * sg))
    pts.append((x2 - ux * q, y2 - uy * q)); pts.append((x2, y2))
    return PL(pts, rang=rang)


def blok_g(x, y, r=18, osma=None):
    """Blok (shkiv). osma=(x, y) bo‘lsa — o‘qdan shiftga ilinadi."""
    s = ""
    if osma:
        s += L(x, y, osma[0], osma[1])
    return s + C(x, y, r) + C(x, y, 3, fill=S)


def rezistor(x1, y1, x2, y2, nom=None, d=(0, -16), uz=40, en=16):
    """(x1,y1)–(x2,y2) gorizontal yoki vertikal sim; o‘rtasida rezistor to‘rtburchagi."""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    if y1 == y2:
        s = L(x1, y1, mx - uz / 2, y1) + L(mx + uz / 2, y1, x2, y2) + R(mx - uz / 2, my - en / 2, uz, en)
    else:
        s = L(x1, y1, x1, my - uz / 2) + L(x1, my + uz / 2, x2, y2) + R(mx - en / 2, my - uz / 2, en, uz)
    if nom:
        s += T(mx + d[0], my + d[1] + 5, nom)
    return s


def manba(x1, y1, x2, y2, nom=None, d=(0, -20), musbat_chap=True):
    """Tok manbai: uzun (musbat) va qisqa (manfiy) chiziq."""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    if y1 == y2:
        a, b = (mx - 4, mx + 4) if musbat_chap else (mx + 4, mx - 4)
        s = L(x1, y1, min(a, b), y1) + L(max(a, b), y1, x2, y2) + L(a, my - 14, a, my + 14) + L(b, my - 7, b, my + 7, w=5)
    else:
        a, b = (my - 4, my + 4) if musbat_chap else (my + 4, my - 4)
        s = L(x1, y1, x1, min(a, b)) + L(x1, max(a, b), x2, y2) + L(mx - 14, a, mx + 14, a) + L(mx - 7, b, mx + 7, b, w=5)
    if nom:
        s += T(mx + d[0], my + d[1] + 5, nom)
    return s


def asbob(x, y, harf, r=14):
    return C(x, y, r) + T(x, y + 5, harf, b=True)


def kondensator(x1, y1, x2, y2, nom=None, d=(0, -20), o=5, h=14):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    if y1 == y2:
        s = L(x1, y1, mx - o, y1) + L(mx + o, y1, x2, y2) + L(mx - o, my - h, mx - o, my + h) + L(mx + o, my - h, mx + o, my + h)
    else:
        s = L(x1, y1, x1, my - o) + L(x1, my + o, x2, y2) + L(mx - h, my - o, mx + h, my - o) + L(mx - h, my + o, mx + h, my + o)
    if nom:
        s += T(mx + d[0], my + d[1] + 5, nom)
    return s


def galtak(x1, y1, x2, y2, nom=None, d=(0, -18), n=4):
    """Induktiv g‘altak (yarim aylanalar)."""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    uz = 48; r = uz / n / 2
    if y1 == y2:
        dd = f"M{mx - uz / 2:g} {my:g} " + " ".join(f"a{r:g} {r:g} 0 0 1 {2 * r:g} 0" for _ in range(n))
        s = L(x1, y1, mx - uz / 2, y1) + L(mx + uz / 2, y1, x2, y2) + P(dd)
    else:
        dd = f"M{mx:g} {my - uz / 2:g} " + " ".join(f"a{r:g} {r:g} 0 0 1 0 {2 * r:g}" for _ in range(n))
        s = L(x1, y1, x1, my - uz / 2) + L(x1, my + uz / 2, x2, y2) + P(dd)
    if nom:
        s += T(mx + d[0], my + d[1] + 5, nom)
    return s


def lampa(x, y, r=13, nom=None, d=(0, -20)):
    k = r * 0.7
    s = C(x, y, r) + L(x - k, y - k, x + k, y + k) + L(x - k, y + k, x + k, y - k)
    if nom:
        s += T(x + d[0], y + d[1] + 5, nom)
    return s


def kalit_g(x1, y, x2, ochiq=True, nom=None):
    s = C(x1, y, 3, fill=S) + C(x2, y, 3, fill=S)
    s += L(x1, y, x2 - 4, y - 16) if ochiq else L(x1, y, x2, y)
    if nom:
        s += T((x1 + x2) / 2, y - 22, nom)
    return s


def tugun(x, y):
    return C(x, y, 3.5, fill=S, w=0)


def linza(x, y, h=70, yiguvchi=True, rang=U1):
    """Linza belgisi: vertikal chiziq, uchlarida strelkalar (yig‘uvchi — tashqariga, sochuvchi — ichkariga)."""
    if yiguvchi:
        return (f"<line x1='{x:g}' y1='{y + h:g}' x2='{x:g}' y2='{y - h:g}' stroke='{rang}' stroke-width='2.5' "
                f"marker-start='url(#ok)' marker-end='url(#ok)'/>")
    return (L(x, y - h, x, y + h, rang=rang, w=2.5) + PL([(x - 7, y - h - 8), (x, y - h), (x + 7, y - h - 8)], rang=rang)
            + PL([(x - 7, y + h + 8), (x, y + h), (x + 7, y + h + 8)], rang=rang))


def buyum(x, y0, h, nom="AB", rang=S):
    """Buyum strelkasi (pastdan yuqoriga yoki aksincha)."""
    m = {U1: "ok", U2: "os", S: "oq"}.get(rang, "oq")
    return f"<line x1='{x:g}' y1='{y0:g}' x2='{x:g}' y2='{y0 - h:g}' stroke='{rang}' stroke-width='2.5' marker-end='url(#{m})'/>"


def nuqta(x, y, nom=None, d=(0, -10), rang=S):
    s = C(x, y, 3.5, fill=rang, w=0)
    if nom:
        s += T(x + d[0], y + d[1], nom, rang=rang)
    return s


def yoy(cx, cy, r, a1, a2, rang=U2, nom=None, nr=None):
    """Burchak yoyi (gradus, matematik yo‘nalishda, y pastga)."""
    x1 = cx + r * math.cos(math.radians(a1)); y1 = cy - r * math.sin(math.radians(a1))
    x2 = cx + r * math.cos(math.radians(a2)); y2 = cy - r * math.sin(math.radians(a2))
    big = 1 if abs(a2 - a1) > 180 else 0
    sw = 0 if a2 > a1 else 1
    s = P(f"M{x1:.1f} {y1:.1f} A{r} {r} 0 {big} {sw} {x2:.1f} {y2:.1f}", rang=rang)
    if nom:
        am = math.radians((a1 + a2) / 2); rr = nr or r + 13
        s += T(cx + rr * math.cos(am), cy - rr * math.sin(am) + 5, nom, rang=S)
    return s


def qiya(x0, y0, uz, alfa, rang=S, fill=FON):
    """Qiya tekislik: chap pastki burchak (x0,y0), asos uzunligi uz, burchak alfa (chapda).
    Qaytaradi: (svg, funksiya s→(x,y) qiyalik bo‘ylab nuqta)"""
    h = uz * math.tan(math.radians(alfa))
    s = PG([(x0, y0), (x0 + uz, y0), (x0 + uz, y0 - h)], fill=fill)
    c, sn = math.cos(math.radians(alfa)), math.sin(math.radians(alfa))
    return s, (lambda d: (x0 + d * c, y0 - d * sn))


def brusok(x, y, alfa=0, w=56, h=32, nom="m", rang=U1):
    """Qiyalikda (x,y) nuqtada turgan brusok (pastki markazi)."""
    return (f"<g transform='translate({x:.1f},{y:.1f}) rotate({-alfa:g})'>"
            f"<rect x='{-w / 2:g}' y='{-h:g}' width='{w}' height='{h}' fill='#fff' stroke='{rang}' stroke-width='2'/>"
            + (T(0, -h / 2 + 5, nom, rang=rang) if nom else "") + "</g>")


def suv(x, y, w, h, fill="#CFE6FA"):
    return f"<rect x='{x:g}' y='{y:g}' width='{w:g}' height='{h:g}' fill='{fill}' stroke='none'/>"


def idish(x, y, w, h, suv_h=None, fill="#CFE6FA"):
    """Ochiq idish: chap-yuqori (x,y), suv balandligi suv_h (pastdan)."""
    s = ""
    if suv_h:
        s += suv(x, y + h - suv_h, w, suv_h, fill)
    return s + PL([(x, y), (x, y + h), (x + w, y + h), (x + w, y)], w=2.5)


def sath(x1, x2, y, nom=None, rang=U1, dash=None):
    """Energetik sath."""
    s = L(x1, y, x2, y, rang=rang, w=2.5, dash=dash)
    if nom:
        s += T(x2 + 8, y + 5, nom, anc="start")
    return s


def olcham(x1, y1, x2, y2, nom, d=(0, -8), rang=S):
    """O‘lcham chizig‘i (ikki tomonlama strelka)."""
    m = {U1: "ok", U2: "os", S: "oq"}.get(rang, "oq")
    return (f"<line x1='{x1:g}' y1='{y1:g}' x2='{x2:g}' y2='{y2:g}' stroke='{rang}' stroke-width='1.3' "
            f"marker-start='url(#{m})' marker-end='url(#{m})'/>" + T((x1 + x2) / 2 + d[0], (y1 + y2) / 2 + d[1], nom, fs=14))


def nuqtali(x1, y1, x2, y2, rang="#8A8FB0"):
    return L(x1, y1, x2, y2, rang=rang, w=1.3, dash="5 4")


def oqlar(x0, y0, uzx, uzy, nx="x", ny="y"):
    """Koordinata o‘qlari."""
    return (A(x0, y0, x0 + uzx, y0, rang=S, w=1.6) + A(x0, y0, x0, y0 - uzy, rang=S, w=1.6)
            + T(x0 + uzx - 4, y0 + 18, nx, fs=14) + T(x0 - 12, y0 - uzy + 6, ny, fs=14))


def maydon_x(x, y, r=7, rang=U1):
    """Kuzatuvchidan uzoqlashuvchi maydon (×)."""
    k = r * 0.7
    return L(x - k, y - k, x + k, y + k, rang=rang, w=1.6) + L(x - k, y + k, x + k, y - k, rang=rang, w=1.6)


def maydon_n(x, y, rang=U1):
    """Kuzatuvchiga yo‘nalgan maydon (•)."""
    return C(x, y, 6, rang=rang, fill="#fff", w=1.6) + C(x, y, 2, rang=rang, fill=rang, w=0)


def tor(x0, y0, nx, ny, q, fn):
    """Panjara bo‘ylab belgi (fn(x, y))."""
    return "".join(fn(x0 + i * q, y0 + j * q) for i in range(nx) for j in range(ny))
