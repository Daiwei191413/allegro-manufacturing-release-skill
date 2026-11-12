"""Audit an explicit Allegro release plan and emit a file-integrity manifest."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys


REQUIRED_GROUPS = {"source", "artwork", "drill"}
ALLOWED_GROUPS = REQUIRED_GROUPS | {"assembly", "documentation", "reports"}


def safe_path(root: Path, name: str) -> Path:
    relative = Path(name)
    if relative.is_absolute() or not relative.parts or ".." in relative.parts:
        raise ValueError(f"unsafe relative path: {name!r}")
    candidate = (root / relative).resolve()
    if not candidate.is_relative_to(root):
        raise ValueError(f"path escapes release root: {name!r}")
    return candidate


def fingerprint(path: Path) -> tuple[int, str]:
    hasher = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            size += len(chunk)
            hasher.update(chunk)
    return size, hasher.hexdigest()


def audit(root: Path, plan: object) -> tuple[list[str], dict]:
    if not isinstance(plan, dict) or plan.get("schema") != 1:
        raise ValueError("release plan schema must equal 1")
    candidate_id = plan.get("candidate_id")
    if not isinstance(candidate_id, str) or not candidate_id.strip():
        raise ValueError("candidate_id must be a non-empty string")
    groups = plan.get("groups")
    if not isinstance(groups, dict):
        raise ValueError("groups must be an object")
    unknown = set(groups) - ALLOWED_GROUPS
    if unknown:
        raise ValueError("unknown groups: " + ", ".join(sorted(unknown)))
    missing = REQUIRED_GROUPS - set(groups)
    if missing:
        raise ValueError("missing required groups: " + ", ".join(sorted(missing)))
    for group in REQUIRED_GROUPS:
        if not isinstance(groups[group], list) or not groups[group]:
            raise ValueError(f"{group} must list at least one file")
    if len(groups["source"]) != 1 or Path(groups["source"][0]).suffix.lower() != ".brd":
        raise ValueError("source must contain exactly one .brd file")

    issues: list[str] = []
    records = []
    seen: set[str] = set()
    for group, names in groups.items():
        if not isinstance(names, list):
            raise ValueError(f"{group} must be a list")
        for index, name in enumerate(names):
            if not isinstance(name, str) or not name.strip():
                raise ValueError(f"{group}[{index}] must be a non-empty string")
            normalized = Path(name).as_posix()
            key = normalized.casefold()
            if key in seen:
                issues.append(f"DUPLICATE: {normalized}")
                continue
            seen.add(key)
            path = safe_path(root, name)
            if not path.is_file():
                issues.append(f"MISSING: {normalized}")
                continue
            size, sha256 = fingerprint(path)
            if size == 0:
                issues.append(f"EMPTY: {normalized}")
                continue
            records.append({"group": group, "path": normalized, "size": size, "sha256": sha256})
    manifest = {
        "schema": 1,
        "candidate_id": candidate_id,
        "files": sorted(records, key=lambda item: (item["group"], item["path"].casefold())),
    }
    return issues, manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Release directory")
    parser.add_argument("plan", type=Path, help="release-plan.json")
    parser.add_argument("--output", type=Path, help="Optional new manifest path")
    args = parser.parse_args(argv)
    try:
        root = args.root.resolve(strict=True)
        if not root.is_dir():
            raise ValueError("release root must be a directory")
        plan = json.loads(args.plan.read_text(encoding="utf-8"))
        issues, manifest = audit(root, plan)
        if issues:
            for issue in issues:
                print(f"ISSUE: {issue}")
            return 1
        body = json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            with args.output.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(body)
        else:
            print(body, end="")
        return 0
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

