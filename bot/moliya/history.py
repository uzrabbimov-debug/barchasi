"""Mahalliy arxivni jurnal va tekshirish navbatiga bog‘lash."""
from collections import Counter, defaultdict
from datetime import datetime
import csv
import hashlib
import json
import re

from . import integrations as I
from .core import tiyin


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def amounts(row):
    return tiyin(row["kirim"] or 0) - tiyin(row["chiqim"] or 0)


def coverage(m, name, dates):
    dates = sorted(d for d in dates if d)
    months = sorted({d[:7] for d in dates})
    m.con.execute("INSERT OR REPLACE INTO fin_coverage VALUES (?,?,?,?,?)",
                  (name, min(dates, default=None), max(dates, default=None), len(dates), json.dumps(months)))
    m.audit("manba_qamrovi", "fin_coverage", source=name, months=months)


def bank_source(m, root, filename, bank, cash_id, classified=None):
    path = root / "02_EXTRACTED_DATA" / filename
    raw = read_csv(path)
    rows = []
    for r in raw:
        if bank == "TBC":
            date = datetime.strptime(r["sana"], "%d-%m-%Y").date().isoformat()
            ref = None
            value = tiyin(r["summa"]) * (1 if r["turi"] == "Kirim" else -1)
            party = r["yetkazib_nomi"]
            desc = " ".join(filter(None, (r["izoh"], r["tafsilot"])))
        else:
            date = r["op_sana"]
            ref = r["hujjat_raqam"]
            evidence = classified.get(r["hujjat_raqam"])
            kind = r["tur"]
            value = tiyin(r["summa"])
            if kind.startswith(("Оплата", "Комиссия", "Перевод Visa Direct", "P2P")):
                value = -abs(value)
            party, desc = r["mid"], r["desc"]
            if evidence and abs(amounts(evidence)) == abs(value):
                value = amounts(evidence)
                if evidence["biz"] == "Biznes" and evidence["kategoriya"] in ("Meta Target", "AI xizmatlari"):
                    # The archive links the card processor's MID to the billing merchant.
                    desc += " · " + evidence["subkategoriya"]
        rows.append(dict(date=date, time=r["vaqt"], amount=value, ref=ref, raw=r,
                         description=desc, counterparty=party))
    I.store_bank_rows(m, bank, filename, hashlib.sha256(path.read_bytes()).hexdigest(), rows, cash_id)
    if classified:
        # Repair already imported archive rows in place, keeping their bank IDs and links.
        by_doc = {row["raw"]["hujjat_raqam"]: row for row in rows}
        for old in m.con.execute("SELECT id,amount,description,raw,status FROM bank_transactions WHERE bank=?", (bank,)):
            raw = json.loads(old["raw"] or "{}")
            row = by_doc.get(raw.get("hujjat_raqam") or raw.get("hujjat_raqami"))
            if not row or (old["amount"], old["description"]) == (row["amount"], row["description"]):
                continue
            kind, category = I.classify(row["description"] + " " + row["counterparty"], row["amount"], m)
            m.con.execute("UPDATE bank_transactions SET amount=?,description=?,suggested_kind=?,suggested_category_id=? WHERE id=?",
                          (row["amount"], row["description"], kind, m.category_id(category) if category else None, old["id"]))
            m.audit("bank_dalili_tuzatildi", "bank_transactions", old["id"], old_amount=old["amount"], amount=row["amount"])
    coverage(m, bank, [r["date"] for r in rows])


def bank_index(m):
    index = defaultdict(list)
    for txn in m.con.execute("SELECT id,bank,txn_date,amount,raw FROM bank_transactions"):
        r = json.loads(txn["raw"] or "{}")
        if txn["bank"] == "TBC" and "vaqt" in r:
            key = ("TBC Bank", txn["txn_date"], r["vaqt"], abs(txn["amount"]))
        elif txn["bank"] == "Uzum Bank" and (r.get("hujjat_raqam") or r.get("hujjat_raqami")):
            key = ("Uzum Bank", r.get("hujjat_raqam") or r.get("hujjat_raqami"))
        else:
            continue
        index[key].append(txn["id"])
    return index


def import_receipts(m, root, ledger):
    ocr = {str(r[0]): r for r in json.loads((root / "04_TELEGRAM_RECEIPTS/ocr_items.json").read_text())}
    classified = {r["tg_id"]: r for r in ledger if r["tg_id"]}
    ids = {}
    for chat_id, group in ((-1, "harajatlar"), (-2, "akamga_berilgan")):
        folder = root / "01_RAW_DATA" / group
        messages = json.loads((folder / "messages.json").read_text())
        by_id = {r["id"]: r for r in messages}
        replies = defaultdict(list)
        for msg in messages:
            if msg["reply_to"] and msg["text"]:
                replies[msg["reply_to"]].append(msg["text"])
        for msg in messages:
            mid = str(msg["id"])
            media = msg["media"]
            row, item = classified.get(mid), ocr.get(mid)
            if not (media or row or item):
                continue
            reply = by_id.get(msg["reply_to"], {}).get("text") or ""
            path = next(iter(sorted((folder / "media").glob(mid + ".*"))), None)
            ids[mid] = I.add_receipt(
                m, chat_id=chat_id, message_id=msg["id"], sender_tg=msg["from_id"], sender_name=msg["from"],
                file_id=str(path.relative_to(root)) if path else None, caption=msg["text"],
                reply_text="\n".join(filter(None, [reply, *replies[msg["id"]]])),
                paid_at=row["sana"] if row else item[1] if item else msg["date"][:10],
                amount=abs(amounts(row)) or None if row else tiyin(item[2]) if item and item[2] else None,
                purpose=(row["maqsad"] or row["subkategoriya"]) if row else item[5] if item else None,
                for_whom=row["kim_uchun"] if row else None)
        coverage(m, group, [r["date"][:10] for r in messages])
    return ids


