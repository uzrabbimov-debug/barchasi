# -*- coding: utf-8 -*-
"""Savol → § → rasmiy kichik mavzu (dalil zanjiri bilan).

Dalil manbalari (mustaqil):
  1) § sarlavhasi (bet + satr; pages.headings) → crosswalk.X
  2) THEORY_FINAL nazariya birligi bet oralig'i (oldingi audit)
  3) nomzodlar ichida savol matnidagi belgilovchi atama (crosswalk.KEYWORDS)
Fuzzy o'xshashlik bilan hech narsa STRONG bo'lmaydi.
"""
from __future__ import annotations

import csv
import re
from collections import defaultdict

from tools.biologiya.final import crosswalk as C
from tools.biologiya.final import pages as P
from tools.biologiya.overnight import manba as M

MAPPED = ("EXACT_SOURCE_MAPPING", "STRONG_SOURCE_MAPPING")


def _rcsv(nom):
    with open(M.AUDIT / nom, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _k(s: str) -> str:
    s = M.norm(s)
    s = re.sub(r"[‘’'`ʻʼ*^°′“”\"]", "", s)
    return re.sub(r"[^a-zа-я0-9]", "", s)


class Mapper:
    def __init__(self):
        self.tax = {r["topic_id"]: r for r in _rcsv("TAXONOMY_FINAL.csv")}
        self.units = defaultdict(list)
        for t in _rcsv("THEORY_FINAL.csv"):
            if t["source_id"] and t["subtopic_id"] and t["content_status"] in ("EXPERT_REVIEW", "MAPPING_PENDING"):
                self.units[t["source_id"]].append((int(t["source_page_start"]), int(t["source_page_end"]),
                                                   t["subtopic_id"], t["theory_id"]))
        self.heads = {}
        self.pages = {}
        self.agent = {}
        import json
        eq = M.manba_ildizi() / "05_taksonomiya" / "_ekspert_qarorlar.json"
        if eq.exists():
            for x in json.loads(eq.read_text(encoding="utf-8")).get("qarorlar", []):
                self.agent[x["question_id"]] = x

    # -------------------------------------------------------------- joylashuv
    def _book(self, kod):
        if kod not in self.heads:
            self.heads[kod] = P.headings(kod) if kod in C.X else []
            self.pages[kod] = P.page_lines(kod) if kod in P.BOOKS else {}
        return self.heads[kod], self.pages[kod]

    def locate(self, kod: str, page: int, text: str) -> int | None:
        _, pages = self._book(kod)
        lines = pages.get(page) or []
        key = _k(text)[:22]
        if not key:
            return None
        acc = ""
        starts = []
        for i, s in enumerate(lines):
            starts.append((len(acc), i))
            acc += _k(s)
        j = acc.find(key)
        if j < 0:
            j = acc.find(key[:12]) if len(key) >= 12 else -1
        if j < 0:
            return None
        line = 0
        for off, i in starts:
            if off <= j:
                line = i
        return line

    def section(self, kod: str, page: int, text: str) -> tuple[dict | None, int | None]:
        heads, _ = self._book(kod)
        line = self.locate(kod, page, text)
        return P.section_at(heads, page, line), line

    # -------------------------------------------------------------- xarita
    def sub_name(self, sid: str) -> str:
        return self.tax.get(sid, {}).get("topic_name", "")

    def map(self, u: dict) -> dict:
        out = {"topic_id": "", "subtopic_id": "", "mapping_status": "NO_MAPPING", "mapping_method": "",
               "mapping_evidence": "", "mapping_candidates": "", "section_no": "", "section_title": "",
               "section_evidence": "", "question_line": ""}
        kod = u["mapping_book"]
        text = u["question_text_original"]
        # milliy test / boshqa: § yo'q
        if kod not in C.X:
            nmt_key = f"{kod}#{u['source_question_no']}" if kod.startswith("nmt") else None
            if u.get("topic_id") or u.get("mapping_candidates"):
                out.update(mapping_status="MAPPING_PENDING", mapping_method="PRIOR_AGENT_PROPOSAL",
                           mapping_candidates=u.get("mapping_candidates") or u.get("subtopic_id", ""),
                           mapping_evidence=u.get("mapping_evidence", ""))
            hits = sorted(k for k, rx in C._KW.items() if rx.search(text))
            if hits:
                out["mapping_candidates"] = (out["mapping_candidates"] + " | kalit so'z nomzodlari: " + " ".join(hits[:6])).strip(" |")
                out["mapping_status"] = "MAPPING_PENDING"
                out["mapping_method"] = out["mapping_method"] or "KEYWORD_CANDIDATES_ONLY"
                out["mapping_evidence"] = out["mapping_evidence"] or "§ sarlavhasi yo'q (test to'plami); kalit so'z nomzodi — kanonik emas"
            return out
        try:
            page = int(u["mapping_page"])
        except (TypeError, ValueError):
            return out
        h, line = self.section(kod, page, text)
        out["question_line"] = "" if line is None else line
        th = sorted({s for (a, b, s, _) in self.units.get(kod, []) if a <= page <= b})
        cw_c, cw_rule = ("", "")
        if h:
            out.update(section_no=h["no"], section_title=h["title"], section_evidence=h["evidence"])
            cw_c, cw_rule = C.X[kod].get(h["no"], ("", "crosswalk qatori yo'q"))
        cands = [c for c in cw_c.split("|") if c]
        ev = []
        if h:
            ev.append(f"{kod} p{page}{'' if line is None else f' l{line}'} → {h['no']}-§ «{h['title'][:60]}» ({h['evidence'][:50]})")
        if cands:
            ev.append(f"crosswalk: {cw_c} — {cw_rule}")
        if th:
            ev.append(f"nazariya birligi bet oralig'i: {' '.join(th)}")

        chosen, method = None, ""
        if len(cands) == 1:
            chosen, method = cands[0], "SECTION_CROSSWALK"
        elif len(cands) > 1:
            # nazariya birligi nomzodlardan bittasini bersa
            inter = [c for c in cands if c in th]
            if len(inter) == 1:
                chosen, method = inter[0], "SECTION_CROSSWALK+THEORY_UNIT"
            else:
                r, rev = C.refine(cands, text)
                if r:
                    chosen, method = r, "SECTION_CROSSWALK+QUESTION_TERM"
                    ev.append(rev)
        elif not cands and len(th) == 1 and not h:
            chosen, method = th[0], "THEORY_UNIT_ONLY"

        if chosen:
            conflict = th and chosen not in th and len(th) >= 1 and not cands[1:] and False
            status = "STRONG_SOURCE_MAPPING"
            if h and C.title_term_match(h["title"], self.sub_name(chosen)) and (not th or chosen in th):
                status = "EXACT_SOURCE_MAPPING"
            if th and chosen not in th and method == "SECTION_CROSSWALK":
                # ikki dalil zid: § crosswalk ≠ nazariya birligi → § ustun (bet oralig'i birlik chegarasida
                # qo'shni paragrafni ham qamraydi), lekin EXACT emas
                ev.append(f"diqqat: nazariya birligi {' '.join(th)} — § crosswalk ustun (sarlavha dalili)")
            out.update(topic_id=chosen.rsplit(".", 1)[0], subtopic_id=chosen, mapping_status=status,
                       mapping_method=method, mapping_evidence=" ; ".join(ev), mapping_candidates=" ".join(cands))
            return out
        if cands or th:
            allc = sorted(set(cands) | set(th))
            topics = sorted({c.rsplit(".", 1)[0] for c in allc})
            out.update(mapping_status="MAPPING_PENDING", mapping_method="SECTION_CANDIDATES",
                       mapping_candidates=" ".join(allc), mapping_evidence=" ; ".join(ev),
                       topic_id=topics[0] if len(topics) == 1 else "")
            return out
        out.update(mapping_status="NO_MAPPING", mapping_method="SECTION_NOT_IN_SPEC" if h else "NO_SECTION",
                   mapping_evidence=" ; ".join(ev + ([f"crosswalk: {cw_rule}"] if h else [])))
        return out
