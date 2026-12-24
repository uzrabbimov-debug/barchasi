"""Hisobotlar: dashboard, P&L, pul oqimi, fanlar, hamkorlar, kassalar, qarzlar; Excel va PDF eksport."""
from __future__ import annotations

import datetime as dt
import io
import json
from typing import Optional

from .core import Moliya, som, _today

EXPENSE_GROUPS = {"reklama": "Reklama", "ai_it": "AI va IT", "oylik": "Oylik va xizmat haqi",
                  "kontent": "Kontent", "soliq": "Soliq", "bank": "Bank", "boshqa": "Boshqa"}


def period(kind: str, ref: Optional[str] = None) -> tuple[str, str]:
    d = dt.date.fromisoformat(ref) if ref else dt.date.fromisoformat(_today())
    if kind == "kecha":
        return period("kun", (d - dt.timedelta(days=1)).isoformat())
    if kind == "otgan_hafta":
        return period("hafta", (d - dt.timedelta(days=7)).isoformat())
    if kind == "otgan_oy":
        return period("oy", (d.replace(day=1) - dt.timedelta(days=1)).isoformat())
    if kind == "kun":
        return d.isoformat(), d.isoformat()
    if kind == "hafta":
        s = d - dt.timedelta(days=d.weekday())
        return s.isoformat(), (s + dt.timedelta(days=6)).isoformat()
    if kind == "oy":
        s = d.replace(day=1)
        e = (s.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
        return s.isoformat(), e.isoformat()
    if kind == "yil":
        return f"{d.year}-01-01", f"{d.year}-12-31"
    raise ValueError(kind)


# Foydaga ta’sir qilmaydigan navbat bandlari: kartalararo o‘tkazma, chek nusxasi, shaxsiy, sozlama savollari.
_TASIRSIZ_TUR = {"personal": "shaxsiy", "receipt": "chek", "opening": "sozlama", "partner": "sozlama",
                 "pair": "sozlama", "rules": "sozlama"}
_TASIRSIZ_NOM = {"Ichki o‘tkazmani tekshirish": "o‘tkazma", "Hamkorga berilgan mablag'": "hamkorga berilgan",
                 "O'qituvchilar": "ustozga berilgan"}


def navbat_xulosa(queue: list, d0: str, d1: str) -> dict:
    """Navbatni ikkiga ajratadi: foydani o‘zgartirishi mumkin bo‘lganlar va hisobga kirmaydiganlar."""
    out = {"davr_soni": 0, "davr_summa": 0, "davr_chiqim": 0, "jami_soni": 0, "jami_summa": 0, "hisobga_kirmaydi": {}}
    for g in queue:
        nom = _TASIRSIZ_TUR.get(g["kind"]) or _TASIRSIZ_NOM.get(g["label"])
        for i in g["items"]:
            if nom:
                x = out["hisobga_kirmaydi"].setdefault(nom, {"soni": 0, "summa": 0})
                x["soni"] += 1
                x["summa"] += i["amount"]
                continue
            out["jami_soni"] += 1
            out["jami_summa"] += i["amount"]
            if i.get("date") and d0 <= i["date"][:10] <= d1:
                out["davr_soni"] += 1
                out["davr_summa"] += i["amount"]
                kirim = i.get("signed", 0) > 0 or g["label"] == "Sotuv tushumi"
                out["davr_chiqim"] += 0 if kirim else i["amount"]
    return out


def hamkor_saldo(m):
    """Bosh sahifa va Hamkorlar jadvali bitta hisobdan: + hamkorga to‘lanadi, − hamkor qarzdor."""
    from .jadvallar import hamkorlar
    return [[r["hamkor"], r["saldo"]] for r in hamkorlar(m)]


def dashboard(m: Moliya, d0: str, d1: str) -> dict:
    c = m.con
    pnl = m.pnl(d0, d1, all_subjects=True)
    cash = m.cash_summary()
    inv = c.execute("SELECT COALESCE(SUM(amount-returned),0) s FROM investments i JOIN journal_entries e ON e.id=i.entry_id WHERE e.reversed_by_id IS NULL").fetchone()["s"]
    partners = partner_balances(m)
    debt = loans_report(m)
    recv = sum(r["qoldiq"] for r in debt if r["direction"] == "berilgan")
    pay = sum(r["qoldiq"] for r in debt if r["direction"] == "olingan")
    groups = expense_by_group(m, d0, d1)
    sales_n = c.execute("SELECT COUNT(*) n FROM revenue_records r JOIN journal_entries e ON e.id=r.entry_id "
                        "WHERE e.status='posted' AND e.reversed_by_id IS NULL AND e.entry_date BETWEEN ? AND ?", (d0, d1)).fetchone()["n"]
    active = c.execute("SELECT COUNT(DISTINCT COALESCE(tg_id, phone, customer_name)) n FROM revenue_records "
                       "WHERE sub_status='faol' AND (course_end IS NULL OR course_end>=date('now'))").fetchone()["n"]
    from .confirmations import pending
    queue = pending(m)
    waiting = [item for group in queue for item in group["items"]]
    pending_count = len(waiting)
    pending_amount = sum(item["amount"] for item in waiting)
    draft_effect = c.execute("""SELECT COALESCE(SUM(l.credit-l.debit),0) FROM journal_lines l
        JOIN journal_entries e ON e.id=l.entry_id JOIN accounts a ON a.id=l.account_id
        WHERE e.status='draft' AND a.type IN ('revenue','expense') AND e.entry_date BETWEEN ? AND ?""", (d0, d1)).fetchone()[0]
    estimated = pnl["net"] + draft_effect + sum(
        item["signed"] for item in waiting if not item.get("entry_id")
        and item.get("suggestion") in ("cashback", "kirim_sotuv", "chiqim")
        and item.get("date") and d0 <= item["date"] <= d1)
    month_start, month_end = period("oy")
    current_month = m.pnl(month_start, month_end, all_subjects=True)
    current_month["bank_malumoti_yoq"] = [bank for bank in ("TBC", "Uzum Bank") if not c.execute(
        "SELECT 1 FROM bank_transactions WHERE bank=? AND txn_date BETWEEN ? AND ? LIMIT 1",
        (bank, month_start, month_end)).fetchone()]
    return {"davr": [d0, d1], "daromad": pnl["revenue"], "xarajat": pnl["expenses"] + pnl["taxes"],
            "sof_foyda": pnl["net"], "jami_sof_foyda": m.pnl("2000-01-01", "2999-12-31", all_subjects=True)["net"], "taxminiy_sof_foyda": estimated, "tasdiq_kutayotgan_summa": pending_amount, "kassalar_qoldigi": sum(x["saldo"] for x in cash), "kassalar": cash,
            "investitsiya": inv, "olinadigan_qarz": recv, "tolanadigan_qarz": pay,
            "reklama": groups.get("reklama", 0), "ai_it": groups.get("ai_it", 0), "sotuvlar_soni": sales_n,
            "faol_oquvchilar": active, "tasdiqlanmagan": pending_count, "navbat": navbat_xulosa(queue, d0, d1),
            "grafik_oylar": monthly_series(m, d1), "fanlar": by_subject(m, d0, d1),
            "xarajat_guruhlari": groups, "hamkorlar": partners, "hamkor_saldo": hamkor_saldo(m), "savol_guruh": c.execute("SELECT COUNT(DISTINCT COALESCE(guruh,kalit)) FROM tarix_reyestr WHERE holat='ochiq'").fetchone()[0], "savollar": c.execute("SELECT COUNT(*) FROM tarix_reyestr WHERE holat='ochiq'").fetchone()[0],
            "bugun": cash_flow(m, *period("kun")), "hafta": cash_flow(m, *period("hafta")),
            "oy": current_month,
            "cheklar_kutilmoqda": c.execute("SELECT COUNT(*) FROM receipts WHERE status IN ('loyiha','moslandi')").fetchone()[0]}


def davr_xulosa(m: Moliya, d0: str, d1: str) -> dict:
    """Bot hisoboti: kirim, xarajat, foyda va bitta odam narxi (barcha xarajat ÷ to‘lagan odamlar)."""
    pnl = m.pnl(d0, d1, all_subjects=True)
    xarajat = pnl["expenses"] + pnl["taxes"]
    odam = "COALESCE('t'||r.tg_id,'c'||r.customer_id,'p'||r.phone,'r'||r.id)"
    s = m.con.execute(f"""SELECT COUNT(*) n, COUNT(DISTINCT {odam}) odam,
            COALESCE(SUM(r.tg_id IS NULL AND r.customer_id IS NULL AND r.phone IS NULL),0) nomalum
            FROM revenue_records r JOIN journal_entries e ON e.id=r.entry_id
            WHERE e.status='posted' AND e.reversed_by_id IS NULL AND e.entry_date BETWEEN ? AND ?""", (d0, d1)).fetchone()
    b = m.con.execute("""SELECT COUNT(*) n, COALESCE(-SUM(amount),0) s FROM bank_transactions
            WHERE amount<0 AND status IN ('kutilmoqda','moslandi') AND txn_date BETWEEN ? AND ?""", (d0, d1)).fetchone()
    oxirgi = {r["bank"]: r["d"] for r in m.con.execute(
        "SELECT bank, MAX(txn_date) d FROM bank_transactions GROUP BY bank")}
    fanlar = [{"fan": f["fan"], "sotuv": f["sotuv"], "soni": f["soni"], "sof": f["sof"],
               "narx": (f["bevosita_xarajat"] + f["soliq"] + f["umumiy_ulush"]) // f["soni"]
               if f["soni"] and f["id"] is not None else None}
              for f in by_subject(m, d0, d1) if f["sotuv"]]
    return {"kirim": pnl["revenue"], "xarajat": xarajat, "foyda": pnl["net"], "sotuv_soni": s["n"], "odam": s["odam"],
            "nomalum": s["nomalum"], "odam_narxi": xarajat // s["odam"] if s["odam"] else None,
            "belgilanmagan": b["n"], "belgilanmagan_summa": b["s"], "bank_oxirgi": oxirgi,
            "guruhlar": expense_by_group(m, d0, d1), "fanlar": fanlar}


def expense_by_group(m: Moliya, d0, d1) -> dict:
    out: dict = {}
    for r in m.con.execute(
            """SELECT COALESCE(c.group_code,'boshqa') g, SUM(l.debit-l.credit) s FROM journal_lines l
               JOIN journal_entries e ON e.id=l.entry_id JOIN accounts a ON a.id=l.account_id
               LEFT JOIN expense_categories c ON c.id=l.category_id
               WHERE e.status='posted' AND a.type='expense' AND e.entry_date BETWEEN ? AND ? GROUP BY g""", (d0, d1)):
        out[r["g"]] = r["s"]
    return out


def expense_by_category(m: Moliya, d0, d1) -> list[dict]:
    return [dict(r) for r in m.con.execute(
        """SELECT COALESCE(c.name,'Kategoriyasiz') kategoriya, c.group_code guruh, SUM(l.debit-l.credit) summa
           FROM journal_lines l JOIN journal_entries e ON e.id=l.entry_id JOIN accounts a ON a.id=l.account_id
           LEFT JOIN expense_categories c ON c.id=l.category_id
           WHERE e.status='posted' AND a.type='expense' AND e.entry_date BETWEEN ? AND ?
           GROUP BY c.id ORDER BY summa DESC""", (d0, d1))]


def monthly_series(m: Moliya, until: str, months: int = 12) -> list[dict]:
    end = dt.date.fromisoformat(until).replace(day=1)
    out = []
    bank_coverage = {bank: {row[0] for row in m.con.execute(
        "SELECT DISTINCT substr(txn_date,1,7) FROM bank_transactions WHERE bank=?", (bank,))}
        for bank in ("TBC", "Uzum Bank")}
    for i in range(months - 1, -1, -1):
        y, mo = end.year, end.month - i
        while mo <= 0:
            y, mo = y - 1, mo + 12
        s = dt.date(y, mo, 1)
        e = (s.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
        p = m.pnl(s.isoformat(), e.isoformat(), all_subjects=True)
        cf = cash_flow(m, s.isoformat(), e.isoformat())
        key = s.strftime("%Y-%m")
        missing = [bank for bank, months_with_data in bank_coverage.items() if key not in months_with_data]
        known = len(missing) < len(bank_coverage)
        expenses = p["expenses"] + p["taxes"]
        out.append({"oy": key, "qamrov": known, "bank_malumoti_yoq": missing,
                    "daromad": p["revenue"] if known and (p["revenue"] or "TBC" not in missing) else None,
                    "xarajat": expenses if known and (expenses or "Uzum Bank" not in missing) else None, "foyda": p["net"] if known else None,
                    "pul_kirim": cf["kirim"] if known else None, "pul_chiqim": cf["chiqim"] if known else None})
    return out


def _noaniq_reklama(m: Moliya, d0, d1) -> int:
    """Qaysi fanniki ekani aniqlanmagan reklama: fanlarga taqsimlanmaydi, alohida qatorda turadi."""
    # Bekor yozuvi o‘z sanasida ayriladi: yopilgan oyning natijasi keyin o‘zgarmaydi
    return m.con.execute("""SELECT COALESCE(SUM(CASE WHEN e.id=x.entry_id THEN x.amount+x.bank_fee ELSE -(x.amount+x.bank_fee) END),0) FROM expense_records x
        JOIN journal_entries e ON e.id=x.entry_id OR e.reverses_id=x.entry_id JOIN expense_categories k ON k.id=x.category_id
        LEFT JOIN fin_revenue_subjects mp ON mp.entry_id=x.entry_id WHERE k.group_code='reklama' AND e.status='posted'
        AND COALESCE(x.subject_id,mp.subject_id) IS NULL AND NOT EXISTS(SELECT 1 FROM fin_xarajat_ulush u WHERE u.entry_id=x.entry_id) AND e.entry_date BETWEEN ? AND ?""", (d0, d1)).fetchone()[0]


def _oylar(m: Moliya, d0, d1):
    """Davr ichidagi yozuvi bor oylar: [(birinchi kun, oxirgi kun)], davr chegarasidan chiqmaydi."""
    out = []
    for r in m.con.execute("SELECT DISTINCT substr(entry_date,1,7) oy FROM journal_entries WHERE status='posted' AND entry_date BETWEEN ? AND ? ORDER BY 1", (d0, d1)).fetchall():
        b = (dt.date.fromisoformat(r["oy"] + "-28") + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
        out.append((max(r["oy"] + "-01", d0), min(b.isoformat(), d1)))
    return out


def by_subject(m: Moliya, d0, d1) -> list[dict]:
    """Fanlar bo‘yicha: bevosita daromad/xarajat + umumiy xarajat ulushi (sozlamadagi usul bilan)."""
    c = m.con
    subjects = c.execute("SELECT id,name FROM subjects ORDER BY id").fetchall()
    pg = m.pnl(d0, d1, None)            # fanga bog‘lanmagan (umumiy) qatorlar
    noaniq = _noaniq_reklama(m, d0, d1)
    general = pg["expenses"] + pg["taxes"] - noaniq
    method = m.setting("umumiy_taqsimot", "yoq")   # yoq | daromad_ulushi | teng
    rows = []
    for s in [*subjects, {"id": None, "name": "Fan aniqlanmagan"}]:
        unknown = s["id"] is None
        p = ({"revenue": pg["revenue"], "expenses": noaniq, "taxes": 0, "net": pg["revenue"] - noaniq}
             if unknown else m.pnl(d0, d1, s["id"]))
        mix = {r["t"]: r["s"] for r in c.execute(
            """SELECT COALESCE(r.product_type,'boshqa') t, SUM(r.total) s FROM revenue_records r
               JOIN journal_entries e ON e.id=r.entry_id LEFT JOIN fin_revenue_subjects mp ON mp.entry_id=e.id WHERE e.status='posted' AND COALESCE(r.subject_id,mp.subject_id) IS ?
               AND e.reversed_by_id IS NULL AND e.entry_date BETWEEN ? AND ? GROUP BY t""", (s["id"], d0, d1))}
        n = c.execute("SELECT COUNT(*) n FROM revenue_records r JOIN journal_entries e ON e.id=r.entry_id LEFT JOIN fin_revenue_subjects mp ON mp.entry_id=e.id "
                      "WHERE e.status='posted' AND e.reversed_by_id IS NULL AND COALESCE(r.subject_id,mp.subject_id) IS ? AND e.entry_date BETWEEN ? AND ?",
                      (s["id"], d0, d1)).fetchone()["n"]
        grp = {} if unknown else {r["g"]: r["s"] for r in c.execute(
            """SELECT COALESCE(cat.group_code,'boshqa') g, SUM(l.debit-l.credit) s FROM journal_lines l
               JOIN journal_entries e ON e.id=l.entry_id JOIN accounts a ON a.id=l.account_id
               LEFT JOIN expense_categories cat ON cat.id=l.category_id
               LEFT JOIN fin_revenue_subjects mp ON mp.entry_id=COALESCE(e.reverses_id,e.id)
               WHERE e.status='posted' AND a.type='expense' AND COALESCE(l.subject_id,mp.subject_id)=? AND e.entry_date BETWEEN ? AND ? GROUP BY g""", (s["id"], d0, d1))}
        grp["reklama"] = noaniq if unknown else grp.get("reklama", 0) + c.execute("""SELECT COALESCE(SUM(u.amount),0) FROM fin_xarajat_ulush u JOIN journal_entries e ON e.id=u.entry_id
            WHERE u.subject_id=? AND e.status='posted' AND e.reversed_by_id IS NULL AND e.entry_date BETWEEN ? AND ?""", (s["id"], d0, d1)).fetchone()[0]
        rows.append({"id": s["id"], "fan": s["name"], "sotuv": p["revenue"], "soni": n,
                     "kurs": mix.get("kurs", 0), "qollanma": mix.get("kitob", 0) + mix.get("qollanma", 0),
                     "mock": mix.get("mock", 0), "obuna": mix.get("obuna", 0), "bevosita_xarajat": p["expenses"],
                     "target": grp.get("reklama", 0), "oqituvchi": grp.get("oylik", 0), "soliq": p["taxes"],
                     "umumiy_ulush": 0, "sof": p["net"]})
    tashqari = set((m.setting("umumiy_taqsimot_tashqari") or "").split(","))    # masalan, matematika alohida yuritiladi
    # Umumiy xarajat oyma-oy bo‘linadi: har oyning xarajati o‘sha oyda sotuvi bo‘lgan fanlarga tushadi, shuning uchun
    # oylik taqsimotlar yig‘indisi umumiy jadvalga tiyinigacha teng. Hech qaysi fanda sotuv bo‘lmagan oy bo‘linmay qoladi.
    if method != "yoq":
        fan = {r["id"]: r for r in rows if r["id"] is not None and str(r["id"]) not in tashqari}
        for a, b in _oylar(m, d0, d1):
            g = m.pnl(a, b, None)
            g = g["expenses"] + g["taxes"] - _noaniq_reklama(m, a, b)
            sotuv = [(i, s) for i, s in ((i, m.pnl(a, b, i)["revenue"]) for i in fan) if s > 0]
            if not g or not sotuv:
                continue
            tot, berildi = sum(s for _, s in sotuv), 0
            for n, (i, s) in enumerate(sotuv):
                x = g - berildi if n == len(sotuv) - 1 else g * s // tot if method == "daromad_ulushi" else g // len(sotuv)   # tiyin qoldig‘i oxirgisiga
                berildi += x
                fan[i]["umumiy_ulush"] += x
                fan[i]["sof"] -= x
    shared = sum(r["umumiy_ulush"] for r in rows)
    rows.append({"id": None, "fan": "Umumiy", "sotuv": 0, "soni": 0, "kurs": 0,
                 "qollanma": 0, "mock": 0, "obuna": 0, "bevosita_xarajat": pg["expenses"] - noaniq,
                 "target": 0, "oqituvchi": 0, "soliq": pg["taxes"], "umumiy_ulush": -shared,
                 "sof": -general + shared})
    for r in rows:
        r["rentabellik"] = round(r["sof"] * 100 / r["sotuv"], 1) if r["sotuv"] else None
    return rows


def cash_flow(m: Moliya, d0, d1) -> dict:
    """Pul oqimi: faqat kassa hisoblari harakati, ichki o‘tkazmalarsiz."""
    r = m.con.execute(
        """SELECT COALESCE(SUM(l.debit),0) kirim, COALESCE(SUM(l.credit),0) chiqim FROM journal_lines l
           JOIN journal_entries e ON e.id=l.entry_id WHERE e.status='posted' AND l.cash_account_id IS NOT NULL
           AND COALESCE((SELECT kind FROM journal_entries WHERE id=e.reverses_id),e.kind) NOT IN ('otkazma','boshlangich_qoldiq') AND e.entry_date BETWEEN ? AND ?""", (d0, d1)).fetchone()
    by_kind = [dict(x) for x in m.con.execute(
        """SELECT e.kind tur, SUM(l.debit) kirim, SUM(l.credit) chiqim FROM journal_lines l
           JOIN journal_entries e ON e.id=l.entry_id WHERE e.status='posted' AND l.cash_account_id IS NOT NULL
           AND COALESCE((SELECT kind FROM journal_entries WHERE id=e.reverses_id),e.kind) NOT IN ('otkazma','boshlangich_qoldiq') AND e.entry_date BETWEEN ? AND ? GROUP BY e.kind""",
        (d0, d1))]
    return {"kirim": r["kirim"], "chiqim": r["chiqim"], "sof": r["kirim"] - r["chiqim"], "turlar": by_kind}


def partner_balances(m: Moliya) -> list[dict]:
    """Hamkorlar saldosi. Yagona formula: jadvallar.hamkor_hisobi (kassalari bilan birga). Bu yerda musbat `bal` — hamkor qarzdor."""
    from .jadvallar import hamkor_hisobi
    out = []
    for p in m.con.execute("SELECT * FROM partners WHERE kreditor=0 ORDER BY id").fetchall():
        h = hamkor_hisobi(m, p)
        bal = -h["saldo"]
        cap = m.con.execute("SELECT COALESCE(SUM(amount),0) s FROM investments i JOIN journal_entries e ON e.id=i.entry_id WHERE i.partner_id=? AND e.reversed_by_id IS NULL",
                            (p["id"],)).fetchone()["s"]
        spent = m.con.execute("SELECT COALESCE(SUM(amount+bank_fee),0) s FROM expense_records x JOIN journal_entries e "
                              "ON e.id=x.entry_id WHERE e.status='posted' AND e.reversed_by_id IS NULL AND x.paid_by_partner_id=?",
                              (p["id"],)).fetchone()["s"]
        prof = m.con.execute("SELECT COALESCE(SUM(s.amount),0) a, COALESCE(SUM(s.paid),0) p FROM profit_shares s "
                             "JOIN profit_distributions d ON d.id=s.distribution_id WHERE d.status='tasdiqlangan' "
                             "AND s.partner_id=?", (p["id"],)).fetchone()
        lo, taken = {}, 0
        for loan in m.con.execute("""SELECT l.id,l.direction FROM loans l JOIN journal_entries e ON e.id=l.entry_id
                                     WHERE l.partner_id=? AND e.reversed_by_id IS NULL""", (p["id"],)):
            lo[loan["direction"]] = lo.get(loan["direction"], 0) + m.loan_outstanding(loan["id"])
        paid = m.con.execute("""SELECT COALESCE(SUM(CASE WHEN c.name='Oylik' OR c.name='O‘qituvchilar' THEN x.amount ELSE 0 END),0) salary,
                                       COALESCE(SUM(CASE WHEN c.name='Xizmat haqi' THEN x.amount ELSE 0 END),0) service
                                FROM expense_records x JOIN journal_entries e ON e.id=x.entry_id
                                JOIN expense_categories c ON c.id=x.category_id
                                WHERE e.status='posted' AND e.reversed_by_id IS NULL AND x.to_whom=?""",
                             (p["name"],)).fetchone()
        taken = h["olgan"]
        out.append({"id": p["id"], "ism": p["name"], "rol": p["role"], "investitsiya": cap,
                    "shaxsiy_xarajat": spent, "bergan_qarz": lo.get("olingan", 0), "olgan_qarz": lo.get("berilgan", 0),
                    "olgan_mablag": taken, "oylik": paid["salary"], "xizmat_haqi": paid["service"],
                    "qolgan_majburiyat": max(0, -bal), "qolgan_foyda": prof["a"] - prof["p"],
                    "hisoblangan_foyda": prof["a"], "tolangan_foyda": prof["p"], "saldo": -bal,
                    "izoh": (f"{p['name']} biznesdan {som(bal)} so‘m qarzdor" if bal > 0 else
                             f"Biznes {p['name']}ga {som(-bal)} so‘m qarzdor" if bal < 0 else "Hisob teng")})
    return out


def partner_statement(m: Moliya, pid: int) -> list[dict]:
    """Ilyos–Rufat kabi sahifa: har operatsiyadan keyin joriy saldo."""
    p = m.partner(pid)
    run = 0
    out = []
    for r in m.con.execute(
            """SELECT e.id, e.entry_date, e.kind, e.memo, l.debit, l.credit FROM journal_lines l
               JOIN journal_entries e ON e.id=l.entry_id WHERE e.status='posted' AND l.account_id=?
               ORDER BY e.entry_date, e.id""", (p["account_id"],)):
        run += r["debit"] - r["credit"]
        out.append({"id": r["id"], "sana": r["entry_date"], "operatsiya": r["kind"], "maqsad": r["memo"],
                    "biz_berdik": r["debit"], "biz_oldik": r["credit"], "saldo": run,
                    "saldo_izoh": (f"{p['name']} qarzdor" if run > 0 else "Biznes qarzdor" if run < 0 else "teng")})
    return out


def pair_statement(m, first, second, d0=None, d1=None):
    a, b = m.partner(first), m.partner(second)
    if first == second:
        raise ValueError("ikki_turli_hamkor_kerak")
    rows = []
    run = 0
    confirmed = False
    for row in m.con.execute("""SELECT * FROM pair_movements WHERE cancelled_at IS NULL AND (
                                (from_partner_id=? AND to_partner_id=?) OR (from_partner_id=? AND to_partner_id=?)
                                ) ORDER BY entry_date,id""", (first, second, second, first)):
        r = dict(row)
        confirmed |= r["kind"] == "opening"
        debit = r["from_partner_id"] == first
        run += r["amount"] if debit else -r["amount"]
        if (d0 and r["entry_date"] < d0) or (d1 and r["entry_date"] > d1):
            continue
        r.update(kirim=0 if debit else r["amount"], chiqim=r["amount"] if debit else 0, saldo=run,
                 saldo_izoh=f"{b['name']} {a['name']}ga qarzdor" if run > 0 else
                            f"{a['name']} {b['name']}ga qarzdor" if run < 0 else "Hisob teng")
        rows.append(r)
    return {"qatorlar": rows, "ochilish_tasdiqlangan": confirmed,
            "izoh": "Boshlang‘ich saldo va yo‘nalish tasdiqlanishi kerak" if not confirmed else ""}


def loans_report(m: Moliya) -> list[dict]:
    out = []
    for r in m.con.execute("""SELECT l.*, p.name kontragent,
                              (SELECT cash_account_id FROM journal_lines WHERE entry_id=e.id AND cash_account_id IS NOT NULL
                               LIMIT 1) cash_account_id
                              FROM loans l JOIN partners p ON p.id=l.partner_id
                              JOIN journal_entries e ON e.id=l.entry_id WHERE e.status='posted'
                              AND e.reversed_by_id IS NULL ORDER BY l.issued_at DESC"""):
        item = dict(r)
        item["qoldiq"] = m.loan_outstanding(r["id"])
        item["qaytarilgan"] = item["principal"] - item["qoldiq"]
        item["holat"] = "ochiq" if item["qoldiq"] else "yopilgan"
        out.append(item)
    return out


def marketing_kpi(m: Moliya, d0, d1) -> list[dict]:
    return [dict(r) for r in m.con.execute(
        """SELECT campaign, subject_id, SUM(spend_minor) sarf, currency, SUM(impressions) korishlar,
           SUM(clicks) kliklar, SUM(leads) murojaatlar, SUM(sales) sotuvlar,
           CASE WHEN SUM(clicks)>0 THEN SUM(spend_minor)*1.0/SUM(clicks) END cpc,
           CASE WHEN SUM(leads)>0 THEN SUM(spend_minor)*1.0/SUM(leads) END cpl,
           CASE WHEN SUM(sales)>0 THEN SUM(spend_minor)*1.0/SUM(sales) END cac
           FROM marketing_spend WHERE day BETWEEN ? AND ? GROUP BY campaign, currency ORDER BY sarf DESC""", (d0, d1))]


def journal(m: Moliya, d0, d1, status=None, limit=500) -> list[dict]:
    q = ("SELECT e.*, (SELECT SUM(debit) FROM journal_lines WHERE entry_id=e.id) summa FROM journal_entries e "
         "WHERE e.entry_date BETWEEN ? AND ?")
    args = [d0, d1]
    if status:
        q += " AND e.status=?"
        args.append(status)
    q += " ORDER BY e.entry_date DESC, e.id DESC LIMIT ?"
    args.append(limit)
    return [dict(r) for r in m.con.execute(q, args)]


# ─────────────────────────── eksport ───────────────────────────
REPORTS = {
    "pnl": "P&L (foyda va zarar)", "pul_oqimi": "Pul oqimi", "fanlar": "Fanlar bo‘yicha",
    "hamkorlar": "Hamkorlar", "kassalar": "Kassalar", "qarzlar": "Qarzdorlik", "jurnal": "Jurnal",
    "xarajatlar": "Xarajat kategoriyalari", "marketing": "Marketing KPI",
}


def report_rows(m: Moliya, name: str, d0: str, d1: str) -> tuple[list[str], list[list]]:
    if name == "pnl":
        p = m.pnl(d0, d1, all_subjects=True)
        return ["Ko‘rsatkich", "So‘m"], [["Daromad", p["revenue"] / 100], ["Xarajat", p["expenses"] / 100],
                                         ["Soliq", p["taxes"] / 100], ["Sof foyda", p["net"] / 100]]
    if name == "pul_oqimi":
        cf = cash_flow(m, d0, d1)
        return ["Tur", "Kirim", "Chiqim"], [[t["tur"], t["kirim"] / 100, t["chiqim"] / 100] for t in cf["turlar"]] + \
            [["JAMI", cf["kirim"] / 100, cf["chiqim"] / 100]]
    if name == "fanlar":
        rows = by_subject(m, d0, d1)
        h = ["Fan", "Sotuv", "Soni", "Kurs", "Qo‘llanma", "Mock", "Obuna", "Bevosita xarajat", "Target",
             "O‘qituvchi", "Umumiy ulush", "Soliq", "Sof foyda", "Rentabellik %"]
        return h, [[r["fan"], r["sotuv"] / 100, r["soni"], r["kurs"] / 100, r["qollanma"] / 100, r["mock"] / 100,
                    r["obuna"] / 100, r["bevosita_xarajat"] / 100, r["target"] / 100, r["oqituvchi"] / 100,
                    r["umumiy_ulush"] / 100, r["soliq"] / 100, r["sof"] / 100, r["rentabellik"]] for r in rows]
    if name == "hamkorlar":
        rows = partner_balances(m)
        return ["Hamkor", "Investitsiya", "Shaxsiy xarajat", "Hisoblangan foyda", "To‘langan foyda", "Saldo", "Izoh"], \
            [[r["ism"], r["investitsiya"] / 100, r["shaxsiy_xarajat"] / 100, r["hisoblangan_foyda"] / 100,
              r["tolangan_foyda"] / 100, r["saldo"] / 100, r["izoh"]] for r in rows]
    if name == "kassalar":
        rows = m.cash_summary()
        return ["Kassa", "Boshlang‘ich", "Kirim", "Chiqim", "Ichki o‘tkazma", "Saldo", "Bankdagi", "Tafovut"], \
            [[r["name"], r["opening"] / 100, r["kirim"] / 100, r["chiqim"] / 100, r["ichki"] / 100, r["saldo"] / 100,
              (r["bank_balance"] or 0) / 100 if r["bank_balance"] is not None else "",
              r["tafovut"] / 100 if r["tafovut"] is not None else ""] for r in rows]
    if name == "qarzlar":
        rows = loans_report(m)
        return ["Yo‘nalish", "Kontragent", "Tur", "Summa", "Qaytarilgan", "Qoldiq", "Sana", "Muddat", "Maqsad"], \
            [[r["direction"], r["kontragent"], r["kind"], r["principal"] / 100, r["qaytarilgan"] / 100,
              r["qoldiq"] / 100, r["issued_at"], r["due_at"] or "", r["purpose"] or ""] for r in rows]
    if name == "xarajatlar":
        rows = expense_by_category(m, d0, d1)
        return ["Kategoriya", "Guruh", "Summa"], [[r["kategoriya"], r["guruh"] or "", r["summa"] / 100] for r in rows]
    if name == "marketing":
        rows = marketing_kpi(m, d0, d1)
        return ["Kampaniya", "Sarf", "Valyuta", "Ko‘rishlar", "Kliklar", "Murojaatlar", "Sotuvlar"], \
            [[r["campaign"], r["sarf"] / 100, r["currency"], r["korishlar"], r["kliklar"], r["murojaatlar"],
              r["sotuvlar"]] for r in rows]
    if name == "jurnal":
        rows = journal(m, d0, d1)
        return ["ID", "Sana", "Tur", "Izoh", "Holat", "Summa", "Manba"], \
            [[r["id"], r["entry_date"], r["kind"], r["memo"], r["status"], (r["summa"] or 0) / 100, r["source"]]
             for r in rows]
    raise ValueError("hisobot_nomi_notogri")



def to_xlsx(m: Moliya, names: list[str], d0: str, d1: str) -> bytes:
    return tables_xlsx([(REPORTS[n], *report_rows(m, n, d0, d1)) for n in names], d0, d1)


def toliq_xlsx(m: Moliya, d0: str, d1: str) -> bytes:
    """Bitta davr bo‘yicha to‘liq Excel: xulosa, har bir kirim va xarajat, fanlar, kassalar, belgilanmaganlar."""
    from .confirmations import pending
    x = davr_xulosa(m, d0, d1)
    queue = pending(m)
    n = navbat_xulosa(queue, d0, d1)
    xulosa = [["Kirim, so‘m", x["kirim"] / 100], ["Xarajat, so‘m", x["xarajat"] / 100],
              ["Sof foyda, so‘m", x["foyda"] / 100], ["To‘lovlar soni", x["sotuv_soni"]],
              ["To‘lagan odamlar", x["odam"]],
              ["Bitta odam narxi, so‘m", x["odam_narxi"] / 100 if x["odam_narxi"] is not None else "—"],
              ["Belgilanmagan yozuvlar soni", n["davr_soni"]], ["Belgilanmagan summa, so‘m", n["davr_summa"] / 100]]
    xulosa += [[f"{b} ko‘chirmasi shu kungacha", d] for b, d in sorted(x["bank_oxirgi"].items())]
    kirim = [[r["d"], r["fan"] or "Aniqlanmagan", r["nom"] or "", r["mijoz"] or "", r["kassa"] or "", r["s"] / 100]
             for r in m.con.execute("""SELECT e.entry_date d, s.name fan, r.product_name nom, r.customer_name mijoz,
                 k.name kassa, r.total s FROM revenue_records r JOIN journal_entries e ON e.id=r.entry_id
                 LEFT JOIN subjects s ON s.id=r.subject_id LEFT JOIN cash_accounts k ON k.id=r.cash_account_id
                 WHERE e.status='posted' AND e.reversed_by_id IS NULL AND e.reverses_id IS NULL
                 AND e.entry_date BETWEEN ? AND ? ORDER BY e.entry_date, r.id""", (d0, d1))]
    xarajat = [[r["d"], f"{r['kat'] or 'Xarajat'}, karta to‘lovi" if (r["title"] or "").startswith("Оплата") else r["title"], r["kat"] or "Kategoriyasiz", r["fan"] or "Umumiy", r["kimga"] or "",
                r["kassa"] or r["hamkor"] or "", r["s"] / 100]
               for r in m.con.execute("""SELECT e.entry_date d, x.title, c.name kat, s.name fan, x.to_whom kimga,
                   k.name kassa, p.name hamkor, x.amount + COALESCE(x.bank_fee,0) s
                   FROM expense_records x JOIN journal_entries e ON e.id=x.entry_id
                   LEFT JOIN expense_categories c ON c.id=x.category_id LEFT JOIN subjects s ON s.id=x.subject_id
                   LEFT JOIN cash_accounts k ON k.id=x.cash_account_id LEFT JOIN partners p ON p.id=x.paid_by_partner_id
                   WHERE e.status='posted' AND e.reversed_by_id IS NULL AND e.reverses_id IS NULL
                   AND e.entry_date BETWEEN ? AND ? ORDER BY e.entry_date, x.id""", (d0, d1))]
    # sotuv/xarajat kartochkasi yo‘q qatorlar (keshbek, o‘tkazma komissiyasi) — jami panel bilan teng chiqishi uchun
    for tur, jadval, ishora in (("revenue", "revenue_records", 1), ("expense", "expense_records", -1)):
        for r in m.con.execute(f"""SELECT e.entry_date d, e.memo, e.kind, SUM(l.credit-l.debit)*{ishora} s
                FROM journal_lines l JOIN journal_entries e ON e.id=l.entry_id JOIN accounts a ON a.id=l.account_id
                WHERE e.status='posted' AND e.reversed_by_id IS NULL AND e.reverses_id IS NULL AND a.type='{tur}'
                AND e.entry_date BETWEEN ? AND ? AND e.id NOT IN (SELECT entry_id FROM {jadval})
                GROUP BY e.id HAVING s<>0 ORDER BY d""", (d0, d1)):
            if tur == "revenue":
                kirim.append([r["d"], "—", r["memo"] or r["kind"], "", "", r["s"] / 100])
            else:
                nom = "O‘tkazma komissiyasi" if r["kind"] == "otkazma" else (r["memo"] or r["kind"])
                xarajat.append([r["d"], nom, "Bank komissiyasi", "Umumiy", "", "", r["s"] / 100])
    for rows, k in ((kirim, 6), (xarajat, 7)):
        rows.sort(key=lambda r: r[0])
        rows.append(["JAMI"] + [""] * (k - 2) + [sum(r[-1] for r in rows)])
    belgisiz = sorted(([i["date"][:10], i["amount"] / 100, g["label"], i.get("counterparty") or "", i["reason"]]
                       for g in queue if not (_TASIRSIZ_TUR.get(g["kind"]) or _TASIRSIZ_NOM.get(g["label"]))
                       for i in g["items"] if i.get("date") and d0 <= i["date"][:10] <= d1), key=lambda r: r[0])
    return tables_xlsx([
        ("Xulosa", ["Ko‘rsatkich", "Qiymat"], xulosa),
        ("Kirimlar", ["Sana", "Fan", "Mahsulot", "Mijoz", "Kassa", "Summa"], kirim),
        ("Xarajatlar", ["Sana", "Nima uchun", "Kategoriya", "Fan", "Kimga", "Qayerdan to‘langan", "Summa"], xarajat),
        ("Kategoriyalar", *report_rows(m, "xarajatlar", d0, d1)),
        ("Fanlar", *report_rows(m, "fanlar", d0, d1)),
        ("Kassalar", *report_rows(m, "kassalar", d0, d1)),
        ("Belgilanmaganlar", ["Sana", "Summa", "Turi", "Kontragent", "Izoh"], belgisiz)], d0, d1)


def tables_xlsx(tables, d0: str, d1: str) -> bytes:
    import openpyxl
    from openpyxl.styles import Font, PatternFill
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for title, h, rows in tables:
        ws = wb.create_sheet(title[:31])
        ws.append([f"UZZEHN · {title} · {d0} — {d1}"])
        ws["A1"].font = Font(bold=True, size=13, color="0C112F")
        ws.append(h)
        for c in ws[2]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="0C112F")
        for r in rows:
            ws.append(r)
            for cell in ws[ws.max_row]:
                if isinstance(cell.value, str):
                    cell.data_type = "s"
        for col in ws.columns:
            ws.column_dimensions[col[1].column_letter].width = max(12, min(40, max(len(str(c.value or "")) for c in col[1:]) + 2))
        for row in ws.iter_rows(min_row=3):
            for c in row:
                if isinstance(c.value, float):
                    c.number_format = '#,##0.00'
                if row[0].value == "JAMI":
                    c.font = Font(bold=True)
        ws.freeze_panes = "A3"
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()



def to_pdf(m: Moliya, names: list[str], d0: str, d1: str) -> bytes:
    return tables_pdf([(REPORTS[n], *report_rows(m, n, d0, d1)) for n in names], d0, d1)


def tables_pdf(tables, d0: str, d1: str) -> bytes:
    import pymupdf
    doc = pymupdf.open()
    for name, h, rows in tables:
        page = doc.new_page(width=842, height=595)
        y = 40
        title = f"UZZEHN - {name} - {d0} / {d1}".replace("‘", "'").replace("’", "'")
        page.insert_text((36, y), title, fontsize=14, color=(0.05, 0.07, 0.18))
        y += 26
        w = (842 - 72) / max(len(h), 1)
        def row(vals, bold=False):
            nonlocal y, page
            if y > 560:
                page = doc.new_page(width=842, height=595)
                y = 40
            for i, v in enumerate(vals):
                txt = f"{v:,.2f}".replace(",", " ") if isinstance(v, float) else str(v if v is not None else "")
                txt = txt.replace("‘", "'").replace("’", "'").replace("—", "-").replace("·", "-").replace("−", "-")
                page.insert_text((36 + i * w, y), txt[:int(w / 5)], fontsize=8.5,
                                 fontname="helv" if not bold else "hebo")
            y += 14
        row(h, True)
        for r in rows:
            row(r)
    return doc.tobytes()