def _link(m, tid, eid, rid=None):
    if tid:
        m.con.execute("UPDATE bank_transactions SET status='kiritildi',entry_id=?,receipt_id=COALESCE(?,receipt_id) "
                      "WHERE id=?", (eid, rid, tid))
    if rid:
        m.con.execute("UPDATE receipts SET status='tasdiqlandi',entry_id=?,bank_txn_id=COALESCE(?,bank_txn_id) "
                      "WHERE id=?", (eid, tid, rid))
    m.audit("arxiv_moslandi", "journal_entries", eid, bank_txn_id=tid, receipt_id=rid)


def import_history(m, root):
    ledger = read_csv(root / "06_RECONCILIATION/master_ledger.csv")
    stat = Counter()
    with m.tx():
        cash = {r["name"]: r["id"] for r in m.con.execute("SELECT * FROM cash_accounts")}
        subjects = {r["name"]: r["id"] for r in m.con.execute("SELECT * FROM subjects")}
        partners = {r["name"]: r["id"] for r in m.con.execute("SELECT * FROM partners")}
        lender = partners.get("Uzum mikroqarz") or m.add_partner("Uzum mikroqarz", "boshqa")
        bank_source(m, root, "tbc.csv", "TBC", cash["TBC"])
        uzum_docs = {}
        for row in ledger:
            doc = re.search(r"hujjat (\S+)", row["izoh"])
            if row["bank"] == "Uzum Bank" and doc:
                uzum_docs[doc[1]] = row
        bank_source(m, root, "uzum.csv", "Uzum Bank", cash["Uzum Bank"], uzum_docs)
        index = bank_index(m)
        bank_ids = {}
        for r in ledger:
            doc = re.search(r"hujjat (\S+)", r["izoh"])
            key = ((r["bank"], doc[1]) if doc and r["bank"] == "Uzum Bank" else
                   (r["bank"], r["sana"], r["vaqt"], abs(amounts(r))))
            if len(index[key]) == 1:
                bank_ids[r["id"]] = index[key][0]
        uzum_rrn = {r["rrn"]: r for r in ledger if r["bank"] == "Uzum Bank" and r["rrn"]}
        receipts = import_receipts(m, root, ledger)
        stat["bank_mos"] = len(bank_ids)
        stat["cheklar"] = len(receipts)
        coverage(m, "master_ledger", [r["sana"] for r in ledger])
        meta = [r for account in json.loads((root / "05_META_ADS/meta_ads_insights.json").read_text()).values()
                for r in account]
        I.import_meta_spend(m, (dict(day=r["date_start"], campaign=r.get("campaign_name"),
                                  adset=r.get("adset_name"), ad=r.get("ad_id"), spend_minor=tiyin(r["spend"]),
                                  impressions=int(r["impressions"]), clicks=int(r.get("clicks", 0))) for r in meta))
        coverage(m, "Meta Insights", [r["date_start"] for r in meta])
        stat["meta_statistika"] = len(meta)
        matched = set()
        for r in ledger:
            if r["match"].startswith("Uzum "):
                other = uzum_rrn.get(r["match"].split()[1])
                tid = bank_ids.get(r["id"])
                oid = bank_ids.get(other["id"]) if other else None
                if tid and oid and amounts(r) < 0 and amounts(other) == -amounts(r):
                    key = "history:" + r["id"]
                    old = m.con.execute("SELECT id FROM journal_entries WHERE idempotency_key=?", (key,)).fetchone()
                    from .rules import business_card, seed_rules, bank_day
                    seed_rules(m)
                    sides = [m.con.execute("SELECT * FROM bank_transactions WHERE id=?", (i,)).fetchone()
                             for i in (tid, oid)]
                    enabled = m.con.execute("SELECT enabled FROM fin_rules WHERE name='O‘z kartalari orasida'").fetchone()[0]
                    if not enabled or not all(business_card(t) for t in sides) or abs((bank_day(sides[0]) - bank_day(sides[1])).days) > 1:
                        continue
                    if not old:
                        eid = m.transfer(from_cash=cash["TBC"], to_cash=cash["Uzum Bank"], amount=-amounts(r),
                                         date=r["sana"], idem=key, bank_txn_id=tid)
                        _link(m, tid, eid)
                        _link(m, oid, eid)
                        from .rules import note_application
                        note_application(m, "O‘z kartalari orasida", [tid, oid], [eid])
                        stat["otkazma"] += 1
                    matched.update((r["id"], other["id"]))
        for r in ledger:
            key = "history:" + r["id"]
            amount, category = amounts(r), r["kategoriya"]
            tid, rid = bank_ids.get(r["id"]), receipts.get(r["tg_id"])
            bank = {"TBC Bank": "TBC", "Uzum Bank": "Uzum Bank"}.get(r["bank"])
            cid = cash.get(bank)
            if r["id"] in matched or m.con.execute(
                    "SELECT 1 FROM journal_entries WHERE idempotency_key=?", (key,)).fetchone():
                continue
            if tid and m.con.execute("SELECT status FROM bank_transactions WHERE id=?", (tid,)).fetchone()[0] in (
                    "kiritildi", "etiborsiz"):
                continue
            if r["biz"].startswith("Shaxsiy"):
                if tid:
                    I.approve_bank_txn(m, tid, "etiborsiz")
                m.queue(key, "personal", ledger=r, bank_txn_id=tid)
                stat["shaxsiy"] += 1
                continue
            match = re.fullmatch(r"sales#(\d+)", r["match"])
            if tid and match:
                sale = m.con.execute("SELECT entry_id FROM revenue_records WHERE source_key=? AND total=?",
                                     ("bot_sales:" + match[1], amount)).fetchone()
                if sale:
                    _link(m, tid, sale[0], rid)
                    stat["sotuv_mos"] += 1
                    continue
            if tid and category == "Mikroqarz" and amount > 0 and r["ishonch"] == "Yuqori":
                loan = m.loan(direction="olingan", partner_id=lender, amount=amount, cash_account_id=cid,
                              date=r["sana"], purpose=category, idem=key, bank_txn_id=tid)
                eid = m.con.execute("SELECT entry_id FROM loans WHERE id=?", (loan,)).fetchone()[0]
                _link(m, tid, eid, rid)
                stat["mikroqarz"] += 1
                continue
            eid = None
            if tid and r["biz"] == "Ichki" and amount < 0:
                owner_cash = next((cash[n + " kassasi"] for n in ("Ilyos", "Rufat", "Javohir", "Sohib")
                                   if r["hamkor"].startswith(n)), None)
                if owner_cash and owner_cash != cid:
                    eid = m.transfer(from_cash=cid, to_cash=owner_cash, amount=-amount, date=r["sana"],
                                     memo=category, idem=key, bank_txn_id=tid, auto_post=False)
                    stat["otkazma_loyiha"] += 1
            if r["biz"] == "Biznes" and r["t_xarajat"] and amount < 0 and ((tid and cid) or rid):
                detected = I.classify(" ".join((r["subkategoriya"], r["maqsad"], r["izoh"])), amount)[1]
                known = {"O'qituvchilar": "O‘qituvchilar", "Oylik va xizmat haqi": "Xizmat haqi",
                         "Bank komissiyasi": "Bank komissiyalari"}
                cat = known.get(category, category)
                if not m.con.execute("SELECT 1 FROM expense_categories WHERE name=?", (cat,)).fetchone():
                    cat = detected or "Boshqa"
                if cid:
                    from .rules import business_card
                    evidence = m.con.execute("SELECT * FROM bank_transactions WHERE id=?", (tid,)).fetchone()
                    approved = bool(evidence and business_card(evidence) and r["ishonch"] == "Yuqori")
                    attachment = m.con.execute("SELECT file_id FROM receipts WHERE id=?", (rid,)).fetchone() if rid else None
                    eid = m.record_expense(spent_at=r["sana"], amount=-amount, title=category, category=cat,
                                           cash_account_id=cid, subject_id=subjects.get(r["fan"]), purpose=r["maqsad"],
                                           product=r["mahsulot"], from_whom=r["kimdan"], to_whom=r["kimga"],
                                           for_whom=r["kim_uchun"], note=r["izoh"], receipt_file=attachment[0] if attachment else None,
                                           idem=key, source="arxiv", auto_post=approved, bank_txn_id=tid, receipt_id=rid,
                                           bank_txn_ref=r["rrn"] or None)
                    stat["xarajat_tasdiq" if approved else "xarajat_loyiha"] += 1
                    if approved:
                        _link(m, tid, eid, rid)
                        continue
            if eid and tid:
                m.con.execute("UPDATE bank_transactions SET entry_id=?, receipt_id=COALESCE(?,receipt_id) "
                              "WHERE id=? AND entry_id IS NULL", (eid, rid, tid))
            if eid and rid:
                m.con.execute("UPDATE receipts SET entry_id=?, bank_txn_id=COALESCE(?,bank_txn_id) "
                              "WHERE id=? AND entry_id IS NULL", (eid, tid, rid))
            if m.queue(key, "history", ledger=r, bank_txn_id=tid, receipt_id=rid, entry_id=eid):
                stat["tekshirish"] += 1
        stat.update(I.match_receipts(m))
        m.audit("arxiv_importi", **stat)
    return dict(stat)
