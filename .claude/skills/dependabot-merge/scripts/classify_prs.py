#!/usr/bin/env python3
"""List open Dependabot PRs in the current repo and classify each version bump.

Usage: python3 classify_prs.py [--repo owner/name]
Prints JSON: one object per PR with its updates, the largest bump and a verdict
("auto" = patch/minor, may merge after checks pass; "review" = major, 0.x minor,
unparseable version, or draft — needs a human decision).
"""

import json
import re
import subprocess
import sys

BUMP_ORDER = {"patch": 0, "minor": 1, "major": 2, "unknown": 3}

TABLE_ROW = re.compile(r"^\|\s*\[?([^\]|]+?)\]?(?:\([^)]*\))?\s*\|\s*`?([^`|]+?)`?\s*\|\s*`?([^`|]+?)`?\s*\|\s*$")
TITLE = re.compile(r"bump (\S+) from (\S+) to (\S+)", re.IGNORECASE)


def version_parts(version: str) -> list[int] | None:
    match = re.match(r"^v?(\d+)(?:\.(\d+))?(?:\.(\d+))?", version.strip())
    if not match:
        return None
    return [int(part) if part is not None else 0 for part in match.groups()]


def bump_type(old: str, new: str) -> str:
    old_parts, new_parts = version_parts(old), version_parts(new)
    if old_parts is None or new_parts is None:
        return "unknown"
    if old_parts[0] != new_parts[0]:
        return "major"
    if old_parts[1] != new_parts[1]:
        # semver: before 1.0 a minor bump may break the API
        return "major" if old_parts[0] == 0 else "minor"
    if old_parts[2] != new_parts[2]:
        return "patch"
    return "unknown"  # same numeric version: a suffix/tag change (e.g. docker -alpine)


def parse_updates(title: str, body: str) -> list[dict]:
    updates = []
    for line in body.splitlines():
        row = TABLE_ROW.match(line.strip())
        if row and row.group(1).strip().lower() not in ("package", "---"):
            name, old, new = (part.strip() for part in row.groups())
            if not set(old) <= set("-: "):
                updates.append({"package": name, "from": old, "to": new})
    if not updates:
        match = TITLE.search(title)
        if match:
            updates.append({"package": match.group(1), "from": match.group(2), "to": match.group(3)})
    for update in updates:
        update["bump"] = bump_type(update["from"], update["to"])
    return updates


def main() -> None:
    repo_args = sys.argv[1:3] if len(sys.argv) >= 3 and sys.argv[1] == "--repo" else []
    fields = "number,title,body,headRefName,isDraft,mergeable,mergeStateStatus,labels,url,createdAt"
    raw = subprocess.run(
        ["gh", "pr", "list", *repo_args, "--author", "app/dependabot", "--state", "open", "--limit", "100", "--json", fields],
        check=True, capture_output=True, text=True,
    ).stdout
    result = []
    for pr in json.loads(raw):
        updates = parse_updates(pr["title"], pr["body"] or "")
        largest = max((u["bump"] for u in updates), key=BUMP_ORDER.__getitem__, default="unknown")
        branch_parts = pr["headRefName"].split("/")
        result.append({
            "number": pr["number"],
            "title": pr["title"],
            "url": pr["url"],
            "branch": pr["headRefName"],
            "ecosystem": branch_parts[1] if len(branch_parts) > 1 else "unknown",
            "updates": updates,
            "largest_bump": largest,
            "security": bool(re.search(r"\b(CVE-\d|GHSA-)", pr["body"] or "")),
            "mergeable": pr["mergeable"],
            "merge_state": pr["mergeStateStatus"],
            "draft": pr["isDraft"],
            "verdict": "auto" if largest in ("patch", "minor") and not pr["isDraft"] else "review",
        })
    json.dump(sorted(result, key=lambda pr: pr["number"]), sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
