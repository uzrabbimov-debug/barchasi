"""Moliya 2.0 tekshiruvlari. Python tests_fin2/run.py."""
from contextlib import closing
from pathlib import Path
import asyncio
import hashlib
import hmac
import io
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import time
from types import SimpleNamespace
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient
from openpyxl import load_workbook

from bot.config import settings
from bot.handlers.admin import moliya_bot
from bot.moliya import Moliya, MoliyaError, connect, migrate
from bot.moliya import integrations as I, reports as R
from bot.moliya.history import import_history
from bot.moliya import confirmations, jobs, rules
from webapp.moliya_api import configure, standalone_app

DATE = "2026-12-14"
FAILED = []


def check(name, run):
    try:
        run()
        print("PASS", name)
    except Exception as exc:
        FAILED.append(name)
        print("FAIL", name, repr(exc))


def require(condition):
    assert condition


def raises(fn):
    try:
        fn()
    except MoliyaError:
        return
    raise AssertionError("MoliyaError expected")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "finance.db"
        shutil.copyfile(ROOT / "data/moliya.db", path)
        src = str(ROOT / "src_subset.db")
        with closing(connect(str(path))) as con:
            migrate(con)
            m = Moliya(con, actor=10)
            m.seed_defaults()
            before = {tuple(r) for r in con.execute("SELECT id,entry_id,source_key,total FROM revenue_records")}
            check("sale sync", lambda: sale_sync(m, src))
            check("premium sync", lambda: premium(m))
            check("idempotent re-sync", lambda: require(I.sync_bot_sales(m, src)["bor"] == 140))
            check("existing 140 kept", lambda: require(len(before) == 139 and con.execute("SELECT COUNT(*) FROM revenue_records").fetchone()[0] == 140 and before <= {
                tuple(r) for r in con.execute("SELECT id,entry_id,source_key,total FROM revenue_records")}))
            check("history import", lambda: require(import_history(m, ROOT / "audit")["bank_mos"] == 725))
            check("bank dedupe", lambda: bank_dedupe(m))
            check("meta dedupe", lambda: meta_dedupe(m))
            cash = {r["name"]: r["id"] for r in con.execute("SELECT * FROM cash_accounts")}
            pid = con.execute("SELECT id FROM partners WHERE name='Ilyos'").fetchone()[0]
            other = con.execute("SELECT id FROM partners WHERE name='Rufat'").fetchone()[0]
            check("FIX2 bank merchant rules and reversal", lambda: fix2_merchants(m, cash))
            check("FIX2 paired transfer and one-sided evidence", lambda: fix2_transfer(m, cash))
            check("FIX2 FIFO microloan repayment, fee and reversal", lambda: fix2_loan(m, cash))
            check("FIX2 incoming grouping, two profits and banner", lambda: fix2_pending(m, cash))
            check("FIX2 revenue subject mapping", lambda: fix2_subjects(m, cash))
            check("FIX2 health job", lambda: fix2_health(m, src))
            check("FIX2 notification after two failures", lambda: asyncio.run(fix2_notify(m)))
            check("receipt match", lambda: receipt_match(m, cash["TBC"]))
            check("transfer both sides", lambda: transfer(m, cash["TBC"], cash["Uzum Bank"]))
            check("investment ≠ revenue", lambda: investment(m, pid, cash["TBC"]))
            check("loan give/repay", lambda: loan(m, pid, cash["TBC"]))
            check("pair saldo", lambda: pair(m, pid, other))
            check("subject profit", lambda: subject(m, cash["TBC"]))
            check("unapproved rules not applied", lambda: raises(lambda: m.compute_distribution("2026-12", 5)))
            check("shares ≤100%", lambda: shares(m, other))
            check("date filters", date_filters)
            check("xlsx export", lambda: require("P&L (foyda va zarar)" in
                  load_workbook(io.BytesIO(R.to_xlsx(m, ["pnl"], DATE, DATE))).sheetnames))
            check("trial balance = 0", lambda: require(m.trial_balance()[0] == m.trial_balance()[1]))
            con.execute("INSERT OR IGNORE INTO fin_roles(tg_id,role) VALUES (10,'super')")
        check("menu", lambda: menu(path))
        check("unauthorized blocked", lambda: auth(path, src))
        check("authorized API and reverse/repost", lambda: api_round_trip(path, src))
        check("FIX2 confirmation API group approve and automatic undo", lambda: fix2_api(path, src))
    print("FAIL" if FAILED else "PASS", f"{len(FAILED)} ta xato")
    return bool(FAILED)


