"""Bank daliliga asoslangan qoidalar va ularning teskari yozuvlari."""
from collections import defaultdict
from datetime import date
import json
import re

from . import integrations as I
from .core import MoliyaError, _now, tiyin

MERCHANTS = {
    "Meta Target": r"facebk|facebook|\bmeta\b(?!\s*insights)",
    "Claude": r"anthropic|\bclaude\b",
    "ChatGPT": r"openai|chatgpt",
    "Gemini": r"\bgoogle\b|\bgemini\b",
    "Server": r"contabo|hetzner|digitalocean|timeweb",
    "Hosting": r"hostinger|ahost|sayt\.uz|\bhosting\b",
    "Domen": r"namecheap|godaddy|reg\.ru|\bdomains?\b|\bdomen\b|uzzehn-bot\.uz",
}
TRANSFER = "O‘z kartalari orasida"
REPAY = "Uzum mikroqarz qaytarimi"
TRANSFER_HINT = r"p2p|visa direct|o[‘’ʻ']?tkazma|перевод|transfer"
LOAN_HINT = r"mikro\s*(?:qarz|zaim)|микрозайм|tezcoin|uzum\s+nasiya|погашение\s+(?:займа|кредита)|loan repayment|qarz qaytar"
FEE_HINT = r"foiz|interest|commission|komissiya|комиссия|процент|\bfee\b"


def seed_rules(m):
    defaults = [(name, pattern, "chiqim") for name, pattern in MERCHANTS.items()]
    defaults += [(TRANSFER, TRANSFER_HINT, "otkazma"), (REPAY, LOAN_HINT, "qarz_qaytarish")]
    with m.tx():
        for name, pattern, action in defaults:
            if m.con.execute("INSERT OR IGNORE INTO fin_rules(name,match,action,created_by) VALUES (?,?,?,?)",
                             (name, pattern, action, m.actor)).rowcount:
                m.audit("avto_qoida_yaratildi", "fin_rules", name=name, match=pattern, amal=action)


def card_marker(t):
    raw = json.loads(t["raw"] or "{}")
    return str(raw.get("karta") or raw.get("card") or raw.get("card_number") or "")


def business_card(t):
    suffix = {"TBC": "6394", "Uzum Bank": "0157"}.get(t["bank"])
    return bool(suffix and t["cash_account_id"] and card_marker(t).rstrip().endswith(suffix))


def bank_day(t):
    raw = json.loads(t["raw"] or "{}")
    return date.fromisoformat((raw.get("haqiqiy_sana") or t["txn_date"])[:10])


def statement_text(t):
    return " ".join((t["description"] or "", t["counterparty"] or ""))


def note_application(m, name, bank_ids, entries):
    run = m.con.execute("INSERT INTO fin_rule_runs(name,bank_ids,entry_ids) VALUES (?,?,?)",
                        (name, json.dumps(bank_ids), json.dumps(entries))).lastrowid
    m.audit("avto_qoida_qollandi", "fin_rule_runs", run, name=name, bank_ids=bank_ids, entry_ids=entries)


def _attach(m, t, eid):
    m.con.execute("UPDATE bank_transactions SET status='kiritildi',entry_id=? WHERE id=?", (eid, t["id"]))
    m.con.execute("""UPDATE receipts SET status='tasdiqlandi',entry_id=?,bank_txn_id=COALESCE(bank_txn_id,?)
                     WHERE (bank_txn_id=? OR id=?) AND (entry_id IS NULL OR entry_id=?)""",
                  (eid, t["id"], t["id"], t["receipt_id"], eid))
    for row in m.con.execute("""UPDATE fin_confirmations SET resolved_at=?,resolved_by=?,resolution=?
            WHERE resolved_at IS NULL AND kind='history' AND json_extract(details,'$.bank_txn_id')=?
            RETURNING id""", (_now(), m.actor, '{"amal":"avto"}', t["id"])).fetchall():
        m.audit("tekshirish_yakunlandi", "fin_confirmations", row["id"], entry_id=eid)


def reverse_rule(m, run):
    with m.tx():
        application = m.con.execute("SELECT * FROM fin_rule_runs WHERE id=? AND undone_at IS NULL", (run,)).fetchone()
        if not application:
            raise MoliyaError("qoida_yozuvi_topilmadi")
        entries = json.loads(application["entry_ids"])
        reversals = []
        for eid in reversed(entries):
            row = m.con.execute("SELECT entry_date,reversed_by_id FROM journal_entries WHERE id=?", (eid,)).fetchone()
            reversals.append(row["reversed_by_id"] or m.reverse(
                eid, date=m._open_date(row["entry_date"]), reason=application["name"]))
        for tid in json.loads(application["bank_ids"]):
            m.con.execute("UPDATE bank_transactions SET status='kutilmoqda',entry_id=NULL WHERE id=?", (tid,))
            m.con.execute("UPDATE receipts SET status='loyiha',entry_id=NULL WHERE bank_txn_id=?", (tid,))
        m.con.execute("UPDATE fin_rule_runs SET undone_at=? WHERE id=?", (_now(), run))
        m.audit("avto_qoida_bekor", "fin_rule_runs", run, name=application["name"], reversals=reversals)
        return reversals


