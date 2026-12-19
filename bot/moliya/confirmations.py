"""Bitta operatsiyaning bank qatori, cheki va loyihasi bir navbatda ko‘rinadi."""
from collections import defaultdict
import hashlib
import json
import re

from . import integrations as I
from .core import MoliyaError, _now, som, tiyin
from .rules import MERCHANTS, TRANSFER_HINT, business_card, card_marker, statement_text


def pending(m):
    groups = {}
    seen = defaultdict(set)
    c = m.con
    prices = defaultdict(list)
    for row in c.execute("SELECT * FROM fin_product_prices ORDER BY product,subject_id"):
        prices[row["amount"]].append((row["product"], row["subject_id"]))

    def add(kind, key, label, action, item):
        gid = hashlib.sha256(json.dumps([kind, key], ensure_ascii=False).encode()).hexdigest()[:24]
        group = groups.setdefault(gid, dict(id=gid, kind=kind, label=label, action=action, items=[]))
        group["items"].append(item)
        for field in ("entry_id", "bank_txn_id", "receipt_id"):
            if item.get(field):
                seen[field].add(item[field])

    def bank_item(t, base):
        text = statement_text(t)
        merchant = next((name for name, pattern in MERCHANTS.items() if re.search(pattern, text, re.I)), None)
        raw = json.loads(t["raw"] or "{}")
        cp = (raw.get("tafsilot") if t["bank"] == "TBC" and raw.get("qabul_jonatuvchi")
              else t["counterparty"]) or ""
        cp = cp.strip()[:100]
        cp = re.sub(r"^Карта отправителя:\s*", "Jo‘natuvchi kartasi ", cp)
        cp = {"Перевод на карту": "Kartaga o‘tkazma", "Перевод с карты": "Kartadan o‘tkazma"}.get(cp, cp)
        card = card_marker(t).rstrip()[-4:]
        where = f"{t['bank']}" + (f" *{card}" if card else "")
        amount = abs(t["amount"])
        base.update(date=t["txn_date"], amount=amount, bank_txn_id=t["id"],
                    receipt_id=base.get("receipt_id") or t["receipt_id"], counterparty=cp, signed=t["amount"])
        prefix = f"{where} · {som(amount)} so‘m"
        kind = base["kind"]
        if t["suggested_kind"] == "cashback" and t["amount"] > 0:
            label, action, key, why = "Boshqa daromad (keshbek)", "cashback", "cashback", "bank keshbeki, boshqa daromad deb taklif qilinadi"
        elif t["suggested_kind"] == "otkazma" or re.search(TRANSFER_HINT, text, re.I) and (
                "0157" in text or "6394" in text or "Kassalararo" in (base["details"].get("ledger", {}).get("kategoriya") or "")):
            label, action, key, why = "Ichki o‘tkazmani tekshirish", None, "transfer", "ikkinchi kassa tomoni tasdiqlanmagan"
        elif t["amount"] > 0 and prices[amount]:
            options = prices[amount]
            product, subject = options[0] if len(options) == 1 else ("Tasdiqlangan bank sotuv kirimi", None)
            names = ", ".join(dict.fromkeys(name for name, _ in options))
            label, action, key = f"Sotuvga mos narx · {som(amount)}", "kirim_sotuv", ["price", amount]
            why = f"sotuvga bog‘lanmagan, summa mahsulot narxiga mos ({names})"
            base.update(product=product, subject_id=subject)
        elif t["amount"] > 0:
            label, action, key, why = "Kirim manbasini tekshirish", None, ["incoming", cp.casefold()], "bot sotuviga bog‘lanmagan, to‘lov manbasini aniqlang"
            base["allow_confirmed_sale"] = True
            if cp:
                label += " · " + cp
        elif merchant and not business_card(t):
            label, action, key, why = "Hamkor o‘z pulidan to‘lagan · " + merchant, None, ["reimburse", merchant], f"{merchant} xarajati, qoplashdan oldin to‘lovchi hamkorni aniqlang"
            base["category"] = merchant
            base["reimbursement"] = True
        elif merchant:
            label, action, key, why = merchant + " xarajati", "chiqim", ["expense", merchant], f"{merchant} xarajati deb taklif qilinadi"
            base["category"] = merchant
        else:
            label, action, key, why = "Chiqim maqsadini tekshirish", None, "outgoing", "to‘lov maqsadi yoki oluvchi tasdiqlanmagan"
        base.update(reason=f"{prefix} — {why}.", suggestion=action)
        add(kind, key, label, action, base)

    def draft_item(e, base):
        if e["kind"] == "chiqim" and base.get("bank_txn_id"):
            t = c.execute("SELECT * FROM bank_transactions WHERE id=?", (base["bank_txn_id"],)).fetchone()
            if t and not business_card(t) and any(re.search(p, statement_text(t), re.I) for p in MERCHANTS.values()):
                bank_item(t, base)
                return
        labels = {"chiqim": "Xarajat loyihasi", "kirim": "Kirim loyihasi", "otkazma": "Ichki o‘tkazmani tekshirish"}
        label = labels.get(e["kind"], "Yozuv loyihasi")
        transfer = e["kind"] == "otkazma"
        action = None if transfer else "draft"
        reason = "ikkinchi kassa tomoni tasdiqlanmagan" if transfer else "yozuv tasdiq kutmoqda"
        base.update(entry_id=e["id"], date=e["entry_date"], amount=e["summa"], signed=0,
                    suggestion=action, reason=f"{e['memo'] or label} · {som(e['summa'])} so‘m — {reason}.")
        add(base["kind"], "transfer" if transfer else ["draft", e["kind"]], label, action, base)

    draft = {r["id"]: r for r in c.execute("""SELECT e.*,
        (SELECT COALESCE(SUM(debit),0) FROM journal_lines WHERE entry_id=e.id) summa
        FROM journal_entries e WHERE status='draft'""")}
    banks = {r["id"]: r for r in c.execute("SELECT * FROM bank_transactions WHERE status IN ('kutilmoqda','moslandi')")}
    receipts = {r["id"]: r for r in c.execute("SELECT * FROM receipts WHERE status IN ('loyiha','moslandi')")}
    for row in c.execute("SELECT * FROM fin_confirmations WHERE resolved_at IS NULL ORDER BY id"):
        d = json.loads(row["details"])
        kind, eid, tid, rid = row["kind"], d.get("entry_id"), d.get("bank_txn_id"), d.get("receipt_id")
        base = dict(id=row["id"], kind=kind, details=d, entry_id=eid, bank_txn_id=tid, receipt_id=rid)
        if kind == "history":
            if eid in draft and eid not in seen["entry_id"]:
                draft_item(draft[eid], base)
                continue
            if tid in banks and tid not in seen["bank_txn_id"]:
                bank_item(banks[tid], base)
                continue
            if eid or tid or (rid and rid in seen["receipt_id"]):
                continue
        ledger = d.get("ledger", {})
        label = {"opening": "Kassa boshlang‘ich qoldig‘i", "partner": "Hamkor ismi", "pair": "Juftlik saldosi",
                 "rules": "Foyda foizlari", "personal": "Shaxsiy operatsiyani biznesdan ajratish",
                 "duplicate": "Takror to‘lovni tekshirish", "amount_mismatch": "To‘lov summasini tekshirish"}.get(
                     kind, ledger.get("kategoriya") or "Arxiv dalilini tekshirish")
        subject = d.get("name") or " – ".join(d.get("names", [])) or ledger.get("subkategoriya") or label
        amount = abs(tiyin(ledger.get("uzs") or 0))
        action = "personal" if kind == "personal" else None
        detail = f" · {som(amount)} so‘m" if amount else ""
        reason = "shaxsiy deb belgilangan, biznes hisobiga qo‘shilmagan" if action else "tasdiq yoki qo‘shimcha dalil kerak"
        base.update(amount=amount, date=ledger.get("sana"), suggestion=action,
                    reason=f"{subject}{detail} — {reason}.")
        add(kind, label, label, action, base)

    for eid, e in draft.items():
        if eid not in seen["entry_id"]:
            draft_item(e, dict(kind="draft", details={}, bank_txn_id=e["bank_txn_id"], receipt_id=e["receipt_id"]))
    for tid, t in banks.items():
        if tid not in seen["bank_txn_id"]:
            bank_item(t, dict(kind="bank", details={}))
    for rid, r in receipts.items():
        if rid not in seen["receipt_id"] and r["bank_txn_id"] not in seen["bank_txn_id"]:
            label = "Chekni tekshirish"
            label_text = r["purpose"] or r["sender_name"] or "Telegram cheki"
            add("receipt", label, label, None,
                dict(kind="receipt", details={}, receipt_id=rid, amount=abs(r["amount"] or 0),
                     date=r["paid_at"], reason=f"{label_text} — chek maqsadi va to‘lovchini tekshiring."))
    for group in groups.values():
        group["manual_sale"] = all(i.get("allow_confirmed_sale") for i in group["items"])
        group["count"] = len(group["items"])
        group["amount"] = sum(i["amount"] for i in group["items"])
        group["version"] = hashlib.sha256(json.dumps(group["items"], sort_keys=True).encode()).hexdigest()
    return sorted(groups.values(), key=lambda g: (-g["amount"], g["label"], g["id"]))


