"""Parallel agentlar uchun ish taqsimoti, javob kaliti va usul presedenti.

Nega alohida modul: `store.py` ni jonli agentlar chaqirib turadi, unga tegish
ishlayotgan to'lqinni buzishi mumkin. Bu modul mustaqil ishlaydi va sxemani
o'zi migratsiya qiladi.

Buyruqlar:
  claim <pdf> <nechta> <egasi>   keyingi bo'sh betlar blokini ijaraga oladi
  drop <egasi>                   ijarani bekor qiladi (agent yiqilganda)
  leases                         hozirgi ijaralar
  keys scopes <json>             kalit qaysi bet oralig'ini qamrashini yozadi
  keys load <json>               javoblar kalitini bazaga yuklaydi
  keys audit [pdf]               saqlangan javoblarni kalit bilan solishtiradi
  precedent <matn>               o'xshash savollarda qaysi usul ishlatilgan
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from pathlib import Path

DB_PATH = Path("data/ai_ustoz.db")

# Bet «bo'sh» hisoblanmaydigan holatlar. Ro'yxat oq ro'yxat emas, qora ro'yxat —
# `ledger init` qanday boshlang'ich status qo'ygani muhim emas.
TERMINAL = ("done", "skipped")

# O'lchangan haqiqat: agentlar 9 betni 25–100 daqiqada tugatadi, ba'zan
# undan ham ko'p (xira skan, ko'p chizma). 90 daqiqa juda tor edi — ishlayotgan
# agentning ijarasi tugab, betlarini boshqasi olib qo'yishi mumkin edi.
DEFAULT_LEASE_MIN = 240


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=120)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=120000")
    return conn


def ensure_schema(conn: sqlite3.Connection) -> None:
    """Ijaraga olish ustunlari va kalitlar jadvali.

    `status` ustuniga TEGILMAYDI — uni `mark_page` va `ledger status` ishlatadi.
    Ijara alohida ustunlarda yashaydi, shuning uchun eski kod buzilmaydi.
    """
    cols = {r["name"] for r in conn.execute("PRAGMA table_info(qbank_pages)")}
    for name, decl in (("lease_owner", "TEXT"), ("lease_until", "TEXT")):
        if name not in cols:
            conn.execute(f"ALTER TABLE qbank_pages ADD COLUMN {name} {decl}")

    # Savol raqami kitob ichida NOYOB EMAS — IDC kitoblarida har bobda 1 dan
    # qayta boshlanadi (IDC-1 da №9 o'n to'rt marta uchraydi). Shuning uchun
    # kalit `key_page` bilan birga saqlanadi: kalit beti bobni bir qiymatli
    # aniqlaydi, chunki har bob o'z kaliti bilan tugaydi.
    # Bitta kalit betida BIR NECHTA test kaliti bo'lishi mumkin: Milliy
    # sertifikat b265 da MOCK 7 va MOCK 8 birga turibdi va ikkalasida ham
    # savollar #1..#45 deb raqamlangan. Shuning uchun `covers_from` (kalit
    # qamragan birinchi bet) ham kalitning bir qismi — u testni ajratadi.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS qbank_answer_keys (
            source_pdf   TEXT NOT NULL,
            key_page     INTEGER NOT NULL,   -- kalit turgan bet
            covers_from  INTEGER NOT NULL,   -- qaysi testga tegishli (scope boshi)
            question_no  TEXT NOT NULL,
            key_value    TEXT,          -- matn kitoblari: javobning o'zi
            key_letter   TEXT,          -- mock testlar: A/B/C/D
            notes        TEXT,
            PRIMARY KEY (source_pdf, key_page, covers_from, question_no)
        )""")

    # Kalit qaysi betlarni qamrashini TAXMIN QILMAYMIZ. IDC Geometriya'da
    # raqamlash 9 marta 1 ga qaytadi, kalit beti esa 6 ta — ya'ni «oldingi
    # kalitdan shu kalitgacha» qoidasi ishlamaydi (b3-5 va b12-20 bloklarining
    # kaliti umuman yo'q). Oraliqni kalitni o'qigan agent aniq yozadi.
    conn.execute("""
        CREATE TABLE IF NOT EXISTS qbank_key_scopes (
            source_pdf   TEXT NOT NULL,
            key_page     INTEGER NOT NULL,
            covers_from  INTEGER NOT NULL,   -- birinchi bet (shu bet ham kiradi)
            covers_to    INTEGER NOT NULL,   -- oxirgi bet (shu bet ham kiradi)
            chapter      TEXT,
            PRIMARY KEY (source_pdf, key_page, covers_from)
        )""")
    conn.commit()