def _confirmed_receipts(m, t, category):
    raw = json.loads(t["raw"] or "{}")
    references = (raw.get("rrn"), raw.get("hujjat_raqam") or raw.get("hujjat_raqami"), t["fingerprint"])
    return m.con.execute("""SELECT r.id,r.entry_id FROM receipts r
        JOIN journal_entries e ON e.id=r.entry_id JOIN expense_records x ON x.entry_id=e.id
        WHERE r.status='tasdiqlandi' AND e.status='posted' AND e.reversed_by_id IS NULL
          AND r.amount=? AND x.amount=? AND x.cash_account_id=? AND r.bank_txn_id IS NULL
          AND NOT EXISTS (SELECT 1 FROM bank_transactions b WHERE b.entry_id=e.id)
          AND (r.txn_ref IN (?,?,?) OR (r.card_last4=? AND r.paid_at IN (?,?) AND x.category_id=?))
        ORDER BY r.id LIMIT 2""", (-t["amount"], -t["amount"], t["cash_account_id"], *references,
                                  card_marker(t)[-4:], t["txn_date"], bank_day(t).isoformat(),
                                  m.category_id(category))).fetchall()


def _expense(m, t, name):
    linked = m.con.execute("""SELECT e.id,e.kind,e.status,e.reversed_by_id,e.bank_txn_id,x.amount
        FROM journal_entries e LEFT JOIN expense_records x ON x.entry_id=e.id
        WHERE e.id=COALESCE(?,(SELECT entry_id FROM receipts WHERE id=?))""",
        (t["entry_id"], t["receipt_id"])).fetchone()
    if not linked:
        receipts = _confirmed_receipts(m, t, name)
        if len(receipts) > 1:
            return None
        if receipts:
            rid, eid = receipts[0]
            m.con.execute("UPDATE bank_transactions SET receipt_id=? WHERE id=?", (rid, t["id"]))
            _attach(m, {**dict(t), "receipt_id": rid}, eid)
            m.audit("bank_chekka_boglandi", "bank_transactions", t["id"], rule=name, entry_id=eid)
            return None
    if linked:
        if (linked["kind"] != "chiqim" or linked["amount"] != -t["amount"] or linked["reversed_by_id"]
                or linked["bank_txn_id"] not in (None, t["id"])):
            return None
        eid = linked["id"]
        if linked["status"] == "posted":
            _attach(m, t, eid)
            m.audit("bank_chekka_boglandi", "bank_transactions", t["id"], rule=name, entry_id=eid)
            return None
        if linked["status"] != "draft":
            return None
        cat = m.category_id(name)
        m.con.execute("UPDATE expense_records SET category_id=? WHERE entry_id=?", (cat, eid))
        m.con.execute("UPDATE journal_lines SET category_id=? WHERE entry_id=? AND debit>0", (cat, eid))
        m.approve(eid)
        return eid
    mavjud = I.qolda_kiritilgan(m, t, "chiqim")
    if mavjud:
        _attach(m, t, mavjud)
        m.audit("bank_yozuvga_boglandi", "bank_transactions", t["id"], rule=name, entry_id=mavjud)
        return None
    return m.record_expense(spent_at=m._open_date(t["txn_date"]), amount=-t["amount"], title=name,
                            category=name, cash_account_id=t["cash_account_id"], bank_txn_id=t["id"],
                            receipt_id=t["receipt_id"], source="bank", idem="rule:" + t["fingerprint"])


def _loan_repayment(m, t):
    if t["bank"] != "Uzum Bank":
        return []
    raw = json.loads(t["raw"] or "{}")
    total = -t["amount"]
    parts = (raw.get("interest_tiyin") or 0, raw.get("fee_tiyin") or 0)
    try:
        if any(not re.fullmatch(r"[0-9]+", str(part)) for part in parts):
            return []
        fee = sum(map(int, parts))
    except ValueError:
        return []
    explicit_fee = re.search(
        rf"(?:{FEE_HINT})\s*[:=]?\s*(\d+(?:[ \u00a0]\d{{3}})*(?:[.,]\d{{1,2}})?)\s*(?:so[‘’']m|uzs|сум)\b",
        t["description"], re.I)
    if not fee and explicit_fee:
        fee = tiyin(re.sub(r"\s+", "", explicit_fee[1]).replace(",", "."))
    if not fee and re.search(FEE_HINT, statement_text(t), re.I):
        # A separate interest/fee line can be expensed in full. A combined line
        # needs an explicit split from the lender.
        if not re.search(r"^\s*(foiz|interest|commission|komissiya|комиссия|процент|fee)\b",
                         t["description"], re.I):
            return []
        fee = total
    if not isinstance(fee, int) or not 0 <= fee <= total:
        return []
    principal = total - fee
    available = []
    for row in m.con.execute("""SELECT l.id FROM loans l JOIN partners p ON p.id=l.partner_id
        JOIN journal_entries e ON e.id=l.entry_id WHERE p.name='Uzum mikroqarz' AND l.direction='olingan'
        AND e.status='posted' AND e.reversed_by_id IS NULL AND l.issued_at<=? ORDER BY l.issued_at,l.id""",
                             (t["txn_date"],)):
        available.append((row["id"], m.loan_outstanding(row["id"])))
    if principal > sum(balance for _, balance in available):
        return []
    day = m._open_date(t["txn_date"])
    entries = []
    for lid, balance in available:
        payment = min(balance, principal)
        if payment:
            entries.append(m.repay_loan(loan_id=lid, amount=payment, cash_account_id=t["cash_account_id"], date=day))
            principal -= payment
    if fee:
        entries.append(m.record_expense(spent_at=day, amount=fee, title="Uzum mikroqarz foizi",
                       category="Bank komissiyalari", cash_account_id=t["cash_account_id"],
                       bank_txn_id=t["id"], source="bank", idem="fee:" + t["fingerprint"]))
    return entries