def finish_items(m, items, approve, partner=None, confirmed_sale=False):
    for item in items:
        eid, tid, rid = (item.get(key) for key in ("entry_id", "bank_txn_id", "receipt_id"))
        action = "kirim_sotuv" if confirmed_sale and item.get("allow_confirmed_sale") else item.get("suggestion")
        if approve:
            if item.get("reimbursement") and partner:
                if eid:
                    m.reject(eid, "To‘lovchi hamkor hisobiga o‘tkazildi")
                eid = m.record_expense(spent_at=m._open_date(item["date"]), amount=item["amount"],
                    title=item["category"], category=item["category"], paid_by_partner_id=partner,
                    bank_txn_id=tid, receipt_id=rid, idem=f"hamkor-bank:{tid}:{partner}")
                from .rules import _attach
                _attach(m, {"id": tid, "receipt_id": rid}, eid)
            elif action == "draft":
                m.approve(eid)
            elif action in ("cashback", "kirim_sotuv", "chiqim"):
                I.approve_bank_txn(m, tid, action, subject_id=item.get("subject_id"),
                                   title=item.get("product") or item.get("category"), category=item.get("category"))
            elif action != "personal":
                raise MoliyaError("avval_dalilni_tekshiring")
        else:
            if eid:
                m.reject(eid, "Tasdiqlash oynasida rad etildi")
            if tid:
                m.con.execute("UPDATE bank_transactions SET status='etiborsiz' WHERE id=? AND status<>'kiritildi'", (tid,))
            if rid or tid:
                m.con.execute("UPDATE receipts SET status='rad' WHERE (id=? OR bank_txn_id=?) AND entry_id IS NULL",
                              (rid, tid))
        if item.get("id"):
            m.con.execute("UPDATE fin_confirmations SET resolved_at=?,resolved_by=?,resolution=? WHERE id=?",
                          (_now(), m.actor, "tasdiqla" if approve else "rad", item["id"]))
        m.audit("guruh_band_yakunlandi", "fin_confirmations", item.get("id"),
                amal=action, accepted=approve, bank_txn_id=tid, entry_id=eid, receipt_id=rid)


def finish_group(m, gid, version, approve, index=None, partner=None, confirmed_sale=False):
    with m.tx():
        group = next((g for g in pending(m) if g["id"] == gid), None)
        if not group or group["version"] != version:
            raise MoliyaError("navbat_yangilangan")
        items = group["items"]
        if index is not None:
            if not isinstance(index, int) or not 0 <= index < len(items):
                raise MoliyaError("yozuv_topilmadi")
            items = [items[index]]
        finish_items(m, items, approve, partner if index is not None else None, confirmed_sale)
        return len(items)