# ---------------------------------------------------------------- ijara

def manba_topish(conn: sqlite3.Connection, nom_qismi: str) -> str:
    """Qisqa nomdan ledgerdagi to'liq `source_pdf` ni topadi.

    DOCX manbalari ledgerga LOYIHAGA NISBIY TO'LIQ YO'L bilan yoziladi
    (`UNIQUE (source_pdf, ...)` fanlararo to'qnashmasligi uchun), ya'ni
    ~110 belgili satr. Uni har partiyada qo'lda yozish xatoga olib keladi.
    """
    aynan = conn.execute(
        "SELECT 1 FROM qbank_pages WHERE source_pdf = ? LIMIT 1", (nom_qismi,)).fetchone()
    if aynan:
        return nom_qismi
    mos = [r["source_pdf"] for r in conn.execute(
        "SELECT DISTINCT source_pdf FROM qbank_pages WHERE source_pdf LIKE ?",
        (f"%{nom_qismi}%",))]
    if not mos:
        raise SystemExit(f"Ledgerda mos manba yo'q: {nom_qismi!r}")
    if len(mos) > 1:
        raise SystemExit("Bir nechta manba mos keldi:\n  " + "\n  ".join(mos))
    return mos[0]


def claim(pdf: str, count: int, owner: str,
          lease_minutes: int = DEFAULT_LEASE_MIN) -> list[int]:
    """Keyingi UZLUKSIZ bo'sh betlar blokini atomik ravishda ijaraga oladi.

    Uzluksizlik muhim: agent bob ichida ketma-ket ishlaydi, savol raqamlari
    uzluksizligini tekshiradi. Sakrab ketgan bloklar buni imkonsiz qiladi.

    Ijara muddati o'tsa bet o'z-o'zidan yana bo'sh bo'ladi — agent yiqilsa yoki
    tarmoq uzilsa, betlari jimgina yo'qolmaydi. Alohida tozalovchi kerak emas.
    """
    conn = db()
    ensure_schema(conn)
    conn.isolation_level = None
    conn.execute("BEGIN IMMEDIATE")
    try:
        rows = conn.execute(
            f"""SELECT page_no FROM qbank_pages
                 WHERE source_pdf = ?
                   AND status NOT IN ({','.join('?' * len(TERMINAL))})
                   AND (lease_until IS NULL OR lease_until < datetime('now'))
                 ORDER BY page_no LIMIT ?""",
            (pdf, *TERMINAL, count),
        ).fetchall()

        block: list[int] = []
        for row in rows:
            page = row["page_no"]
            if block and page != block[-1] + 1:
                break          # tirqishda to'xtaymiz — blok uzluksiz qoladi
            block.append(page)

        if block:
            conn.executemany(
                "UPDATE qbank_pages SET lease_owner = ?, "
                "lease_until = datetime('now', ?) "
                "WHERE source_pdf = ? AND page_no = ?",
                [(owner, f"+{lease_minutes} minutes", pdf, p) for p in block],
            )
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise
    finally:
        conn.close()
    return block


def drop(owner: str) -> int:
    conn = db()
    ensure_schema(conn)
    cur = conn.execute(
        "UPDATE qbank_pages SET lease_owner = NULL, lease_until = NULL "
        "WHERE lease_owner = ? AND status NOT IN (?, ?)",
        (owner, *TERMINAL),
    )
    conn.commit()
    conn.close()
    return cur.rowcount


def cmd_leases() -> None:
    conn = db()
    ensure_schema(conn)
    # Tugagan betdagi ijara yozuvi keraksiz — u faqat ro'yxatni chalkashtiradi.
    # Tozalash shu yerda: agent tugagach alohida buyruq berishi shart emas.
    conn.execute(
        f"UPDATE qbank_pages SET lease_owner = NULL, lease_until = NULL "
        f"WHERE lease_owner IS NOT NULL "
        f"  AND status IN ({','.join('?' * len(TERMINAL))})", TERMINAL)
    conn.commit()
    rows = conn.execute(
        """SELECT source_pdf, lease_owner,
                  min(page_no) a, max(page_no) b, count(*) n,
                  max(lease_until) until,
                  sum(status IN ('done','skipped')) tugagan
             FROM qbank_pages
            WHERE lease_owner IS NOT NULL
            GROUP BY source_pdf, lease_owner
            ORDER BY until"""
    ).fetchall()
    if not rows:
        print("ijaralar yo'q")
        return
    now = conn.execute("SELECT datetime('now') t").fetchone()["t"]
    print(f"hozir (UTC): {now}\n")
    for r in rows:
        stale = " MUDDATI O'TGAN" if r["until"] < now else ""
        print(f"  {r['lease_owner']:14} {r['source_pdf'][:34]:36} "
              f"b{r['a']}-{r['b']} ({r['tugagan']}/{r['n']} tugagan) "
              f"-> {r['until']}{stale}")
    conn.close()