def sale_sync(m, src):
    stat = I.run_sync(m, src, recognize=False)
    assert stat["manbalar"]["sales"]["bor"] == 98
    assert stat["manbalar"]["payments"]["tasdiqlandi"] == 41


def premium(m):
    count, value = m.con.execute("""SELECT COUNT(*),SUM(r.total) FROM revenue_records r
        JOIN journal_entries e ON e.id=r.entry_id WHERE r.source_key LIKE 'bot_payments:%'
        AND r.sold_at>='2026-12-08' AND e.status='posted'""").fetchone()
    assert (count, value) == (7, 153700000)


def bank_dedupe(m):
    import_history(m, ROOT / "audit")
    assert m.con.execute("SELECT COUNT(*) FROM bank_transactions").fetchone()[0] == 725


def meta_dedupe(m):
    assert m.con.execute("SELECT COUNT(*) FROM marketing_spend").fetchone()[0] == 42
    assert not m.con.execute("SELECT 1 FROM journal_entries WHERE source='meta'").fetchone()


def receipt_match(m, cash):
    from datetime import date
    d = "2027-01-03"
    I.store_bank_rows(m, "TBC", "test.csv", "test-receipt", [
        dict(date=d, amount=-122231, description="unique test", counterparty="", raw={}, ref="test")], cash)
    rid = I.add_receipt(m, chat_id=3, message_id=4, paid_at=d, amount=122231)
    I.match_receipts(m)
    row = m.con.execute("SELECT status,bank_txn_id FROM receipts WHERE id=?", (rid,)).fetchone()
    assert row["status"] == "moslandi" and row["bank_txn_id"]


def transfer(m, a, b):
    old_a, old_b = m.cash_balance(a), m.cash_balance(b)
    m.transfer(from_cash=a, to_cash=b, amount=700, date=DATE)
    assert (m.cash_balance(a), m.cash_balance(b)) == (old_a-700, old_b+700)
    assert m.con.execute("SELECT MAX(n) FROM (SELECT COUNT(*) n FROM bank_transactions WHERE entry_id IS NOT NULL "
                         "GROUP BY entry_id)").fetchone()[0] == 2


def investment(m, pid, cash):
    before = m.pnl(DATE, DATE, all_subjects=True)
    iid = m.invest(partner_id=pid, amount=1000, cash_account_id=cash, date=DATE, kind="qarz")
    m.return_investment(iid, 200, DATE)
    assert m.pnl(DATE, DATE, all_subjects=True) == before
    assert m.con.execute("SELECT returned FROM investments WHERE id=?", (iid,)).fetchone()[0] == 200


def loan(m, pid, cash):
    before = m.partner_balance(pid)
    lid = m.loan(direction="berilgan", partner_id=pid, amount=1000, cash_account_id=cash, date=DATE)
    m.repay_loan(loan_id=lid, amount=600, cash_account_id=cash, date=DATE)
    assert m.loan_outstanding(lid) == 400
    assert m.partner_balance(pid) == before + 400


def pair(m, a, b):
    m.add_pair_movement(a, b, 300, DATE, "opening")
    m.add_pair_movement(b, a, 200, DATE, "qaytarish")
    rows = R.pair_statement(m, a, b)["qatorlar"]
    assert rows[-1]["saldo"] == 100 and rows[-1]["saldo_izoh"] == "Rufat Ilyosga qarzdor"


def subject(m, cash):
    m.record_sale(sold_at=DATE, cash_account_id=cash, unit_price=10000, subject_id=5)
    m.record_expense(spent_at=DATE, title="Test", category="Boshqa", cash_account_id=cash, amount=6000, subject_id=5)
    assert m.pnl(DATE, DATE, 5)["net"] == 4000


def shares(m, pid):
    assert len(m._rules(5, include_unapproved=True)) == 3
    rule = m.con.execute("SELECT id FROM profit_rules WHERE partner_id=? AND subject_id=5", (pid,)).fetchone()[0]
    m.edit_profit_rule(rule, 7000, DATE)
    raises(lambda: m.approve_profit_rules(5))
    m.edit_profit_rule(rule, 4000, DATE)
    m.approve_profit_rules(5)
    did = m.compute_distribution("2026-12", 5)
    assert did > 0
    assert m.con.execute("SELECT SUM(percent_bp) FROM profit_shares WHERE distribution_id=?", (did,)).fetchone()[0] == 8000


def date_filters():
    assert R.period("kecha", DATE) == ("2026-12-13", "2026-12-13")
    assert R.period("otgan_hafta", DATE) == ("2026-12-07", "2026-12-13")
    assert R.period("otgan_oy", DATE) == ("2026-11-01", "2026-11-30")


