"""Moliyaning 8 ta asosiy jadvali.

Har bir jadvalning ustunlari shu faylda BIR marta yoziladi; panel, Excel va testlar shu ta’rifdan foydalanadi.
Barcha raqamlar bitta bazadagi jurnaldan hisoblanadi, alohida saqlanadigan saldo yo‘q.
Bekor qilingan (tahrirda almashtirilgan) yozuvlar ko‘rinmaydi; tasdiq kutayotganlari ko‘rinadi, lekin yig‘indiga kirmaydi.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from collections import defaultdict

from .core import Moliya, _today

# (kalit, sarlavha, tur): num | matn | pul | sana | chek | holat | foiz
USTUNLAR = {
    "chiqimlar": ("Chiqimlar", [
        ("n", "№", "num"), ("maqsad", "Maqsadi", "matn"), ("miqdor", "Miqdori", "pul"), ("sana", "Sanasi", "sana"),
        ("kimga", "Kimga", "matn"), ("kimdan", "Kimdan", "matn"), ("tolov", "To‘lov turi", "matn"),
        ("chek", "Chek", "chek"), ("izoh", "Izoh", "matn")]),
    "oldi_berdi": ("Oldi-berdi", [
        ("kimdan", "Kimdan", "matn"), ("kimga", "Kimga", "matn"), ("miqdor", "Miqdori", "pul"),
        ("maqsad", "Maqsadi", "matn"), ("sana", "Sanasi", "sana"), ("chek", "Chek", "chek"),
        ("qoldiq", "Qarz qoldig‘i", "pul")]),
    "ilyos_rufat": ("Ilyos – Rufat", [
        ("sana", "Sana", "sana"), ("kirim", "Kirim", "pul"), ("chiqim", "Chiqim", "pul"), ("saldo", "Saldo", "pul"),
        ("maqsad", "Maqsadi", "matn"), ("chek", "Chek", "chek")]),
    "kirimlar": ("Kirimlar", [
        ("kirim", "Kirim", "matn"), ("fan", "Fan", "matn"), ("sana", "Sana", "sana"), ("mahsulot", "Mahsulot", "matn"),
        ("narx", "Narxi", "pul"), ("soni", "Miqdori", "num"), ("jami", "Jami summa", "pul"),
        ("mijoz", "Mijoz ismi", "matn"), ("telefon", "Mijoz telefoni", "matn"), ("chek", "Chek fayli", "chek"),
        ("izoh", "Izoh", "matn"), ("kurs_boshi", "Kurs boshlanish sanasi", "sana"),
        ("kurs_oxiri", "Kurs tugash sanasi", "sana"), ("holat", "Holati", "holat")]),
    "kassalar": ("Kassalar", [
        ("nomi", "Kassa nomi", "matn"), ("boshlangich", "Boshlang‘ich saldo", "pul"), ("kirim", "Kirim", "pul"),
        ("chiqim", "Chiqim", "pul"), ("ichki", "Ichki o‘tkazma", "pul"), ("saldo", "Joriy saldo", "pul")]),
    "investitsiyalar": ("Investitsiyalar", [
        ("investor", "Investor", "matn"), ("sana", "Sana", "sana"), ("summa", "Summa", "pul"),
        ("kassa", "Qaysi kassaga", "matn"), ("maqsad", "Maqsadi", "matn"),
        ("qaytarilgan", "Qaytarilgan summa", "pul"), ("qoldiq", "Qoldiq", "pul"), ("chek", "Chek", "chek")]),
    "hamkorlar": ("Hamkorlar", [
        ("hamkor", "Hamkor", "matn"), ("investitsiya", "Investitsiyasi", "pul"), ("bergan", "Bergan puli", "pul"),
        ("olgan", "Olgan puli", "pul"), ("xarajat", "Xarajatlari", "pul"), ("qarz", "Qarzi", "pul"),
        ("avans", "Foyda avansi", "pul"), ("ulush", "Foyda ulushi", "foiz"), ("hisoblangan", "Hisoblangan foyda", "pul"),
        ("tolangan", "To‘langan foyda", "pul"), ("saldo", "Saldo", "pul")]),
    "foyda": ("Umumiy va fanlar bo‘yicha foyda taqsimoti", [
        ("fan", "Fan", "matn"), ("kirim", "Kirim", "pul"), ("chiqim", "Chiqim", "pul"), ("sof", "Sof foyda", "pul"),
        ("rufat", "Rufat ulushi", "pul"), ("ilyos", "Ilyos ulushi", "pul"), ("sohib", "Sohib ulushi", "pul"),
        ("javohir", "Javohir ulushi", "pul"), ("boshqa", "Boshqa hamkorlar", "pul"),
        ("qolgan", "Taqsimlanmagan foyda", "pul")]),
    "majburiyatlar": ("Kreditorlar va majburiyatlar", [
        ("kreditor", "Kreditor", "matn"), ("sana", "Sana", "sana"), ("amal", "Amal", "matn"), ("asosiy", "Asosiy qarz", "pul"),
        ("foiz", "Foizi", "pul"), ("komissiya", "Komissiyasi", "pul"), ("qaytarilgan", "Qaytarilgan", "pul"),
        ("qoldiq", "Qolgan qarz", "pul"), ("kassa", "Qaysi kartaga", "matn"), ("chek", "Chek", "chek")]),
}
YIGINDI = {"chiqimlar": ["miqdor"], "kirimlar": ["jami"], "ilyos_rufat": ["kirim", "chiqim"],
           "kassalar": ["boshlangich", "kirim", "chiqim", "ichki", "saldo"],
           "investitsiyalar": ["summa", "qaytarilgan", "qoldiq"],
           "hamkorlar": ["investitsiya", "bergan", "olgan", "xarajat", "qarz", "hisoblangan", "tolangan", "avans", "saldo"], "majburiyatlar": ["asosiy", "foiz", "komissiya", "qaytarilgan"]}
BIZNES = "UZZEHN"
QABUL = {"Meta Target": "Meta (Facebook, Instagram)", "Claude": "Anthropic (Claude)", "ChatGPT": "OpenAI (ChatGPT)"}
TURLAR = {"kurs": "Kurs", "kitob": "Qo‘llanma", "qollanma": "Elektron qo‘llanma", "qogoz_qollanma": "Qog‘oz qo‘llanma",
          "sinf_test": "Sinf testi", "mock": "MOCK test", "obuna": "Obuna", "boshqa": "Boshqa"}
TOLOV = {"plastik": "Plastik", "naqd": "Naqd", "karta": "Plastik", "admin": "Plastik (admin)", "click": "Click",
         "payme": "Payme", "boshqa": "Plastik"}
_BANK_MATN = re.compile(r"^(Оплата|P2P|Перевод|Покупка|Списание)", re.I)

_CHEK_SQL = """(SELECT rr.id FROM receipts rr WHERE rr.status<>'rad' AND (rr.entry_id=e.id OR rr.id=e.receipt_id
               OR (rr.file_id IS NOT NULL AND rr.file_id={fayl})) ORDER BY rr.file_id IS NULL, rr.id LIMIT 1)"""
_FAOL = "e.reversed_by_id IS NULL AND e.reverses_id IS NULL AND e.status IN ('posted','draft')"


def _chek(m: Moliya, rid, fayl):
    """Chekni ochish uchun yetarli ma’lumot; chek bo‘lmasa None."""
    if fayl and str(fayl).startswith("yuk:"):
        return {"fayl": fayl}
    if rid:
        r = m.con.execute("SELECT id,chat_id,message_id,file_id FROM receipts WHERE id=?", (rid,)).fetchone()
        if r["file_id"]:
            return {"id": r["id"]}
        if r["chat_id"] <= -1000000000000:
            return {"havola": f"https://t.me/c/{str(r['chat_id'])[4:]}/{r['message_id']}"}
    if fayl:
        return {"havola": fayl} if re.match(r"https?://", str(fayl)) else {"matn": str(fayl)}
    return None


def _maqsad(nomi, maqsad, kategoriya):
    nomi = (nomi or "").strip()
    if not nomi or _BANK_MATN.match(nomi):
        nomi = kategoriya or "Karta orqali to‘lov"
    if maqsad and maqsad.strip() and maqsad.strip() != nomi and not _BANK_MATN.match(maqsad.strip()):
        nomi += f" — {maqsad.strip()}"
    return nomi


def _mahsulot(nom):
    """Bot ichki kodlari o‘rniga odam o‘qiydigan nom: prem_2oy → Premium, 2 oy; bp_39 → Bot Premium, birinchi oy."""
    t = re.fullmatch(r"prem_(\d+)(?:oy|m)", nom or "")
    if t:
        return f"Premium, {t[1]} oy"
    if re.fullmatch(r"bp_39|bp1:\d+", nom or ""):
        return "Bot Premium, birinchi oy"
    return {"bp_49": "Bot Premium, 1 oy", "int_tarix": "Tarix intensiv kursi", "int_geo": "Geografiya intensiv kursi"}.get(nom) or ("Bot Premium, 2 fan" if (nom or "").startswith("bp2:") else nom or "")


def _fan_nomlari(m):
    return {r["id"]: r["name"] for r in m.con.execute("SELECT id,name FROM subjects")}


# ───────────────────────── 1. Chiqimlar ─────────────────────────
def chiqimlar(m: Moliya, d0, d1):
    fan = _fan_nomlari(m)
    rows = []
    ulush, dalil = defaultdict(list), {r["entry_id"]: r for r in m.con.execute("SELECT * FROM reklama_dalil")}
    for u in m.con.execute("SELECT entry_id,subject_id,amount FROM fin_xarajat_ulush ORDER BY amount DESC"):
        ulush[u["entry_id"]].append(u)
    for r in m.con.execute(f"""SELECT x.*, e.status, e.source, e.bank_txn_id, e.entry_date, c.name kategoriya,
            c.group_code guruh, k.name kassa, p.name hamkor, COALESCE(x.subject_id, mp.subject_id) fan_id,
            {_CHEK_SQL.format(fayl='x.receipt_file')} rid
            FROM expense_records x JOIN journal_entries e ON e.id=x.entry_id
            LEFT JOIN expense_categories c ON c.id=x.category_id LEFT JOIN cash_accounts k ON k.id=x.cash_account_id
            LEFT JOIN partners p ON p.id=x.paid_by_partner_id LEFT JOIN fin_revenue_subjects mp ON mp.entry_id=e.id
            WHERE {_FAOL} AND e.entry_date BETWEEN ? AND ?""", (d0, d1)):
        kimga = r["to_whom"] or ""
        if not kimga or kimga.startswith("MID "):
            kimga = QABUL.get(r["kategoriya"], "Karta orqali to‘lov" if kimga else "")
        manba = r["hamkor"] and f"{r['hamkor']} (o‘z pulidan)" or r["kassa"] or r["from_whom"] or ""
        if r["from_whom"] and r["from_whom"] != manba and not r["from_whom"].startswith("Uzum *"):
            manba = f"{r['from_whom']} · {manba}" if manba else r["from_whom"]
        rows.append({
            "maqsad": _maqsad(r["title"], r["purpose"], r["kategoriya"]), "miqdor": r["amount"] + (r["bank_fee"] or 0),
            "sana": r["entry_date"], "kimga": kimga, "kimdan": manba,
            "tolov": TOLOV.get(r["payment_type"], r["payment_type"] or ""),
            "chek": _chek(m, r["rid"], r["receipt_file"]), "izoh": "" if (r["note"] or "").startswith("MID ") else r["note"] or "",
            "_id": r["entry_id"], "_status": r["status"], "_tartib": r["id"], "_xom": {k: r[k] for k in r.keys()},
            "_kategoriya": r["kategoriya"], "_fan": fan.get(r["fan_id"]) or ", ".join(
                f"{fan.get(u['subject_id'], 'Umumiy')} {u['amount'] * 100 / r['amount']:.0f} %" for u in ulush[r["entry_id"]]) or None,
            "_reklama": {k: dalil[r["entry_id"]][k] for k in ("akkaunt", "sana", "usd", "ref", "kampaniya")} if r["entry_id"] in dalil else None, "_nomi": _maqsad(r["title"], None, r["kategoriya"]),
            "_f": {"fan": [u["subject_id"] or -1 for u in ulush[r["entry_id"]]] or r["fan_id"] or 0, "kategoriya": r["category_id"], "kassa": r["cash_account_id"],
                   "tolov": "naqd" if r["payment_type"] == "naqd" else "plastik",
                   "chek": "bor" if r["rid"] or r["receipt_file"] else "yoq", "holat": r["status"]}})
    # Alohida kartochkasi yo‘q xarajat (masalan, o‘tkazma komissiyasi) ham jami bilan mos bo‘lishi uchun ko‘rinadi.
    for r in m.con.execute(f"""SELECT e.id, e.entry_date, e.kind, e.memo, e.status, SUM(l.debit-l.credit) s, MAX(k.name) kassa
            FROM journal_lines l JOIN journal_entries e ON e.id=l.entry_id JOIN accounts a ON a.id=l.account_id
            LEFT JOIN journal_lines kl ON kl.entry_id=e.id AND kl.credit>0 AND kl.cash_account_id IS NOT NULL
            LEFT JOIN cash_accounts k ON k.id=kl.cash_account_id
            WHERE {_FAOL} AND a.type='expense' AND e.id NOT IN (SELECT entry_id FROM expense_records)
            AND e.entry_date BETWEEN ? AND ? GROUP BY e.id""", (d0, d1)):
        rows.append({"maqsad": "O‘tkazma komissiyasi" if r["kind"] == "otkazma" else (r["memo"] or r["kind"]),
                     "miqdor": r["s"], "sana": r["entry_date"], "kimga": "Bank", "kimdan": r["kassa"] or "",
                     "tolov": "Plastik", "chek": None, "izoh": "", "_id": r["id"], "_status": r["status"],
                     "_tartib": 0, "_xom": None, "_kategoriya": "Bank komissiyasi", "_fan": None,
                     "_f": {"fan": 0, "tolov": "plastik", "chek": "yoq", "holat": r["status"]}})
    rows.sort(key=lambda r: (r["sana"], r["_id"]))
    for i, r in enumerate(rows, 1):
        r["n"] = i
    return rows[::-1]


# ───────────────────────── 2–3. Oldi-berdi ─────────────────────────
def _qarz_harakatlari(m: Moliya):
    """Biznes↔kontragent qarzlari, ularning qaytimi va hamkorlar o‘rtasidagi harakatlar, vaqt tartibida."""
    ism = {r["id"]: r["name"] for r in m.con.execute("SELECT id,name FROM partners")}
    out = []
    kassa = """(SELECT k.name FROM journal_lines l JOIN cash_accounts k ON k.id=l.cash_account_id
                WHERE l.entry_id=e.id LIMIT 1)"""
    kid = "(SELECT l.cash_account_id FROM journal_lines l WHERE l.entry_id=e.id AND l.cash_account_id IS NOT NULL LIMIT 1)"
    for r in m.con.execute(f"""SELECT n.*, e.status, e.entry_date, e.bank_txn_id, {kassa} kassa, {kid} cash_account_id,
            {_CHEK_SQL.format(fayl='n.receipt_file')} rid FROM loans n JOIN journal_entries e ON e.id=n.entry_id
            WHERE {_FAOL}"""):
        biz = f"{BIZNES} · {r['kassa']}"
        a, b = (biz, ism[r["partner_id"]]) if r["direction"] == "berilgan" else (ism[r["partner_id"]], biz)
        out.append(dict(kimdan=a, kimga=b, miqdor=r["principal"], maqsad=r["purpose"] or ("Avans" if r["kind"] == "avans" else "Qarz"),
                        sana=r["entry_date"], chek=_chek(m, r["rid"], r["receipt_file"]), _id=r["entry_id"], _tur="qarz",
                        _tomon=(0, r["partner_id"]), _ishora=1 if r["direction"] == "berilgan" else -1, _status=r["status"],
                        _xom={**{k: r[k] for k in r.keys()}, "ochiq": m.loan_outstanding(r["id"]), **({"cash_account_id": m.con.execute(
                            "SELECT cash_account_id FROM journal_lines WHERE entry_id=? AND credit>0 AND cash_account_id IS NOT NULL", (r["pul_entry_id"],)).fetchone()[0]} if r["pul_entry_id"] else {})}))
    for r in m.con.execute(f"""SELECT q.*, n.partner_id, n.direction, e.status, e.entry_date, {kassa} kassa,
            {kid} cash_account_id, {_CHEK_SQL.format(fayl='q.receipt_file')} rid
            FROM loan_repayments q JOIN loans n ON n.id=q.loan_id JOIN journal_entries e ON e.id=q.entry_id
            WHERE {_FAOL}"""):
        biz = f"{BIZNES} · {r['kassa']}"
        a, b = (ism[r["partner_id"]], biz) if r["direction"] == "berilgan" else (biz, ism[r["partner_id"]])
        out.append(dict(kimdan=a, kimga=b, miqdor=r["amount"], maqsad=r["purpose"] or "Qarz qaytarildi", sana=r["entry_date"],
                        chek=_chek(m, r["rid"], r["receipt_file"]), _id=r["entry_id"], _tur="qaytim",
                        _tomon=(0, r["partner_id"]), _ishora=-1 if r["direction"] == "berilgan" else 1,
                        _status=r["status"], _xom={k: r[k] for k in r.keys()}))
    for r in m.con.execute("SELECT * FROM pair_movements WHERE cancelled_at IS NULL"):
        a, b = r["from_partner_id"], r["to_partner_id"]
        rid = m.con.execute("SELECT id FROM receipts WHERE file_id=? AND file_id IS NOT NULL", (r["receipt_file"],)).fetchone()
        out.append(dict(kimdan=ism[a], kimga=ism[b], miqdor=r["amount"],
                        maqsad=r["purpose"] or ("Boshlang‘ich saldo" if r["kind"] == "opening" else r["kind"].capitalize()),
                        sana=r["entry_date"], chek=_chek(m, rid and rid["id"], r["receipt_file"]), _id=r["id"], _tur="juftlik",
                        _tomon=(min(a, b), max(a, b)), _ishora=1 if a < b else -1, _status="posted",
                        _xom={k: r[k] for k in r.keys()}))
    out.sort(key=lambda x: (x["sana"], x["_tur"] == "juftlik", x["_id"]))
    saldo = defaultdict(int)
    for x in out:
        a, b = x["_tomon"]
        saldo[x["_tomon"]] += x["_ishora"] * x["miqdor"]
        s = saldo[x["_tomon"]]
        x["qoldiq"] = abs(s)
        qarzdor, egasi = (b, a) if s > 0 else (a, b)
        nom = lambda i: BIZNES if i == 0 else ism[i]                        # noqa: E731
        x["_kim_qarz"] = f"{nom(qarzdor)} → {nom(egasi)}" if s else "Hisob teng"
    return out


def oldi_berdi(m: Moliya, d0, d1):
    rows = [x for x in _qarz_harakatlari(m) if d0 <= x["sana"] <= d1]
    for x in rows:
        x["izoh_"] = x["_xom"].get("note") or ""
        x["_f"] = {"hamkor": [i for i in x["_tomon"] if i], "tur": x["_tur"], "chek": "bor" if x["chek"] else "yoq"}
    return rows[::-1]


def _juft(m: Moliya):
    r = {x["name"]: x["id"] for x in m.con.execute("SELECT id,name FROM partners WHERE name IN ('Ilyos','Rufat')")}
    return r["Ilyos"], r["Rufat"]


def _reyestr_chek(m, eid):
    """Yozuvning cheki reyestrdagi dalildan: avval chek rasmi, bo‘lmasa Telegram xabari."""
    r = m.con.execute("SELECT chek_id,dalillar FROM tarix_reyestr WHERE entry_id=? ORDER BY chek_id IS NULL LIMIT 1", (eid,)).fetchone()
    if not r:
        return None
    c = _chek(m, r["chek_id"], None) if r["chek_id"] and m.con.execute("SELECT 1 FROM receipts WHERE id=?", (r["chek_id"],)).fetchone() else None
    return c or next(({"havola": d["havola"]} for d in json.loads(r["dalillar"] or "[]") if d.get("havola")), None)


def ilyos_rufat(m: Moliya, d0, d1):
    """Ilyos hisobidan: Kirim — Rufatdan olgani, Chiqim — Rufatga bergani. Saldo = oldingi saldo + kirim − chiqim."""
    il, ru = _juft(m)
    rows, saldo = [], 0
    shaxsiy = [dict(r) for r in m.con.execute("""SELECT * FROM pair_movements WHERE cancelled_at IS NULL AND
            ((from_partner_id=? AND to_partner_id=?) OR (from_partner_id=? AND to_partner_id=?)) ORDER BY entry_date,id""",
                           (il, ru, ru, il))]
    # Ilyos kartasidan Rufatga (yoki aksincha) UZZEHN nomidan o‘tgan pul: jurnaldagi o‘sha yozuvning ko‘rinishi, ikkinchi marta yozilmaydi
    for r in m.con.execute(f"""SELECT e.id, e.entry_date, e.memo, l1.debit amount, k1.partner_id ga, k2.partner_id dan, k2.name kassa FROM journal_entries e
            JOIN journal_lines l1 ON l1.entry_id=e.id AND l1.debit>0 JOIN cash_accounts k1 ON k1.id=l1.cash_account_id
            JOIN journal_lines l2 ON l2.entry_id=e.id AND l2.credit>0 JOIN cash_accounts k2 ON k2.id=l2.cash_account_id
            WHERE {_FAOL} AND e.status='posted' AND e.kind='otkazma' AND ((k1.partner_id=? AND k2.partner_id=?) OR (k1.partner_id=? AND k2.partner_id=?))""", (ru, il, il, ru)):
        shaxsiy.append({"id": r["id"], "from_partner_id": r["dan"], "to_partner_id": r["ga"], "entry_date": r["entry_date"], "amount": r["amount"], "receipt_file": None,
                        "purpose": f"UZZEHN nomidan · {(r['memo'] or '').removeprefix('Rufat: ')}", "kind": "biznes", "biznes": True})
    for r in sorted(shaxsiy, key=lambda x: (x["entry_date"], x["id"])):
        kirim, chiqim = (r["amount"], 0) if r["from_partner_id"] == ru else (0, r["amount"])
        saldo += kirim - chiqim
        if not d0 <= r["entry_date"] <= d1:
            continue
        rid = m.con.execute("SELECT id FROM receipts WHERE file_id=? AND file_id IS NOT NULL", (r["receipt_file"],)).fetchone()
        rows.append({"sana": r["entry_date"], "kirim": kirim, "chiqim": chiqim, "saldo": saldo,
                     "maqsad": r["purpose"] or ("Boshlang‘ich saldo" if r["kind"] == "opening" else r["kind"].capitalize()),
                     "chek": _chek(m, rid and rid["id"], r["receipt_file"]) or (_reyestr_chek(m, r["id"]) if r.get("biznes") else None), "_id": r["id"], "_tur": "yozuv" if r.get("biznes") else "juftlik",
                     "_status": "posted", "_kim_qarz": "Ilyos ko‘p olgan" if saldo > 0 else "Ilyos ko‘p bergan" if saldo < 0 else "Hisob teng",
                     "_xom": None if r.get("biznes") else r, "_f": {"yonalish": "kirim" if kirim else "chiqim", "tur": "biznes" if r.get("biznes") else "shaxsiy"}})
    return rows[::-1]


# ───────────────────────── 4. Kirimlar ─────────────────────────
def kirimlar(m: Moliya, d0, d1):
    fan, bugun, rows = _fan_nomlari(m), _today(), []
    for r in m.con.execute(f"""SELECT x.*, e.status, e.source, e.entry_date, k.name kassa,
            COALESCE(x.subject_id, mp.subject_id) fan_id, {_CHEK_SQL.format(fayl='x.receipt_file')} rid
            FROM revenue_records x JOIN journal_entries e ON e.id=x.entry_id
            LEFT JOIN cash_accounts k ON k.id=x.cash_account_id LEFT JOIN fin_revenue_subjects mp ON mp.entry_id=e.id
            WHERE {_FAOL} AND e.entry_date BETWEEN ? AND ?""", (d0, d1)):
        if r["status"] == "draft":
            holat = "Tasdiq kutmoqda"
        elif r["payment_status"] in ("qaytarilgan", "qisman_qaytarilgan"):
            holat = "Qaytarilgan" if r["payment_status"] == "qaytarilgan" else "Qisman qaytarilgan"
        elif r["course_end"]:
            holat = "Kurs tugagan" if r["course_end"] < bugun else "Kurs davom etmoqda" if (r["course_start"] or "") <= bugun else "Kurs boshlanmagan"
        else:
            holat = "To‘langan"
        nom = _mahsulot(r["product_name"])
        rows.append({
            "kirim": f"№{r['id']} · {TURLAR.get(r['product_type'], r['product_type'] or 'Boshqa')}",
            "fan": fan.get(r["fan_id"], "Aniqlanmagan"), "sana": r["entry_date"], "mahsulot": nom, "narx": r["unit_price"],
            "soni": r["qty"], "jami": r["total"], "mijoz": r["customer_name"] or "", "telefon": r["phone"] or "",
            "chek": _chek(m, r["rid"], r["receipt_file"]),
            "izoh": (f"Chegirma {r['discount'] // 100:,} so‘m. ".replace(",", " ") if r["discount"] else "") + (r["note"] or ""),
            "kurs_boshi": r["course_start"] or "", "kurs_oxiri": r["course_end"] or "", "holat": holat,
            "_id": r["entry_id"], "_status": r["status"], "_xom": {k: r[k] for k in r.keys()}, "_kassa": r["kassa"],
            "_f": {"fan": r["fan_id"] or 0, "mahsulot": r["product_type"] or "boshqa", "kassa": r["cash_account_id"],
                   "holat": holat, "chek": "bor" if r["rid"] or r["receipt_file"] else "yoq",
                   "manba": "bot" if (r["source"] or "").startswith("bot") else "bank" if r["source"] == "bank" else "qolda"}})
    for r in m.con.execute(f"""SELECT e.id, e.entry_date, e.kind, e.memo, e.status, e.subject_id, SUM(l.credit-l.debit) s
            FROM journal_lines l JOIN journal_entries e ON e.id=l.entry_id JOIN accounts a ON a.id=l.account_id
            WHERE {_FAOL} AND a.type='revenue' AND e.kind NOT IN ('tan_olish','yopish')
            AND e.id NOT IN (SELECT entry_id FROM revenue_records) AND e.entry_date BETWEEN ? AND ?
            GROUP BY e.id HAVING s<>0""", (d0, d1)):
        nom = {"cashback": "Keshbek", "qaytarish": "Mijozga qaytarildi"}.get(r["kind"], "Boshqa kirim")
        rows.append({"kirim": f"№{r['id']} · {nom}", "fan": fan.get(r["subject_id"], "Aniqlanmagan"), "sana": r["entry_date"],
                     "mahsulot": r["memo"] or "", "narx": r["s"], "soni": 1, "jami": r["s"], "mijoz": "", "telefon": "",
                     "chek": None, "izoh": "", "kurs_boshi": "", "kurs_oxiri": "", "holat": nom, "_id": r["id"],
                     "_status": r["status"], "_xom": None, "_f": {"fan": r["subject_id"] or 0, "mahsulot": "boshqa",
                                                                "holat": nom, "chek": "yoq", "manba": "bank"}})
    rows.sort(key=lambda r: (r["sana"], r["_id"]), reverse=True)
    return rows


# ───────────────────────── 5–6 ─────────────────────────
def kassalar(m: Moliya, d0, d1):
    def izoh(c):
        k = m.cash_row(c["id"])
        if c["name"] == "Tekshiruvdagi pul":
            return "TBC dan chiqqan, kimga ketgani so‘ralmoqda" if c["saldo"] else ""
        if k["partner_id"] and k["kind"] != "hamkor":
            return f"{m.partner(k['partner_id'])['name']}ning shaxsiy kartasi: faqat UZZEHN to‘lovlari yuritiladi"
        if c["saldo"] < 0:
            q = m.con.execute("SELECT COALESCE(SUM(summa),0) FROM tarix_reyestr WHERE savol='tekshiruv' AND holat='ochiq' AND taklif='…6367'").fetchone()[0]
            return "Kirimidan ko‘p chiqim yozilgan" + (f": TBC dan ketgan {q // 100:,} so‘m shu kartaga o‘tgan bo‘lishi mumkin".replace(",", " ") if q and "6367" in c["name"] else ", kirimi yozilmagan")
        return ""
    return [{"_kim_qarz": izoh(c), "nomi": c["name"], "boshlangich": c["opening"], "kirim": c["kirim"], "chiqim": c["chiqim"],
             "ichki": c["ichki"], "saldo": c["saldo"], "_id": c["id"], "_status": "posted", "_xom": c,
             "_egasi": m.cash_row(c["id"])["kind"] != "hamkor" and m.cash_row(c["id"])["partner_id"], "_f": {"tur": c["kind"], "holat": "faol" if c["active"] else "nofaol"}} for c in m.cash_summary(d0, d1)]


def kassa_harakati(m: Moliya, cid: int, d0, d1):
    """Bitta kassaning har bir harakati va undan keyingi saldosi."""
    acc = m.cash_row(cid)["account_id"]
    saldo, rows = 0, []
    for r in m.con.execute("""SELECT e.id, e.entry_date, e.kind, e.memo, l.debit, l.credit FROM journal_lines l
            JOIN journal_entries e ON e.id=l.entry_id WHERE l.account_id=? AND e.status='posted'
            AND e.reversed_by_id IS NULL AND e.reverses_id IS NULL ORDER BY e.entry_date, e.id""", (acc,)):
        saldo += r["debit"] - r["credit"]
        if d0 <= r["entry_date"] <= d1:
            memo = re.sub(r"(prem_\d+(?:oy|m)|bp_\d+)", lambda t: _mahsulot(t[0]), r["memo"] or "").strip(" ·")
            rows.append({"sana": r["entry_date"], "tur": r["kind"], "maqsad": _maqsad(memo, None, "Karta to‘lovi"),
                         "kirim": r["debit"], "chiqim": r["credit"], "saldo": saldo})
    return rows[::-1]


def _investitsiya_yozuvlari(m: Moliya, d0, d1):
    return [{"investor": r["investor"], "sana": r["entry_date"], "summa": r["amount"], "kassa": r["kassa"],
             "maqsad": r["purpose"] or r["project"] or "", "qaytarilgan": r["returned"], "qoldiq": r["amount"] - r["returned"],
             "chek": _chek(m, r["rid"], r["receipt_file"]), "_id": r["entry_id"], "_status": r["status"],
             "_xom": {k: r[k] for k in r.keys()},
             "_f": {"hamkor": r["partner_id"], "kassa": r["cash_account_id"],
                    "tur": "investitsiya", "holat": "ochiq" if r["amount"] > r["returned"] else "yopilgan"}}
            for r in m.con.execute(f"""SELECT i.*, e.status, e.entry_date, p.name investor, k.name kassa,
                {_CHEK_SQL.format(fayl='i.receipt_file')} rid FROM investments i JOIN journal_entries e ON e.id=i.entry_id
                JOIN partners p ON p.id=i.partner_id JOIN cash_accounts k ON k.id=i.cash_account_id
                WHERE {_FAOL} AND e.entry_date BETWEEN ? AND ? ORDER BY e.entry_date DESC, e.id DESC""", (d0, d1))]


def oz_mablagi(m: Moliya, pid: int) -> list[dict]:
    """Hamkor biznesga kiritgan o‘z puli, oyma-oy: o‘z kartalaridan to‘lagan xarajat va jamoaga bergani.

    Kartasiga tushgan mikroqarz uning puli emas (kreditorlar bo‘limida turadi). Qaytarilgan pul eng eski oydan yopiladi."""
    h = hamkor_hisobi(m, m.partner(pid))
    kassa = [k["account_id"] for k in m.con.execute("SELECT account_id FROM cash_accounts WHERE partner_id=?", (pid,))]
    oylar = defaultdict(lambda: defaultdict(int))
    hisob = ",".join(map(str, [m.partner(pid)["account_id"], *kassa]))
    for r in m.con.execute(f"""SELECT e.id, e.kind, substr(e.entry_date,1,7) oy, SUM(l.credit-l.debit) s,
            (SELECT c.name FROM expense_records x JOIN expense_categories c ON c.id=x.category_id WHERE x.entry_id=e.id) kat
            FROM journal_lines l JOIN journal_entries e ON e.id=l.entry_id WHERE l.account_id IN ({hisob}) AND e.status='posted'
            AND e.reversed_by_id IS NULL AND e.reverses_id IS NULL AND e.kind NOT IN ('foyda_taqsimoti','foyda_tolovi','investitsiya') 
            AND NOT EXISTS(SELECT 1 FROM expense_records y JOIN expense_categories z ON z.id=y.category_id WHERE y.entry_id=e.id AND z.group_code='oylik' AND y.to_whom=?)
            GROUP BY e.id HAVING s>0""", (m.partner(pid)["name"],)):        # o‘ziga yozilgan oylik — uning puli emas
        oylar[r["oy"]][r["kat"] or "Jamoaga berilgan"] += r["s"]
    kredit, qaytgan, rows = h["mikroqarz"], h["olgan_sof"] - h["mikroqarz"], []      # foyda avansi va qarz — qaytarim emas
    for oy in sorted(oylar):
        jami = sum(oylar[oy].values())
        k = min(kredit, jami)                       # shu oy xarajatining mikroqarz hisobidan qoplangan qismi
        kredit -= k
        summa = jami - k
        if summa <= 0:
            continue
        q = min(qaytgan, summa)
        qaytgan -= q
        tarkib = sorted(oylar[oy].items(), key=lambda x: -x[1])
        rows.append({"oy": oy, "summa": summa, "qaytarilgan": q, "qoldiq": summa - q, "kredit": k, "tarkib": tarkib})
    return rows


def investitsiyalar(m: Moliya, d0, d1):
    """Rasmiy investitsiyalar va hamkorlar biznesga kiritgan o‘z puli. Ikkinchisi jurnaldan hisoblanadi, alohida yozuv emas."""
    rows = _investitsiya_yozuvlari(m, d0, d1)
    for p in m.con.execute("SELECT id,name FROM partners WHERE kreditor=0 ORDER BY id").fetchall():
        for x in oz_mablagi(m, p["id"]):
            sana = x["oy"] + "-01"
            if not (d0[:7] <= x["oy"] <= d1[:7]):
                continue
            nomlar = ", ".join(f"{n} {f'{s // 100:,}'.replace(',', ' ')}" for n, s in x["tarkib"][:4]) + ("…" if len(x["tarkib"]) > 4 else "")
            rows.append({"investor": f"{p['name']} · o‘z puli", "sana": sana, "summa": x["summa"], "kassa": "O‘z kartasidan to‘lagan",
                         "maqsad": f"{x['oy'][5:]}.{x['oy'][:4]}: {nomlar}", "qaytarilgan": x["qaytarilgan"], "qoldiq": x["qoldiq"], "chek": None, "_id": f"m{p['id']}-{x['oy']}", "_status": "posted",
                         "_xom": None, "_tafsil": {n: s for n, s in x["tarkib"]} | ({"Shundan mikroqarz hisobidan (bu yerga kirmagan)": x["kredit"]} if x["kredit"] else {}),
                         "_f": {"hamkor": p["id"], "kassa": 0, "tur": "mablag", "holat": "ochiq" if x["qoldiq"] else "yopilgan"}})
    rows.sort(key=lambda r: r["sana"], reverse=True)
    return rows


# ───────────────────────── Kreditorlar ─────────────────────────
def majburiyatlar(m: Moliya, d0, d1):
    rows = []
    for p in m.con.execute("SELECT id,name FROM partners WHERE kreditor=1 ORDER BY id").fetchall():
        op = [(r["entry_date"], r["id"], "qarz", "Qarz olindi", r["principal"], 0, 0, 0, r["kassa"], _chek(m, r["rid"], r["receipt_file"]), r["purpose"]) for r in m.con.execute(
            f"""SELECT n.*, n.entry_id id, e.entry_date, (SELECT k.name FROM journal_lines l JOIN cash_accounts k ON k.id=l.cash_account_id WHERE l.entry_id=e.id LIMIT 1) kassa,
                {_CHEK_SQL.format(fayl='n.receipt_file')} rid FROM loans n JOIN journal_entries e ON e.id=n.entry_id WHERE n.partner_id=? AND n.direction='olingan' AND e.status='posted' AND {_FAOL}""", (p["id"],))]
        op += [(r["entry_date"], r["entry_id"], "tolov" if r["tur"] == "tolov" else "haq", {"foiz": "Foiz hisoblandi", "komissiya": "Komissiya hisoblandi"}.get(r["tur"], "To‘lov"),
                0 if r["tur"] == "tolov" else r["asosiy"], 0 if r["tur"] == "tolov" else r["foiz"], 0 if r["tur"] == "tolov" else r["komissiya"],
                r["asosiy"] + r["foiz"] + r["komissiya"] if r["tur"] == "tolov" else 0, r["kassa"] or "", _chek(m, None, r["receipt_file"]),
                (f"asosiy {r['asosiy'] // 100:,}, foiz {r['foiz'] // 100:,}, komissiya {r['komissiya'] // 100:,}".replace(",", " ").replace("  ", ", ") if r["tur"] == "tolov" else r["izoh"])) for r in m.con.execute(
            f"""SELECT y.*, e.entry_date, (SELECT k.name FROM journal_lines l JOIN cash_accounts k ON k.id=l.cash_account_id WHERE l.entry_id=e.id LIMIT 1) kassa
                FROM kredit_yozuv y JOIN journal_entries e ON e.id=y.entry_id WHERE y.partner_id=? AND e.status='posted' AND {_FAOL}""", (p["id"],))]
        op += [(r["entry_date"], r["entry_id"], "tolov", "To‘lov", 0, 0, 0, r["amount"], r["kassa"], _chek(m, None, r["receipt_file"]), "asosiy qarz") for r in m.con.execute(
            f"""SELECT q.*, e.entry_date, (SELECT k.name FROM journal_lines l JOIN cash_accounts k ON k.id=l.cash_account_id WHERE l.entry_id=e.id LIMIT 1) kassa FROM loan_repayments q
                JOIN loans n ON n.id=q.loan_id JOIN journal_entries e ON e.id=q.entry_id WHERE n.partner_id=? AND n.direction='olingan' AND e.status='posted' AND {_FAOL}
                AND q.entry_id NOT IN (SELECT entry_id FROM kredit_yozuv)""", (p["id"],))]
        qoldiq = 0
        for sana, eid, tur, amal, a, f, k, t, kassa, chek, izoh in sorted(op, key=lambda x: (x[0], x[1])):
            qoldiq += a + f + k - t
            if d0 <= sana <= d1:
                rows.append({"kreditor": p["name"], "sana": sana, "amal": amal + (f" ({izoh})" if izoh and tur == "tolov" else ""), "asosiy": a, "foiz": f, "komissiya": k, "qaytarilgan": t, "qoldiq": qoldiq,
                             "kassa": kassa, "chek": chek, "_id": eid, "_tur": "yozuv", "_status": "posted", "_xom": None, "_izoh": izoh, "_f": {"tur": tur, "hamkor": p["id"]}})
    return rows[::-1]


# ───────────────────────── Bank bilan solishtirish ─────────────────────────
def solishtirma(m: Moliya) -> list[dict]:
    """Har bir karta: ko‘chirmadagi harakat va kitobdagi harakat. Farq qaysi qatorlardan iboratligi bilan."""
    out = []
    for c in m.con.execute("SELECT * FROM cash_accounts WHERE kind<>'hamkor' OR partner_id IS NULL ORDER BY id").fetchall():
        b = m.con.execute("""SELECT COUNT(*) n, MIN(COALESCE(json_extract(raw,'$.haqiqiy_sana'),txn_date)) d0, MAX(txn_date) d1, COALESCE(SUM(MAX(amount,0)),0) k, COALESCE(SUM(MAX(-amount,0)),0) c
            FROM bank_transactions WHERE cash_account_id=?""".replace("SUM(MAX(amount,0))", "SUM(CASE WHEN amount>0 THEN amount ELSE 0 END)").replace("SUM(MAX(-amount,0))", "SUM(CASE WHEN amount<0 THEN -amount ELSE 0 END)"), (c["id"],)).fetchone()
        kitob = m.cash_balance(c["id"])
        if not b["n"] and not kitob and c["kind"] != "bank":
            continue
        guruh = []
        for r in m.con.execute("""SELECT CASE WHEN t.entry_id IS NOT NULL THEN 'kitobda' WHEN y.guruh IS NOT NULL AND y.holat='ochiq' THEN y.guruh
                WHEN y.izoh IS NOT NULL THEN y.izoh ELSE 'UZZEHNga tegishli emas' END g, COUNT(*) n, SUM(CASE WHEN t.amount>0 THEN t.amount ELSE 0 END) k, SUM(CASE WHEN t.amount<0 THEN -t.amount ELSE 0 END) c
                FROM bank_transactions t LEFT JOIN (SELECT j.value bid, r.guruh, r.holat, r.izoh FROM tarix_reyestr r, json_each(COALESCE(r.bank_ids,'[]')) j GROUP BY j.value) y ON y.bid=t.id
                WHERE t.cash_account_id=? GROUP BY g ORDER BY g<>'kitobda', COUNT(*) DESC""", (c["id"],)):
            guruh.append({"nomi": "Kitobga kiritilgan" if r["g"] == "kitobda" else r["g"], "soni": r["n"], "kirim": r["k"], "chiqim": r["c"], "kitobda": r["g"] == "kitobda"})
        chetda = sum(g["kirim"] - g["chiqim"] for g in guruh if not g["kitobda"])
        # Ko‘chirma tugagan kundan keyingi yozuvlar: farq xato emas, bank ma’lumoti hali yuklanmagan
        keyin = [dict(r) for r in m.con.execute("""SELECT e.id, e.entry_date sana, COALESCE(v.customer_name,'')||CASE WHEN v.id IS NOT NULL THEN ' · ' ELSE '' END||COALESCE(s.name,e.memo) nomi, l.debit-l.credit summa
            FROM journal_lines l JOIN journal_entries e ON e.id=l.entry_id LEFT JOIN revenue_records v ON v.entry_id=e.id LEFT JOIN subjects s ON s.id=v.subject_id
            WHERE l.cash_account_id=? AND e.status='posted' AND e.reversed_by_id IS NULL AND e.reverses_id IS NULL AND e.entry_date>? AND e.kind<>'egasi_qopladi'
            AND NOT EXISTS(SELECT 1 FROM bank_transactions t WHERE t.entry_id=e.id) ORDER BY e.entry_date""", (c["id"], b["d1"]))] if b["n"] else []
        bankda = b["k"] - b["c"]
        out.append({"id": c["id"], "nomi": c["name"], "izoh": c["purpose"], "egasi": m.partner(c["partner_id"])["name"] if c["partner_id"] else None, "kochirma": bool(b["n"]), "qatorlar": b["n"], "d0": (b["d0"] or "")[:10], "d1": b["d1"],
                    "boshlangich": c["opening_balance"], "bank_kirim": b["k"], "bank_chiqim": b["c"], "bank_ozgarish": bankda, "kitob": kitob, "chetda": chetda,
                    "kochirmasiz": kitob - c["opening_balance"] - (bankda - chetda) if b["n"] else kitob - c["opening_balance"], "farq": kitob - c["opening_balance"] - bankda, "guruhlar": guruh, "keyingi": keyin, "bank_qoldiq": c["bank_balance"]})
    return out


def solishtirma_qatorlar(m: Moliya, cid: int) -> list[dict]:
    """Bitta kartaning har bir bank operatsiyasi: qaysi yozuvga bog‘langan yoki nega kitobga kirmagan."""
    rows = []
    for t in m.con.execute("""SELECT t.*, e.kind, e.memo, y.guruh, y.holat, y.izoh, y.daraja, y.maqsad FROM bank_transactions t LEFT JOIN journal_entries e ON e.id=t.entry_id
            LEFT JOIN (SELECT j.value bid, r.* FROM tarix_reyestr r, json_each(COALESCE(r.bank_ids,'[]')) j GROUP BY j.value) y ON y.bid=t.id
            WHERE t.cash_account_id=? ORDER BY t.txn_date, t.id""", (cid,)):
        x = json.loads(t["raw"] or "{}")
        rows.append({"id": t["id"], "vaqt": x.get("haqiqiy_sana") or f"{t['txn_date']} {x.get('vaqt', '')}".strip(), "summa": t["amount"], "kim": x.get("yetkazib_nomi") or t["counterparty"] or "", "tavsif": (t["description"] or "")[:90],
                     "holat": "Kitobda" if t["entry_id"] else "Savolda" if t["holat"] == "ochiq" else "Kitobga kirmaydi", "sabab": t["maqsad"] or _maqsad(t["memo"], None, "Karta to‘lovi") if t["entry_id"] else t["guruh"] if t["holat"] == "ochiq" else t["izoh"] or "Shaxsiy",
                     "entry_id": t["entry_id"], "daraja": t["daraja"]})
    return rows


# ───────────────────────── Sof foyda farqi ─────────────────────────
def farq_reyestri(m: Moliya, d0: str, d1: str) -> dict:
    """Tanlangan davr sof foydasi bilan umumiy sof foyda o‘rtasidagi farq: qaysi oylar va qaysi yozuvlar."""
    def pnl(a, b):
        return m.pnl(a, b, all_subjects=True)
    davr, jami = pnl(d0, d1), pnl("2000-01-01", "2999-12-31")
    oylar = []
    for r in m.con.execute("SELECT DISTINCT substr(entry_date,1,7) oy FROM journal_entries WHERE status='posted' ORDER BY 1").fetchall():
        a, b = r["oy"] + "-01", (dt.date.fromisoformat(r["oy"] + "-28") + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
        x = pnl(a, b.isoformat())
        if not (x["revenue"] or x["expenses"] or x["taxes"]):
            continue
        ichida = max(a, d0) <= min(b.isoformat(), d1)
        y = pnl(max(a, d0), min(b.isoformat(), d1)) if ichida else {"net": 0}
        guruh = [{"nomi": g["g"], "summa": g["s"]} for g in m.con.execute("""SELECT COALESCE(c.name,'Bank komissiyasi') g, SUM(l.debit-l.credit) s FROM journal_lines l JOIN journal_entries e ON e.id=l.entry_id
            JOIN accounts a ON a.id=l.account_id LEFT JOIN expense_categories c ON c.id=l.category_id WHERE a.type='expense' AND e.status='posted' AND e.entry_date BETWEEN ? AND ? GROUP BY g HAVING s<>0 ORDER BY s DESC""", (a, b.isoformat()))]
        oylar.append({"oy": r["oy"], "kirim": x["revenue"], "xarajat": x["expenses"] + x["taxes"], "sof": x["net"], "davrda": y["net"], "tashqarida": x["net"] - y["net"], "xarajatlar": guruh,
                      "yozuvlar": m.con.execute("""SELECT COUNT(DISTINCT e.id) FROM journal_entries e JOIN journal_lines l ON l.entry_id=e.id JOIN accounts a ON a.id=l.account_id
                          WHERE a.type IN ('revenue','expense') AND e.status='posted' AND e.reversed_by_id IS NULL AND e.reverses_id IS NULL AND e.entry_date BETWEEN ? AND ?""", (a, b.isoformat())).fetchone()[0]})
    kutmoqda = m.con.execute("SELECT COUNT(*) n FROM journal_entries WHERE status='draft'").fetchone()["n"]
    return {"davr": [d0, d1], "davr_sof": davr["net"], "jami_sof": jami["net"], "farq": jami["net"] - davr["net"], "oylar": oylar, "tekshiruv": jami["net"] - davr["net"] - sum(o["tashqarida"] for o in oylar), "loyihalar": kutmoqda}




# ───────────────────────── 7. Hamkorlar ─────────────────────────
def _foiz(bp):
    return f"{bp / 100:g} %"


def hamkor_hisobi(m: Moliya, p) -> dict:
    """Saldo = bergan − olgan + xarajatlari + hisoblangan foyda − to‘langan foyda. Investitsiya bunga aralashmaydi."""
    h = dict(bergan=0, olgan=0, xarajat=0, hisoblangan=0, tolangan=0, kassada=0, bergan_hamkor=0, olgan_hamkor=0, mikroqarz=0, investga=0, haq=0)
    # Hamkorning hisobi va uning kassalari birga: o‘z kassasidagi pulni qarzga o‘tkazish «oldi» ham, «berdi» ham emas.
    kassa = [k["account_id"] for k in m.con.execute("SELECT account_id FROM cash_accounts WHERE partner_id=?", (p["id"],))]
    hisob = ",".join(map(str, [p["account_id"], *kassa]))
    for r in m.con.execute(f"""SELECT e.kind, SUM(l.debit)-SUM(l.credit) s FROM journal_lines l JOIN journal_entries e ON e.id=l.entry_id
            WHERE l.account_id IN ({hisob}) AND e.status='posted' AND e.reversed_by_id IS NULL AND e.reverses_id IS NULL GROUP BY e.id"""):
        if r["kind"] == "chiqim":
            h["xarajat"] -= r["s"]
        elif r["kind"] == "foyda_taqsimoti":
            h["hisoblangan"] -= r["s"]
        elif r["kind"] == "foyda_tolovi":
            h["tolangan"] += r["s"]
        elif r["kind"] == "investitsiya":
            h["investga"] += r["s"]
        elif r["s"] > 0:
            h["olgan"] += r["s"]
            h["mikroqarz"] += r["s"] if r["kind"] == "qarz_olingan" else 0
        else:
            h["bergan"] -= r["s"]
    h["kassada"] = sum(m.balance(a) for a in kassa)
    for r in m.con.execute("SELECT from_partner_id a, amount s FROM pair_movements WHERE cancelled_at IS NULL AND ? IN (from_partner_id,to_partner_id)", (p["id"],)):
        t = "bergan" if r["a"] == p["id"] else "olgan"
        h[t] += r["s"]
        h[t + "_hamkor"] += r["s"]
    biznes_qarz = sum(m.loan_outstanding(r["id"]) for r in m.con.execute(
        """SELECT n.id FROM loans n JOIN journal_entries e ON e.id=n.entry_id WHERE n.partner_id=? AND n.direction='berilgan' AND n.foyda=0
           AND e.status='posted' AND e.reversed_by_id IS NULL""", (p["id"],)).fetchall())
    av = m.con.execute("""SELECT n.id,n.principal FROM loans n JOIN journal_entries e ON e.id=n.entry_id WHERE n.partner_id=? AND n.direction='berilgan' AND n.foyda=1
           AND e.status='posted' AND e.reversed_by_id IS NULL""", (p["id"],)).fetchall()
    h["avans_berilgan"] = sum(r["principal"] for r in av)
    h["avans"] = sum(m.loan_outstanding(r["id"]) for r in av)               # hali foydadan chegirilmagan qismi, keyingi oyga o‘tadi
    h["avans_chegirilgan"] = h["avans_berilgan"] - h["avans"]
    h["biznes_qarz"] = biznes_qarz
    # Har bir hamkor bilan alohida: Rufatning Ilyosdan qarzi Ilyosning Sohibdan qarzini kamaytirmaydi.
    juft = defaultdict(int)
    for r in m.con.execute("SELECT from_partner_id a,to_partner_id b,amount s FROM pair_movements WHERE cancelled_at IS NULL AND ? IN (from_partner_id,to_partner_id)", (p["id"],)):
        juft[r["b"] if r["a"] == p["id"] else r["a"]] += -r["s"] if r["a"] == p["id"] else r["s"]
    h["qarz"] = biznes_qarz + sum(max(0, s) for s in juft.values())
    h["saldo"] = h["bergan"] - h["olgan"] + h["xarajat"] + h["hisoblangan"] - h["tolangan"] - h["investga"]
    # Ko‘rsatish uchun: avans va qarz «olgan puli»dan alohida. Bergan − Olgan + Xarajat + Hisoblangan − To‘langan − Avans − Qarz = Saldo
    h["olgan_sof"] = h["olgan"] - h["avans_berilgan"] - biznes_qarz + h["investga"]
    h["tolangan_jami"] = h["tolangan"] + h["avans_chegirilgan"]
    return h


def hamkorlar(m: Moliya, d0=None, d1=None):
    """Hisob boshidan bugungacha: hamkor saldosi davrga bog‘liq emas."""
    fan, rows = _fan_nomlari(m), []
    for p in m.con.execute("SELECT * FROM partners WHERE kreditor=0 ORDER BY id").fetchall():
        h = hamkor_hisobi(m, p)
        inv = m.con.execute("""SELECT COALESCE(SUM(i.amount-i.returned),0) FROM investments i JOIN journal_entries e
            ON e.id=i.entry_id WHERE i.partner_id=? AND e.status='posted' AND e.reversed_by_id IS NULL""", (p["id"],)).fetchone()[0]
        bugun = _today()
        q = [(fan.get(r["subject_id"], "Umumiy"), r["percent_bp"]) for r in m.con.execute(
            """SELECT subject_id,percent_bp FROM profit_rules WHERE partner_id=? AND status='tasdiqlangan' AND valid_from<=?
               AND (valid_to IS NULL OR valid_to>?) ORDER BY subject_id""", (p["id"], bugun, bugun))]
        bps = sorted({bp for _, bp in q})
        oylik = m.con.execute("""SELECT COALESCE(SUM(x.amount),0) FROM expense_records x JOIN journal_entries e ON e.id=x.entry_id
            JOIN expense_categories c ON c.id=x.category_id WHERE e.status='posted' AND e.reversed_by_id IS NULL
            AND c.group_code='oylik' AND x.to_whom LIKE '%'||?||'%'""", (p["name"],)).fetchone()[0]
        rows.append({"hamkor": p["name"], "investitsiya": inv, "olgan": h["olgan_sof"], "_biznes_qarz": h["biznes_qarz"], **{k: h[k] for k in ("bergan", "xarajat", "qarz", "avans")},
                     "ulush": "—" if not bps else _foiz(bps[0]) if len(bps) == 1 else f"{bps[0] / 100:g}–{_foiz(bps[-1])}",
                     "hisoblangan": h["hisoblangan"], "tolangan": h["tolangan_jami"], "saldo": h["saldo"],
                     "_kim_qarz": "unga to‘lanadi" if h["saldo"] > 0 else "Hisob teng" if not h["saldo"] else "maqsadi so‘ralmoqda" if m.con.execute(
                         "SELECT 1 FROM tarix_reyestr WHERE holat='ochiq' AND savol='hamkorga' AND hamkor_id=? AND entry_id IS NOT NULL", (p["id"],)).fetchone() else "u qarzdor",
                     "_id": p["id"], "_status": "posted", "_xom": {"id": p["id"], "name": p["name"], "role": p["role"], "active": p["active"]},
                     "_tafsil": {"Berilgan foyda avansi, jami": h["avans_berilgan"], "Shundan foyda ulushidan chegirilgan": h["avans_chegirilgan"], "Keyingi oylarga o‘tadigan avans": h["avans"], "Shundan hamkorlarga bergan": h["bergan_hamkor"], "Shundan hamkorlardan olgan": h["olgan_hamkor"],
                                 ("Kassasida turgan pul" if h["kassada"] >= 0 else "O‘z kartasidan UZZEHN uchun sarflagani"): abs(h["kassada"]), "Shundan kartasiga tushgan mikroqarz": h["mikroqarz"], "Oylik va xizmat haqi": oylik},
                     "_ulushlar": [[f, _foiz(bp)] for f, bp in q], "_f": {"rol": p["role"]}})
    return rows


# ───────────────────────── 8. Foyda taqsimoti ─────────────────────────
def qoidalar(m: Moliya, fan_id, sana):
    """Fanning o‘z ulushlari; belgilanmagan bo‘lsa — umumiy ulushlar."""
    for fid in ([fan_id] if fan_id is None else [fan_id, None]):
        r = m.con.execute("""SELECT r.*, p.name FROM profit_rules r JOIN partners p ON p.id=r.partner_id
            WHERE r.subject_id IS ? AND r.status='tasdiqlangan' AND r.valid_from<=? AND (r.valid_to IS NULL OR r.valid_to>?)
            ORDER BY r.percent_bp DESC, p.id""", (fid, sana, sana)).fetchall()
        if r:
            return r, fid is None and fan_id is not None
    return [], False


def foyda(m: Moliya, d0, d1):
    from .reports import by_subject
    ustun = {"Rufat": "rufat", "Ilyos": "ilyos", "Sohib": "sohib", "Javohir": "javohir"}
    rows = []
    umumiy = {"kirim": 0, "chiqim": 0, "sof": 0}
    for s in by_subject(m, d0, d1):
        chiqim = s["bevosita_xarajat"] + s["umumiy_ulush"] + s["soliq"]
        if s["id"] is None:
            s_noaniq = s["target"] if s["fan"] != "Umumiy" else s_noaniq
        if s["id"] is None:                       # fani aniqlanmagan kirim va fanlarga bo‘linmagan xarajat bitta qatorda
            umumiy["kirim"] += s["sotuv"]
            umumiy["chiqim"] += chiqim
            umumiy["sof"] += s["sof"]
            continue
        if not (s["sotuv"] or chiqim):
            continue
        row = {"fan": s["fan"], "kirim": s["sotuv"], "chiqim": chiqim, "sof": s["sof"], "_id": s["id"],
               "_tafsil": {"Fanning o‘z xarajati": s["bevosita_xarajat"] + s["soliq"], "Umumiy xarajatdan ulushi": s["umumiy_ulush"]}}
        ulush = dict(rufat=0, ilyos=0, sohib=0, javohir=0, boshqa=0)
        q, umumiydan = qoidalar(m, s["id"], d1)
        for r in q:
            ulush[ustun.get(r["name"], "boshqa")] += max(s["sof"], 0) * r["percent_bp"] // 10000
        row.update(ulush, qolgan=s["sof"] - sum(ulush.values()))
        row["_foizlar"] = [[r["name"], r["percent_bp"], r["partner_id"]] for r in q]
        row["_umumiydan"] = umumiydan
        rows.append(row)
    if any(umumiy.values()):
        rows.append({"fan": "Fani aniqlanmagan", **umumiy, "rufat": 0, "ilyos": 0, "sohib": 0, "javohir": 0, "boshqa": 0,
                     "qolgan": umumiy["sof"], "_id": 0, "_foizlar": [],
                     "_tafsil": {"Fani topilmagan reklama": s_noaniq, "Sotuv bo‘lmagan oylardagi umumiy xarajat": umumiy["chiqim"] - s_noaniq}})
    for r in rows:
        r.update(_status="posted", _f={"fan": r["_id"]})
    jami = {k: sum(r[k] for r in rows) for k in ("kirim", "chiqim", "sof", "rufat", "ilyos", "sohib", "javohir", "boshqa", "qolgan")}
    rows.insert(0, {"fan": "Umumiy", **jami, "_id": -1, "_status": "posted", "_jami": True, "_foizlar": [], "_f": {"fan": -1}})
    return rows


def ulush_saqla(m: Moliya, fan_id, foizlar: dict, boshlanish: str):
    """Bitta fan (yoki umumiy) uchun ulushlarni almashtiradi. Eski qoida tarixda qoladi."""
    from .core import MoliyaError, _now
    dt.date.fromisoformat(boshlanish)
    toza = {int(p): int(bp) for p, bp in foizlar.items() if int(bp)}
    if any(m.partner(p)["kreditor"] for p in toza):
        raise MoliyaError("kreditorga_alohida_tolov")
    if any(bp < 0 for bp in toza.values()) or sum(toza.values()) > 10000:
        raise MoliyaError("ulushlar_100_foizdan_oshdi")
    if fan_id is not None and not m.con.execute("SELECT 1 FROM subjects WHERE id=?", (fan_id,)).fetchone():
        raise MoliyaError("fan_topilmadi")
    if not toza and fan_id is None:
        raise MoliyaError("kamida_bitta_ulush_kerak")
    for p in toza:
        m.partner(p)
    with m.tx():
        for r in m.con.execute("SELECT * FROM profit_rules WHERE subject_id IS ? AND (valid_to IS NULL OR valid_to>?)",
                               (fan_id, boshlanish)).fetchall():
            # Yangi sanadan keyin boshlanadigan eski qoida (valid_to = valid_from) umuman kuchga kirmaydi.
            m.con.execute("UPDATE profit_rules SET valid_to=? WHERE id=?", (max(boshlanish, r["valid_from"]), r["id"]))
            m.con.execute("INSERT INTO profit_rule_history(rule_id,action,percent_bp,at,actor) VALUES (?,?,?,?,?)",
                          (r["id"], "closed", r["percent_bp"], _now(), m.actor))
        for p, bp in toza.items():
            rid = m.con.execute("""INSERT INTO profit_rules(subject_id,partner_id,percent_bp,valid_from,status,source,approved_by,approved_at)
                VALUES (?,?,?,?,'tasdiqlangan','Panel: fan ulushlari',?,?)""", (fan_id, p, bp, boshlanish, m.actor, _now())).lastrowid
            m.con.execute("INSERT INTO profit_rule_history(rule_id,action,percent_bp,at,actor) VALUES (?,?,?,?,?)",
                          (rid, "approved", bp, _now(), m.actor))
        m.audit("fan_ulushlari", "profit_rules", None, fan_id=fan_id, foizlar=toza, boshlanish=boshlanish)


# ───────────────────────── umumiy interfeys ─────────────────────────
JADVAL = {"majburiyatlar": majburiyatlar, "chiqimlar": chiqimlar, "oldi_berdi": oldi_berdi, "ilyos_rufat": ilyos_rufat, "kirimlar": kirimlar,
          "kassalar": kassalar, "investitsiyalar": investitsiyalar, "hamkorlar": hamkorlar, "foyda": foyda}


def filtrlar(m: Moliya, nom: str) -> list[dict]:
    con = m.con
    fan = [[0, "Aniqlanmagan"]] + [[r["id"], r["name"]] for r in con.execute("SELECT id,name FROM subjects ORDER BY name")]
    kassa = [[r["id"], r["name"]] for r in con.execute("SELECT id,name FROM cash_accounts WHERE active=1 ORDER BY id")]
    hamkor = [[r["id"], r["name"]] for r in con.execute("SELECT id,name FROM partners WHERE kreditor=0 ORDER BY id")]
    chek = {"k": "chek", "t": "Chek", "opts": [["bor", "Cheki bor"], ["yoq", "Cheksiz"]]}
    kat = [[r["id"], r["name"]] for r in con.execute(
        "SELECT DISTINCT c.id,c.name FROM expense_categories c JOIN expense_records x ON x.category_id=c.id ORDER BY c.name")]
    return {
        "chiqimlar": [{"k": "kategoriya", "t": "Kategoriya", "opts": kat}, {"k": "fan", "t": "Fan", "opts": fan + [[-1, "Hamma fanlar uchun umumiy"]]},
                      {"k": "kassa", "t": "Kassa", "opts": kassa},
                      {"k": "tolov", "t": "To‘lov turi", "opts": [["plastik", "Plastik"], ["naqd", "Naqd"]]}, chek],
        "kirimlar": [{"k": "fan", "t": "Fan", "opts": fan}, {"k": "mahsulot", "t": "Mahsulot", "opts": [list(x) for x in TURLAR.items()]},
                     {"k": "holat", "t": "Holati", "opts": [[x, x] for x in ("To‘langan", "Kurs davom etmoqda", "Kurs boshlanmagan",
                      "Kurs tugagan", "Qisman qaytarilgan", "Qaytarilgan", "Tasdiq kutmoqda")]},
                     {"k": "manba", "t": "Manba", "opts": [["bot", "Bot sotuvi"], ["bank", "Bank"], ["qolda", "Qo‘lda"]]},
                     {"k": "kassa", "t": "Kassa", "opts": kassa}, chek],
        "oldi_berdi": [{"k": "hamkor", "t": "Kontragent", "opts": hamkor},
                       {"k": "tur", "t": "Turi", "opts": [["qarz", "Qarz va avans"], ["qaytim", "Qaytarilgan"], ["juftlik", "Hamkorlar o‘rtasida"]]}, chek],
        "ilyos_rufat": [{"k": "yonalish", "t": "Yo‘nalish", "opts": [["kirim", "Kirim"], ["chiqim", "Chiqim"]]},
                        {"k": "tur", "t": "Turi", "opts": [["biznes", "UZZEHN nomidan"], ["shaxsiy", "Shaxsiy hisob-kitob"]]}],
        "majburiyatlar": [{"k": "tur", "t": "Amal", "opts": [["qarz", "Olingan"], ["haq", "Foiz va komissiya"], ["tolov", "To‘lov"]]}],
        "kassalar": [{"k": "tur", "t": "Turi", "opts": [["bank", "Karta"], ["naqd", "Naqd"], ["hamkor", "Hamkor kassasi"], ["boshqa", "Boshqa"]]}],
        "investitsiyalar": [{"k": "tur", "t": "Turi", "opts": [["investitsiya", "Investitsiya"], ["mablag", "Biznesga kiritgan o‘z puli"]]}, {"k": "hamkor", "t": "Investor", "opts": hamkor}, {"k": "kassa", "t": "Kassa", "opts": kassa},
                            {"k": "holat", "t": "Holati", "opts": [["ochiq", "Qaytarilmagan"], ["yopilgan", "To‘liq qaytarilgan"]]}],
        "hamkorlar": [{"k": "rol", "t": "Roli", "opts": [["hamkor", "Hamkor"], ["ustoz", "Ustoz"], ["investor", "Investor"], ["xodim", "Xodim"], ["boshqa", "Boshqa"]]}],
        "foyda": [{"k": "fan", "t": "Fan", "opts": fan}]}[nom]


def eslatma(m: Moliya, nom: str, rows: list) -> str:
    if nom == "ilyos_rufat":
        out = "Hisob Ilyos tomonidan yuritiladi: Kirim — Rufatdan olgani, Chiqim — Rufatga bergani. «UZZEHN nomidan» berilgan pul Rufatning foyda avansi: u Ilyosga shaxsan qarz emas. "
        bosh = m.setting("ilyos_rufat_boshi")
        il, ru = _juft(m)
        if not m.con.execute("""SELECT 1 FROM pair_movements WHERE kind='opening' AND cancelled_at IS NULL AND
                from_partner_id IN (?,?) AND to_partner_id IN (?,?)""", (il, ru, il, ru)).fetchone():
            out += bosh or "Boshlang‘ich saldo hali kiritilmagan."
        return out
    if nom == "oldi_berdi":
        return "Qarz qoldig‘i — shu operatsiyadan keyin ikki tomon o‘rtasida qolgan qarz."
    if nom == "hamkorlar":
        return "Hisob boshidan bugungacha. Bergan − Olgan + Xarajat + Hisoblangan foyda − To‘langan foyda − Avans − UZZEHNdan olgan qarzi = Saldo. Musbat saldo hamkorga to‘lanadi; manfiy saldo — undagi avans yoki qarz, keyingi foydadan chegiriladi."
    if nom == "investitsiyalar":
        ochiq = sum(r["qoldiq"] for r in rows if r["_f"]["tur"] == "mablag")
        kishi = defaultdict(int)
        for r in rows:
            if r["_f"]["tur"] == "mablag" and r["qoldiq"]:
                kishi[r["investor"].split(" · ")[0]] += r["qoldiq"]
        bolak = ": " + ", ".join(f"{n} {f'{s // 100:,}'.replace(',', ' ')}" for n, s in sorted(kishi.items(), key=lambda x: -x[1])) + ". Bu raqam hamkorning umumiy saldosiga har kim bo‘yicha alohida solishtiriladi" if len(kishi) > 1 else ""
        return ("«O‘z puli» — hamkor biznes uchun o‘z kartasidan to‘lagan pul, oyma-oy. Qaytarilgani eng eski oydan yopiladi. "
                + (f"Qaytarilmagan {f'{ochiq // 100:,}'.replace(',', ' ')} so‘m hozircha UZZEHN qarzi hisoblanadi{bolak}; investitsiyaga aylantirish alohida qaror bilan bo‘ladi." if ochiq else ""))
    if nom == "majburiyatlar":
        return "Kreditor hamkor emas: foyda ulushi yo‘q. Asosiy qarz, foiz, komissiya va to‘lov alohida yuritiladi. Foiz va komissiya bank ko‘chirmasida ko‘rinmaydi, Uzum ilovasidagi jadvaldan kiritiladi."
    if nom == "kassalar":
        manfiy = [r["nomi"] for r in rows if r["saldo"] < 0]
        return f"{', '.join(manfiy)}: saldo manfiy. Kartaga bank ko‘chirmasida ko‘rinmagan yoki egasining o‘z puli tushgan." if manfiy else ""
    if nom == "foyda":
        out = ""
        r = m.con.execute(f"""SELECT COUNT(*) n, COALESCE(SUM(x.amount),0) s FROM expense_records x JOIN journal_entries e ON e.id=x.entry_id
            JOIN expense_categories k ON k.id=x.category_id LEFT JOIN fin_revenue_subjects mp ON mp.entry_id=e.id
            WHERE {_FAOL} AND e.status='posted' AND k.group_code='reklama' AND COALESCE(x.subject_id,mp.subject_id) IS NULL
            AND NOT EXISTS(SELECT 1 FROM fin_xarajat_ulush u WHERE u.entry_id=e.id)""").fetchone()
        if r["n"]:
            out = f"Fani aniqlanmagan reklama: {r['n']} ta, {f"{r['s'] // 100:,}".replace(",", " ")} so‘m. U fanlarga bo‘linmagan, «Fani aniqlanmagan» qatorida turadi. "
        if rows and rows[0]["sof"] <= 0 < sum(rows[0][k] for k in ("rufat", "ilyos", "sohib", "javohir", "boshqa")):
            out += "Diqqat: ayrim fanlar foydada, lekin umumiy natija zarar. Ulushlar hisob-kitob uchun, to‘lashga asos emas. "
        out += "Ulush tanlangan davrning umumiy natijasidan, davr oxiridagi foiz bilan hisoblanadi; to‘lov esa pastdagi oylik taqsimot bo‘yicha. "
        kech = -m.balance(m.acc("2100"))
        if kech:
            out += f"Kurs muddatiga qarab keyingi oylarga o‘tadigan kirim: {kech // 100:,} so‘m.".replace(",", " ")
        return out
    return ""


def jadval(m: Moliya, nom: str, d0: str, d1: str, q: str = "", filtr: dict = None, sort: str = None, teskari=False) -> dict:
    sarlavha, ustunlar = USTUNLAR[nom]
    hammasi = JADVAL[nom](m, d0, d1)
    rows = hammasi
    for k, v in (filtr or {}).items():
        if v in (None, ""):
            continue
        rows = [r for r in rows if (str(v) in map(str, r["_f"].get(k)) if isinstance(r["_f"].get(k), list)
                                    else str(r["_f"].get(k, "")) == str(v))]
    if q:
        s = q.casefold().strip()
        raqam = re.sub(r"[\s,.]", "", s)
        rows = [r for r in rows if s in " ".join(str(r.get(k) or "") for k, _, t in ustunlar if t not in ("pul", "chek")).casefold()
                or (raqam.isdigit() and any(raqam in str(abs(r.get(k) or 0) // 100) for k, _, t in ustunlar if t == "pul"))]
    if sort in {k for k, _, _ in ustunlar}:
        jami = [r for r in rows if r.get("_jami")]
        rows = jami + sorted((r for r in rows if not r.get("_jami")), key=lambda r: (
            r.get(sort) is None, int(re.search(r"\d+", r["kirim"])[0]) if sort == "kirim" and isinstance(r.get("kirim"), str) and re.search(r"№\d", r["kirim"]) else bool(r[sort]) if isinstance(r.get(sort), dict) else r.get(sort) if not isinstance(r.get(sort), str) else r[sort].casefold()), reverse=teskari)
    hisob = [r for r in rows if r["_status"] == "posted"]
    return {"nom": nom, "sarlavha": sarlavha, "ustunlar": [{"k": k, "t": t, "tur": x} for k, t, x in ustunlar],
            "qatorlar": rows, "jami": len(rows), "davr": [d0, d1], "eslatma": eslatma(m, nom, hammasi),
            "yigindi": {k: sum(r[k] for r in hisob) for k in YIGINDI.get(nom, [])},
            "kutmoqda": sum(r["_status"] == "draft" for r in rows)}


def excel(m: Moliya, nomlar: list[str], d0: str, d1: str, q: str = "", filtr: dict = None) -> bytes:
    import io
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for nom in nomlar:
        d = jadval(m, nom, d0, d1, q, filtr)
        ws = wb.create_sheet({"foyda": "Foyda taqsimoti"}.get(nom, d["sarlavha"])[:31])
        ws.append([f"UZZEHN · {d['sarlavha']} · {d0} — {d1}"])
        ws["A1"].font = Font(bold=True, size=13, color="0C112F")
        ws.append([u["t"] for u in d["ustunlar"]])
        for c in ws[2]:
            c.font, c.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="0C112F")
            c.alignment = Alignment(wrap_text=True, vertical="center")
        for r in d["qatorlar"]:
            qator = []
            for u in d["ustunlar"]:
                v = r.get(u["k"])
                if u["tur"] == "pul":
                    v = (v or 0) / 100
                elif u["tur"] == "chek":
                    v = "" if not v else v.get("havola") or v.get("matn") or "Bor (panelda ochiladi)"
                qator.append(v)
            ws.append(qator)
            for c, u in zip(ws[ws.max_row], d["ustunlar"]):
                if u["tur"] == "pul":
                    c.number_format = "#,##0.00"
                elif isinstance(c.value, str):
                    c.data_type = "s"             # formula sifatida o‘qilmasin
                if r.get("_jami"):
                    c.font = Font(bold=True)
        if d["yigindi"]:
            ws.append(["JAMI" if i == 0 and u["k"] not in d["yigindi"] else d["yigindi"][u["k"]] / 100 if u["k"] in d["yigindi"] else None
                       for i, u in enumerate(d["ustunlar"])])
            for c in ws[ws.max_row]:
                c.font = Font(bold=True)
                if isinstance(c.value, (int, float)):
                    c.number_format = "#,##0.00"
        for i, u in enumerate(d["ustunlar"], 1):
            eng = max([len(u["t"])] + [len(str(ws.cell(j, i).value or "")) for j in range(3, ws.max_row + 1)])
            ws.column_dimensions[get_column_letter(i)].width = max(10, min(42, eng + 3))
        ws.freeze_panes = "A3"
        ws.auto_filter.ref = f"A2:{get_column_letter(len(d['ustunlar']))}{max(2, 2 + d['jami'])}"
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