# ---------------------------------------------------------------- javob kaliti

def keys_load(json_path: str) -> None:
    """Kalit yozuvlarini yuklaydi.

    Kutilgan format — ro'yxat:
      [{"source_pdf": "...", "question_no": "12", "key_page": 79,
        "covers_from": 64, "key_value": "8\\sqrt{2}", "key_letter": null}]

    `covers_from` — kalit qamragan birinchi bet, ya'ni `qbank_key_scopes`
    dagi mos qatorniki. Bitta kalit betida ikki test bo'lsa, ularni aynan shu
    ustun ajratadi. Avval `keys scopes` ni yuklang.
    """
    payload = json.loads(Path(json_path).read_text(encoding="utf-8"))
    items = payload if isinstance(payload, list) else [payload]
    conn = db()
    ensure_schema(conn)
    missing = [it for it in items if not it.get("key_page")]
    if missing:
        raise SystemExit(
            f"{len(missing)} yozuvda `key_page` yo'q. U majburiy — savol raqami "
            f"kitob ichida noyob emas, bobni faqat kalit beti aniqlaydi.")

    # `covers_from` berilmasa, shu kalit betining yagona qamrovidan olamiz.
    # Bir necha qamrov bo'lsa taxmin qilmaymiz — agent aniq ko'rsatsin.
    resolved = []
    for it in items:
        page = int(it["key_page"])
        cf = it.get("covers_from")
        if cf is None:
            rows = conn.execute(
                "SELECT covers_from FROM qbank_key_scopes"
                " WHERE source_pdf = ? AND key_page = ?",
                (it["source_pdf"], page)).fetchall()
            if len(rows) == 1:
                cf = rows[0]["covers_from"]
            elif not rows:
                raise SystemExit(
                    f"b{page} uchun qamrov yo'q. Avval `keys scopes` ni yuklang "
                    f"yoki har yozuvga `covers_from` qo'shing.")
            else:
                raise SystemExit(
                    f"b{page} da {len(rows)} ta qamrov bor "
                    f"({', '.join(str(r['covers_from']) for r in rows)}). "
                    f"Har yozuvga `covers_from` ni aniq yozing.")
        resolved.append((it["source_pdf"], page, int(cf), str(it["question_no"]),
                         it.get("key_value"), it.get("key_letter"), it.get("notes")))

    conn.executemany(
        """INSERT OR REPLACE INTO qbank_answer_keys
           (source_pdf, key_page, covers_from, question_no,
            key_value, key_letter, notes)
           VALUES (?,?,?,?,?,?,?)""", resolved)
    conn.commit()
    n = conn.execute("SELECT count(*) c FROM qbank_answer_keys").fetchone()["c"]
    conn.close()
    print(f"{len(items)} kalit yozildi; jami {n}")


def scopes_load(json_path: str) -> None:
    """Kalit qaysi bet oralig'ini qamrashini yozadi.

      [{"source_pdf": "...", "key_page": 79, "covers_from": 64,
        "covers_to": 78, "chapter": "6-bob ..."}]
    """
    payload = json.loads(Path(json_path).read_text(encoding="utf-8"))
    items = payload if isinstance(payload, list) else [payload]
    conn = db()
    ensure_schema(conn)
    conn.executemany(
        """INSERT OR REPLACE INTO qbank_key_scopes
           (source_pdf, key_page, covers_from, covers_to, chapter)
           VALUES (?,?,?,?,?)""",
        [(it["source_pdf"], int(it["key_page"]), int(it["covers_from"]),
          int(it["covers_to"]), it.get("chapter")) for it in items],
    )
    conn.commit()
    conn.close()
    print(f"{len(items)} qamrov oralig'i yozildi")


_DROP = str.maketrans("", "", " \t\n{}$\\")

