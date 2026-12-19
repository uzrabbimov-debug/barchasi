#!/usr/bin/env python3
"""Mavzu ro'yxati (bot bazasi nusxasidan, faqat o'qish): python3 mavzular.py fizika|tarix"""
import json, sqlite3, sys
SNAP = "file:/opt/claude-navbat/manba/snapshot/current.db?mode=ro"
FAN = {"fizika": (4, "fzi_"), "tarix": (5, "trd_"), "geografiya": (9, "geo_")}
sid, pre = FAN[sys.argv[1]]
c = sqlite3.connect(SNAP, uri=True)
out = []
for i, kod, nom, bo, sec in c.execute(
        "select id, code, name_uz_lat, section, section_no from topics where subject_id=? and code like ? order by \"order\", id",
        (sid, pre + "%")):
    sub = [r[0] for r in c.execute("select name from subtopics where topic_id=? order by \"order\"", (i,))]
    n = c.execute("select count(*) from tests where topic_id=?", (i,)).fetchone()[0]
    out.append({"mavzu_id": i, "mavzu_kodi": kod, "mavzu": nom, "bolim": bo, "bolim_no": sec,
                "kichik_mavzular": sub, "mavjud_testlar": n})
print(json.dumps(out, ensure_ascii=False, indent=1))
