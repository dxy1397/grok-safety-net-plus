#!/usr/bin/env python3
"""grok-safety-net-plus rulebook checker (original code, zero dependencies).

Reads a shell command, evaluates it against every rulebook in ../rulebooks/,
and reports the strongest matching action:

  block -> prints "BLOCKED by grok-safety-net-plus [<rule id>] ..." and exits 2
  warn  -> prints "WARNING from grok-safety-net-plus [<rule id>] ..." and exits 0
  allow -> exits 0 silently

Input modes:
  python3 check-command.py "<command>"
  echo '{"tool_input": {"command": "..."}}' | python3 check-command.py   (hook stdin JSON)
  echo "<command>" | python3 check-command.py -                            (plain stdin)

This checker only implements THIS package's own rulebooks (cloud billing
guard + CN-cloud extras). Destructive git/filesystem/secret rules are the
upstream CC Safety Net's job; see README for how the two compose.
"""

import json
import re
import sys
from pathlib import Path

RULEBOOK_DIR = Path(__file__).resolve().parent.parent / "rulebooks"


def load_rules():
    rules = []
    for path in sorted(RULEBOOK_DIR.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for rule in data.get("rules", []):
            rule["_compiled"] = re.compile(rule["match"], re.IGNORECASE)
            rule["_book"] = data.get("name", path.stem)
            rules.append(rule)
    return rules


def extract_command(argv):
    if len(argv) > 1 and argv[1] != "-":
        return argv[1]
    raw = sys.stdin.read().strip()
    if not raw:
        return ""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return raw
    if isinstance(data, dict):
        tool_input = data.get("tool_input") or data.get("input") or {}
        if isinstance(tool_input, dict) and tool_input.get("command"):
            return str(tool_input["command"])
        if data.get("command"):
            return str(data["command"])
    return raw


def main():
    command = extract_command(sys.argv)
    if not command:
        return 0
    matches = [r for r in load_rules() if r["_compiled"].search(command)]
    if not matches:
        return 0
    blocks = [r for r in matches if r["action"] == "block"]
    chosen = blocks[0] if blocks else matches[0]
    label = "BLOCKED" if chosen["action"] == "block" else "WARNING"
    print(f"{label} by grok-safety-net-plus [{chosen['_book']}:{chosen['id']}]")
    print(f"  命令 / Command: {command}")
    print(f"  原因 / Reason: {chosen['reason_zh']} ({chosen['reason_en']})")
    print(f"  更稳的做法 / Safer: {chosen['safer']}")
    return 2 if chosen["action"] == "block" else 0


if __name__ == "__main__":
    sys.exit(main())