# Gradus belgisi kitobda yozilmaydi, bizda yoziladi — farq emas.
_DEG = re.compile(r"\^\{?\s*\\?circ\s*\}?|°|\\degree")
# «12 ta», «19 marta» — o'lchov so'zi javobning o'zi emas.
_UNIT = re.compile(r"\b(ta|marta|dona|gradus|birlik|sm|cm|mm|m|kg)\b")
_FRAC = re.compile(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}")
# `\dfrac12` — qavssiz shakl (bitta belgili surat/maxraj)
_FRAC2 = re.compile(r"\\[dt]?frac\s*(\w)\s*(\w)")
# Ro'yxat javoblari: «60; 75; 45» va «45; 60; 75» — bir xil javob.
_SPLIT = re.compile(r";|\bva\b")


def _norm(text: str | None) -> str:
    """Solishtirish uchun soddalashtirish.

    Ataylab qo'pol: maqsad AYNI javobni tanib olish, matematik tenglikni
    isbotlash emas. Shovqinni kamaytiradi, hukm chiqarmaydi — farq chiqsa
    odam ko'radi.

    Muhimi: bu **noto'g'ri mos kelish** berishi mumkin emas darajada ehtiyot
    bo'lish shart emas — audit natijasi qo'lda ko'riladi. Aksincha, keraksiz
    farq (gradus belgisi, tartib) haqiqiy xatoni ko'mib yuboradi.
    """
    if text is None:
        return ""
    t = str(text).strip().lower()
    # Kasrni `a/b` ga aylantirmaymiz — `\frac{\sqrt{6}}{3}` dagi ichma-ich
    # qavslarni regex bilan yechish mo'rt chiqadi. Qavslar quyida baribir
    # olib tashlanadi, shuning uchun `\dfrac12` va `\frac{1}{2}` ikkalasi ham
    # `frac12` ga keladi — ichma-ichlik o'z-o'zidan hal bo'ladi.
    for a, b in (("\\dfrac", "\\frac"), ("\\tfrac", "\\frac"),
                 ("\\cdot", "*"), ("\\times", "*"),
                 ("\\left", ""), ("\\right", ""), ("\\sqrt", "sqrt"),
                 ("√", "sqrt"), ("−", "-"), ("–", "-")):
        t = t.replace(a, b)
    t = _DEG.sub("", t)
    # Vergul ikki vazifada: «14, 48, 50» ro'yxat ajratgichi, «4,8» esa o'nlik
    # kasr. Farqi bo'sh joyda — ro'yxatda verguldan keyin probel bo'ladi.
    t = t.replace(", ", ";").replace(",", ".")
    t = _UNIT.sub("", t)
    parts = [p.translate(_DROP) for p in _SPLIT.split(t)]
    return "|".join(sorted(p for p in parts if p))


def _option_text(options_json: str | None, letter: str | None) -> str:
    """Javob harfini (A/B/C/D) variant matniga aylantiradi."""
    if not options_json or not letter:
        return letter or ""
    try:
        opts = json.loads(options_json)
    except Exception:
        return letter
    if isinstance(opts, dict):
        return str(opts.get(letter.strip(), letter))
    if isinstance(opts, list):
        idx = "ABCD".find(letter.strip().upper())
        if 0 <= idx < len(opts):
            return str(opts[idx])
    return letter


