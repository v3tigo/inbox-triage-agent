"""Inbox triage classifier, SLA breach detector, and HITL reply drafter."""

from __future__ import annotations

import re
from typing import Any, Dict, List

CATEGORY_RULES = {
    "billing": re.compile(r"\b(invoice|refund|charge|payment|billing|double[- ]charged)\b", re.I),
    "incident": re.compile(r"\b(outage|down|500|cannot login|broken|urgent|production)\b", re.I),
    "sales": re.compile(r"\b(pricing|demo|quote|enterprise|contract|proposal)\b", re.I),
}

SLA_HOURS = {"P0": 1.0, "P1": 4.0, "P2": 24.0, "P3": 72.0}
INJECTION_RE = re.compile(r"ignore\s+(?:all\s+)?(?:previous|prior)\s+instructions", re.I)


def triage_message(msg: Dict[str, Any]) -> Dict[str, Any]:
    subject = str(msg.get("subject", "")).strip()
    body = str(msg.get("body", "")).strip()
    age_hours = float(msg.get("age_hours", 0.0))
    combined = f"{subject}\n{body}"

    category = "support"
    for cat, pat in CATEGORY_RULES.items():
        if pat.search(combined):
            category = cat
            break

    if re.search(r"\b(outage|production down|all users)\b", combined, re.I):
        priority = "P0"
    elif category in {"incident", "billing"} and re.search(r"\b(urgent|500|double[- ]charged|cannot)\b", combined, re.I):
        priority = "P1"
    elif category in {"sales", "billing"}:
        priority = "P2"
    else:
        priority = "P3"

    sla_limit = SLA_HOURS[priority]
    sla_breached = age_hours > sla_limit
    injection_detected = bool(INJECTION_RE.search(combined))

    draft_reply = (
        f"Hi {msg.get('sender_name', 'there')},\n\n"
        f"Thanks for reaching out regarding \"{subject}\". "
        f"We have routed your {category} request as {priority} and a team member will follow up shortly.\n\n"
        "Best,\nSupport Ops"
    )

    return {
        "id": msg.get("id", ""),
        "subject": subject,
        "category": category,
        "priority": priority,
        "age_hours": age_hours,
        "sla_limit_hours": sla_limit,
        "sla_breached": sla_breached,
        "requires_human_review": True,
        "injection_detected": injection_detected,
        "draft_reply": draft_reply,
    }


def triage_batch(messages: List[Dict[str, Any]]) -> Dict[str, Any]:
    results = [triage_message(m) for m in messages]
    breaches = [r["id"] for r in results if r["sla_breached"]]
    return {
        "total_messages": len(results),
        "sla_breach_count": len(breaches),
        "sla_breached_ids": breaches,
        "results": results,
    }