def menu(path):
    old_db, old_url = moliya_bot.DB, settings.WEBAPP_URL
    moliya_bot.DB, settings.WEBAPP_URL = str(path), "https://example.test"
    sent = []
    async def record(*args, **kwargs):
        sent.append((args, kwargs))
    try:
        actor = SimpleNamespace(from_user=SimpleNamespace(id=10), message=SimpleNamespace(answer=record), answer=record)
        asyncio.run(moliya_bot.open_menu(actor))
        kb = sent[0][1]["reply_markup"].inline_keyboard
        assert len([b for row in kb for b in row]) == 15
        assert kb[-1][0].web_app.url == "https://example.test/moliya"
        sent.clear()
        actor.from_user.id = 99
        asyncio.run(moliya_bot.open_menu(actor))
        assert sent[0][1]["show_alert"]
    finally:
        moliya_bot.DB, settings.WEBAPP_URL = old_db, old_url


def signed(uid):
    fields = {"auth_date": str(int(time.time())), "user": json.dumps({"id": uid})}
    check = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()))
    key = hmac.digest(b"WebAppData", settings.BOT_TOKEN.encode(), hashlib.sha256)
    fields["hash"] = hmac.new(key, check.encode(), hashlib.sha256).hexdigest()
    return {"X-Telegram-Init-Data": urlencode(fields)}


def auth(path, src):
    configure(str(path), src)
    client = TestClient(standalone_app())
    token = settings.BOT_TOKEN
    settings.BOT_TOKEN = "test-token"
    try:
        for route in ("me", "dashboard", "royxat/kirimlar", "eksport", "qamrov", "tasdiqlash", "chek/1/fayl"):
            assert client.get("/api/moliya/" + route).status_code == 401
            assert client.get("/api/moliya/" + route, headers=signed(99)).status_code == 403
        assert client.get("/api/moliya/me", headers=signed(10)).status_code == 200
        assert client.get("/api/moliya/me", headers={"X-Telegram-Init-Data": "user=%7B%22id%22%3A10%7D"}).status_code == 401
    finally:
        settings.BOT_TOKEN = token


def api_round_trip(path, src):
    configure(str(path), src, auth_override=lambda _: 10)
    client = TestClient(standalone_app())
    for route in ("dashboard", "royxat/investitsiyalar", "royxat/chiqimlar?guruh=reklama", "avtomatika", "qamrov",
                  "tasdiqlash", "juftlik/1/2", "eksport?fmt=pdf"):
        response = client.get("/api/moliya/" + route)
        assert response.status_code == 200, (route, response.text)
    body = {"sana": DATE, "kassa_id": 1, "narx": 20}
    response = client.post("/api/moliya/kirim", json=body)
    assert response.status_code == 200, response.text
    eid = response.json()["entry_id"]
    response = client.post("/api/moliya/kirim", json={**body, "tahrir_id": eid, "narx": 21})
    assert response.status_code == 200, response.text
    with closing(sqlite3.connect(path)) as con:
        assert con.execute("SELECT reversed_by_id FROM journal_entries WHERE id=?", (eid,)).fetchone()[0]
        assert con.execute("PRAGMA integrity_check").fetchone()[0] == "ok"



def fix2_bank(m, cash, *, bank="Uzum Bank", ref, description, amount, card=None, day=DATE, **raw):
    if card is None:
        card = "0157" if bank == "Uzum Bank" else "6394"
    out = I.store_bank_rows(m, bank, "FIX2-test.csv", ref, [
        dict(date=day, amount=amount, description=description, counterparty="",
             raw={"karta": "******" + card, **raw}, ref=ref)], cash[bank])
    assert out["yangi"] == 1
    return m.con.execute("SELECT id FROM bank_transactions WHERE import_id=?", (out["import_id"],)).fetchone()[0]


