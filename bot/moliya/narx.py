"""Mahsulotlar va narxlar: yagona katalog, narx tarixi, takliflar va tasdiq, chegirmalar, platformalar solishtiruvi, sotuv bilan bog‘lanish.

Qoidalar:
  • narx faqat tasdiqlangan taklif orqali o‘zgaradi; tasdiqlay oladiganlar `narx_tasdiqlovchi` sozlamasida;
  • narx versiyalari o‘chirilmaydi va tahrirlanmaydi (bazadagi trigger to‘sadi), sotuvda o‘sha kungi narx nusxasi qoladi;
  • summalar tiyinda.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sqlite3

from . import narx_tizim as N
from .core import Moliya, MoliyaError, _now

TURLAR = {"kurs_oy": "Oylik kurs", "kurs_toliq": "To‘liq kurs", "premium": "Premium obuna", "el_qollanma": "Elektron qo‘llanma",
          "bosma_qollanma": "Bosma qo‘llanma", "mock": "MOCK test", "toplam": "Kompleks to‘plam"}
FAN_BOYICHA = {"kurs_intensiv", "toplam", "toplam_asar"}           # bu narxlar har fanda alohida yuradi
FANLI = {"kurs_oy", "kurs_2oy", "bot_premium_oy", "kitob"}         # umumiy kalit bilan birga har fanniki ham chiqadi: bot va sayt avval o‘sha fanni qidiradi
GURUH = {"kurs_oy": "Oylik kurs", "kurs_2oy": "2 oylik kurs", "kurs_intensiv": "Intensiv kurs", "kurs_55": "To‘liq kurs, 55 kun", "bot_premium_oy": "Bot Premium, 1 oy", "bot_premium_birinchi_oy": "Bot Premium, birinchi oy",
         "bot_premium_2fan": "Bot Premium, 2 fan", "kitob": "Elektron qo‘llanma, 1 kitob", "kitob_olimpiada": "Olimpiada savollari", "teacher_book": "Attestatsiya to‘plami", "toplam": "To‘liq kitoblar to‘plami", "toplam_asar": "Ona tili asarlar to‘plami", "asar_bitta": "Ona tili: bitta asar", "asar_29": "Ona tili: 29 ta asar"}
_SEED = os.path.join(os.path.dirname(__file__), "narx_boshlangich.json")


def hozir() -> dt.datetime:
    """Toshkent vaqti."""
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) + dt.timedelta(hours=5)


def bugun() -> str:
    return hozir().date().isoformat()


# ───────────────────────── Boshlang‘ich ma’lumot ─────────────────────────
def boshla(m: Moliya) -> dict:
    """Inventarizatsiya natijasini bir marta kiritadi. Amaldagi narxlar o‘zgarmaydi, faqat katalogga yoziladi."""
    with open(_SEED, encoding="utf-8") as f:
        d = json.load(f)
    with m.tx():
        if m.con.execute("SELECT 1 FROM narx_mahsulot").fetchone():      # ikki jarayon birga yonsa ham bir marta
            d = None
    if d is None:
        return {"yangi": 0, "sotuv": dalillarni_kirit(m)["boglandi"] + sotuvlarni_bogla(m)}
    with m.tx():
        if m.con.execute("SELECT 1 FROM narx_mahsulot").fetchone():
            return {"yangi": 0}
        for p in d["mahsulotlar"]:
            pid = m.con.execute("INSERT INTO narx_mahsulot(kod,nomi,tur,fan_id,kalit,muddat_kun,tavsif,holat,yaratildi,elon_eski) VALUES (?,?,?,?,?,?,?,?,?,?)",
                                (p["kod"], p["nomi"], p["tur"], p.get("fan"), p["kalit"], p.get("kun"), p.get("tavsif"), p.get("holat", "faol"), _now(), p["elon_eski"] * 100 if p.get("elon_eski") else None)).lastrowid
            for sana, narx, manba in p.get("tarix", []):
                m.con.execute("INSERT INTO narx_versiya(mahsulot_id,narx,amal_dan,manba,yaratildi) VALUES (?,?,?,?,?)", (pid, narx * 100, sana, manba, _now()))
        for a in d["aksiyalar"]:
            m.con.execute("INSERT INTO narx_aksiya(kod,nomi,tur,qiymat,kalitlar,fan_id,boshi,oxiri,holat,manba,izoh,tarixiy,yaratildi) VALUES (?,?,?,?,?,?,?,?,'tasdiqlandi',?,?,1,?)",
                          (a["kod"], a["nomi"], a["tur"], a["qiymat"], json.dumps(a["kalitlar"]), a.get("fan"), a.get("boshi"), a.get("oxiri"), a.get("manba"), a.get("izoh"), _now()))
        for k in d["kuzatuvlar"]:
            for kalit in k["kalit"] if isinstance(k["kalit"], list) else [k["kalit"]]:
                _kuzatuv(m, {**k, "kalit": kalit, "fan_id": k.get("fan"), "narx": k["narx"] * 100, "eski_narx": k["eski"] * 100 if k.get("eski") else None}, 0)
        if m.setting("narx_tasdiqlovchi") is None:                # narxni faqat egasi tasdiqlaydi
            m.set_setting("narx_tasdiqlovchi", os.environ.get("NARX_TASDIQLOVCHI", "8309493312"))
        m.audit("narx_katalogi_ochildi", "narx_mahsulot", None, mahsulotlar=len(d["mahsulotlar"]), kuzatuvlar=len(d["kuzatuvlar"]))
    x = dalillarni_kirit(m)
    n = sotuvlarni_bogla(m) + x["boglandi"]
    from . import narx_post
    narx_post.boshla(m)
    tekshir(m)
    narx_post.tahrir_takliflari(m)
    return {"yangi": len(d["mahsulotlar"]), "sotuv": n}


def _kuzatuv(m, k, jonli):
    m.con.execute("DELETE FROM narx_kuzatuv WHERE platforma=? AND joy=? AND kalit=? AND fan_id IS ?", (k["platforma"], k["joy"], k["kalit"], k.get("fan_id")))
    m.con.execute("INSERT INTO narx_kuzatuv(kalit,fan_id,platforma,joy,narx,eski_narx,sana,havola,faol,jonli,izoh,korildi) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                  (k["kalit"], k.get("fan_id"), k["platforma"], k["joy"], k["narx"], k.get("eski_narx"), k.get("sana") or bugun(), k.get("havola"), k.get("faol", 1), jonli, k.get("izoh"), _now()))


# ───────────────────────── Narx hisobi ─────────────────────────
def versiya(m: Moliya, mahsulot_id: int, sana: str = None):
    return m.con.execute("SELECT * FROM narx_versiya WHERE mahsulot_id=? AND amal_dan<=? ORDER BY amal_dan DESC, id DESC LIMIT 1", (mahsulot_id, (sana or bugun())[:10])).fetchone()


def _aksiyalar(m, vaqt: str, hammaga=True):
    """Shu vaqtda ishlayotgan, tasdiqlangan qoidalar (inventarizatsiyadagi eski e’lonlar narxga ta’sir qilmaydi)."""
    return [dict(r) | {"kalitlar": json.loads(r["kalitlar"])} for r in m.con.execute(
        "SELECT * FROM narx_aksiya WHERE holat='tasdiqlandi' AND tarixiy=0 AND COALESCE(boshi,'')<=? AND COALESCE(oxiri,'9999')>=?" + (" AND kimga='hamma' AND promo IS NULL" if hammaga else "") + " ORDER BY id", (vaqt, vaqt))]


KIMGA = {"hamma": "Hammaga", "birinchi_oy": "Birinchi oy", "keyingi_oy": "Keyingi oylar", "yangi": "Yangi o‘quvchi", "eski": "Eski o‘quvchi", "individual": "Bitta o‘quvchi"}
_DARAJA = {"individual": 0, "promo": 1, "birinchi_oy": 2, "keyingi_oy": 2, "yangi": 2, "eski": 2, "hamma": 3}


def _tanla(oddiy: int, qoidalar: list[dict]) -> tuple:
    """Ustma-ust tushgan qoidalardan bittasi ishlaydi, ular qo‘shilmaydi:
    1) ustuvorlik raqami kattasi; 2) teng bo‘lsa, xaridorga arzonrog‘i; 3) yana teng bo‘lsa: individual → promo-kod → tarif → umumiy aksiya; 4) keyin tuzilgani."""
    q = [(a, _chegir(oddiy, a)) for a in qoidalar]
    q = [(a, n) for a, n in q if n < oddiy]
    if not q:
        return oddiy, None
    a, n = min(q, key=lambda x: (-(x[0].get("ustuvorlik") or 0), x[1], _DARAJA["promo" if x[0].get("promo") else x[0].get("kimga") or "hamma"], -x[0]["id"]))
    return n, a


def _chegir(narx: int, a: dict) -> int:
    n = narx - narx * a["qiymat"] // 100 if a["tur"] == "foiz" else narx - a["qiymat"] if a["tur"] == "summa" else a["qiymat"]
    n = n // 100 * 100                                              # butun so‘m
    return n if 1000_00 <= n < narx else narx                       # 1 000 so‘mdan pastga tushirib yuboradigan aksiya ishlamaydi


def samarali(m: Moliya, p, vaqt: str = None) -> tuple:
    """Hammaga ko‘rinadigan narx: (to‘lanadigan narx, oddiy narx, aksiya, versiya)."""
    vaqt = vaqt or hozir().strftime("%Y-%m-%d %H:%M")
    v = versiya(m, p["id"], vaqt)
    if not v:
        return None, None, None, None
    n, ak = _tanla(v["narx"], [a for a in _aksiyalar(m, vaqt) if p["kalit"] in a["kalitlar"] and a["fan_id"] in (None, p["fan_id"])])
    return n, v["narx"], ak, v


def _tel(x) -> str:
    return re.sub(r"\D", "", str(x or ""))[-9:]


def mijoz_holati(m: Moliya, p, tel=None, tg=None) -> dict:
    """O‘quvchi yangimi, eskimi, shu mahsulotni birinchi marta olyaptimi: faqat bazadagi to‘lovlardan aniqlanadi, xaridorning so‘zidan emas."""
    t, tg = _tel(tel), int(tg) if str(tg or "").isdigit() else None
    if len(t) < 9 and not tg:
        return {"malum": False, "holatlar": set(), "xaridlar": 0}
    bor = shu = 0
    for r in m.con.execute("""SELECT r.phone, r.tg_id, d.telefon, z.kalit, z.fan_id FROM revenue_records r JOIN journal_entries e ON e.id=r.entry_id
            LEFT JOIN narx_sotuv z ON z.entry_id=r.entry_id LEFT JOIN narx_dalil d ON d.entry_id=r.entry_id WHERE e.status='posted' AND e.reversed_by_id IS NULL"""):
        if (tg and r["tg_id"] == tg) or (len(t) == 9 and t in (_tel(r["phone"]), _tel(r["telefon"]))):
            bor += 1
            shu += r["kalit"] == p["kalit"] and r["fan_id"] in (None, p["fan_id"])
    return {"malum": True, "xaridlar": bor, "holatlar": {"eski" if bor else "yangi", "keyingi_oy" if shu else "birinchi_oy"}}


def hisobla(m: Moliya, mahsulot_id: int, vaqt: str = None, promo: str = None, tel=None, tg=None) -> dict:
    """To‘lov summasini server hisoblaydi: katalog narxi, umumiy aksiya, tarif, promo-kod va individual chegirma. Kod yoki shart to‘g‘ri kelmasa, sababi qaytadi."""
    p = m.con.execute("SELECT * FROM narx_mahsulot WHERE id=? AND holat='faol'", (mahsulot_id,)).fetchone()
    if not p:
        raise MoliyaError("mahsulot_topilmadi")
    vaqt = vaqt or hozir().strftime("%Y-%m-%d %H:%M")
    v = versiya(m, p["id"], vaqt)
    if not v:
        raise MoliyaError("narx_belgilanmagan")
    h, kod, izoh, q = mijoz_holati(m, p, tel, tg), (promo or "").strip().upper(), None, []
    kod_topildi = False
    for a in _aksiyalar(m, vaqt, hammaga=False):
        if p["kalit"] not in a["kalitlar"] or a["fan_id"] not in (None, p["fan_id"]):
            continue
        if a["promo"]:
            if a["promo"] != kod:
                continue
            kod_topildi = True
            if a["limit_soni"] and m.con.execute("SELECT COUNT(*) FROM narx_sotuv z JOIN journal_entries e ON e.id=z.entry_id WHERE z.aksiya_id=? AND e.status IN ('posted','draft') AND e.reversed_by_id IS NULL", (a["id"],)).fetchone()[0] >= a["limit_soni"]:
                izoh = "Promo-kod limiti tugagan"
                continue
        if a["kimga"] == "individual":
            if not a["mijoz"] or a["mijoz"] not in (_tel(tel), str(tg or "")):
                continue
        elif a["kimga"] != "hamma" and a["kimga"] not in h["holatlar"]:
            if a["promo"]:
                izoh = f"Bu kod faqat «{KIMGA[a['kimga']]}» uchun"
            continue
        q.append(a)
    if kod and not kod_topildi:
        izoh = "Bunday promo-kod yo‘q yoki muddati tugagan"
    n, ak = _tanla(v["narx"], q)
    return {"mahsulot_id": p["id"], "nomi": p["nomi"], "kalit": p["kalit"], "fan_id": p["fan_id"], "oddiy": v["narx"], "narx": n, "chegirma": v["narx"] - n, "versiya_id": v["id"], "vaqt": vaqt,
            "qoida": ak and {"id": ak["id"], "nomi": ak["nomi"], "kimga": KIMGA[ak["kimga"]], "promo": ak["promo"]}, "mijoz": {"malum": h["malum"], "xaridlar": h["xaridlar"], "holatlar": sorted(KIMGA[x] for x in h["holatlar"])}, "izoh": izoh}


def tolov_tekshir(m: Moliya, mahsulot_id: int, summa: int, soni: int = 1, **kw) -> dict:
    """Kelgan to‘lovni server hisoblagan narx bilan solishtiradi. 3 % gacha kam bo‘lsa, bank komissiyasi deb olinadi."""
    if summa <= 0 or not 1 <= soni <= 1000:
        raise MoliyaError("sana_yoki_summa_notogri")
    x = hisobla(m, mahsulot_id, **kw)
    kerak = x["narx"] * soni
    holat = "mos" if summa == kerak else "komissiya" if kerak * 97 // 100 <= summa < kerak else "kam" if summa < kerak else "ortiq"
    return {**x, "soni": soni, "kerak": kerak, "summa": summa, "farq": summa - kerak, "holat": holat}


def eksport(m: Moliya) -> dict:
    """Tizimlar o‘qiydigan ko‘rinish, so‘mda: {"kurs_oy": 199000, "kurs_oy_tarix": 199000, "toplam_tarix": 379000, …}.

    Umumiy kalit — ko‘pchilik fandagi narx. Chegirma payti oddiy narx `…_eski`da ketadi. Promo-kod va tariflar bu yerga chiqmaydi: ular faqat `hisobla`da."""
    out, umumiy = {}, {}
    for p in m.con.execute("SELECT * FROM narx_mahsulot WHERE holat='faol' ORDER BY id"):
        s, oddiy, _, v = samarali(m, p)
        if not v:
            continue
        fanli = p["kalit"] in FAN_BOYICHA or p["kalit"] in FANLI
        k = f"{p['kalit']}_{N.FAN_KOD[p['fan_id']]}" if fanli else p["kalit"]
        if out.setdefault(k, s // 100) != s // 100:
            raise MoliyaError("narx_guruhi_har_xil")               # bir fanning bir xil mahsulotida ikki raqam: hech narsa yozilmaydi
        if s != oddiy:
            out[k + "_eski"] = oddiy // 100
        elif p["elon_eski"] and p["elon_eski"] > s:
            out[k + "_eski"] = p["elon_eski"] // 100
        if p["kalit"] in FANLI:
            umumiy.setdefault(p["kalit"], {})[p["fan_id"]] = (s // 100, oddiy // 100)
    for k, x in umumiy.items():
        q = list(x.values())
        s, oddiy = max(q, key=lambda n: (q.count(n), n))           # teng bo‘linsa, qimmatrog‘i: xaridor kutganidan arzon chiqsa, zarari yo‘q
        out[k] = s
        if s != oddiy:
            out[k + "_eski"] = oddiy
    return out


# ───────────────────────── Ko‘rinishlar ─────────────────────────
def _fanlar(m):
    return {r["id"]: r["name"] for r in m.con.execute("SELECT id,name FROM subjects")}


def katalog(m: Moliya) -> dict:
    fan, sot = _fanlar(m), sotuv_hisoboti(m)["guruhlar"]
    sotuv = {}
    for g in sot:                                                  # fansiz mahsulotda (Bot Premium, birinchi oy) hamma fandagi sotuv birga
        for k in {(g["kalit"], g["fan_id"]), (g["kalit"], None)}:
            x = sotuv.setdefault(k, {"soni": 0, "jami": 0})
            x["soni"] += g["soni"]
            x["jami"] += g["jami"]
    farq, joy, sol = {}, {}, solishtir(m)
    for r in sol["qatorlar"]:
        farq[(r["kalit"], r["fan_id"])] = r["farqlar"]
        joy[(r["kalit"], r["fan_id"])] = sum(1 for x in r["platformalar"] if x["holat"] != "tugagan")
    kut = set()
    for t in m.con.execute("SELECT mahsulotlar FROM narx_taklif WHERE holat='kutilmoqda'"):
        kut |= set(json.loads(t[0]))
    rows, soni = [], {}
    for p in m.con.execute("SELECT * FROM narx_mahsulot"):
        soni[(p["kalit"], p["fan_id"])] = soni.get((p["kalit"], p["fan_id"]), 0) + 1
    for p in m.con.execute("SELECT * FROM narx_mahsulot ORDER BY CASE holat WHEN 'faol' THEN 0 WHEN 'narxsiz' THEN 1 ELSE 2 END, id"):
        s, oddiy, ak, v = samarali(m, p)
        keyingi = m.con.execute("SELECT narx,amal_dan FROM narx_versiya WHERE mahsulot_id=? AND amal_dan>? ORDER BY amal_dan,id DESC LIMIT 1", (p["id"], bugun())).fetchone()
        z = sotuv.get((p["kalit"], p["fan_id"]))
        rows.append({**{k: p[k] for k in ("id", "kod", "nomi", "tur", "fan_id", "kalit", "muddat_kun", "tavsif", "holat")}, "tur_nomi": TURLAR[p["tur"]], "fan": fan.get(p["fan_id"]) or "Barcha fanlar",
                     "narx": s, "oddiy": oddiy, "aksiya": ak and ak["nomi"], "amal_dan": v and v["amal_dan"], "manba": v and v["manba"], "keyingi": dict(keyingi) if keyingi else None,
                     "farq": farq.get((p["kalit"], p["fan_id"]), 0) if p["holat"] == "faol" else 0, "joylar": joy.get((p["kalit"], p["fan_id"]), 0), "kutmoqda": p["id"] in kut,
                     "sotuv": {"soni": z["soni"], "jami": z["jami"], "guruhda": soni[(p["kalit"], p["fan_id"])]} if z else None})
    return {"turlar": TURLAR, "guruh_nomlari": GURUH, "farq_guruh": sol["guruhlar"], "qatorlar": rows, "fanlar": [{"id": k, "nomi": v} for k, v in fan.items() if any(r["fan_id"] == k for r in rows)]}


def narx_excel(m: Moliya) -> bytes:
    """Narxlar ro‘yxati: sotuvdagi mahsulotlar, amaldagi narx va boshqa narx turgan joylar."""
    from .reports import tables_xlsx
    farq = {(r["kalit"], r["fan_id"]): "; ".join(f"{x['platforma']}, {x['joy']}: {x['narx'] // 100:,}".replace(",", " ").replace("  ", ", ") for x in r["platformalar"] if x["holat"] == "farq") for r in solishtir(m)["qatorlar"]}
    q = [[i, r["nomi"], r["fan"], r["tur_nomi"], r["narx"] / 100, r["oddiy"] / 100 if r["oddiy"] != r["narx"] else None, r["aksiya"], r["amal_dan"], r["muddat_kun"], farq.get((r["kalit"], r["fan_id"])) or None]
         for i, r in enumerate((r for r in katalog(m)["qatorlar"] if r["holat"] == "faol" and r["narx"]), 1)]
    return tables_xlsx([("Narxlar", ["№", "Mahsulot", "Fan", "Turi", "Narxi, so‘m", "Oddiy narxi, so‘m", "Aksiya", "Qaysi kundan", "Muddati, kun", "Boshqa narx turgan joy"], q)], bugun(), bugun())


def mahsulot(m: Moliya, pid: int) -> dict:
    p = m.con.execute("SELECT * FROM narx_mahsulot WHERE id=?", (pid,)).fetchone()
    if not p:
        raise MoliyaError("yozuv_topilmadi")
    x = next(r for r in katalog(m)["qatorlar"] if r["id"] == pid)
    sol = next((r for r in solishtir(m)["qatorlar"] if (r["kalit"], r["fan_id"]) == (p["kalit"], p["fan_id"])), None)
    return {**x, "tarix": [dict(r) for r in m.con.execute("SELECT id,narx,amal_dan,manba,taklif_id FROM narx_versiya WHERE mahsulot_id=? ORDER BY amal_dan DESC,id DESC", (pid,))],
            "platformalar": sol["platformalar"] if sol else [],
            "guruh": [dict(r) for r in m.con.execute("SELECT id,nomi,fan_id FROM narx_mahsulot WHERE kalit=? AND holat='faol'", (p["kalit"],))]}


def solishtir(m: Moliya) -> dict:
    """Har bir narx guruhi (mahsulot turi va fan) uchun platformalardagi narx va katalogdan farqi."""
    fan, guruh = _fanlar(m), {}
    for p in m.con.execute("SELECT * FROM narx_mahsulot WHERE holat='faol' ORDER BY id"):
        guruh.setdefault((p["kalit"], p["fan_id"]), []).append(p)
    from . import narx_post
    kuz = [dict(r) for r in m.con.execute("SELECT * FROM narx_kuzatuv ORDER BY jonli DESC, sana DESC")] + [{**x, "jonli": 0} for x in narx_post.kuzatuvlar(m)]
    B = [dict(r) for r in m.con.execute("SELECT kalit,fan_id,narx,eski_narx,qaror_vaqti FROM narx_banner WHERE holat='amalda'")]      # tasdiqlangan banner qo‘lda chizilgan eskisining o‘rnini oladi
    kuz = [k for k in kuz if k["platforma"] != "Bot bannerlari" or not any((b["kalit"], b["fan_id"]) == (k["kalit"], k["fan_id"]) for b in B)] + [{"kalit": b["kalit"], "fan_id": b["fan_id"], "platforma": "Bot bannerlari", "joy": "Katalogdan chizilgan banner", "narx": b["narx"], "eski_narx": b["eski_narx"], "sana": (b["qaror_vaqti"] or "")[:10], "havola": None, "izoh": None, "jonli": 0, "faol": 1} for b in B]
    rows = []
    try:
        umumiy = eksport(m)                                        # botdagi tariflar jadvalida bitta tarif hamma fanga birdan: u umumiy narx bilan solishtiriladi
    except MoliyaError:
        umumiy = {}
    for (kalit, f), ps in guruh.items():
        s, oddiy, ak, v = samarali(m, ps[0])
        if not v:
            continue
        plat = []
        for k in kuz:
            if k["kalit"] != kalit or (f and k["fan_id"] not in (None, f)) or (f and k["fan_id"] is None and any(z["platforma"] == k["platforma"] and z["joy"] == k["joy"] and z["kalit"] == kalit and z["fan_id"] == f for z in kuz)):
                continue
            eski_hisob = k["platforma"] == "To‘lov sahifasi" and k["sana"] < v["amal_dan"]          # narx o‘zgarishidan oldin yaratilgan hisob
            holat = "tugagan" if not k["faol"] or eski_hisob else "mos" if k["narx"] in (s, oddiy) or f and k["joy"] == "Tariflar jadvali" and kalit in FANLI and k["narx"] == (umumiy.get(kalit) or 0) * 100 else "farq"
            plat.append({**{x: k[x] for x in ("platforma", "joy", "narx", "eski_narx", "sana", "havola", "izoh", "jonli")}, "holat": holat, "farq": k["narx"] - s})
        nomi = ps[0]["nomi"] if len(ps) == 1 else GURUH.get(kalit, TURLAR[ps[0]["tur"]])
        rows.append({"kalit": kalit, "fan_id": f, "fan": fan.get(f) or "Barcha fanlar", "nomi": nomi, "tur": ps[0]["tur"], "tur_nomi": TURLAR[ps[0]["tur"]], "soni": len(ps), "mahsulot_id": ps[0]["id"], "narx": s, "oddiy": oddiy,
                     "platformalar": plat, "farqlar": sum(1 for x in plat if x["holat"] == "farq")})
    rows.sort(key=lambda r: (-(r["farqlar"] > 0), list(TURLAR).index(r["tur"]), r["fan"]))
    oxirgi = m.con.execute("SELECT MAX(korildi) FROM narx_kuzatuv WHERE jonli=1").fetchone()[0]
    return {"qatorlar": rows, "farqlar": sum(r["farqlar"] for r in rows), "guruhlar": sum(1 for r in rows if r["farqlar"]), "tekshirildi": oxirgi, "holat": json.loads(m.setting("narx_tizim_holati", "[]")),
            "platformalar": sorted({x["platforma"] for r in rows for x in r["platformalar"]})}


def tekshir(m: Moliya) -> dict:
    """Jonli tizimlarni qayta o‘qiydi. Kanal va reklama kuzatuvlari joyida qoladi."""
    kuz, holat = N.oqi()
    with m.tx():
        if any(h["ok"] for h in holat):
            oqilgan = {k["platforma"] for k in kuz}
            for pl in oqilgan:
                m.con.execute("DELETE FROM narx_kuzatuv WHERE jonli=1 AND platforma=?", (pl,))
            for k in kuz:
                _kuzatuv(m, k, 1)
        m.set_setting("narx_tizim_holati", json.dumps(holat, ensure_ascii=False))
    s = solishtir(m)
    return {"oqildi": len(kuz), "farqlar": s["farqlar"], "holat": holat}


# ───────────────────────── Taklif va tasdiq ─────────────────────────
def tasdiqlovchimi(m: Moliya, tg: int) -> bool:
    return str(tg) in [x.strip() for x in (m.setting("narx_tasdiqlovchi", "") or "").split(",") if x.strip()]


def _sana(s: str) -> str:
    try:
        d = dt.date.fromisoformat(str(s)[:10]).isoformat()
    except ValueError:
        raise MoliyaError("sana_yoki_summa_notogri") from None
    if not bugun() <= d <= (hozir().date() + dt.timedelta(days=366)).isoformat():
        raise MoliyaError("narx_sanasi_otgan")                    # o‘tgan kunga narx qo‘yib bo‘lmaydi: sotuvlar tarixi buzilmasin
    return d


def _guruh_kengaytir(m, ids) -> list[int]:
    """Bot bir fandagi hamma kitobni bitta narxda sotadi: bittasi tanlansa, o‘sha fandagi qolganlari ham birga o‘zgaradi."""
    out = []
    for i in ids:
        p = m.con.execute("SELECT * FROM narx_mahsulot WHERE id=? AND holat<>'arxiv'", (i,)).fetchone()
        if not p:
            raise MoliyaError("yozuv_topilmadi")
        out += [r[0] for r in m.con.execute("SELECT id FROM narx_mahsulot WHERE kalit=? AND fan_id IS ? AND holat<>'arxiv' ORDER BY id", (p["kalit"], p["fan_id"]))]
    return list(dict.fromkeys(out))


def yangi_narxlar(m: Moliya, ids: list[int], usul: str, qiymat: int, sana: str) -> dict:
    """usul: narx — aniq narx (tiyin); foiz — ±%; summa — ±tiyin. Foizda natija 1 000 so‘mgacha yaxlitlanadi."""
    out = {}
    for i in _guruh_kengaytir(m, ids):
        v = versiya(m, i, sana)
        if usul == "narx":
            n = qiymat
        elif v is None:
            raise MoliyaError("narx_belgilanmagan")
        elif usul == "foiz":
            n = (v["narx"] * (100 + qiymat) // 100 + 500_00) // 1000_00 * 1000_00
        elif usul == "summa":
            n = v["narx"] + qiymat
        else:
            raise MoliyaError("sana_yoki_summa_notogri")
        if n < 1000_00 or n % 100 or n > 100_000_000_00:
            raise MoliyaError("sana_yoki_summa_notogri")
        out[i] = n
    if not out:
        raise MoliyaError("yozuv_topilmadi")
    return out


def _tayyorla(m, yangilar: dict, sana, katta):
    eski = {}
    for i, n in yangilar.items():
        v = versiya(m, i, sana)
        eski[str(i)] = {"versiya": v["id"] if v else None, "narx": v["narx"] if v else None}
        if m.con.execute("SELECT 1 FROM narx_taklif, json_each(mahsulotlar) j WHERE holat='kutilmoqda' AND j.value=?", (i,)).fetchone():
            raise MoliyaError("narx_taklifi_bor")
    if all(eski[str(i)]["narx"] == n for i, n in yangilar.items()):
        raise MoliyaError("narx_ozgarmagan")
    if not katta and any(eski[str(i)]["narx"] and not eski[str(i)]["narx"] // 2 <= n <= eski[str(i)]["narx"] * 2 for i, n in yangilar.items()):
        raise MoliyaError("narx_keskin")
    return eski


def taklif(m: Moliya, mahsulot_id, yangi: int, sabab: str, amal_dan: str = None, hammasi: bool = False, katta: bool = False, usul: str = "narx") -> int:
    ids = list(mahsulot_id) if isinstance(mahsulot_id, (list, tuple, set)) else [mahsulot_id]
    if not (sabab or "").strip():
        raise MoliyaError("sabab_kerak")
    sana = _sana(amal_dan or bugun())
    if hammasi:                                                    # shu turdagi mahsulot hamma fanda
        ids += [r[0] for r in m.con.execute("SELECT id FROM narx_mahsulot WHERE holat<>'arxiv' AND kalit=(SELECT kalit FROM narx_mahsulot WHERE id=?)", (ids[0],))]
    y = yangi_narxlar(m, ids, usul, yangi, sana)
    return _taklif_yoz(m, y, sabab, sana, _tayyorla(m, y, sana, katta))


def _taklif_yoz(m, y, sabab, sana, eski, qaytargan=None):
    q = list(y.values())
    tid = m.con.execute("INSERT INTO narx_taklif(mahsulotlar,eski,yangi,yangilar,amal_dan,sabab,kim,yaratildi,qaytargan) VALUES (?,?,?,?,?,?,?,?,?)",
                        (json.dumps(list(y)), json.dumps(eski), max(q, key=q.count), json.dumps(y) if len(set(q)) > 1 else None, sana, sabab.strip()[:300], m.actor, _now(), qaytargan)).lastrowid
    m.audit("narx_taklif", "narx_taklif", tid, yangi=sorted(set(q)), soni=len(y), qaytargan=qaytargan)
    return tid


def _yangilar(t) -> dict:
    return {int(i): n for i, n in json.loads(t["yangilar"]).items()} if t["yangilar"] else {i: t["yangi"] for i in json.loads(t["mahsulotlar"])}


def qaror(m: Moliya, tid: int, tasdiq: bool, izoh: str = None) -> dict:
    """Tasdiqlansa — yangi versiya yoziladi. Tizimlarga uzatish alohida qadam: `uzat`."""
    if not tasdiqlovchimi(m, m.actor):
        raise MoliyaError("narx_tasdiq_huquqi_yoq")
    t = m.con.execute("SELECT * FROM narx_taklif WHERE id=? AND holat='kutilmoqda'", (tid,)).fetchone()
    if not t:
        raise MoliyaError("yozuv_topilmadi")
    if tasdiq:
        sana, y = max(t["amal_dan"], bugun()), _yangilar(t)
        for i, e in json.loads(t["eski"]).items():
            v = versiya(m, int(i), sana)
            if (v["id"] if v else None) != e["versiya"]:
                raise MoliyaError("narx_ozgarib_bolgan")           # taklifdan keyin boshqa narx tasdiqlangan
            m.con.execute("INSERT INTO narx_versiya(mahsulot_id,narx,amal_dan,manba,taklif_id,yaratildi,kim) VALUES (?,?,?,?,?,?,?)", (int(i), y[int(i)], sana, f"{'Qaytarildi' if t['qaytargan'] else 'Tasdiq'}: {t['sabab']}", tid, _now(), m.actor))
            m.con.execute("UPDATE narx_mahsulot SET holat='faol' WHERE id=? AND holat='narxsiz'", (int(i),))
    m.con.execute("UPDATE narx_taklif SET holat=?,qaror_kim=?,qaror_vaqti=?,qaror_izoh=? WHERE id=?", ("tasdiqlandi" if tasdiq else "rad", m.actor, _now(), izoh, tid))
    m.audit("narx_tasdiqlandi" if tasdiq else "narx_rad_etildi", "narx_taklif", tid, yangi=t["yangi"], izoh=izoh)
    return {"id": tid, "holat": "tasdiqlandi" if tasdiq else "rad", "kuchda": bool(tasdiq and t["amal_dan"] <= bugun())}


def sotuvdan_ol(m: Moliya, mid: int, olish: bool) -> dict:
    """Mahsulotni sotuvdan oladi yoki qaytaradi. Narx tarixi va eski sotuvlar qoladi; bot tugmasi va fayldagi narx yo‘qoladi."""
    if not tasdiqlovchimi(m, m.actor):
        raise MoliyaError("narx_tasdiq_huquqi_yoq")
    p = m.con.execute("SELECT * FROM narx_mahsulot WHERE id=?", (mid,)).fetchone()
    if not p or p["holat"] != ("faol" if olish else "arxiv") or not versiya(m, mid, bugun()):
        raise MoliyaError("yozuv_topilmadi")
    if olish and p["kalit"] not in ("kurs_intensiv", "kitob_olimpiada", "toplam_asar"):
        raise MoliyaError("sotuvdan_olinmaydi")                    # bot va sayt bularsiz ishlay olmaydi: avval bot katalogi o‘zgaradi
    if olish and m.con.execute("SELECT 1 FROM narx_taklif t, json_each(t.eski) j WHERE t.holat='kutilmoqda' AND CAST(j.key AS INTEGER)=?", (mid,)).fetchone():
        raise MoliyaError("narx_taklifi_bor")
    m.con.execute("UPDATE narx_mahsulot SET holat=? WHERE id=?", ("arxiv" if olish else "faol", mid))
    m.audit("mahsulot_sotuvdan_olindi" if olish else "mahsulot_sotuvga_qaytdi", "narx_mahsulot", mid)
    return {"id": mid, "holat": "arxiv" if olish else "faol"}


def qaytar(m: Moliya, tid: int) -> dict:
    """Tasdiqlangan o‘zgarishni bekor qiladi: tarix o‘chmaydi, oldingi narx yangi versiya bo‘lib yoziladi. Faqat egasi."""
    if not tasdiqlovchimi(m, m.actor):
        raise MoliyaError("narx_tasdiq_huquqi_yoq")
    t = m.con.execute("SELECT * FROM narx_taklif WHERE id=? AND holat='tasdiqlandi'", (tid,)).fetchone()
    if not t:
        raise MoliyaError("yozuv_topilmadi")
    sana, y = max(t["amal_dan"], bugun()), {}
    for i, e in json.loads(t["eski"]).items():
        v = versiya(m, int(i), sana)
        if v["taklif_id"] != tid:
            raise MoliyaError("narx_keyin_ozgargan")
        if e["narx"] is None:
            raise MoliyaError("narx_avval_bolmagan")
        o = m.con.execute("SELECT narx FROM narx_versiya WHERE mahsulot_id=? AND amal_dan<=? AND taklif_id IS NOT ? ORDER BY amal_dan DESC,id DESC LIMIT 1", (int(i), sana, tid)).fetchone()
        y[int(i)] = o["narx"] if o else e["narx"]                  # orada boshqa narx tasdiqlangan bo‘lsa, o‘sha kuchda qoladi
    yid = _taklif_yoz(m, y, f"№{tid} o‘zgarish bekor qilindi", sana, _tayyorla(m, y, sana, True), tid)
    return qaror(m, yid, True) | {"qaytarildi": tid}


def oldindan(m: Moliya, ids, usul: str, qiymat: int, amal_dan: str = None) -> dict:
    """Tasdiqdan oldin: qaysi mahsulot, tizim, post va banner o‘zgaradi, mavjud o‘quvchilarga ta’siri qanday. Hech narsa yozilmaydi."""
    from . import narx_banner as NB, narx_post as NP
    sana = _sana(amal_dan or bugun())
    y, fan = yangi_narxlar(m, list(ids), usul, qiymat, sana), _fanlar(m)
    mah, guruh = [], {}
    for i, n in y.items():
        p, v = m.con.execute("SELECT * FROM narx_mahsulot WHERE id=?", (i,)).fetchone(), versiya(m, i, sana)
        mah.append({"id": i, "nomi": p["nomi"], "fan": fan.get(p["fan_id"]) or "Barcha fanlar", "eski": v["narx"] if v else None, "yangi": n})
        if v is None or v["narx"] != n:
            guruh[(p["kalit"], p["fan_id"])] = n
    sotilgan = _sotilgan(m, list(y))
    joy = {}
    for r in solishtir(m)["qatorlar"]:
        if (r["kalit"], r["fan_id"]) in guruh:
            for x in r["platformalar"]:
                if x["jonli"] and x["platforma"] != "To‘lov sahifasi":
                    joy.setdefault((x["platforma"], x["joy"]), set()).add(r["nomi"])
    return {"amal_dan": sana, "bugundan": sana <= bugun(), "mahsulotlar": mah, "platformalar": [{"platforma": a, "joy": b, "soni": len(z), "usul": "tasdiq" if a == "Bot bannerlari" else "umumiy" if b == "Tariflar jadvali" and any(k in FANLI for k, _ in guruh) else "avto"} for (a, b), z in joy.items()],
            "postlar": NP.tasir(m, guruh), "bannerlar": NB.tasir(m, guruh), "sotilgan": sotilgan, "kutayotgan_hisob": N.kutayotgan_hisoblar(set(guruh)),
            "faol_aksiya": sorted({a["nomi"] for a in _aksiyalar(m, max(sana, bugun()) + " 12:00", False) for k, f in guruh if k in a["kalitlar"] and a["fan_id"] in (None, f)})}


def uzat(m: Moliya, taklif_id: int = None, aksiya_id: int = None, avto: bool = False) -> list[dict]:
    """Amaldagi katalogni tizimlarga yozadi, qayta o‘qib tekshiradi, qo‘lda almashtiriladigan joylarni ro‘yxat qiladi."""
    try:
        with N.qulf():
            natija = N.yoz(eksport(m))                            # narx qulf ichida hisoblanadi: eskirgan nusxa yozilmaydi
    except TimeoutError:
        natija = [{"tizim": "fayl", "holat": "xato", "natija": "Boshqa uzatish davom etyapti, 5 daqiqada qayta uriniladi"}]
    kalitlar = {}
    if taklif_id:
        t = m.con.execute("SELECT mahsulotlar FROM narx_taklif WHERE id=?", (taklif_id,)).fetchone()
        for i in json.loads(t[0]):
            p = m.con.execute("SELECT kalit,fan_id FROM narx_mahsulot WHERE id=?", (i,)).fetchone()
            kalitlar.setdefault(p["kalit"], set()).add(p["fan_id"])
    with m.tx():
        for n in natija:
            m.con.execute("INSERT INTO narx_uzatish(taklif_id,aksiya_id,tizim,holat,natija,vaqt) VALUES (?,?,?,?,?,?)", (taklif_id, aksiya_id, n["tizim"], n["holat"], n["natija"], _now()))
        if not avto:
            m.set_setting("narx_uzatish_boshlandi", _now())       # shundan keyin farq chiqsa, navbat o‘zi tuzatadi
        m.audit("narx_uzatildi", "narx_uzatish", None, taklif=taklif_id, aksiya=aksiya_id, natija={n["tizim"]: n["holat"] for n in natija})
    tekshir(m)
    from . import narx_banner, narx_post
    try:                                                          # banner va post takliflari: narxni uzatishga xalaqit bermaydi
        narx_banner.yangila(m)
        narx_post.tahrir_takliflari(m)
    except Exception:  # noqa: BLE001
        import logging
        logging.getLogger("moliya.narx").exception("banner yoki post taklifi tuzilmadi")
    qolda = []
    for r in solishtir(m)["qatorlar"]:
        if r["kalit"] in kalitlar and r["fan_id"] in kalitlar[r["kalit"]]:
            for x in r["platformalar"]:
                if x["holat"] == "farq" and x["platforma"].startswith(("Meta", "Instagram")):
                    qolda.append(("reklama", x, r))
    with m.tx():
        for tizim, x, r in qolda:
            bosh = f"{r['nomi']} · {r['fan']}: {x['joy']} — "
            matn = f"{bosh}{x['narx'] // 100:,} o‘rniga {r['narx'] // 100:,} so‘m".replace(",", " ")
            m.con.execute("UPDATE narx_uzatish SET holat='eskirdi' WHERE holat='qolda' AND substr(natija,1,?)=? AND (taklif_id IS NOT ? OR substr(natija,1,?)<>?)", (len(bosh), bosh, taklif_id, len(matn), matn))
            if not m.con.execute("SELECT 1 FROM narx_uzatish WHERE taklif_id IS ? AND tizim=? AND substr(natija,1,?)=?", (taklif_id, tizim, len(matn), matn)).fetchone():
                m.con.execute("INSERT INTO narx_uzatish(taklif_id,aksiya_id,tizim,holat,natija,vaqt) VALUES (?,?,?,'qolda',?,?)", (taklif_id, aksiya_id, tizim, matn + (f" · {x['havola']}" if x["havola"] else ""), _now()))
    return natija


def navbat(m: Moliya) -> bool:
    """Har 5 daqiqada: kuni kelgan narx, boshlangan yoki tugagan aksiya, oldin yozilmay qolgan yoki chetdan o‘zgartirilgan tizim."""
    if not N.yoqilgan() or not m.setting("narx_uzatish_boshlandi"):
        return False                                              # birinchi uzatish faqat egasining tasdig‘i bilan bo‘ladi
    kelgan = [r[0] for r in m.con.execute("SELECT id FROM narx_taklif t WHERE holat='tasdiqlandi' AND amal_dan<=? AND NOT EXISTS(SELECT 1 FROM narx_uzatish u WHERE u.taklif_id=t.id) ORDER BY id", (bugun(),))]
    if kelgan:                                                    # kuni kelgan narx: qo‘lda almashtiriladigan joylari ham chiqadi
        if any(n["holat"] == "xato" for t in kelgan for n in uzat(m, t, avto=True)):
            raise MoliyaError("Narx tizimlarga to‘liq yozilmadi")
        return True
    if N.mosmi(eksport(m)):
        return False
    if any(n["holat"] == "xato" for n in uzat(m, avto=True)):
        raise MoliyaError("Narx tizimlarga to‘liq yozilmadi")     # ish xato bo‘lib qayd etiladi, ketma-ket ikki marta bo‘lsa xabar boradi
    return True


def tenglashadi(m: Moliya) -> list[dict]:
    """Keyingi uzatishda tizimlarda nima o‘zgaradi: tasdiqdan oldin ko‘rsatiladi."""
    try:
        farq = [x for x in N.farqi(eksport(m)) if x[2] and x[3] and not x[1].endswith("_eski")]
    except (MoliyaError, OSError, sqlite3.Error):
        return []
    kod = {v: _fanlar(m).get(k) for k, v in N.FAN_KOD.items()}

    def nomi(k):
        for g in sorted(GURUH, key=len, reverse=True):
            if k.startswith(g):
                return GURUH[g] + (f": {kod[k[len(g) + 1:]]}" if k[len(g) + 1:] in kod else "")
        return k
    return [{"joy": j, "nomi": "Admin «Intensiv» tarifi" if k == "intensiv" else nomi(N.TARIF.get(k, k)), "eski": e * 100 if e else None, "yangi": y * 100} for j, k, e, y in farq]


def _guruh_nomi(nom, ids, fan) -> str:
    """Bir turdagi mahsulotlar turi bilan, aralash guruh faqat soni bilan ataladi."""
    k, f = {nom[i][2] for i in ids}, {nom[i][1] for i in ids}
    if len(k) > 1:
        return f"{len(ids)} ta mahsulot"
    return (f"{fan.get(next(iter(f)))}: " if len(f) == 1 and next(iter(f)) else "") + f"{GURUH.get(next(iter(k)), nom[ids[0]][0])}, {len(ids)} ta"


def takliflar(m: Moliya) -> dict:
    nom = {r["id"]: (r["nomi"], r["fan_id"], r["kalit"]) for r in m.con.execute("SELECT id,nomi,fan_id,kalit FROM narx_mahsulot")}
    fan, out = _fanlar(m), []
    rol = {r["tg_id"]: "egasi" if tasdiqlovchimi(m, r["tg_id"]) else {"super": "administrator"}.get(r["role"], r["role"]) for r in m.con.execute("SELECT tg_id,role FROM fin_roles")}
    for t in m.con.execute("SELECT * FROM narx_taklif ORDER BY holat<>'kutilmoqda', id DESC LIMIT 100"):
        ids, eski = json.loads(t["mahsulotlar"]), json.loads(t["eski"])
        narx = sorted({e["narx"] for e in eski.values() if e["narx"] is not None})
        out.append({**{k: t[k] for k in ("id", "yangi", "amal_dan", "sabab", "yaratildi", "holat", "qaror_vaqti", "qaror_izoh")}, "eski": narx, "nomi": nom[ids[0]][0] if len(ids) == 1 else _guruh_nomi(nom, ids, fan),
                    "kim": rol.get(t["kim"]), "kuchda": t["amal_dan"] <= bugun(),
                    "yangilar": sorted(set(_yangilar(t).values())), "qaytargan": t["qaytargan"], "qaytarilgan": bool(m.con.execute("SELECT 1 FROM narx_taklif WHERE qaytargan=? AND holat='tasdiqlandi'", (t["id"],)).fetchone()), "qaytarsa_boladi": t["holat"] == "tasdiqlandi" and all(e["narx"] is not None and (versiya(m, int(i), max(t["amal_dan"], bugun())) or {"taklif_id": 0})["taklif_id"] == t["id"] for i, e in eski.items()),
                    "mahsulotlar": [{"id": i, "nomi": nom[i][0], "fan": fan.get(nom[i][1]) or "Barcha fanlar", "eski": eski[str(i)]["narx"], "yangi": _yangilar(t)[i]} for i in ids], "sotilgan": _sotilgan(m, ids),
                    "uzatish": [dict(u) for u in m.con.execute("SELECT id,tizim,holat,natija,vaqt FROM narx_uzatish WHERE taklif_id=? AND holat<>'eskirdi' AND (holat NOT IN ('uzatildi','xato') OR id IN (SELECT MAX(id) FROM narx_uzatish WHERE taklif_id=? GROUP BY tizim)) ORDER BY id", (t["id"], t["id"]))]})
    return {"qatorlar": out, "tenglashadi": tenglashadi(m), "tasdiqlay_oladi": tasdiqlovchimi(m, m.actor), "uzatish_yoqilgan": N.yoqilgan(), "tizimlar": {k: {"nomi": v[0], "izoh": v[1], "usul": v[2]} for k, v in N.TIZIMLAR.items()}}


def _sotilgan(m, ids):
    r = m.con.execute(f"""SELECT COUNT(*) n, COALESCE(SUM(r.total),0) s FROM narx_sotuv z JOIN revenue_records r ON r.entry_id=z.entry_id JOIN journal_entries e ON e.id=z.entry_id
        WHERE e.status='posted' AND e.reversed_by_id IS NULL AND EXISTS(SELECT 1 FROM narx_mahsulot p WHERE p.id IN ({','.join('?' * len(ids))}) AND p.kalit=z.kalit AND (p.fan_id IS NULL OR p.fan_id IS z.fan_id))""", ids).fetchone()
    return {"soni": r["n"], "jami": r["s"]}


def qolda_bajarildi(m: Moliya, uid: int):
    if not m.con.execute("UPDATE narx_uzatish SET holat='bajarildi',vaqt=? WHERE id=? AND holat='qolda'", (_now(), uid)).rowcount:
        raise MoliyaError("yozuv_topilmadi")
    m.audit("narx_qolda_bajarildi", "narx_uzatish", uid)
    return {"id": uid}


# ───────────────────────── Aksiyalar ─────────────────────────
def _aksiya_narxlari(m, a) -> list[dict]:
    """Aksiya qaysi narxni nechaga tushiradi: tasdiqlashdan oldin ko‘rsatiladi."""
    out = {}
    for p in m.con.execute("SELECT * FROM narx_mahsulot WHERE holat='faol' ORDER BY id"):
        v = versiya(m, p["id"])
        if v and p["kalit"] in a["kalitlar"] and a["fan_id"] in (None, p["fan_id"]):
            out.setdefault((p["kalit"], v["narx"]), {"nomi": GURUH[p["kalit"]] if p["kalit"] in FANLI else p["nomi"], "eski": v["narx"], "yangi": _chegir(v["narx"], a)})
    return list(out.values())


def aksiyalar(m: Moliya) -> list[dict]:
    fan, vaqt = _fanlar(m), hozir().strftime("%Y-%m-%d %H:%M")
    out = []
    for a in m.con.execute("SELECT * FROM narx_aksiya ORDER BY holat<>'kutilmoqda', COALESCE(oxiri,'9999') DESC, id DESC"):
        h = {"kutilmoqda": "Tasdiq kutmoqda", "rad": "Rad etilgan", "toxtatildi": "To‘xtatilgan"}.get(a["holat"]) or ("Tugagan" if (a["oxiri"] or "9999") < vaqt else "Boshlanmagan" if (a["boshi"] or "") > vaqt else "Amalda")
        out.append({**dict(a), "kalitlar": json.loads(a["kalitlar"]), "narxlar": [] if a["tarixiy"] else _aksiya_narxlari(m, dict(a) | {"kalitlar": json.loads(a["kalitlar"])}),
                    "uzatish": [dict(u) for u in m.con.execute("SELECT tizim,holat,natija FROM narx_uzatish WHERE aksiya_id=? AND holat='xato' AND id>(SELECT COALESCE(MAX(id),0) FROM narx_uzatish WHERE aksiya_id=? AND holat='uzatildi')", (a["id"], a["id"]))], "fan": fan.get(a["fan_id"]) or "Barcha fanlar", "holati": h, "kimga_nomi": KIMGA[a["kimga"]], "ommaviy": a["kimga"] == "hamma" and not a["promo"],
                    "nimaga": ", ".join(dict.fromkeys(TURLAR[r[0]] for k in json.loads(a["kalitlar"]) for r in m.con.execute("SELECT DISTINCT tur FROM narx_mahsulot WHERE kalit=?", (k,))))})
    return out


def aksiya_taklif(m: Moliya, nomi, tur, qiymat, kalitlar, boshi, oxiri, fan_id=None, izoh=None, katta=False, kimga="hamma", promo=None, mijoz=None, ustuvorlik=0, limit_soni=None) -> int:
    """Aksiya yoki tarif. `oxiri` faqat tarifda (kimga ≠ hamma) bo‘sh qolishi mumkin: doimiy shart. Vaqtlar — Toshkent vaqti."""
    try:
        a = dt.datetime.fromisoformat(str(boshi))
        b = dt.datetime.fromisoformat(str(oxiri)) if oxiri else None
    except ValueError:
        raise MoliyaError("sana_yoki_summa_notogri") from None
    kimga, kod = kimga or "hamma", re.sub(r"\s", "", str(promo or "")).upper() or None
    bor = {r[0] for r in m.con.execute("SELECT DISTINCT kalit FROM narx_mahsulot WHERE holat='faol'")}
    if (b is None and kimga == "hamma") or (b and (a >= b or b <= hozir())):
        raise MoliyaError("aksiya_muddati")
    if not (nomi or "").strip():
        raise MoliyaError("aksiya_nomi_kerak")
    if not kalitlar or not set(kalitlar) <= bor or tur not in ("foiz", "summa", "narx") or kimga not in KIMGA:
        raise MoliyaError("aksiya_notogri")
    if qiymat <= 0 or tur == "foiz" and qiymat > 90:
        raise MoliyaError("aksiya_qiymati")
    if (a.tzinfo or b and b.tzinfo):
        raise MoliyaError("aksiya_notogri")
    if kod and (not re.fullmatch(r"[A-Z0-9_-]{3,20}", kod) or m.con.execute("SELECT 1 FROM narx_aksiya WHERE promo=? AND holat IN ('kutilmoqda','tasdiqlandi')", (kod,)).fetchone()):
        raise MoliyaError("promo_notogri")
    egasi = None
    if kimga == "individual":
        r = re.sub(r"\D", "", str(mijoz or ""))
        egasi = r[-9:] if len(r) in (9, 12) else r if 5 <= len(r) <= 12 else None          # telefon yoki Telegram ID
        if not egasi:
            raise MoliyaError("mijoz_kerak")
    if not isinstance(ustuvorlik, int) or not 0 <= ustuvorlik <= 9 or (limit_soni is not None and (not isinstance(limit_soni, int) or limit_soni < 1 or not kod)):
        raise MoliyaError("aksiya_notogri")
    t = _aksiya_narxlari(m, {"tur": tur, "qiymat": qiymat, "kalitlar": list(kalitlar), "fan_id": fan_id})
    if not t or all(x["yangi"] == x["eski"] for x in t):
        raise MoliyaError("aksiya_qiymati")                       # narxni tushirmaydi yoki 1 000 so‘mdan pastga tushiradi
    if not katta and any(x["yangi"] * 2 < x["eski"] for x in t):
        raise MoliyaError("narx_keskin")
    i = m.con.execute("INSERT INTO narx_aksiya(nomi,tur,qiymat,kalitlar,fan_id,boshi,oxiri,izoh,kim,yaratildi,kimga,promo,mijoz,ustuvorlik,limit_soni) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (nomi.strip()[:120], tur, qiymat, json.dumps(list(kalitlar)), fan_id, a.strftime("%Y-%m-%d %H:%M"), b and b.strftime("%Y-%m-%d %H:%M"), izoh, m.actor, _now(), kimga, kod, egasi, ustuvorlik, limit_soni)).lastrowid
    m.audit("aksiya_taklif", "narx_aksiya", i, nomi=nomi, kimga=kimga, promo=bool(kod))
    return i


def aksiya_qaror(m: Moliya, aid: int, amal: str) -> dict:
    if not tasdiqlovchimi(m, m.actor):
        raise MoliyaError("narx_tasdiq_huquqi_yoq")
    dan, ga = {"tasdiqla": ("kutilmoqda", "tasdiqlandi"), "rad": ("kutilmoqda", "rad"), "toxtat": ("tasdiqlandi", "toxtatildi")}[amal]
    if not m.con.execute("UPDATE narx_aksiya SET holat=?,qaror_kim=?,qaror_vaqti=? WHERE id=? AND holat=? AND tarixiy=0", (ga, m.actor, _now(), aid, dan)).rowcount:
        raise MoliyaError("yozuv_topilmadi")
    m.audit("aksiya_" + amal, "narx_aksiya", aid)
    return {"id": aid, "holat": ga}


# ───────────────────────── Moliya bilan bog‘lanish ─────────────────────────
def _aniqla(tur: str, nom: str, kitob_soni: dict, fan):
    """Sotuv nomidan mahsulot kaliti va soni. Aniq bo‘lmasa — None: taxmin yozilmaydi."""
    n = (nom or "").strip()
    past = n.casefold()
    if n in ("prem_1oy", "prem_1m"):
        return "kurs_oy", 1
    if n == "prem_2oy":
        return "kurs_2oy", 1
    if n == "prem_55" or "55 kun" in past:
        return "kurs_55", 1
    if n.startswith("int_") or "intensiv" in past:
        return "kurs_intensiv", 1
    if n.startswith("bp2"):
        return "bot_premium_2fan", 1
    if n.startswith("bp"):
        return "bot_premium_birinchi_oy" if n == "bp_39" or n.startswith("bp1") else "bot_premium_oy", 1
    if n.startswith("["):
        try:
            k = json.loads(n)
        except ValueError:
            return None, 1
        return ("toplam", 1) if len(k) >= 6 and len(k) == kitob_soni.get(fan) else ("kitob", len(k))
    if tur in ("kitob", "qollanma"):
        x = re.search(r"(?:^|\()(\d) ta(?= qo|[,) ]|$)(?! (?:savol|variant|asar))", past)
        if "to'liq to'plam" in past or "to‘liq to‘plam" in past:
            return "toplam", 1
        return "kitob", int(x[1]) if x else 1
    if tur == "kurs" and re.search(r"(?<!\d)2 oy(?!lik aksiya)", past) and "qism" not in past:
        return "kurs_2oy", 1
    if tur == "kurs" and re.search(r"(?<!\d)1[ -]oy", past) and "qism" not in past:
        return "kurs_oy", 1
    return None, 1


def mahsulotni_top(m: Moliya, tur, nom, fan):
    """Kirim nomidan katalog mahsuloti va soni: (qator, soni) yoki (None, 1). Aniq bo‘lmasa taxmin qilinmaydi."""
    p = m.con.execute("SELECT * FROM narx_mahsulot WHERE nomi=? AND (fan_id IS ? OR fan_id IS NULL OR ? IS NULL) AND holat='faol'", (nom or "", fan, fan)).fetchall()
    if len(p) == 1:
        return p[0], 1
    soni_b = {x["fan_id"]: x["n"] for x in m.con.execute("SELECT fan_id,COUNT(*) n FROM narx_mahsulot WHERE kalit='kitob' AND holat='faol' GROUP BY fan_id")}
    kalit, soni = _aniqla(tur, nom, soni_b, fan)
    if not kalit:
        return None, 1
    return m.con.execute("SELECT * FROM narx_mahsulot WHERE kalit=? AND (fan_id IS ? OR fan_id IS NULL) ORDER BY fan_id IS NULL, holat<>'faol', id LIMIT 1", (kalit, fan)).fetchone(), soni


def sotuvni_bogla(m: Moliya, entry_id: int, mahsulot_id: int = None, manba="avto", aniq: tuple = None, aksiya_id: int = None) -> bool:
    """Sotuvga o‘sha kundagi katalog narxining nusxasini biriktiradi. Bir marta yoziladi, keyin o‘zgarmaydi."""
    r = m.con.execute("SELECT r.*, COALESCE(r.subject_id,f.subject_id) fan FROM revenue_records r LEFT JOIN fin_revenue_subjects f ON f.entry_id=r.entry_id WHERE r.entry_id=?", (entry_id,)).fetchone()
    if not r or m.con.execute("SELECT 1 FROM narx_sotuv WHERE entry_id=?", (entry_id,)).fetchone():
        return False
    fan = r["fan"]
    asl = m.con.execute("SELECT * FROM narx_sotuv WHERE entry_id=?", (m.narx_nusxa,)).fetchone() if m.narx_nusxa else None
    if asl and mahsulot_id and mahsulot_id != asl["mahsulot_id"]:
        asl = None                                                 # tahrirda mahsulotning o‘zi almashtirildi
    if asl:
        o = m.con.execute("SELECT r.*, COALESCE(r.subject_id,f.subject_id) fan FROM revenue_records r LEFT JOIN fin_revenue_subjects f ON f.entry_id=r.entry_id WHERE r.entry_id=?", (m.narx_nusxa,)).fetchone()
        if o["product_type"] == r["product_type"] and fan in (None, o["fan"]):      # sana, izoh yoki nom tuzatilsa ham sotuv paytidagi narx muhri qoladi
            m.con.execute("INSERT INTO narx_sotuv(entry_id,mahsulot_id,kalit,fan_id,soni,versiya_id,katalog_narx,aksiya_id,manba) VALUES (?,?,?,?,?,?,?,?,?)",
                          (entry_id, asl["mahsulot_id"], asl["kalit"], asl["fan_id"], asl["soni"] // o["qty"] * r["qty"], asl["versiya_id"], asl["katalog_narx"], asl["aksiya_id"], asl["manba"]))
            m.con.execute("INSERT OR IGNORE INTO narx_dalil(entry_id,holat,daraja,mijoz,telefon,qisman,dalillar,savol,kim,vaqt) SELECT ?,holat,daraja,mijoz,telefon,qisman,dalillar,savol,kim,vaqt FROM narx_dalil WHERE entry_id=?", (entry_id, m.narx_nusxa))
            return True
    if aniq:                                                       # dalil bilan aniqlangan: (kalit, fan, soni)
        kalit, fan, soni = aniq
        p = m.con.execute("SELECT * FROM narx_mahsulot WHERE kalit=? AND (fan_id IS ? OR fan_id IS NULL) ORDER BY fan_id IS NULL, holat<>'faol', id LIMIT 1", (kalit, fan)).fetchone()
        if not p:
            raise MoliyaError("mahsulot_topilmadi")
    elif mahsulot_id:
        p = m.con.execute("SELECT * FROM narx_mahsulot WHERE id=?", (mahsulot_id,)).fetchone()
        if not p:
            raise MoliyaError("mahsulot_topilmadi")
        kalit, soni, fan = p["kalit"], r["qty"], p["fan_id"] or fan
    else:
        p, soni = mahsulotni_top(m, r["product_type"], r["product_name"], fan)
        if not p and not _aniqla(r["product_type"], r["product_name"], {}, fan)[0]:
            return False
        kalit = p["kalit"] if p else _aniqla(r["product_type"], r["product_name"], {}, fan)[0]
        soni *= r["qty"]
    v, ak = None, None
    if p:
        _, _, ak, v = samarali(m, p, (r["sold_at"] + " 12:00:00")[:16].replace("T", " "))
    m.con.execute("INSERT INTO narx_sotuv(entry_id,mahsulot_id,kalit,fan_id,soni,versiya_id,katalog_narx,aksiya_id,manba) VALUES (?,?,?,?,?,?,?,?,?)",
                  (entry_id, p["id"] if p and (mahsulot_id or kalit != "kitob") else None, kalit, fan, soni, v["id"] if v else None, v["narx"] if v else None, (aksiya_id or None) if aksiya_id is not None else (ak["id"] if ak else None), manba))
    return True


_DALIL = os.path.join(os.path.dirname(__file__), "narx_dalil.json")


def dalillarni_kirit(m: Moliya) -> dict:
    """Mahsuloti yozilmagan eski sotuvlarni topilgan dalil (chek, bot to‘lovi, e’lon) bilan bog‘laydi. Dalili yetmagani savol bo‘lib qoladi. Qayta ishga tushsa, takror yozmaydi."""
    try:
        with open(_DALIL, encoding="utf-8") as f:
            L = json.load(f)
    except FileNotFoundError:
        return {"boglandi": 0, "savol": 0}
    n = {"boglandi": 0, "savol": 0, "topilmadi": 0}
    with m.tx():
        for x in L:
            asos = """SELECT r.entry_id, COALESCE(r.subject_id,f.subject_id) fan FROM revenue_records r JOIN journal_entries e ON e.id=r.entry_id LEFT JOIN fin_revenue_subjects f ON f.entry_id=r.entry_id
                WHERE e.status='posted' AND e.reversed_by_id IS NULL AND """
            r = m.con.execute(asos + "(r.source_key=? OR r.source_key GLOB ? || ':tiklandi*')", (x["kalit_manba"],) * 2).fetchone()
            if not r and x.get("kun"):                             # import yozuvining raqami bazaga qarab o‘zgaradi: sana va summa bo‘yicha, faqat bittasi mos kelsa
                q = m.con.execute(asos + "r.source_key LIKE 'tarix:%:qayta-%' AND date(r.sold_at)=? AND r.total=?", (x["kun"], x["summa"])).fetchall()
                r = q[0] if len(q) == 1 else None
            if not r:
                n["topilmadi"] += 1
                continue
            if m.con.execute("SELECT 1 FROM narx_dalil WHERE entry_id=?", (r["entry_id"],)).fetchone() or m.con.execute("SELECT 1 FROM narx_sotuv WHERE entry_id=?", (r["entry_id"],)).fetchone():
                continue
            if x.get("savol"):
                m.con.execute("INSERT INTO narx_dalil(entry_id,holat,savol,mijoz,telefon,vaqt) VALUES (?,'savol',?,?,?,?)", (r["entry_id"], x["savol"], x.get("mijoz"), x.get("tel"), _now()))
                n["savol"] += 1
                continue
            _bogla_dalil(m, r["entry_id"], r["fan"], x["mahsulot"], x["fan"], x["soni"], x["qisman"], x.get("mijoz"), x.get("tel"), x["daraja"], x["dalillar"], "boglandi", "dalil")
            n["boglandi"] += 1
        if n["boglandi"] or n["savol"]:
            m.audit("sotuvlar_dalil_bilan_boglandi", "narx_dalil", None, **n)
    return n


def _bogla_dalil(m, eid, eski_fan, kalit, fan, soni, qisman, mijoz, tel, daraja, dalillar, holat, manba):
    if eski_fan is None and fan:
        m.con.execute("INSERT OR IGNORE INTO fin_revenue_subjects(entry_id,subject_id) VALUES (?,?)", (eid, fan))
        m.con.execute("UPDATE tarix_reyestr SET holat='kiritilgan',fan_id=?,izoh=COALESCE(izoh,'Fan sotuv dalilidan aniqlandi') WHERE entry_id=? AND holat='ochiq' AND savol='fan'", (fan, eid))
    elif fan and eski_fan != fan:
        raise MoliyaError("sotuv_fani_boshqa")                      # fan moliyada boshqacha yozilgan: jimgina almashtirilmaydi
    sotuvni_bogla(m, eid, manba=manba, aniq=(kalit, fan or eski_fan, soni))
    m.con.execute("INSERT INTO narx_dalil(entry_id,holat,daraja,mijoz,telefon,qisman,dalillar,kim,vaqt) VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT(entry_id) DO UPDATE SET holat=excluded.holat,daraja=excluded.daraja,mijoz=COALESCE(excluded.mijoz,mijoz),telefon=COALESCE(excluded.telefon,telefon),qisman=excluded.qisman,dalillar=excluded.dalillar,kim=excluded.kim,vaqt=excluded.vaqt",
                  (eid, holat, daraja, mijoz, tel, int(bool(qisman)), json.dumps(dalillar, ensure_ascii=False), m.actor, _now()))


def sotuv_javob(m: Moliya, entry_id: int, mahsulot_id: int, soni: int = 1, qisman=False, mijoz=None, izoh=None) -> dict:
    """Dalili yetmagan sotuvga odamning javobi. Summa va narx o‘zgarmaydi, faqat mahsulot, fan va mijoz yoziladi."""
    r = m.con.execute("""SELECT r.entry_id, COALESCE(r.subject_id,f.subject_id) fan FROM revenue_records r JOIN journal_entries e ON e.id=r.entry_id LEFT JOIN fin_revenue_subjects f ON f.entry_id=r.entry_id
        WHERE r.entry_id=? AND e.status='posted' AND e.reversed_by_id IS NULL AND NOT EXISTS(SELECT 1 FROM narx_sotuv z WHERE z.entry_id=r.entry_id)""", (entry_id,)).fetchone()
    p = m.con.execute("SELECT * FROM narx_mahsulot WHERE id=?", (mahsulot_id,)).fetchone()
    if not r or not p:
        raise MoliyaError("yozuv_topilmadi")
    if not 1 <= soni <= 50:
        raise MoliyaError("sana_yoki_summa_notogri")
    x = m.con.execute("SELECT total,sold_at FROM revenue_records WHERE entry_id=?", (entry_id,)).fetchone()
    v = versiya(m, p["id"], x["sold_at"][:10])
    if v:                                                          # 120 000 to‘lovga 50 ta to‘plam yoki sababsiz kam summa: avval so‘raladi
        k, a = v["narx"] * soni, samarali(m, p, x["sold_at"][:10] + " 12:00")[0] * soni
        teng = any(n * 97 // 100 <= x["total"] <= n * 103 // 100 for n in (k, a))
        if x["total"] > k * 3 // 2 or x["total"] * 10 < k or not teng and not qisman and not (izoh or "").strip():
            raise MoliyaError("javob_mos_emas")
    _bogla_dalil(m, entry_id, r["fan"], p["kalit"], p["fan_id"], soni, qisman, (mijoz or "").strip()[:120] or None, None, "A", [{"tur": "Javob", "matn": (izoh or "Panelda belgilandi").strip()[:300]}], "javob", "javob")
    m.audit("sotuv_mahsuloti_belgilandi", "revenue_records", entry_id, mahsulot=p["kod"], soni=soni)
    return {"entry_id": entry_id}


def zanjir(m: Moliya, d0="2000-01-01", d1="2999-12-31", faqat=None, offset=0, limit=50) -> dict:
    """Har bir sotuv: mijoz → mahsulot → sotuv paytidagi narx → to‘lov → kassa → fan → hisobot. Qaysi bo‘g‘in yetishmasa, ko‘rinib turadi."""
    fan = _fanlar(m)
    nom = {r["id"]: r["nomi"] for r in m.con.execute("SELECT id,nomi FROM narx_mahsulot")}
    rows, yoq = [], {}
    for r in m.con.execute("""SELECT r.entry_id, r.sold_at, r.total, r.customer_name, r.phone, r.receipt_file, r.note, r.product_name, r.source_key, k.name kassa, COALESCE(r.subject_id,f.subject_id) fan_id, e.entry_date, e.source,
            z.kalit, z.mahsulot_id, z.soni, z.katalog_narx, z.manba bog, z.kalit IS NOT NULL bogli, a.nomi aksiya, d.holat dh, d.daraja, d.mijoz dm, d.telefon dt, d.qisman, d.dalillar, d.savol,
            (SELECT COALESCE(SUM(l.credit-l.debit),0) FROM journal_lines l JOIN accounts x ON x.id=l.account_id WHERE l.entry_id=e.id AND x.code IN ('4000','2100')) jurnal
            FROM revenue_records r JOIN journal_entries e ON e.id=r.entry_id LEFT JOIN cash_accounts k ON k.id=r.cash_account_id LEFT JOIN fin_revenue_subjects f ON f.entry_id=r.entry_id
            LEFT JOIN narx_sotuv z ON z.entry_id=r.entry_id LEFT JOIN narx_aksiya a ON a.id=z.aksiya_id LEFT JOIN narx_dalil d ON d.entry_id=r.entry_id
            WHERE e.status='posted' AND e.reversed_by_id IS NULL AND e.entry_date BETWEEN ? AND ? ORDER BY e.entry_date DESC, r.entry_id DESC""", (d0, d1)):
        b = {"mijoz": bool(r["customer_name"] or r["dm"]), "mahsulot": bool(r["bogli"]), "narx": r["katalog_narx"] is not None, "tolov": r["total"] > 0, "kassa": bool(r["kassa"]), "fan": r["fan_id"] is not None, "hisobot": r["jurnal"] == r["total"]}
        for k, v in b.items():
            yoq[k] = yoq.get(k, 0) + (not v)
        if faqat == "savol" and r["bogli"] or faqat == "toliq" and not all(b.values()) or faqat == "uzuq" and all(b.values()):
            continue
        rows.append({"entry_id": r["entry_id"], "sana": r["entry_date"], "mijoz": r["customer_name"] or r["dm"], "telefon": r["phone"] or r["dt"], "mahsulot": nom.get(r["mahsulot_id"]) or GURUH.get(r["kalit"]), "soni": r["soni"], "katalog": r["katalog_narx"], "tolov": r["total"],
                     "kassa": r["kassa"], "fan": fan.get(r["fan_id"]), "fan_id": r["fan_id"], "aksiya": r["aksiya"], "daraja": r["daraja"] or ("A" if r["bogli"] else None), "qisman": bool(r["qisman"]) or "Bo‘lib to‘lash: hisobdagi" in (r["note"] or ""), "dalillar": json.loads(r["dalillar"] or "[]"), "savol": r["savol"] if not r["bogli"] else None, "bogin": b, "toliq": all(b.values())})
    return {"jami": len(rows), "qatorlar": rows[offset:offset + limit], "yetishmaydi": yoq}


def sotuvlarni_bogla(m: Moliya) -> int:
    n = 0
    with m.tx():
        for r in m.con.execute("SELECT entry_id FROM revenue_records WHERE entry_id NOT IN (SELECT entry_id FROM narx_sotuv)").fetchall():
            n += sotuvni_bogla(m, r["entry_id"], manba="tarix")
    return n


def sotuv_hisoboti(m: Moliya, d0="2000-01-01", d1="2999-12-31") -> dict:
    """Katalog narxi va haqiqiy tushum. Qaytarilgan pul qaytarilgan oyida ayriladi, jami jurnaldagi sotuv tushumiga teng."""
    fan, nomi = _fanlar(m), {r["kalit"]: GURUH.get(r["kalit"], TURLAR[r["tur"]]) for r in m.con.execute("SELECT kalit,tur FROM narx_mahsulot")}
    g, jami = {}, {"soni": 0, "jami": 0, "qaytarilgan": 0, "nomalum_soni": 0, "nomalum_jami": 0}
    S = """SELECT {summa} total, {soni} n, z.* FROM revenue_records r JOIN journal_entries e ON e.id={bog} LEFT JOIN narx_sotuv z ON z.entry_id=r.entry_id
           WHERE e.status='posted' AND e.reversed_by_id IS NULL AND e.reverses_id IS NULL AND e.entry_date BETWEEN ? AND ? {shart}"""
    sotuv = [dict(r) for r in m.con.execute(S.format(summa="r.total", soni="1", bog="r.entry_id", shart=""), (d0, d1))]
    qaytim = [dict(r) for r in m.con.execute(S.format(summa="-(SELECT SUM(debit) FROM journal_lines WHERE entry_id=e.id)", soni="0", bog="e.id AND CAST(e.source_ref AS INTEGER)=r.entry_id", shart="AND e.kind='qaytarish'"), (d0, d1))]
    for r in sotuv + qaytim:
        jami["soni"] += r["n"]
        jami["jami"] += r["total"]
        jami["qaytarilgan"] -= min(0, r["total"])
        if not r["kalit"]:
            jami["nomalum_soni"] += r["n"]
            jami["nomalum_jami"] += r["total"]
            continue
        x = g.setdefault((r["kalit"], r["fan_id"]), {"kalit": r["kalit"], "fan_id": r["fan_id"], "fan": fan.get(r["fan_id"]) or "Barcha fanlar", "nomi": nomi.get(r["kalit"], r["kalit"]), "soni": 0, "dona": 0, "jami": 0, "katalog": 0, "katalogli": 0, "sotuv": 0})
        x["soni"] += r["n"]
        x["dona"] += (1 if r["soni"] is None else r["soni"]) * r["n"]
        x["jami"] += r["total"]
        x["sotuv"] += r["total"] * r["n"]
        if r["katalog_narx"] and r["n"]:
            x["katalog"] += r["katalog_narx"] * r["soni"]
            x["katalogli"] += r["total"]
    for x in g.values():
        x["ortacha"] = x["sotuv"] // x["dona"] if x["dona"] else None
        x["chegirma"] = x["katalog"] - x["katalogli"] if x["katalog"] else None
    return {"guruhlar": sorted(g.values(), key=lambda x: -x["jami"]), **jami}
