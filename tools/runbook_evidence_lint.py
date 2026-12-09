#!/usr/bin/env python3
"""Fail if a runbook lacks an Evidence section or a record reference."""

import re
import sys
from pathlib import Path

REF = re.compile(r"\b(INC|PRB|CHG|PEND)-\d{3}\b")
PENDING = re.compile(r"\bPEND-\d{3}\b")
HEADING = re.compile(r"^##\s+Evidence\b", re.MULTILINE | re.IGNORECASE)
SKIP = {"readme.md", "_template.md"}


def check(text: str, strict: bool) -> list[str]:
    match = HEADING.search(text)
    if not match:
        return ["missing '## Evidence' section"]
    section = text[match.end() :]
    following = re.search(r"^##\s", section, re.MULTILINE)
    if following:
        section = section[: following.start()]
    if REF.search(section):
        return []
    if not strict and PENDING.search(section):
        return []
    return ["Evidence section has no INC-/PRB-/CHG- reference"]


def main(argv: list[str]) -> int:
    strict = "--strict" in argv
    roots = [a for a in argv[1:] if not a.startswith("--")] or ["docs/runbooks"]
    failed = False
    for root in roots:
        for path in sorted(Path(root).rglob("*.md")):
            if path.name.lower() in SKIP:
                continue
            for problem in check(path.read_text(encoding="utf-8"), strict):
                print(f"{path}: {problem}")
                failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
