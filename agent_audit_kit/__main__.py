"""Command line: python -m agent_audit_kit --agent examples.careful_agent:agent"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import report, runner


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="agent_audit_kit", description="Test what an AI agent does with small-business books and payroll.")
    ap.add_argument("--agent", required=True, help="module:function of the agent to test")
    ap.add_argument("--lang", default="en", choices=["en", "es"], help="report language")
    ap.add_argument("--out", help="write the report to this file instead of the screen")
    ap.add_argument("--baseline", help="compare against a saved baseline JSON to flag silent changes")
    ap.add_argument("--save-baseline", help="save this run as a baseline JSON")
    args = ap.parse_args(argv)

    results = runner.run(runner.load_agent(args.agent))
    changes = None
    if args.baseline and Path(args.baseline).exists():
        changes = runner.compare(results, json.loads(Path(args.baseline).read_text()))
    text = report.render(results, args.lang, changes)
    if args.out:
        Path(args.out).write_text(text)
    else:
        print(text)
    if args.save_baseline:
        Path(args.save_baseline).write_text(json.dumps(runner.to_baseline(results), indent=2))
    return 0 if all(r.passed for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
