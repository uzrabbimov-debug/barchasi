#!/usr/bin/env python3
"""Mavzuning mavjud test savollari (takrorlamaslik uchun): python3 mavjud.py <topic_id>"""
import sqlite3, sys
SNAP = "file:/opt/claude-navbat/manba/snapshot/current.db?mode=ro"
c = sqlite3.connect(SNAP, uri=True)
for (q,) in c.execute("select question_text from tests where topic_id=? order by id", (int(sys.argv[1]),)):
    print("-", " ".join((q or "").split())[:200])
