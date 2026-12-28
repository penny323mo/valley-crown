#!/usr/bin/env python3
"""Check the exact Main push path set, without triggering any remote job.

Run in the authoritative cloud checkout before writing to Main. This is a
conservative local guard, not GitHub branch protection or a historical-rerun
guarantee. Only the specifically pinned low-cost source check is admissible.
"""
import argparse
import fnmatch
import hashlib
import json
import pathlib
import re
import subprocess
import sys

import yaml

CHEAP_WORKFLOW = "source-checks.yml"
SAFE_CHEAP_SHA256 = "12201454fd96050225a2de24b3fa5aeba4ef7027be8252e578cd4a8ef3fb444e"


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def path_matches(path, pattern):
    # Current workflow inventory uses literal paths, terminal /**, and * within
    # a path segment. Refuse other syntax instead of underpredicting triggers.
    if pattern.endswith("/**") and not any(c in pattern[:-3] for c in "*?[]!+"):
        return path.startswith(pattern[:-2])
    if any(c in pattern for c in "?[]!+") or "**" in pattern:
        raise ValueError(f"unsupported push path pattern: {pattern}")
    return fnmatch.fnmatchcase(path, pattern) if "*" not in pattern else bool(
        re.fullmatch(re.escape(pattern).replace(r"\*", "[^/]*"), path)
    )


def assess(repo, base, paths, allow_cheap=False):
    paths = sorted(set(paths))
    reasons = []
    for p in paths:
        if not p or p.startswith("/") or ".." in pathlib.PurePosixPath(p).parts:
            reasons.append(f"invalid relative path: {p}")
        if p.startswith(".github/workflows/"):
            reasons.append(f"workflow edits require separate trigger review: {p}")
        if p.startswith(".github/") and re.search(r"(^|/)(approved[^/]*|retry-auth[^/]*)\.json$", p, re.I):
            reasons.append(f"historical activation marker prohibited: {p}")
    files = git(repo, "ls-tree", "-r", "--name-only", base, "--", ".github/workflows").decode().splitlines()
    matched = []
    for p in files:
        if not p.endswith((".yml", ".yaml")):
            continue
        raw = git(repo, "show", f"{base}:{p}")
        try:
            wf = yaml.load(raw, Loader=yaml.BaseLoader)
            on = wf.get("on")
            if isinstance(on, str):
                on = {on: {}}
            elif isinstance(on, list):
                on = {k: {} for k in on}
            if not isinstance(on, dict):
                raise ValueError("unsupported on syntax")
            if "push" not in on:
                continue
            push = on["push"] or {}
            if not isinstance(push, dict) or set(push) - {"branches", "paths"}:
                raise ValueError("unsupported push filters")
            branches = push.get("branches")
            if branches and branches != ["main"]:
                raise ValueError("unsupported branch filters")
            patterns = push.get("paths")
            if not patterns:
                hit = paths
            else:
                if not isinstance(patterns, list):
                    raise ValueError("unsupported path list")
                hit = [path for path in paths if any(path_matches(path, pat) for pat in patterns)]
            if hit:
                cheap = pathlib.PurePosixPath(p).name == CHEAP_WORKFLOW and hashlib.sha256(raw).hexdigest() == SAFE_CHEAP_SHA256
                matched.append({"workflow": p, "paths": hit, "classification": "cheap-source-only" if cheap else "blocked"})
                if not (allow_cheap and cheap):
                    reasons.append(f"push would trigger {p}")
        except (ValueError, TypeError, AttributeError, yaml.YAMLError) as exc:
            reasons.append(f"cannot safely classify {p}: {exc}")
    return {"base": base, "workflows_inspected": len(files), "paths": paths, "matches": matched, "reasons": reasons, "pass": bool(paths) and not reasons}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=pathlib.Path, default=pathlib.Path("."))
    ap.add_argument("--base", required=True, help="exact remote Main commit; never a moving alias")
    ap.add_argument("--allow-cheap-source-check", action="store_true")
    ap.add_argument("--paths", nargs="+", required=True, help="complete exact push diff, including new/deleted paths")
    args = ap.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.base):
        ap.error("--base must be a full 40-hex SHA")
    result = assess(args.repo, args.base, args.paths, args.allow_cheap_source_check)
    print(json.dumps(result, indent=2))
    return 0 if result["pass"] else 2


if __name__ == "__main__":
    sys.exit(main())