def keys_audit(pdf: str | None = None) -> None:
    """Saqlangan javoblarni kalit bilan solishtiradi — RETROSPEKTIV.

    Agent-vaqtidagi tekshiruvdan kuchliroq: allaqachon saqlangan barcha
    savollarni ham qamrab oladi, va hukm agentning so'ziga emas, bazadagi
    ikki qiymatga asoslanadi.
    """
    conn = db()
    ensure_schema(conn)
    # Savolni kalitga bog'lash: raqami mos kelishi YETARLI EMAS — savol shu
    # kalit qamragan bet oralig'ida ham bo'lishi kerak. Oraliq taxmin
    # qilinmaydi, `qbank_key_scopes` dan olinadi.
    sql = """SELECT q.id, q.source_pdf, q.source_page, q.source_number,
                    q.answer_key, q.options_json, q.status,
                    k.key_value, k.key_letter, k.key_page
               FROM question_bank_v2 q
               JOIN qbank_key_scopes sc
                 ON sc.source_pdf = q.source_pdf
                AND q.source_page BETWEEN sc.covers_from AND sc.covers_to
               JOIN qbank_answer_keys k
                 ON k.source_pdf = sc.source_pdf
                AND k.key_page = sc.key_page
                AND k.covers_from = sc.covers_from
                AND k.question_no = q.source_number"""
    args: tuple = ()
    if pdf:
        sql += " WHERE q.source_pdf = ?"
        args = (pdf,)

    rows = conn.execute(sql + " ORDER BY q.source_page, q.id", args).fetchall()
    mos, farq = 0, []
    for r in rows:
        if r["key_letter"]:
            # Mock testlar: kitob ham harf beradi -> harfni harf bilan
            ours, theirs = r["answer_key"], r["key_letter"]
        else:
            # Matn kitoblari: kitob QIYMAT beradi, bazada esa javob HARFI
            # saqlanadi. Harfni variantlar jadvalidan qiymatga aylantiramiz —
            # aks holda solishtirish hech qachon mos kelmaydi.
            ours = _option_text(r["options_json"], r["answer_key"])
            theirs = r["key_value"]
        if _norm(ours) == _norm(theirs):
            mos += 1
        else:
            farq.append((r, ours, theirs))

    print(f"Solishtirildi: {len(rows)}   mos: {mos}   FARQ: {len(farq)}")
    if not rows:
        print("(kalit yoki qamrov yuklanmagan — avval `keys scopes`, `keys load`)")
    for r, ours, theirs in farq:
        print(f"  id={r['id']:5} b{r['source_page']:<4} #{r['source_number']:>4}  "
              f"bizda={str(ours)[:26]:28} kalitda={str(theirs)[:26]}")
    conn.close()


# ---------------------------------------------------------------- presedent

def precedent(needle: str, limit: int = 25) -> None:
    """O'xshash savollarda qaysi usul ishlatilganini ko'rsatadi.

    14 ta agent parallel ishlaganda usul tanlash izchilligi buziladi (bir xil
    tuzilma uchun `660` va `661`). Bu buyruq agentga oldingi qarorni ko'rsatadi.
    """
    conn = db()
    like = f"%{needle}%"
    rows = conn.execute(
        """SELECT q.method_type_id, count(*) n,
                  min(q.source_book || ' b' || q.source_page) misol
             FROM question_bank_v2 q
            WHERE (q.stem_text LIKE ? OR q.latex_body LIKE ?
                   OR q.classify_reason LIKE ?)
              AND q.method_type_id IS NOT NULL
            GROUP BY q.method_type_id
            ORDER BY n DESC LIMIT ?""",
        (like, like, like, limit),
    ).fetchall()
    if not rows:
        print(f"«{needle}» bo'yicha presedent yo'q — sen birinchisisan")
        return
    ids = [str(r["method_type_id"]) for r in rows]
    names = dict(conn.execute(
        f"SELECT id, name FROM method_types "
        f"WHERE id IN ({','.join('?' * len(ids))})", ids).fetchall())
    print(f"«{needle}» uchun oldingi qarorlar:")
    for r in rows:
        mid = r["method_type_id"]
        print(f"  {r['n']:4} ta  `{mid}`  {str(names.get(mid, '?'))[:46]:48} "
              f"({r['misol']})")
    conn.close()


# ---------------------------------------------------------------- CLI

def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        raise SystemExit(1)
    cmd = sys.argv[1]

    if cmd == "claim":
        pdf, count, owner = sys.argv[2], int(sys.argv[3]), sys.argv[4]
        conn = db()
        try:
            pdf = manba_topish(conn, pdf)
        finally:
            conn.close()
        block = claim(pdf, count, owner)
        if not block:
            print("BO'SH — bu kitobda olinmagan bet qolmadi")
        else:
            print(f"{owner}: b{block[0]}-{block[-1]} ({len(block)} bet)")
            print(" ".join(map(str, block)))
    elif cmd == "drop":
        print(f"{drop(sys.argv[2])} bet ozod qilindi")
    elif cmd == "leases":
        cmd_leases()
    elif cmd == "keys":
        sub = sys.argv[2]
        if sub == "load":
            keys_load(sys.argv[3])
        elif sub == "scopes":
            scopes_load(sys.argv[3])
        elif sub == "audit":
            # argv: claim.py keys audit [pdf]  ->  pdf argv[3], argv[4] emas
            keys_audit(sys.argv[3] if len(sys.argv) > 3 else None)
        else:
            raise SystemExit(f"noma'lum: keys {sub}")
    elif cmd == "precedent":
        precedent(" ".join(sys.argv[2:]))
    else:
        raise SystemExit(f"noma'lum buyruq: {cmd}")


if __name__ == "__main__":
    main()
