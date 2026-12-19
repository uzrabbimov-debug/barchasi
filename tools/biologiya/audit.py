# -*- coding: utf-8 -*-
"""Append-only audit log — kim, qachon, nimaga asoslanib o'zgartirdi.

Provenansning eng oxirgi qatlami. Har bir qiymat o'zgarishi shu
yerga yoziladi va HECH QACHON o'chirilmaydi yoki tahrirlanmaydi:
fayl faqat oxiriga qo'shish rejimida ochiladi.

Yozuv:
    entity        nima (masalan "question:NMT02-Q29")
    field         qaysi maydon
    old_value     oldingi qiymat
    new_value     yangi qiymat
    actor_type    AGENT | HUMAN_EXPERT | SECOND_EXPERT | SYSTEM
    actor_id      kim (ism yoki skript nomi)
    timestamp     ISO
    reason        nimaga asoslanib

NEGA MUHIM
Agent qarori inson qarori sifatida yozilib qolmasligi uchun
`actor_type` majburiy va tekshiriladi. `HUMAN_EXPERT` yozuvini
faqat inson kiritgan ma'lumotdan kelib chiqqan o'zgarish oladi;
agent o'zi uchun `AGENT` dan boshqasini yoza olmaydi.

    from tools.biologiya.audit import yoz, AGENT, HUMAN_EXPERT
"""
from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
LOG = ILDIZ / "fanlar" / "biologiya" / "07_audit" / "audit_log.jsonl"

AGENT = "AGENT"
HUMAN_EXPERT = "HUMAN_EXPERT"
SECOND_EXPERT = "SECOND_EXPERT"
SYSTEM = "SYSTEM"
AKTOR = {AGENT, HUMAN_EXPERT, SECOND_EXPERT, SYSTEM}

# Faqat inson kiritgan ma'lumotdan kelib chiqishi mumkin bo'lgan
# maydonlar. Agar bularga AGENT yozmoqchi bo'lsa — xato.
INSON_MAYDONI = {
    "expert_section_id", "expert_topic_id", "expert_subtopic_id",
    "expert_skill_id", "expert_status", "expert_confidence",
    "expert_note", "expert_reviewed", "taxonomy_verified",
    "image_review_status", "verified_text", "ocr_verdict",
}


class AuditXato(Exception):
    """Audit qoidasi buzilgan — yozuv qabul qilinmadi."""


def yoz(entity: str, field: str, old_value, new_value,
        actor_type: str, actor_id: str, reason: str) -> dict:
    """Bitta o'zgarishni logga qo'shadi (append-only)."""
    if actor_type not in AKTOR:
        raise AuditXato(f"noma'lum actor_type: {actor_type}")
    if not reason:
        raise AuditXato("reason bo'sh bo'lmasin — nimaga asoslanib?")
    if actor_type == AGENT and field in INSON_MAYDONI:
        raise AuditXato(
            f"AGENT «{field}» maydonini yoza olmaydi — bu inson "
            f"ekspert maydoni. Agent taklifi agent_* ga yoziladi.")
    if old_value == new_value:
        raise AuditXato(f"{entity}.{field}: qiymat o'zgarmagan")

    yozuv = {
        "entity": entity, "field": field,
        "old_value": old_value, "new_value": new_value,
        "actor_type": actor_type, "actor_id": actor_id,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "reason": reason,
    }
    LOG.parent.mkdir(parents=True, exist_ok=True)
    # 'a' — faqat qo'shish. Fayl hech qachon qayta yozilmaydi.
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(yozuv, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
    return yozuv


def oqi(entity: str | None = None) -> list[dict]:
    if not LOG.exists():
        return []
    yozuvlar = [json.loads(q) for q in
                LOG.read_text(encoding="utf-8").splitlines() if q.strip()]
    return [y for y in yozuvlar if entity is None or y["entity"] == entity]


def tarix(entity: str, field: str) -> list[dict]:
    return [y for y in oqi(entity) if y["field"] == field]


def main() -> int:
    y = oqi()
    print(f"Audit log: {LOG.relative_to(ILDIZ)}  ({len(y)} yozuv)")
    from collections import Counter
    if y:
        print("   actor_type:", dict(Counter(x["actor_type"] for x in y)))
        print("   entity:", len({x["entity"] for x in y}))
        for x in y[-5:]:
            print(f"   {x['timestamp']} {x['actor_type']:13s} "
                  f"{x['entity']}.{x['field']}: "
                  f"{x['old_value']!r} -> {x['new_value']!r}")
    else:
        print("   hali yozuv yo'q")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
