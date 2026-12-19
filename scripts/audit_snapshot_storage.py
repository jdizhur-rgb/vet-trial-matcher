"""Exact-file deduplication of intermediate working ledgers.

Keep changed JSON as native Git text: Git's delta compression is much more
efficient than separately compressed ZIP snapshots. Unchanged ledger bytes
reference one physical prior file in the same committed run (no link chains).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
from check_evidence_keys import GOOGLE_API_KEY

FORMAT = "exact-file-ref-v1"
SEGMENT = re.compile(r"segment-[A-Za-z0-9][A-Za-z0-9_-]*")
SHA = re.compile(r"[0-9a-f]{64}")
LEDGERS = frozenset({
    "execution-baseline.json", "execution-review.json", "execution-preview.json",
    "receipt-working.json", "deadline-review.json", "gap-review-working.json",
    "gap-review.json", "discovery-intake.json", "global-search-screening.json",
    "continuation-plan.json",
})


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def deduplicate(segment, data, previous=None):
    """Return direct immutable references only for byte-identical ledgers."""
    locations = {}
    for name, body in data.items():
        if name not in LEDGERS:
            continue
        if GOOGLE_API_KEY.search(body.decode("utf-8")):
            raise ValueError(f"unredacted Google API key in checkpoint ledger: {name}")
        sha = digest(body)
        if not previous or previous["files"].get(name) != sha:
            continue
        ref = previous.get("storage", {}).get("files", {}).get(name)
        owner = ref["segment"] if ref else previous["segment"]
        if not SEGMENT.fullmatch(owner) or owner == segment:
            raise ValueError("invalid checkpoint reference source")
        locations[name] = {"segment": owner, "sha256": sha, "bytes": len(body)}
    return {"format": FORMAT, "files": locations} if locations else None


def restore(path, raw_reader):
    """Read an omitted logical ledger, only with its exact manifest reference."""
    path = Path(path).absolute()
    segment = path.parent
    if (path.name not in LEDGERS or not SEGMENT.fullmatch(segment.name)
            or path.resolve() != path):
        raise FileNotFoundError(path)
    manifest = json.loads(raw_reader(segment / "checkpoint.json"))
    storage = manifest.get("storage", {})
    ref = storage.get("files", {}).get(path.name)
    if ref is None:
        raise FileNotFoundError(path)
    if (storage.get("format") != FORMAT or manifest.get("run_id") != segment.parent.name
            or manifest.get("segment") != segment.name or not isinstance(ref, dict)):
        raise ValueError(f"invalid deduplicated checkpoint manifest: {path}")
    owner, sha, size = ref["segment"], ref["sha256"], ref["bytes"]
    if (not isinstance(owner, str) or not SEGMENT.fullmatch(owner) or owner == segment.name
            or not isinstance(sha, str) or not SHA.fullmatch(sha)
            or type(size) is not int or size < 0 or sha != manifest.get("files", {}).get(path.name)):
        raise ValueError(f"invalid deduplicated checkpoint reference: {path}")
    source = segment.parent / owner / path.name
    if source.resolve() != source:
        raise ValueError(f"checkpoint reference target is not a regular file: {source}")
    # raw_reader is deliberately not artifact_bytes: no recursive references.
    result = raw_reader(source)
    if len(result) != size or digest(result) != sha:
        raise ValueError(f"checkpoint digest mismatch: {path}")
    return result
