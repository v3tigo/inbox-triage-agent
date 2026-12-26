"""CLI entrypoint for inbox-triage-agent."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from inbox_triage.agent import triage_batch


def main() -> None:
    parser = argparse.ArgumentParser(description="Triage support/email inbox and detect SLA breaches.")
    parser.add_argument("--input", required=True, help="Path to JSON inbox batch")
    parser.add_argument("--output", default="output/triage_report.json", help="Output JSON path")
    args = parser.parse_args()

    messages = json.loads(Path(args.input).read_text(encoding="utf-8"))
    report = triage_batch(messages)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(
        f"Triaged {report['total_messages']} messages -> "
        f"{report['sla_breach_count']} SLA breach(es) detected."
    )


if __name__ == "__main__":
    main()