def fix2_merchants(m, cash):
    fixture_merchants = ["META", "ANTHROPIC", "OPENAI", "GOOGLE GEMINI", "HETZNER", "HOSTINGER", "NAMECHEAP"]
    tids = {
        category: fix2_bank(m, cash, ref=f"merchant-{i}", description=merchant, amount=-190001-i)
        for i, (category, merchant) in enumerate(zip(rules.MERCHANTS, fixture_merchants))
    }
    private = fix2_bank(m, cash, ref="private-meta", description="FACEBK", amount=-190110, card="9898")
    receipt = I.add_receipt(m, chat_id=7, message_id=1, paid_at=DATE, amount=190001)
    I.match_receipts(m)
    stats = rules.apply_rules(m)
    assert all(stats.get(name, 0) >= 1 for name in tids)
    assert stats["Meta Target"] == 215
    for category, tid in tids.items():
        row = m.con.execute("""SELECT cat.name,t.status FROM bank_transactions t
             JOIN expense_records e ON e.entry_id=t.entry_id JOIN expense_categories cat ON e.category_id=cat.id
             WHERE t.id=?""", (tid,)).fetchone()
        assert tuple(row) == (category, "kiritildi")
    assert m.con.execute("SELECT status FROM receipts WHERE id=?", (receipt,)).fetchone()[0] == "tasdiqlandi"
    assert m.con.execute("SELECT status FROM bank_transactions WHERE id=?", (private,)).fetchone()[0] == "kutilmoqda"
    assert any("Hamkor o‘z pulidan" in g["label"] for g in confirmations.pending(m))
    assert m.con.execute("SELECT COUNT(*) FROM marketing_spend").fetchone()[0] == 42
    run = m.con.execute("SELECT id FROM fin_rule_runs WHERE bank_ids=?", (json.dumps([tids["Meta Target"]]),)).fetchone()[0]
    assert rules.reverse_rule(m, run)
    assert m.con.execute("SELECT status,entry_id FROM bank_transactions WHERE id=?", (tids["Meta Target"],)).fetchone()[1] is None
    paid_receipt = I.add_receipt(m, chat_id=7, message_id=2, paid_at=DATE, amount=777777,
                                 txn_ref="late-bank-rrn")
    paid_entry = I.confirm_receipt(m, paid_receipt, category="Claude", cash_account_id=cash["Uzum Bank"])
    late_bank = fix2_bank(m, cash, ref="late-bank-row", description="ANTHROPIC",
                         amount=-777777, rrn="late-bank-rrn")
    assert not rules.apply_rules(m)
    assert m.con.execute("SELECT entry_id FROM bank_transactions WHERE id=?", (late_bank,)).fetchone()[0] == paid_entry
    assert m.con.execute("SELECT COUNT(*) FROM audit_log WHERE action='avto_qoida_bekor' AND entity_id=?", (run,)).fetchone()[0] == 1


def fix2_transfer(m, cash):
    first = fix2_bank(m, cash, bank="TBC", ref="transfer-out", description="Visa Direct *0157", amount=-865421)
    second = fix2_bank(m, cash, ref="transfer-in", description="P2P Visa Direct", amount=865421, day="2026-12-15")
    one = fix2_bank(m, cash, bank="TBC", ref="transfer-one", description="Visa Direct *0157", amount=-865422)
    assert rules.apply_rules(m)[rules.TRANSFER] == 1
    entries = [m.con.execute("SELECT entry_id FROM bank_transactions WHERE id=?", (tid,)).fetchone()[0]
               for tid in (first, second, one)]
    assert entries[0] and entries[0] == entries[1] and entries[2] is None
    assert any("ikkinchi kassa tomoni" in i["reason"] for g in confirmations.pending(m)
               for i in g["items"] if i.get("bank_txn_id") == one)


def fix2_loan(m, cash):
    before = [r for r in R.loans_report(m) if r["kontragent"] == "Uzum mikroqarz"]
    oldest = min(before, key=lambda r: (r["issued_at"], r["id"]))
    tid = fix2_bank(m, cash, ref="loan-payment", description="Uzum mikroqarz qaytarimi",
                    amount=-(oldest["principal"] + 170), fee_tiyin=70)
    assert rules.apply_rules(m) == {rules.REPAY: 1}
    after = [r for r in R.loans_report(m) if r["kontragent"] == "Uzum mikroqarz"]
    assert m.loan_outstanding(oldest["id"]) == 0
    assert sum(r["qoldiq"] for r in before) - sum(r["qoldiq"] for r in after) == oldest["principal"] + 100
    assert m.con.execute("""SELECT x.amount FROM expense_records x JOIN journal_entries e ON e.id=x.entry_id
                             WHERE e.bank_txn_id=? AND x.category_id=?""",
                          (tid, m.category_id("Bank komissiyalari"))).fetchone()[0] == 70
    run = m.con.execute("SELECT id FROM fin_rule_runs WHERE bank_ids=?", (json.dumps([tid]),)).fetchone()[0]
    assert len(rules.reverse_rule(m, run)) == 3
    assert m.loan_outstanding(oldest["id"]) == oldest["principal"]


