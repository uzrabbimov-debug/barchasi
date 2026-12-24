"""Tarixiy reyestr: har bir pul harakati, uning dalillari, ishonch darajasi va noaniq savollar.

Reyestr hisob-kitob yadrosi emas: pul faqat jurnalda (journal_entries) turadi, reyestr unga dalil bog‘laydi.
Daraja: A — bank va chek mos; B — bitta ishonchli manba; C — maqsadi yoki shaxsi noaniq; D — ma’lumotlar zid; E — ehtimoliy takror.
"""
from __future__ import annotations

import json

from .core import Moliya, MoliyaError, _now


# Savol turlari va tugmalar: kod → (matn, qanday ishlaydi)
JAVOBLAR = {
    "hamkorga": [["oylik", "Oylik"], ["xizmat", "Xizmat haqi"], ["avans", "Avans"], ["qarz", "Qarz"], ["foyda", "Foydadan avans"],
                 ["qoplash", "Xarajatini qoplash"]],
    "chiqim": [["xarajat", "Biznes xarajati"], ["hamkorga", "Hamkor yoki ustozga berildi"], ["shaxsiy", "Shaxsiy, UZZEHNga tegishli emas"]],
    "tushum": [["oz_puli", "Karta egasining o‘z puli"], ["uzzehn", "UZZEHN kartasidan o‘tgan"], ["shaxsiy", "UZZEHNga tegishli emas"]],
    "takror": [["takror", "Ha, bu o‘sha pul (takror)"], ["alohida", "Yo‘q, bu alohida pul"]],
    "fan": [["fan", "Fanni belgilash"]],
    "avansmi": [["foyda", "Ha, foydadan avans"], ["oylik", "Yo‘q, oylik"], ["xizmat", "Yo‘q, xizmat haqi"], ["qoplash", "Yo‘q, xarajatini qoplash"]],
    "oylikmi": [["oylik", "Oylik, xarajatda qolsin"], ["foyda", "Foyda ulushidan avans"]],
    "reklama": [["fan", "Fanni belgilash"], ["umumiy", "Hamma fanlar uchun umumiy"]],
    "tekshiruv": [["oz_karta", "…6367 kartamga o‘tkazganman"], ["ozim", "O‘zimga ishlatganman (Sohib)"], ["xarajat", "Biznes xarajati"], ["foyda", "Hamkor yoki ustozga, foydadan avans"]],
    "sotuv": [["sotuv", "Ha, pul olingan"], ["shaxsiy", "Pul olinmagan, sotuv emas"]],
}


def yoz(m: Moliya, kalit: str, **f):
    """Bir operatsiya — bitta qator. Qayta chaqirilsa yangilanadi, ikkinchi qator ochilmaydi."""
    for k in ("dalillar", "bank_ids"):
        if isinstance(f.get(k), (list, dict)):
            f[k] = json.dumps(f[k], ensure_ascii=False)
    ust = ["kalit", *f]
    m.con.execute(f"INSERT INTO tarix_reyestr({','.join(ust)}) VALUES ({','.join('?' * len(ust))}) "
                  f"ON CONFLICT(kalit) DO UPDATE SET {','.join(f'{k}=excluded.{k}' for k in f)} WHERE tarix_reyestr.holat!='javob_berildi'",
                  [kalit, *f.values()])


def _nomlar(m):
    return ({r["id"]: r["name"] for r in m.con.execute("SELECT id,name FROM cash_accounts")},
            {r["id"]: r["name"] for r in m.con.execute("SELECT id,name FROM subjects")})


def _chek_bor(m, cid):
    """Chek rasmi haqiqatan saqlangan bo‘lsagina «Ko‘rish» tugmasi chiqadi."""
    return cid if cid and m.con.execute("SELECT 1 FROM receipts WHERE id=? AND file_id IS NOT NULL AND file_id!=''", (cid,)).fetchone() else None


def qator(m, r, kassa, fan):
    d = dict(r)
    d["chek_id"] = _chek_bor(m, d["chek_id"])
    d["dalillar"] = json.loads(d["dalillar"] or "[]")
    d["bank"] = [dict(b) for i in json.loads(d.pop("bank_ids") or "[]") for b in m.con.execute(
        "SELECT id,bank,txn_date,amount,counterparty,description FROM bank_transactions WHERE id=?", (i,))]
    d["kassadan_nomi"], d["kassaga_nomi"], d["fan"] = kassa.get(d["kassadan"]), kassa.get(d["kassaga"]), fan.get(d["fan_id"])
    d["javoblar"] = JAVOBLAR.get(d["savol"], [])
    return d


def savollar(m: Moliya) -> list[dict]:
    """«Aniqlashtirish kerak»: bir xil turdagilar bitta guruhda, katta summalisi yuqorida."""
    kassa, fan = _nomlar(m)
    guruh = {}
    for r in m.con.execute("SELECT * FROM tarix_reyestr WHERE holat='ochiq' ORDER BY sana DESC, id"):
        d = qator(m, r, kassa, fan)
        g = guruh.setdefault(d["guruh"] or d["kalit"], {"guruh": d["guruh"] or d["kalit"], "sabab": d["sabab"], "savol": d["savol"], "javoblar": d["javoblar"],
                                                       "nomi": d["guruh"] or f"{d['kimga'] or d['maqsad']}", "jami": 0, "qatorlar": []})
        g["jami"] += d["summa"]
        g["qatorlar"].append(d)
    # Avval odamlarga berilgan pul va sotuvlar: ular ulush va qarzga ta’sir qiladi; mayda va karta egasiga oid savollar oxirida
    tartib = {"hamkorga": 0, "takror": 0, "sotuv": 1, "fan": 2, "chiqim": 3, "tushum": 4}
    return sorted(guruh.values(), key=lambda g: (3.5 if str(g["guruh"]).startswith(("Uzum", "TBC")) and g["savol"] == "chiqim" else tartib.get(g["savol"], 3), -g["jami"]))


