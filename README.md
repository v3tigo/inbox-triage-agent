# Support & Email Inbox Triage Agent

Automated inbox triage agent that classifies incoming support/sales/billing emails, detects SLA breaches, flags prompt-injection attempts, and drafts human-in-the-loop (HITL) replies.

**Status:** working prototype on sample inbox data — drafts replies for human review, sends nothing.

## Problem
Support and ops inboxes mix urgent billing/outage tickets with routine questions, leading to missed SLAs and slow first responses.

## Solution
A rule + AI-ready triage pipeline + GitHub Actions workflow (`triage.yml`) that scores priority (`P0`–`P3`), checks SLA thresholds, flags prompt-injection payloads, and outputs HITL draft replies.

## Setup & Usage
```bash
PYTHONPATH=src python3 -m inbox_triage.cli --input samples/inbox_batch.json
```

## Demo (Sample Run)
**Captured Output:**
```text
Triaged 3 messages -> 1 SLA breach(es) detected.
```
**`output/triage_report.json` (excerpt):**
```json
{
  "total_messages": 3,
  "sla_breach_count": 1,
  "sla_breached_ids": ["MSG-101"],
  "results": [
    {
      "id": "MSG-101",
      "subject": "Urgent: Double-charged on monthly invoice",
      "category": "billing",
      "priority": "P1",
      "age_hours": 5.5,
      "sla_limit_hours": 4.0,
      "sla_breached": true,
      "requires_human_review": true,
      "injection_detected": false
    }
  ]
}
```

## Test Results
**Command:** `PYTHONPATH=src pytest tests -v`
```text
tests/test_inbox_triage.py::test_triage_batch_detects_sla_breach_and_injection PASSED [100%]
1 passed in 0.03s
```

## Limitations
- **HITL Only (No Auto-Send):** `requires_human_review` is always `true`; drafts are never sent automatically without human approval.
- **Keyword-Based Priority & Injection Rules:** Novel phrasing or obfuscated prompt injections outside the regex rules require LLM-assisted classification.
- **Static JSON Batch Input:** Live IMAP/Gmail polling requires connecting a mail webhook or Gmail OAuth trigger.
