# -*- coding: utf-8 -*-
"""30/30 mapping tugagach ikkinchi QA o'tishi.

Oltita tekshiruv:
  1  tugun boshqa sohaga tushib qolganmi (botanika savoli odam
     organizmi bo'limiga va h.k.)
  2  agent_section_id va agent_topic_id bir-biriga mosmi
  3  agent_subtopic_id haqiqatan shu mavzuning bolasimi
  4  manba (sinf/darslik) va tanlangan bo'lim ziddiyatda emasmi
  5  o'xshash savollar turli tugunga ketib qolmaganmi
  6  Q29 kabi AUTO_SUGGESTION xatolari kanonikka o'tmaganmi

    venv/Scripts/python.exe tools/biologiya/ekspert_qa.py
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"

# Darslik sinfi -> shu sinfda kutiladigan bo'limlar.
# Bu QATTIQ qoida emas: umumbiologiya darsliklari (9-11) deyarli
# barcha bo'limga tegishli bo'lishi mumkin. Faqat 6, 7, 8-sinf
# ixtisoslashgan (botanika / zoologiya / odam), shuning uchun
# ziddiyat aynan shularda mazmunli.
SINF_BOLIM = {
    6: {"B01", "B03", "B04"},
    7: {"B01", "B03", "B04"},
    8: {"B05"},
}


def _yukla():
    taks = {n["id"]: n for n in json.loads(
        (FAN / "05_taksonomiya" / "BIO_MS_TAXONOMY_V1.json")
        .read_text(encoding="utf-8"))["tugunlar"]}
    qaror = json.loads((FAN / "05_taksonomiya" / "_ekspert_qarorlar.json")
                       .read_text(encoding="utf-8"))
    from openpyxl import load_workbook
    ws = load_workbook(FAN / "Biology_Expert_Mapping.xlsx")["Expert_Mapping"]
    taklif = {r[0]: {"qismiy": r[7], "bolim": r[5], "ball": r[17]}
              for r in ws.iter_rows(min_row=2, values_only=True)}
    return taks, qaror["qarorlar"], taklif


def tekshir() -> list[dict]:
    taks, qaror, taklif = _yukla()
    refs = defaultdict(list)
    for r in json.loads((FAN / "06_ocr" / "_savol_manba_refs.json")
                        .read_text(encoding="utf-8")):
        refs[r["question_id"]].append(r)

    topilma: list[dict] = []

    def qayd(tekshiruv, qid, daraja, matn):
        topilma.append({"tekshiruv": tekshiruv, "question_id": qid,
                        "daraja": daraja, "izoh": matn})

    for q in qaror:
        qid = q["question_id"]
        qis, mav, bol = (q["agent_subtopic_id"], q["agent_topic_id"],
                         q["agent_section_id"])

        # 2 — bo'lim / mavzu mosligi
        if taks[mav]["ota"] != bol:
            qayd("2 bo'lim-mavzu", qid, "XATO",
                 f"{mav} ning otasi {taks[mav]['ota']}, yozilgani {bol}")

        # 3 — mavzu / qismiy ajdodligi
        if taks[qis]["ota"] != mav:
            qayd("3 mavzu-qismiy", qid, "XATO",
                 f"{qis} ning otasi {taks[qis]['ota']}, yozilgani {mav}")

        # 1 va 4 — manba sinfi va bo'lim ziddiyati
        sinflar = {r["sinf"] for r in refs[qid]}
        kutilgan = set()
        ixtisos = sinflar & set(SINF_BOLIM)
        for s in ixtisos:
            kutilgan |= SINF_BOLIM[s]
        if ixtisos and sinflar <= set(SINF_BOLIM) and bol not in kutilgan:
            qayd("1/4 soha ziddiyati", qid, "TEKSHIRILSIN",
                 f"manba sinf(lar) {sorted(sinflar)}, kutilgan bo'lim "
                 f"{sorted(kutilgan)}, yozilgani {bol}")

        # 6 — mashina taklifi kanonikka o'tganmi
        t = taklif.get(qid, {})
        if t.get("ball") == 1 and t.get("qismiy") != q["agent_subtopic_nom"]:
            qayd("6 taklif regressiyasi", qid, "OK",
                 f"suggestion_score = 1.00 bo'lsa ham taklif RAD ETILDI "
                 f"(«{t['qismiy']}» -> «{q['agent_subtopic_nom']}»)")
        elif t.get("qismiy") == q["agent_subtopic_nom"]:
            qayd("6 taklif regressiyasi", qid, "MOS",
                 f"taklif agent qarori bilan mos keldi "
                 f"(ball {t.get('ball')})")

    # 5 — o'xshash savollar turli tugunda
    guruh = defaultdict(list)
    for q in qaror:
        guruh[q["agent_topic_id"]].append(q)
    juft = [("NMT02-Q23", "NMT02-Q24"), ("NMT02-Q29", "NMT02-Q30"),
            ("NMT02-Q07", "NMT02-Q18"), ("NMT02-Q19", "NMT02-Q22"),
            ("NMT02-Q11", "NMT02-Q12")]
    xarita = {q["question_id"]: q for q in qaror}
    for a, b in juft:
        qa, qb = xarita[a], xarita[b]
        bir = qa["agent_subtopic_id"] == qb["agent_subtopic_id"]
        qayd("5 o'xshash savollar", f"{a}/{b}",
             "MOS" if bir else "FARQLI",
             f"{qa['agent_subtopic_id']} vs {qb['agent_subtopic_id']}"
             + ("" if bir else " — mazmuni yaqin, lekin tugun boshqa; "
                               "sabab agent_note da"))
    return topilma


def main() -> int:
    t = tekshir()
    yol = FAN / "06_ocr" / "_ekspert_qa.json"
    yol.write_text(json.dumps(t, ensure_ascii=False, indent=2),
                   encoding="utf-8")
    print(f"Yozildi: {yol.relative_to(ILDIZ)}  ({len(t)} yozuv)")
    from collections import Counter
    print(dict(Counter(x["daraja"] for x in t)))
    for x in t:
        if x["daraja"] in ("XATO", "TEKSHIRILSIN", "FARQLI"):
            print(f"  [{x['daraja']}] {x['tekshiruv']} {x['question_id']}: "
                  f"{x['izoh']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
