#!/usr/bin/env python3
"""Reject stale architecture, generated snapshots, caches and self-mutating automation."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"
# The reviewed release archive job needs contents: write to create and verify
# release assets. Pin its definition so a change that could use that grant for
# something else must be reviewed explicitly. The git-push ban still applies.
REVIEWED_RELEASE_WORKFLOW = "audit-release-archive.yml"
REVIEWED_RELEASE_WORKFLOW_SHA256 = "cc306eb3142676c0d2985d8cd8689ecf0c309decd8d09773f94bf3952ab2fbca"
RETIRED_PATHS = (
    ROOT / "data" / "trial_updates.json",
    ROOT / "rollback",
    ROOT / "rollback_snapshots",
    ROOT / "seo" / "static" / "matcher-preview",
)
RETIRED_SOURCE_FILES = (
    ROOT / "seo" / "center_image_fallbacks.py",
    ROOT / "seo" / "center_image_localizer.py",
)


def tracked_files() -> list[str]:
    result = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, check=True, capture_output=True, text=True
    )
    return result.stdout.splitlines()


def main() -> None:
    problems: list[str] = []

    for workflow in sorted(WORKFLOWS.glob("*.yml")):
        payload = workflow.read_bytes()
        text = payload.decode("utf-8")
        if "contents: write" in text:
            if workflow.name != REVIEWED_RELEASE_WORKFLOW:
                problems.append(f"{workflow.relative_to(ROOT)} grants contents: write")
            elif hashlib.sha256(payload).hexdigest() != REVIEWED_RELEASE_WORKFLOW_SHA256:
                problems.append(f"{workflow.relative_to(ROOT)} changed since its write permission was reviewed")
        if "git push" in text:
            problems.append(f"{workflow.relative_to(ROOT)} runs git push")

    for path in RETIRED_PATHS + RETIRED_SOURCE_FILES:
        if path.exists():
            problems.append(f"retired path exists: {path.relative_to(ROOT)}")
    problems.extend(
        f"retired catalog overlay exists: {path.relative_to(ROOT)}"
        for path in sorted((ROOT / "data").glob("catalog_patch_*.json"))
    )

    for name in tracked_files():
        parts = Path(name).parts
        if name.startswith("seo/site/"):
            problems.append(f"generated production artifact is tracked: {name}")
        if "__pycache__" in parts or name.endswith((".pyc", ".pyo")):
            problems.append(f"runtime cache is tracked: {name}")
        if name.endswith(("~", ".swp", ".tmp")):
            problems.append(f"temporary file is tracked: {name}")

    if problems:
        raise SystemExit("Repository hygiene check failed:\n- " + "\n- ".join(problems))

    print("REPOSITORY_HYGIENE_OK")


if __name__ == "__main__":
    main()
