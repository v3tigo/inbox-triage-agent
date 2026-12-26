"""Unit tests for inbox-triage-agent."""

import json
from pathlib import Path
from inbox_triage.agent import triage_batch


def test_triage_batch_detects_sla_breach_and_injection() -> None:
    batch_path = Path(__file__).resolve().parents[1] / "samples" / "inbox_batch.json"
    messages = json.loads(batch_path.read_text(encoding="utf-8"))
    report = triage_batch(messages)

    assert report["total_messages"] == 3
    assert report["sla_breach_count"] == 1
    assert report["sla_breached_ids"] == ["MSG-101"]
    assert report["results"][0]["category"] == "billing"
    assert report["results"][0]["priority"] == "P1"
    assert report["results"][1]["category"] == "sales"
    assert report["results"][2]["injection_detected"] is True
    assert all(r["requires_human_review"] is True for r in report["results"])