def _pair_candidates(rows, pattern):
    candidates = defaultdict(list)
    by_amount = defaultdict(list)
    for t in rows:
        by_amount[t["amount"]].append(t)
    for t in rows:
        if t["amount"] >= 0:
            continue
        for other in by_amount[-t["amount"]]:
            if t["bank"] == other["bank"] or t["cash_account_id"] == other["cash_account_id"]:
                continue
            if abs((bank_day(other) - bank_day(t)).days) > 1:
                continue
            a, b = statement_text(t), statement_text(other)
            if not (re.search(pattern, a, re.I) and re.search(pattern, b, re.I)):
                continue
            if not (card_marker(other)[-4:] in a or card_marker(t)[-4:] in b):
                continue
            candidates[t["id"]].append(other)
            candidates[other["id"]].append(t)
    return candidates


def bekor_qilingan(m, t):
    """Odam bekor qilgan bank yozuvini qoida o‘zi qayta kiritmaydi — qaror odamda qoladi."""
    fp = t["fingerprint"]
    return m.con.execute("""SELECT 1 FROM journal_entries e WHERE e.reversed_by_id IS NOT NULL
        AND (e.bank_txn_id=? OR e.idempotency_key IN (?,?,?)) AND NOT EXISTS(SELECT 1 FROM audit_log a WHERE a.action='yozuv_tahrirlandi'
        AND a.entity='journal_entries' AND a.entity_id=e.id)""", (t["id"], "rule:" + fp, "bank:" + fp, "transfer-rule:" + fp)).fetchone()


def apply_rules(m):
    with m.tx():
        seed_rules(m)
        rules = m.con.execute("SELECT * FROM fin_rules WHERE enabled=1 ORDER BY name").fetchall()
        suppressed = {tid for r in m.con.execute("SELECT bank_ids FROM fin_rule_runs WHERE undone_at IS NOT NULL")
                      for tid in json.loads(r[0])}
        rows = [t for t in m.con.execute("""SELECT * FROM bank_transactions
            WHERE status IN ('kutilmoqda','moslandi') ORDER BY txn_date,id""")
                if t["id"] not in suppressed and not bekor_qilingan(m, t) and business_card(t) and m.cash(t["cash_account_id"])["name"] == t["bank"]]
        used = set()
        counts = defaultdict(int)
        for rule in rules:
            name, pattern, action = rule["name"], rule["match"], rule["action"]
            if action != "otkazma":
                continue
            candidates = _pair_candidates([t for t in rows if not t["entry_id"]], pattern)
            for t in rows:
                options = candidates[t["id"]]
                if t["id"] in used or t["amount"] >= 0 or len(options) != 1:
                    continue
                other = options[0]
                if other["id"] in used or len(candidates[other["id"]]) != 1:
                    continue
                eid = m.transfer(from_cash=t["cash_account_id"], to_cash=other["cash_account_id"],
                                 amount=-t["amount"], date=m._open_date(t["txn_date"]), bank_txn_id=t["id"],
                                 idem="transfer-rule:" + t["fingerprint"])
                _attach(m, t, eid)
                _attach(m, other, eid)
                used.update((t["id"], other["id"]))
                note_application(m, name, [t["id"], other["id"]], [eid])
                counts[name] += 1
        for t in rows:
            if t["id"] in used or t["amount"] >= 0:
                continue
            matched = [r for r in rules if r["action"] != "otkazma"
                       and re.search(r["match"], statement_text(t), re.I)]
            if len(matched) != 1:
                continue
            rule = matched[0]
            name = rule["name"]
            if rule["action"] == "chiqim":
                eid = _expense(m, t, name)
                entries = [eid] if eid else []
            elif rule["action"] == "qarz_qaytarish" and not t["entry_id"]:
                entries = _loan_repayment(m, t)
            else:
                entries = []
            if entries:
                _attach(m, t, entries[0])
                note_application(m, name, [t["id"]], entries)
                counts[name] += 1
        return dict(counts)
