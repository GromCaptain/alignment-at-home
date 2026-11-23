#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Generate STATUS.md from the dated project snapshot; no network requests."""

import argparse
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK_STATES = {"ready", "in_progress", "needs_review", "blocked", "closed"}
ASSESSMENTS = {"unreviewed", "supported_in_scope", "contested", "refuted", "retracted"}
FRESHNESS = {"current", "needs_recheck", "stale"}


def cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def render(data):
    if data["schema_version"] != 1:
        raise ValueError("Unsupported status schema")
    date.fromisoformat(data["as_of"])
    ids = [task["id"] for task in data["tasks"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Task IDs must be unique")
    for task in data["tasks"]:
        if task["work_state"] not in WORK_STATES or task["freshness"] not in FRESHNESS:
            raise ValueError(f"Invalid task state: {task['id']}")
        if task["claim_assessment"] not in ASSESSMENTS:
            raise ValueError(f"Invalid claim assessment: {task['id']}")
        if not isinstance(task["revision"], int) or task["revision"] < 1:
            raise ValueError(f"Invalid task revision: {task['id']}")
    for finding in data["reviewed_findings"]:
        if finding["assessment"] not in ASSESSMENTS or not finding["evidence"]:
            raise ValueError("A finding needs an assessment and linked evidence")
    lines = [
        "# Project status", "",
        "<!-- Generated from status.json. Update the snapshot, then run scripts/render_status.py. -->", "",
        f"**Snapshot date:** {data['as_of']}", "",
        data["scope"], "",
        "This is a dated overview. Read the current task issue before beginning work.", "",
        "## Research tasks", "",
        "| Task | Work state | Assessment | Freshness | Next useful contribution |",
        "| --- | --- | --- | --- | --- |",
    ]
    for task in data["tasks"]:
        lines.append(
            f"| [{cell(task['id'])}]({task['issue']}) — {cell(task['title'])} (r{task['revision']}) "
            f"| {cell(task['work_state'])} | {cell(task['claim_assessment'])} "
            f"| {cell(task['freshness'])} | {cell(task['next_action'])} |"
        )
    lines += ["", "## Reviewed findings", ""]
    if data["reviewed_findings"]:
        lines += [f"- [{item['title']}]({item['artifact']}): {item['summary']} — `{item['assessment']}`." for item in data["reviewed_findings"]]
    else:
        lines.append("No reviewed research finding has been published in this repository yet. Task specifications are questions, not completed results.")
    lines += ["", "## Next milestone", "", data["next_milestone"], "",
              "See the [research map](RESEARCH_MAP.md), [development plan](ROADMAP.md), and [machine-readable snapshot](status.json).", "",
              "Work state, claim assessment, and freshness answer different questions. No overall percentage of alignment solved is inferred from them.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check agreement without modifying files")
    args = parser.parse_args()
    data = json.loads((ROOT / "status.json").read_text(encoding="utf-8"))
    expected = render(data)
    target = ROOT / "STATUS.md"
    if args.check:
        if not target.exists() or target.read_text(encoding="utf-8") != expected:
            raise SystemExit("STATUS.md differs from status.json; regenerate after reviewing the snapshot")
        print("Status views agree. This check does not verify scientific claims or live issue state.")
    else:
        target.write_text(expected, encoding="utf-8")
        print("Generated STATUS.md; the snapshot date was not changed.")


if __name__ == "__main__":
    main()
