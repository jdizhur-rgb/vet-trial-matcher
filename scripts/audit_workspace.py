#!/usr/bin/env python3
"""Read excluded, committed audit evidence without expanding historical archives.

Only an exact tracked skip-worktree file can fall back to HEAD. Missing local
working artifacts, symlinks, and untracked paths must not be silently rescued.
"""
from pathlib import Path
import subprocess


def read_excluded(path):
    path = Path(path).absolute()
    if path.exists() or path.is_symlink() or path.resolve() != path:
        raise FileNotFoundError(path)
    # The requested segment itself may be absent in a sparse checkout.
    parent = next((p for p in path.parents if p.is_dir()), None)
    if parent is None:
        raise FileNotFoundError(path)
    def git(*args):
        result = subprocess.run(["git", "-C", str(parent), *args],
                                capture_output=True, check=False)
        if result.returncode:
            raise FileNotFoundError(path)
        return result.stdout
    root = Path(git("rev-parse", "--show-toplevel").decode().strip())
    parent = root
    rel = path.relative_to(root).as_posix()
    if not rel.startswith("research/audit-runs/"):
        raise FileNotFoundError(path)
    if git("config", "--bool", "core.sparseCheckout").strip() != b"true":
        raise FileNotFoundError(path)
    if git("ls-files", "-v", "-z", "--", rel) != b"S " + rel.encode() + b"\0":
        raise FileNotFoundError(path)
    # No staged replacement or removal can be mistaken for the committed file.
    tree = git("ls-tree", "-z", "HEAD", "--", rel)
    if not tree.startswith((b"100644 blob ", b"100755 blob ")):
        raise FileNotFoundError(path)
    index = git("ls-files", "--stage", "-z", "--", rel)
    if len(index.split()) < 3 or tree.split()[2] != index.split()[1]:
        raise FileNotFoundError(path)
    return git("cat-file", "blob", "HEAD:" + rel)


def raw_artifact_bytes(path):
    path = Path(path)
    if path.is_file():
        return path.read_bytes()
    return read_excluded(path)


def artifact_bytes(path):
    try:
        return raw_artifact_bytes(path)
    except FileNotFoundError:
        from audit_snapshot_storage import restore
        return restore(path, raw_artifact_bytes)


def artifact_exists(path):
    try:
        return bool(artifact_bytes(path))
    except (OSError, ValueError):
        return False
