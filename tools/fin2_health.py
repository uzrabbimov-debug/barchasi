"""Moliya bazasi holati va oxirgi avtomatika natijalari."""
import argparse
from contextlib import closing
import json
import sqlite3
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bot.moliya import Moliya, connect, migrate, som
from bot.moliya.confirmations import pending
from bot.moliya.jobs import integrity, run_job
from bot.moliya.rules import apply_rules


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=ROOT / "staging.db")
    parser.add_argument("--src", type=Path, default=ROOT / "src_subset.db")
    parser.add_argument("--rules", action="store_true", help="Bank qoidalarini qo‘llash")
    args = parser.parse_args()
    if not args.db.is_file() or args.db.resolve() == (ROOT / "data/moliya.db").resolve():
        parser.error("Mavjud moliya nusxasini ko‘rsating")
    with closing(connect(str(args.db))) as con:
        migrate(con)
        m = Moliya(con)
        if args.rules:
            print("Qoidalar", json.dumps(apply_rules(m), ensure_ascii=False))
        try:
            result = run_job(m, "yaxlitlik", lambda: integrity(m, args.src), is_check=True)
        except (OSError, ValueError, sqlite3.Error) as exc:
            result = None
            print(f"Yaxlitlik tekshiruvini bajarib bo‘lmadi · {exc}")
        print(f"Moliya holati — {args.db.name}")
        if result:
            print(f"Jurnal farqi {som(result['farq'])} · SQLite {', '.join(result['sqlite'])}"
                  f" · tashqi kalit xatosi {result['tashqi_kalit_xatosi']}")
            print(f"Kirimlar {result['moliyada']}/{result['manbada']} · takror {result['takror']}"
                  f" · yetishmagan {len(result['yetishmaydi'])} · ortiqcha {len(result['ortiqcha'])}")
        groups = pending(m)
        print(f"Tasdiq kutmoqda {len(groups)} guruh, {sum(g['count'] for g in groups)} yozuv, "
              f"{som(sum(g['amount'] for g in groups))}")
        for job in con.execute("SELECT * FROM fin_jobs ORDER BY name"):
            state = "joyida" if job["ok"] else job["error"]
            print(f"{job['name']}  {job['last_run']}  {state}  · ketma-ket xato {job['consecutive_failures']}")
        return not con.execute("SELECT ok FROM fin_jobs WHERE name='yaxlitlik'").fetchone()[0]


if __name__ == "__main__":
    sys.exit(main())