def reyestr(m: Moliya, q="", daraja=None, holat=None, offset=0, limit=50, shaxsiy=True) -> dict:
    kassa, fan = _nomlar(m)
    shart, args = ["1=1" if shaxsiy else "holat<>'biznesga_oid_emas'"], []
    if daraja:
        shart.append("daraja=?"); args.append(daraja)
    if holat:
        shart.append("holat=?"); args.append(holat)
    rows = m.con.execute(f"SELECT * FROM tarix_reyestr WHERE {' AND '.join(shart)} ORDER BY sana DESC, id DESC", args).fetchall()
    if q:
        s = q.casefold().strip()
        rows = [r for r in rows if s in " ".join(str(r[k] or "") for k in ("kimdan", "kimga", "maqsad", "izoh", "sana", "kategoriya")).casefold() + " " + ".".join(reversed((r["sana"] or "").split("-")))
                or (s.replace(" ", "").isdigit() and s.replace(" ", "") in str(r["summa"] // 100))]
    return {"jami": len(rows), "summa": sum(r["summa"] for r in rows), "qatorlar": [qator(m, r, kassa, fan) for r in rows[offset:offset + limit]],
            "darajalar": {r[0]: [r[1], r[2]] for r in m.con.execute("SELECT daraja,COUNT(*),SUM(summa) FROM tarix_reyestr GROUP BY daraja")},
            "holatlar": {r[0]: r[1] for r in m.con.execute("SELECT holat,COUNT(*) FROM tarix_reyestr GROUP BY holat")}}


def _hamkor_kassasi(m, pid):
    r = m.con.execute("SELECT id FROM cash_accounts WHERE partner_id=? AND kind='hamkor'", (pid,)).fetchone()
    return r["id"] if r else m.add_cash_account(f"{m.partner(pid)['name']} kassasi", "hamkor", "Unga berilgan pul")


def javob_ber(m: Moliya, rid: int, javob: str, kassa_id=None, hamkor_id=None, kategoriya=None, fan_id=None, izoh=None) -> dict:
    """Bitta savolga javob: tegishli yozuv jurnalga tushadi va barcha jadvallar o‘zi yangilanadi."""
    from . import integrations as I
    r = m.con.execute("SELECT * FROM tarix_reyestr WHERE id=? AND holat='ochiq'", (rid,)).fetchone()
    if not r:
        raise MoliyaError("yozuv_topilmadi")
    if javob not in {k for k, _ in JAVOBLAR.get(r["savol"], [])}:
        raise MoliyaError("javob_notogri")
    bank = [b for b in json.loads(r["bank_ids"] or "[]")
            if m.con.execute("SELECT 1 FROM bank_transactions WHERE id=? AND entry_id IS NULL AND status IN ('kutilmoqda','moslandi')", (b,)).fetchone()]
    kassa = r["kassadan"] or kassa_id            # kassasi ma’lum qatorga guruh uchun tanlangan kassa ta’sir qilmaydi
    pid = hamkor_id or r["hamkor_id"]
    sana = m._open_date(r["sana"])
    # Bekor qilingan javobdan keyin qayta javob berish mumkin bo‘lsin: kalit har safar yangi
    idem = f"javob:{r['kalit']}:{m.con.execute('SELECT COALESCE(MAX(id),0) FROM journal_entries').fetchone()[0]}"
    eid, holat, ochildi = r["entry_id"], "javob_berildi", []
    if kategoriya and not m.con.execute("SELECT 1 FROM expense_categories WHERE id=?", (kategoriya,)).fetchone():
        raise MoliyaError("kategoriya_id_kerak")

    def kerak(x, nom):
        if not x:
            raise MoliyaError(nom)
        return x

    def xarajat(kat, k):
        e = m.record_expense(spent_at=sana, amount=r["summa"], title=r["maqsad"] or kat, category=kat, cash_account_id=k, subject_id=fan_id or r["fan_id"],
                             to_whom=m.partner(pid)["name"] if pid else r["kimga"], note=izoh or r["izoh"], idem=idem, source="qolda",
                             bank_txn_id=bank[0] if bank else None)
        if bank:
            m.con.execute("UPDATE bank_transactions SET status='kiritildi', entry_id=? WHERE id=?", (e, bank[0]))
        return e

    def avans(hk):
        lid = m.loan(direction="berilgan", partner_id=pid, amount=r["summa"], cash_account_id=hk, date=sana, purpose=r["maqsad"], kind="avans", foyda=True)
        return m.con.execute("SELECT entry_id FROM loans WHERE id=?", (lid,)).fetchone()[0]

    if r["savol"] == "takror":
        if javob == "takror":
            holat = "takror"
        else:                       # alohida pul ekan: hamkorga berilgan pul sifatida yoziladi
            eid = m.transfer(from_cash=kerak(kassa, "kassa_id_kerak"), to_cash=_hamkor_kassasi(m, kerak(pid, "hamkor_id_kerak")), amount=r["summa"],
                             date=sana, memo=r["maqsad"], idem=idem)
    elif r["savol"] == "reklama" and javob == "umumiy":
        m.con.execute("INSERT INTO fin_xarajat_ulush(entry_id,subject_id,amount) VALUES (?,NULL,?)", (r["entry_id"], r["summa"]))
    elif r["savol"] == "oylikmi" and javob == "oylik" or r["savol"] == "avansmi" and javob == "foyda":
        pass                                         # yozuv to‘g‘ri ekan: faqat tasdiqlandi
    elif r["savol"] in ("oylikmi", "avansmi"):       # tasnif boshqacha ekan: pul o‘sha odamda, faqat turi almashadi
        kerak(pid, "hamkor_id_kerak")
        m.reverse(joriy(m, r["entry_id"]), reason="Tahrir")
        if javob == "foyda":
            eid = avans(_hamkor_kassasi(m, pid))
        elif javob == "qoplash":
            eid = None
        else:
            eid = xarajat("Oylik" if javob == "oylik" else "Xizmat haqi", _hamkor_kassasi(m, pid))
    elif r["savol"] == "tekshiruv" and javob in ("oz_karta", "ozim"):
        uz = m.con.execute("SELECT id FROM cash_accounts WHERE name LIKE '%6367%'").fetchone()
        eid = m.transfer(from_cash=kassa, to_cash=uz["id"] if javob == "oz_karta" else _hamkor_kassasi(m, m.con.execute("SELECT id FROM partners WHERE name='Sohib'").fetchone()["id"]),
                         amount=r["summa"], date=sana, memo="TBC → …6367" if javob == "oz_karta" else "Sohib: o‘ziga ishlatgan", idem=idem)
    elif r["savol"] in ("fan", "reklama"):
        m.con.execute("INSERT INTO fin_revenue_subjects(entry_id,subject_id) VALUES (?,?) ON CONFLICT(entry_id) DO UPDATE SET subject_id=excluded.subject_id",
                      (r["entry_id"], kerak(fan_id, "fan_id_kerak")))
    elif javob == "sotuv":
        eid = m.record_sale(sold_at=sana, cash_account_id=kerak(kassa_id, "kassa_id_kerak"), unit_price=r["summa"], subject_id=fan_id or r["fan_id"],
                            product_type="boshqa", product_name=r["mahsulot"], customer_name=r["kimdan"], note=izoh or r["excel"], source_key=idem)
    elif r["savol"] == "tushum":
        for b in bank:
            if javob == "uzzehn":
                eid = I.approve_bank_txn(m, b, "otkazma", to_cash=kerak(kassa_id, "kassa_id_kerak"))
            else:
                I.approve_bank_txn(m, b, "etiborsiz")
        holat = "javob_berildi" if javob == "uzzehn" else "biznesga_oid_emas"
    elif javob == "shaxsiy":
        for b in bank:
            I.approve_bank_txn(m, b, "etiborsiz")
        holat = "biznesga_oid_emas"
    elif javob == "xarajat":
        eid = xarajat(int(kerak(kategoriya, "kategoriya_id_kerak")), kerak(kassa, "kassa_id_kerak"))
    else:
        kerak(pid, "hamkor_id_kerak")
        hk = _hamkor_kassasi(m, pid)
        if not r["entry_id"] or r["savol"] == "tekshiruv":       # pul hali yozilmagan: avval unga berilgani yoziladi
            if bank:
                eid = I.approve_bank_txn(m, bank[0], "otkazma", to_cash=hk)
            else:
                eid = m.transfer(from_cash=kerak(kassa, "kassa_id_kerak"), to_cash=hk, amount=r["summa"], date=sana,
                                 memo=f"{m.partner(pid)['name']}: {r['maqsad'] or 'berildi'}", idem=idem + ":pul")
            ochildi.append(eid)
        if javob in ("oylik", "xizmat"):
            idem += ":haq"
            bank = []
            eid = xarajat("Oylik" if javob == "oylik" else "Xizmat haqi", hk)
        elif javob in ("avans", "qarz"):
            lid = m.loan(direction="berilgan", partner_id=pid, amount=r["summa"], cash_account_id=hk, date=sana, purpose=r["maqsad"], kind=javob)
            eid = m.con.execute("SELECT entry_id FROM loans WHERE id=?", (lid,)).fetchone()[0]
        elif javob == "foyda":
            eid = avans(hk)
        # «qoplash», «hamkorga»: pul hamkor hisobida qoladi va uning saldosini kamaytiradi
    if r["savol"] not in ("fan", "reklama") and eid and eid != r["entry_id"] and eid not in ochildi:
        ochildi.append(eid)
    m.con.execute("UPDATE tarix_reyestr SET holat=?, javob=?, javob_bergan=?, javob_vaqti=?, entry_id=?, javob_yozuvlari=?, asl=?, hamkor_id=COALESCE(?,hamkor_id), "
                  "fan_id=COALESCE(?,fan_id), izoh=COALESCE(?,izoh) WHERE id=?", (holat, javob, m.actor, _now(), eid, json.dumps(ochildi), json.dumps({k: r[k] for k in ("entry_id", "hamkor_id", "fan_id", "izoh")}, ensure_ascii=False), pid, fan_id, izoh, rid))
    m.audit("savolga_javob", "tarix_reyestr", rid, javob=javob, entry_id=eid)
    return {"id": rid, "entry_id": eid}


def joriy(m: Moliya, eid: int):
    """Tahrirlangan yozuvning hozirgi nusxasi; butunlay bekor qilingan bo‘lsa — None."""
    while eid:
        r = m.con.execute("SELECT reversed_by_id FROM journal_entries WHERE id=?", (eid,)).fetchone()
        if not r or not r[0]:
            return eid if r else None
        x = m.con.execute("SELECT details FROM audit_log WHERE action='yozuv_tahrirlandi' AND entity='journal_entries' AND entity_id=? ORDER BY id DESC", (eid,)).fetchone()
        eid = json.loads(x["details"])["replacement"] if x else None
    return None


def ulush_yoz(m: Moliya, eid: int, jami: int, vazn: list):
    """Summani fanlarga vazniga qarab bo‘ladi; tiyinlar yo‘qolmaydi (qoldiq eng kattasiga)."""
    w = sum(v for _, v in vazn)
    q = [[f, int(jami * v / w)] for f, v in sorted(vazn, key=lambda x: -x[1])]
    q[0][1] += jami - sum(s for _, s in q)
    m.con.executemany("INSERT INTO fin_xarajat_ulush(entry_id,subject_id,amount) VALUES (?,?,?)", [(eid, f, s) for f, s in q if s > 0])


def almashdi(m: Moliya, eski: int, yangi: int):
    """Yozuv tahrirlandi: reyestr yangi nusxaga ko‘chadi."""
    m.con.execute("UPDATE tarix_reyestr SET entry_id=? WHERE entry_id=?", (yangi, eski))
    s = m.con.execute("""SELECT COALESCE((SELECT amount FROM expense_records WHERE entry_id=:e),(SELECT total FROM revenue_records WHERE entry_id=:e),(SELECT principal FROM loans WHERE entry_id=:e),
        (SELECT SUM(debit) FROM journal_lines WHERE entry_id=:e))""", {"e": yangi}).fetchone()[0]
    m.con.execute("UPDATE tarix_reyestr SET summa=? WHERE entry_id=? AND holat IN ('ochiq','kiritilgan')", (s, yangi))        # keyingi javob yangi summa bilan yoziladi
    m.con.execute("INSERT OR IGNORE INTO fin_revenue_subjects(entry_id,subject_id) SELECT ?,subject_id FROM fin_revenue_subjects WHERE entry_id=?", (yangi, eski))
    if not m.con.execute("SELECT 1 FROM fin_xarajat_ulush WHERE entry_id=?", (yangi,)).fetchone():       # fan ulushlari yangi summaga mos ko‘chadi
        q = m.con.execute("SELECT subject_id,amount FROM fin_xarajat_ulush WHERE entry_id=? ORDER BY id", (eski,)).fetchall()
        x = m.con.execute("SELECT amount+bank_fee a, subject_id FROM expense_records WHERE entry_id=?", (yangi,)).fetchone()
        if q and x and not x["subject_id"]:
            ulush_yoz(m, yangi, x["a"], [(r["subject_id"], r["amount"]) for r in q])
    m.con.execute("INSERT OR IGNORE INTO reklama_dalil SELECT ?,akkaunt,sana,usd,ref,kampaniya FROM reklama_dalil WHERE entry_id=?", (yangi, eski))
    for r in m.con.execute("SELECT id,javob_yozuvlari y,asl FROM tarix_reyestr WHERE javob_yozuvlari IS NOT NULL").fetchall():
        y, asl = json.loads(r["y"]), json.loads(r["asl"])
        if eski in y or asl.get("entry_id") == eski:
            asl["entry_id"] = yangi if asl.get("entry_id") == eski else asl.get("entry_id")
            m.con.execute("UPDATE tarix_reyestr SET javob_yozuvlari=?,asl=? WHERE id=?", (json.dumps([yangi if e == eski else e for e in y]), json.dumps(asl, ensure_ascii=False), r["id"]))


def _ochish(m, r):
    """Javob ochgan barcha yozuvlarni teskari qiladi va savolni javobdan oldingi holatiga qaytaradi."""
    asl = json.loads(r["asl"])
    m.con.execute("UPDATE tarix_reyestr SET holat='ochiq',javob=NULL,javob_yozuvlari=NULL,asl=NULL,entry_id=?,hamkor_id=?,fan_id=?,izoh=? WHERE id=?",
                  (asl["entry_id"], asl["hamkor_id"], asl["fan_id"], asl["izoh"], r["id"]))
    for e in reversed(json.loads(r["javob_yozuvlari"] or "[]")):
        e = joriy(m, e)
        if e:
            m.reverse(e, reason="Javob qaytarildi")
    if r["savol"] in ("fan", "reklama"):
        m.con.execute(f"DELETE FROM {'fin_revenue_subjects' if r['javob'] == 'fan' else 'fin_xarajat_ulush'} WHERE entry_id=?", (r["entry_id"],))
    if r["savol"] in ("oylikmi", "avansmi") and asl["entry_id"] and not joriy(m, asl["entry_id"]):
        _tiklash(m, asl["entry_id"])
    for b in json.loads(r["bank_ids"] or "[]"):
        m.con.execute("UPDATE bank_transactions SET status='kutilmoqda' WHERE id=? AND status='etiborsiz'", (b,))
    m.audit("javob_qaytarildi", "tarix_reyestr", r["id"], javob=r["javob"])


def _tiklash(m, eid):
    """Teskari qilingan xarajat yoki avansni o‘z holicha qayta yozadi."""
    a = m.con.execute("SELECT * FROM loans WHERE entry_id=?", (eid,)).fetchone()
    if a:
        k = m.con.execute("SELECT cash_account_id FROM journal_lines WHERE entry_id=? AND cash_account_id IS NOT NULL", (eid,)).fetchone()[0]
        lid = m.loan(direction=a["direction"], partner_id=a["partner_id"], amount=a["principal"], cash_account_id=k, date=m._open_date(a["issued_at"][:10]), purpose=a["purpose"], kind=a["kind"],
                     note=a["note"], receipt_file=a["receipt_file"], foyda=bool(a["foyda"]))
        m.con.execute("UPDATE loans SET pul_entry_id=? WHERE id=?", (a["pul_entry_id"], lid))
        n = m.con.execute("SELECT entry_id FROM loans WHERE id=?", (lid,)).fetchone()[0]
        m.audit("yozuv_tahrirlandi", "journal_entries", eid, replacement=n)
        almashdi(m, eid, n)
        return n
    return xarajat_nusxa(m, None, asl=eid)


def javob_qaytar(m: Moliya, rid: int) -> dict:
    """Adashib berilgan javobni bekor qiladi."""
    r = m.con.execute("SELECT * FROM tarix_reyestr WHERE id=? AND javob IS NOT NULL", (rid,)).fetchone()
    if not r:
        raise MoliyaError("yozuv_topilmadi")
    _ochish(m, r)
    return {"ok": True}


def bekor_boldi(m: Moliya, eid: int):
    """Yozuv jadvaldan bekor qilindi: unga bog‘langan savol qayta ochiladi, reyestrda osilib qolgan havola qolmaydi."""
    m.con.execute("UPDATE tarix_reyestr SET entry_id=NULL, holat='biznesga_oid_emas', savol=NULL, izoh=COALESCE(izoh||'. ','')||'Yozuv bekor qilingan' "
                  "WHERE entry_id=? AND holat='ochiq' AND savol IN ('avansmi','oylikmi','reklama','fan')", (eid,))
    for r in m.con.execute("SELECT * FROM tarix_reyestr WHERE javob_yozuvlari IS NOT NULL").fetchall():
        if eid in {joriy(m, e) or e for e in json.loads(r["javob_yozuvlari"])} | set(json.loads(r["javob_yozuvlari"])):
            _ochish(m, r)
    m.con.execute("UPDATE tarix_reyestr SET entry_id=NULL WHERE entry_id=? AND holat='ochiq'", (eid,))
    m.con.execute("UPDATE tarix_reyestr SET entry_id=NULL, holat='ochiq', savol='chiqim', guruh='Bekor qilingan bank yozuvlari', sabab='Yozuv bekor qilindi, bank qatori yana tasnif kutmoqda.' "
                  "WHERE entry_id=? AND holat='kiritilgan' AND tur='chiqim' AND COALESCE(bank_ids,'[]')!='[]'", (eid,))
    m.con.execute("UPDATE tarix_reyestr SET entry_id=NULL, holat='ochiq', savol='tushum', guruh='Bekor qilingan bank tushumlari', sabab='Yozuv bekor qilindi, bank qatori yana tasnif kutmoqda.' "
                  "WHERE entry_id=? AND holat='kiritilgan' AND tur='kirim' AND COALESCE(bank_ids,'[]')!='[]'", (eid,))
    m.con.execute("UPDATE tarix_reyestr SET entry_id=NULL, holat='ochiq', savol='chiqim', guruh='Bekor qilingan o‘tkazmalar', sabab='O‘tkazma bekor qilindi, bank qatori yana tasnif kutmoqda.' "
                  "WHERE entry_id=? AND holat='kiritilgan' AND tur='otkazma' AND COALESCE(bank_ids,'[]')!='[]'", (eid,))
    m.con.execute("UPDATE tarix_reyestr SET entry_id=NULL, holat='biznesga_oid_emas', izoh=COALESCE(izoh||'. ','')||'Yozuv bekor qilingan' WHERE entry_id=? AND holat='kiritilgan'", (eid,))


def oxshash(m: Moliya, rid: int, javob: str) -> list[str]:
    """Javobdan oldin: shu pul boshqa yozuvda bormi (summa ±2 %, sana ±3 kun)?"""
    r = m.con.execute("SELECT * FROM tarix_reyestr WHERE id=?", (rid,)).fetchone()
    if not r or javob not in ("xarajat", "sotuv") or json.loads(r["bank_ids"] or "[]"):
        return []                                        # bank qatori bor bo‘lsa, takrorni bankning o‘zi to‘sadi
    jad, ust, nom = ("revenue_records", "total", "customer_name") if javob == "sotuv" else ("expense_records", "amount", "title")
    return [f"{x['entry_date']} · {x[ust] // 100} so‘m · {x[nom] or 'nomsiz'}" for x in m.con.execute(
        f"""SELECT x.*, e.entry_date FROM {jad} x JOIN journal_entries e ON e.id=x.entry_id WHERE e.status='posted' AND e.reversed_by_id IS NULL
            AND ABS(x.{ust}-?)<=?*0.02 AND ABS(julianday(e.entry_date)-julianday(?))<=3 LIMIT 3""", (r["summa"], r["summa"], r["sana"]))]


def kartochka(m: Moliya, pid: int) -> dict:
    """Hamkor profili: har bir ko‘rsatkich tarkibidagi yozuvlar bilan. Turlari bitta saldoga qo‘shib yuborilmaydi."""
    from .jadvallar import _qarz_harakatlari, hamkor_hisobi
    p = m.partner(pid)
    acc = [p["account_id"]] + [k["account_id"] for k in m.con.execute("SELECT account_id FROM cash_accounts WHERE partner_id=?", (pid,))]
    b = {k: [] for k in ("olgan", "mikroqarz", "bergan", "xarajat", "oylik", "xizmat", "qarz", "qaytim", "investitsiya", "avans", "hisoblangan", "tolangan")}
    rey = {r["entry_id"]: r for r in m.con.execute("SELECT entry_id,daraja,dalillar,chek_id FROM tarix_reyestr WHERE entry_id IS NOT NULL")}

    def op(e, summa, maqsad, sana):
        x = rey.get(e)
        return {"entry_id": e, "sana": sana, "summa": summa, "maqsad": maqsad, "daraja": x["daraja"] if x else None,
                "dalillar": json.loads(x["dalillar"] or "[]") if x else [], "chek": _chek_bor(m, x["chek_id"]) if x else None}
    from .jadvallar import _maqsad
    for i, a in enumerate(["x"]):            # hamkorning barcha hisoblari birga: o‘z kassasidan qarzga o‘tish ikki marta ko‘rinmasin
        for r in m.con.execute(f"""SELECT e.id,e.kind,e.entry_date,e.memo,SUM(l.debit) d,SUM(l.credit) c FROM journal_lines l JOIN journal_entries e
                ON e.id=l.entry_id WHERE l.account_id IN ({','.join(map(str, acc))}) AND e.status='posted' AND e.reversed_by_id IS NULL AND e.reverses_id IS NULL
                GROUP BY e.id ORDER BY e.entry_date DESC"""):
            nom = _maqsad(r["memo"], None, "Karta to‘lovi")
            if r["kind"] == "chiqim":
                b["xarajat"].append(op(r["id"], r["c"] - r["d"], nom, r["entry_date"]))
            elif r["kind"] == "foyda_taqsimoti":
                b["hisoblangan"].append(op(r["id"], r["c"] - r["d"], nom, r["entry_date"]))
            elif r["kind"] == "foyda_tolovi" and i == 0:
                b["tolangan"].append(op(r["id"], r["d"] - r["c"], nom, r["entry_date"]))
            elif r["kind"] == "investitsiya":
                continue                             # o‘z pulidan investitsiyaga aylantirilgani «Investitsiyasi» bo‘limida
            elif r["d"] != r["c"]:
                b["mikroqarz" if r["kind"] == "qarz_olingan" and r["d"] > r["c"] else "olgan" if r["d"] > r["c"] else "bergan"].append(
                    op(r["id"], abs(r["d"] - r["c"]), nom, r["entry_date"]))
    for r in m.con.execute("""SELECT x.entry_id,x.amount,x.title,c.name kat,e.entry_date FROM expense_records x JOIN journal_entries e ON e.id=x.entry_id
            JOIN expense_categories c ON c.id=x.category_id WHERE e.status='posted' AND e.reversed_by_id IS NULL AND c.group_code='oylik' AND x.to_whom LIKE '%'||?||'%'""", (p["name"],)):
        b["oylik" if r["kat"] != "Xizmat haqi" else "xizmat"].append(op(r["entry_id"], r["amount"], r["title"], r["entry_date"]))
    for x in _qarz_harakatlari(m):
        if pid in x["_tomon"]:
            b["qaytim" if x["_tur"] == "qaytim" else "qarz"].append({**op(x["_id"] if x["_tur"] != "juftlik" else None, x["miqdor"], f"{x['kimdan']} → {x['kimga']}: {x['maqsad']}", x["sana"]), "qoldiq": x["qoldiq"], "kim": x["_kim_qarz"]})
    for r in m.con.execute("SELECT i.entry_id,i.amount-i.returned s,i.purpose,e.entry_date FROM investments i JOIN journal_entries e ON e.id=i.entry_id WHERE i.partner_id=? AND e.reversed_by_id IS NULL", (pid,)):
        b["investitsiya"].append(op(r["entry_id"], r["s"], r["purpose"], r["entry_date"]))
    for r in m.con.execute("SELECT n.id,n.entry_id,n.principal,n.purpose,n.issued_at FROM loans n JOIN journal_entries e ON e.id=n.entry_id WHERE n.partner_id=? AND n.foyda=1 AND e.status='posted' AND e.reversed_by_id IS NULL ORDER BY n.issued_at DESC", (pid,)):
        b["avans"].append({**op(r["entry_id"], r["principal"], r["purpose"], r["issued_at"][:10]), "qoldiq": m.loan_outstanding(r["id"]), "kim": "hali foydadan chegirilmagan"})
    NOM = {"avans": "Foyda ulushi hisobidan berilgan avanslar", "olgan": "Unga berilgan pul, jami (avans ham shu ichida)", "mikroqarz": "Kartasiga tushgan mikroqarz (biznesga ishlatilgan)", "bergan": "Qaytargan yoki o‘tkazib bergan puli", "xarajat": "Xarajatga yozilgani (biznes uchun to‘lagani va oyligi)", "oylik": "Oyligi (biznes xarajatida)",
           "xizmat": "Xizmat haqi (biznes xarajatida)", "qarz": "Qarz va avanslar", "qaytim": "Qarz qaytimlari", "investitsiya": "Investitsiyasi",
           "hisoblangan": "Hisoblangan foyda ulushi", "tolangan": "To‘langan foyda ulushi"}
    h = hamkor_hisobi(m, p)
    kiritgan = h["bergan"] + h["xarajat"] - h["mikroqarz"]
    inv = sum(o["summa"] for o in b["investitsiya"])
    hk = {k["id"] for k in m.con.execute("SELECT id FROM cash_accounts WHERE partner_id=? AND kind='hamkor'", (pid,))}
    haq = sum(o["summa"] for k in ("oylik", "xizmat") for o in b[k] if m.con.execute("SELECT cash_account_id FROM expense_records WHERE entry_id=?", (o["entry_id"],)).fetchone()[0] in hk)
    korsatkich = [["Bergan puli", h["bergan"], "Karta va kassasidan jamoaga"], ["Olgan puli", h["olgan_sof"], "Avans va qarzdan tashqari" + (f"; {h['mikroqarz'] // 100:,} mikroqarz ham shunda".replace(",", " ") if h["mikroqarz"] else "")], ["Investitsiyasi", inv, "Rasman investitsiya deb yozilgan"],
                  ["Biznesga to‘lagan xarajati", h["xarajat"] - haq, "O‘z kartasi yoki pulidan"], ["Oyligi va xizmat haqi", haq, "UZZEHN xarajatiga yozilgan"], ["Qarzi", h["biznes_qarz"], "UZZEHNga qaytarishi kerak"], ["Foyda avansi", h["avans"], f"Berilgan {h['avans_berilgan'] // 100:,}, chegirilgan {h['avans_chegirilgan'] // 100:,}".replace(",", " ")],
                  ["Hisoblangan foyda", h["hisoblangan"], "Tasdiqlangan oylar bo‘yicha"], ["To‘langan foyda", h["tolangan_jami"], "Pul bilan to‘langani va avansdan chegirilgani"]]
    return {"korsatkich": korsatkich, "kiritgan": kiritgan if h["mikroqarz"] or h["bergan"] else 0, "mikroqarz": h["mikroqarz"], "id": pid, "ism": p["name"], "rol": p["role"], "saldo": h["saldo"], "biznes_qarzdor": max(0, h["saldo"]), "hamkor_qarzdor": max(0, -h["saldo"]),
            "savollar": m.con.execute("SELECT COUNT(*) FROM tarix_reyestr WHERE holat='ochiq' AND hamkor_id=?", (pid,)).fetchone()[0],
            "bolimlar": [{"k": k, "t": NOM[k], "jami": sum(o["summa"] for o in v), "yozuvlar": v} for k, v in b.items() if v]}


# ───────────── import partiyasi ─────────────
def xarajat_nusxa(m, eid, asl=None, **yangi):
    """`eid` bekor qilinib, uning (yoki `asl` yozuvining) nusxasi `yangi` maydonlar bilan qayta yoziladi."""
    x = dict(m.con.execute("SELECT x.*, e.bank_txn_id, e.receipt_id, e.source, e.entry_date FROM expense_records x JOIN journal_entries e ON e.id=x.entry_id WHERE x.entry_id=?", (asl or eid,)).fetchone())
    if eid:
        m.reverse(eid, reason="Tahrir")
    eid = eid or asl
    k = dict(spent_at=x["spent_at"] if x["spent_at"][:10] == x["entry_date"] else x["entry_date"], amount=x["amount"], title=x["title"], category=x["category_id"], cash_account_id=x["cash_account_id"], paid_by_partner_id=x["paid_by_partner_id"],
             subject_id=x["subject_id"], purpose=x["purpose"], product=x["product"], from_whom=x["from_whom"], to_whom=x["to_whom"], for_whom=x["for_whom"], payment_type=x["payment_type"],
             bank_fee=x["bank_fee"] or 0, note=x["note"], receipt_file=x["receipt_file"], tg_link=x["tg_link"], bank_txn_ref=x["bank_txn_ref"], bank_txn_id=x["bank_txn_id"], receipt_id=x["receipt_id"], source=x["source"])
    n = m.record_expense(**{**k, **yangi})
    m.con.execute("UPDATE bank_transactions SET entry_id=? WHERE entry_id=?", (n, eid))
    m.con.execute("UPDATE receipts SET entry_id=? WHERE entry_id=?", (n, eid))
    m.audit("yozuv_tahrirlandi", "journal_entries", eid, replacement=n)
    almashdi(m, eid, n)
    return n


def korsatkich(m: Moliya) -> dict:
    p = m.pnl("2000-01-01", "2999-12-31", all_subjects=True)
    from .jadvallar import foyda, hamkorlar
    return {"kirim": p["revenue"], "xarajat": p["expenses"] + p["taxes"], "sof": p["net"], "kassalar": {c["name"]: c["saldo"] for c in m.cash_summary()},
            "hamkorlar": {h["hamkor"]: h["saldo"] for h in hamkorlar(m)}, "fanlar": {r["fan"]: r["sof"] for r in foyda(m, "2000-01-01", "2999-12-31")},
            "debet_kredit": list(m.trial_balance())}


class Partiya:
    """Har bir o‘zgarish jurnalga yoziladi: `qaytar` uni teskari tartibda bekor qiladi."""
    def __init__(self, m: Moliya, pid: str):
        self.m, self.id, self.amal = m, pid, []
        self.nusxa = m.con.execute("SELECT COALESCE(MAX(id),0) FROM journal_entries").fetchone()[0]
        if m.con.execute("SELECT 1 FROM tarix_partiya WHERE id=? AND qaytarildi IS NULL", (pid,)).fetchone():
            raise MoliyaError("partiya_avval_kiritilgan")
        m.con.execute("INSERT OR REPLACE INTO tarix_partiya(id,boshlandi,oldin) VALUES (?,?,?)", (pid, _now(), json.dumps(korsatkich(m), ensure_ascii=False)))

    def idem(self, kalit):
        """Qaytarilgan import qayta kiritilsa, eski kalitlar bilan to‘qnashmaydi."""
        return f"tarix:{self.nusxa}:{kalit}"

    def yozuv(self, eid):
        self.amal.append(["yozuv", eid]); return eid

    def qator(self, jadval, rid, **yangi):
        eski = self.m.con.execute(f"SELECT {','.join(yangi)} FROM {jadval} WHERE id=?", (rid,)).fetchone()
        self.amal.append(["qator", jadval, rid, dict(eski)])
        self.m.con.execute(f"UPDATE {jadval} SET {','.join(k + '=?' for k in yangi)} WHERE id=?", (*yangi.values(), rid))

    def fan(self, eid, fan_id):
        if self.m.con.execute("INSERT OR IGNORE INTO fin_revenue_subjects(entry_id,subject_id) VALUES (?,?)", (eid, fan_id)).rowcount:
            self.amal.append(["fan", eid])

    def ulush(self, eid, dalil, jami=None, vazn=None):
        """Reklama to‘lovining kvitansiyasi va (bir necha fan bo‘lsa) fanlarga bo‘linishi."""
        self.m.con.execute("INSERT OR REPLACE INTO reklama_dalil(entry_id,akkaunt,sana,usd,ref,kampaniya) VALUES (?,?,?,?,?,?)", (eid, *dalil))
        if vazn:
            ulush_yoz(self.m, eid, jami, vazn)
        self.amal.append(["ulush", eid])

    def sotuv_emas(self, eid):
        """Sotuv deb yozilgan, aslida o‘tkazma bo‘lgan tushum: sotuv teskari yoziladi, bank qatori bo‘shaydi."""
        self.m.reverse(eid, reason="Tahrir")
        self.amal.append(["sotuv", eid])
        for b in self.m.con.execute("SELECT id FROM bank_transactions WHERE entry_id=?", (eid,)).fetchall():
            self.qator("bank_transactions", b["id"], entry_id=None)

    def sozlama(self, kalit, qiymat):
        self.amal.append(["sozlama", kalit, self.m.setting(kalit)])
        self.m.set_setting(kalit, qiymat)

    def almashtir(self, eid, **yangi):
        """Noto‘g‘ri tasniflangan xarajatni to‘g‘risi bilan almashtiradi (eski yozuv tarixda qoladi)."""
        n = xarajat_nusxa(self.m, eid, **yangi)
        self.amal.append(["almash", eid, n])
        return n

    def tugat(self):
        self.m.con.execute("UPDATE tarix_partiya SET tugadi=?,amallar=?,keyin=? WHERE id=?",
                           (_now(), json.dumps(self.amal, ensure_ascii=False), json.dumps(korsatkich(self.m), ensure_ascii=False), self.id))
        self.m.audit("tarix_import", "tarix_partiya", None, partiya=self.id, amallar=len(self.amal))


def qaytar(m: Moliya, pid: str) -> int:
    """Hammasi yoki hech narsa: o‘rtada to‘xtasa, baza o‘zgarmay qoladi."""
    with m.tx():
        if m.con.execute("SELECT 1 FROM periods WHERE status='closed'").fetchone():
            raise MoliyaError("avval_yopilgan_oylarni_oching")
        if m.con.execute("SELECT 1 FROM profit_distributions WHERE status='tasdiqlangan'").fetchone():
            raise MoliyaError("avval_foyda_taqsimotini_bekor_qiling")
        return _qaytar(m, pid)


def _qaytar(m: Moliya, pid: str) -> int:
    r = m.con.execute("SELECT * FROM tarix_partiya WHERE id=? AND qaytarildi IS NULL", (pid,)).fetchone()
    if not r:
        raise MoliyaError("partiya_topilmadi")
    if m.con.execute("SELECT 1 FROM tarix_reyestr WHERE javob IS NOT NULL").fetchone():
        raise MoliyaError("savollarga_javob_berilgan")     # keyingi qarorlar yo‘qolmasin: bunda baza zaxirasidan tiklanadi
    amal = json.loads(r["amallar"])
    if any(a[0] == "almash" and not joriy(m, a[2]) for a in amal):
        raise MoliyaError("tuzatilgan_yozuv_bekor_qilingan")          # aslini tiklab bo‘lmaydi: baza zaxirasidan tiklanadi
    for a in reversed(amal):
        if a[0] == "yozuv":
            e = joriy(m, a[1])                   # keyin tahrirlangan bo‘lsa — oxirgi nusxasi; odam bekor qilgan bo‘lsa — hech narsa
            if e:
                m.reverse(e, reason="Tahrir")
        elif a[0] == "sozlama":
            m.set_setting(a[1], a[2]) if a[2] is not None else m.con.execute("DELETE FROM settings WHERE key=?", (a[1],))
        elif a[0] == "almash":
            if joriy(m, a[2]):
                xarajat_nusxa(m, joriy(m, a[2]), asl=a[1])
        elif a[0] == "ulush":
            m.con.execute("DELETE FROM fin_xarajat_ulush WHERE entry_id=?", (a[1],))
            m.con.execute("DELETE FROM reklama_dalil WHERE entry_id=?", (a[1],))
        elif a[0] == "sotuv":
            x = m.con.execute("SELECT * FROM revenue_records WHERE entry_id=?", (a[1],)).fetchone()
            n = m.record_sale(sold_at=x["sold_at"], cash_account_id=x["cash_account_id"], unit_price=x["unit_price"], qty=x["qty"], discount=x["discount"], subject_id=x["subject_id"],
                              product_type=x["product_type"], product_name=x["product_name"], customer_name=x["customer_name"], source_key=f"{x['source_key']}:tiklandi{m.con.execute('SELECT MAX(id) FROM journal_entries').fetchone()[0]}", source="tizim", note=x["note"])
            m.con.execute("UPDATE bank_transactions SET entry_id=? WHERE entry_id=?", (n, a[1]))
            m.audit("yozuv_tahrirlandi", "journal_entries", a[1], replacement=n)
        elif a[0] == "fan":
            m.con.execute("DELETE FROM fin_revenue_subjects WHERE entry_id=?", (a[1],))
        else:
            m.con.execute(f"UPDATE {a[1]} SET {','.join(k + '=?' for k in a[3])} WHERE id=?", (*a[3].values(), a[2]))
    for r in m.con.execute("SELECT c.id,c.entry_id FROM receipts c JOIN journal_entries e ON e.id=c.entry_id WHERE e.reversed_by_id IS NOT NULL").fetchall():
        if joriy(m, r["entry_id"]):
            m.con.execute("UPDATE receipts SET entry_id=? WHERE id=?", (joriy(m, r["entry_id"]), r["id"]))
    m.con.execute("DELETE FROM tarix_reyestr WHERE partiya=?", (pid,))
    m.con.execute("UPDATE tarix_partiya SET qaytarildi=? WHERE id=?", (_now(), pid))
    m.audit("tarix_import_qaytarildi", "tarix_partiya", None, partiya=pid)
    return len(amal)