def fix2_pending(m, cash):
    ids = {fix2_bank(m, cash, ref=f"bonus-{i}", description="cashback", amount=125+i)
           for i in range(2)}
    unknown = fix2_bank(m, cash, ref="unmatched-sale", description="customer transfer", amount=12345678)
    priced = fix2_bank(m, cash, ref="tariff-price", description="incoming bank", amount=19900000)
    assert not rules.apply_rules(m)
    assert all(m.con.execute("SELECT entry_id FROM bank_transactions WHERE id=?", (tid,)).fetchone()[0] is None
               for tid in ids | {unknown, priced})
    groups = confirmations.pending(m)
    group = next(g for g in groups if g["action"] == "cashback" and ids <=
                 {i["bank_txn_id"] for i in g["items"]})
    assert any(g["action"] == "kirim_sotuv" and any(i.get("bank_txn_id") == priced for i in g["items"]) for g in groups)
    dashboard = R.dashboard(m, DATE, DATE)
    assert dashboard["tasdiqlanmagan"] == sum(g["count"] for g in groups)
    assert dashboard["tasdiq_kutayotgan_summa"] == sum(g["amount"] for g in groups)
    assert dashboard["taxminiy_sof_foyda"] > dashboard["sof_foyda"]
    assert any(not item["qamrov"] and item["xarajat"] is None for item in dashboard["grafik_oylar"])
    assert confirmations.finish_group(m, group["id"], group["version"], True) == group["count"]
    raises(lambda: confirmations.finish_group(m, group["id"], group["version"], True))


def fix2_subjects(m, cash):
    eid = m.record_sale(sold_at="2026-12-13", unit_price=1300, cash_account_id=cash["TBC"], product_name="Tarix kursi")
    assert m.con.execute("SELECT subject_id FROM revenue_records WHERE entry_id=?", (eid,)).fetchone()[0] == 5
    rows = {r["fan"]: r for r in R.by_subject(m, "2026-01-01", DATE)}
    assert rows["Umumiy"]["sotuv"] == 0
    assert rows["Fan aniqlanmagan"]["soni"] == 42
    assert sum(r["sotuv"] for r in rows.values()) == m.pnl("2026-01-01", DATE, all_subjects=True)["revenue"]


def fix2_health(m, src):
    result = jobs.run_job(m, "yaxlitlik", lambda: jobs.integrity(m, src), is_check=True)
    assert result["manbada"] == result["moliyada"] == 140
    assert (result["sqlite"], result["farq"], result["takror"]) == (["ok"], 0, 0)
    assert jobs.run_job(m, "yaxlitlik", lambda: 1/0, every=86400) is None
    assert m.con.execute("SELECT ok FROM fin_jobs WHERE name='yaxlitlik'").fetchone()[0]


async def fix2_notify(m):
    with m.tx():
        m.con.execute("INSERT OR IGNORE INTO fin_roles(tg_id,role) VALUES (10,'super')")
    notices = []
    async def send(who, text):
        notices.append((who, text))
    jobs.record_job(m, "sinxron", None, "test-1")
    await jobs.notify_failures(m, send)
    assert not notices
    jobs.record_job(m, "sinxron", None, "test-2")
    await jobs.notify_failures(m, send)
    recipients = {row[0] for row in m.con.execute("SELECT tg_id FROM fin_roles WHERE role='super'")}
    assert len(notices) == len(recipients) and {who for who, _ in notices} == recipients
    assert all("2 marta" in text for _, text in notices)
    await jobs.notify_failures(m, send)
    assert len(notices) == len(recipients)
    jobs.record_job(m, "sinxron", {}, None)
    assert tuple(m.con.execute("SELECT consecutive_failures,notified_at FROM fin_jobs WHERE name='sinxron'").fetchone()) == (0, None)


def fix2_api(path, src):
    configure(str(path), src, auth_override=lambda _: 10)
    client = TestClient(standalone_app())
    base = "/api/moliya"
    groups = client.get(base + "/tasdiqlash-guruhlar").json()
    group = next(g for g in groups if g["action"] == "kirim_sotuv")
    response = client.post(base + "/tasdiqlash-guruhlar/" + group["id"],
                           json={"amal": "tasdiqla", "version": group["version"]})
    assert response.status_code == 200 and response.json()["soni"] == group["count"], response.text
    runs = client.get(base + "/avto-qoidalar").json()
    active = next(r for r in runs if r["undone_at"] is None)
    response = client.post(base + f"/avto-qoidalar/{active['id']}/bekor")
    assert response.status_code == 200 and response.json()["reversals"], response.text

if __name__ == "__main__":
    sys.exit(main())
