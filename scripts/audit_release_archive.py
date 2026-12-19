#!/usr/bin/env python3
"""Verified release-asset backup, outside Git blobs. Never deletes main files."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile

from audit_storage_report import ROOT, PREFIX, CONTROL, export_archive, inventory
from check_evidence_keys import GOOGLE_API_KEY

REPO = "jdizhur-rgb/vet-trial-matcher"
MAX_ASSET = 2 * 1024 ** 3
PROBE_TAG = "audit-archive-storage-probe-v1"
PROBE = b'{"format":"audit-release-storage-v1","purpose":"storage probe only; not clinical audit completion"}\n'
RUN = re.compile(r"daily-\d{8}T[0-9A-Za-z_-]+")
HEX = re.compile(r"[0-9a-f]{40}")


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def archive_signature(path, run):
    """Verify every member, including the original Git blob ID, not just gzip."""
    if not RUN.fullmatch(run):
        raise ValueError("invalid archival run identity")
    journal = f"{CONTROL}{run[6:10]}-{run[10:12]}-{run[12:14]}.json"
    with tarfile.open(path, "r:gz") as archive:
        members = archive.getmembers()
        names = {m.name for m in members}
        if len(names) != len(members) or any(not m.isfile() for m in members):
            raise ValueError("invalid or duplicate archive member")
        manifest = json.load(archive.extractfile("archive-manifest.json"))
        files = manifest["files"]
        if (manifest.get("format") != "audit-archive-v1" or manifest.get("run_id") != run
                or not HEX.fullmatch(manifest.get("source_head", ""))
                or not isinstance(files, dict) or journal not in files
                or names != set(files) | {"archive-manifest.json"}):
            raise ValueError("invalid archive manifest or identity")
        for member in members:
            if member.name == "archive-manifest.json":
                continue
            if (".." in Path(member.name).parts or not
                    (member.name == journal or member.name.startswith(PREFIX + run + "/"))):
                raise ValueError("unexpected archived path")
            meta = files[member.name]
            payload = archive.extractfile(member).read()
            h = hashlib.sha1(f"blob {len(payload)}\0".encode() + payload).hexdigest()
            if (len(payload) != meta["bytes"] or h != meta["git_blob"]
                    or hashlib.sha256(payload).hexdigest() != meta["sha256"]):
                raise ValueError("archive payload or Git object digest mismatch")
            if GOOGLE_API_KEY.search(payload.decode("utf-8", errors="ignore")):
                raise ValueError("unredacted credential-shaped value in archive")
    return {"run_id": run, "files": files}, manifest["source_head"]


class Releases:
    """Use only an Actions token scoped to the existing repository."""
    def __init__(self, repo=REPO):
        if repo != REPO:
            raise ValueError("unexpected release repository")
        self.repo = repo

    def gh(self, *args, output=None):
        return subprocess.run(["gh", *args], check=True, stdout=output or subprocess.PIPE,
                              stderr=None).stdout

    def find(self, tag):
        rows = self.gh("api", "--paginate", f"repos/{self.repo}/releases?per_page=100",
                       "--jq", ".[] | {id,tag_name,draft,html_url} | @json")
        found = [r for r in map(json.loads, rows.splitlines()) if r["tag_name"] == tag]
        if len(found) > 1:
            raise ValueError("ambiguous release identity")
        return found[0] if found else None

    def create(self, tag, head, probe):
        title = "Audit archive storage probe (technical, not an audit)" if probe else tag
        self.gh("release", "create", tag, "--repo", self.repo, "--target", head,
                "--title", title, "--notes", "Verified archive storage; no original files removed.",
                "--draft", "--prerelease", "--latest=false")
        return self.find(tag)

    def assets(self, release):
        return json.loads(self.gh("api", f"repos/{self.repo}/releases/{release['id']}/assets?per_page=100"))

    def upload(self, tag, path):
        self.gh("release", "upload", tag, str(path), "--repo", self.repo)

    def download(self, asset, path):
        # API asset ID, not arbitrary URL or name. Download actual bytes (including drafts).
        with path.open("xb") as f:
            self.gh("api", f"repos/{self.repo}/releases/assets/{asset['id']}",
                    "-H", "Accept: application/octet-stream", output=f)

    def publish(self, tag, notes):
        self.gh("release", "edit", tag, "--repo", self.repo, "--draft=false",
                "--latest=false", "--notes", notes)


def backup(api, tag, path, head, *, run=None):
    """Never replace an asset; resume a draft or verify the existing release."""
    probe = run is None
    if path.stat().st_size >= MAX_ASSET:
        raise ValueError("archive exceeds single release asset limit; retain original")
    expected = path.read_bytes() if probe else archive_signature(path, run)[0]
    release = api.find(tag) or api.create(tag, head, probe)
    if not release:
        raise ValueError("release creation not confirmed")

    def readback(release):
        assets = api.assets(release)
        if len(assets) != 1 or assets[0]["name"] != path.name:
            raise ValueError("unexpected release assets; refuse overwrite")
        asset = assets[0]
        if asset.get("state") != "uploaded":
            raise ValueError("release asset not uploaded")
        with tempfile.TemporaryDirectory() as tmp:
            downloaded = Path(tmp) / path.name
            api.download(asset, downloaded)
            if downloaded.stat().st_size != asset["size"]:
                raise ValueError("remote asset truncated")
            if probe:
                actual, original_head = downloaded.read_bytes(), None
            else:
                actual, original_head = archive_signature(downloaded, run)
            if actual != expected:
                raise ValueError("remote archive differs from exact committed inventory")
            remote_hash = sha256(downloaded)
            if asset.get("digest") and asset["digest"] != "sha256:" + remote_hash:
                raise ValueError("remote reported asset digest mismatch")
            return {"readback": "PASS", "archive_sha256": remote_hash,
                    "bytes": downloaded.stat().st_size, "source_head": original_head,
                    "asset_id": asset["id"]}

    assets = api.assets(release)
    if not assets:
        if not release["draft"]:
            raise ValueError("published release missing expected asset")
        api.upload(tag, path)
    verified = readback(release)
    if probe:
        if not release["draft"]:
            raise ValueError("storage probe unexpectedly public")
    elif release["draft"]:
        notes = ("Verified archival copy of " + run + "\n\n"
                 + "Source commit: " + verified["source_head"] + "\n\n"
                 + "SHA-256: " + verified["archive_sha256"] + "\n\n"
                 + "Originals retained in main. Same-provider storage, not an independent backup.")
        api.publish(tag, notes)
        release = api.find(tag)
        if not release or release["draft"]:
            raise ValueError("release publication not confirmed")
        if readback(release) != verified:
            raise ValueError("archive changed after release publication")
    return {"tag": tag, "release_id": release["id"], "url": release["html_url"],
            "draft": release["draft"], **verified, "same_provider": True,
            "main_files_removed": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--probe-only", action="store_true")
    args = parser.parse_args()
    if os.environ.get("GITHUB_REPOSITORY") != REPO:
        parser.error("run only in the configured GitHub Actions repository")
    root = args.root.resolve()
    report = inventory(root, verify_all=not args.probe_only)
    print(json.dumps({"head": report["head"], "candidate_count": len(report["archive_review_candidates"]),
                      "retention_decisions": report["retention_decisions"]}), flush=True)
    api = Releases()
    with tempfile.TemporaryDirectory(prefix="audit-release-") as tmp:
        probe = Path(tmp) / "storage-probe.json"
        probe.write_bytes(PROBE)
        print(json.dumps(backup(api, PROBE_TAG, probe, report["head"])), flush=True)
        if not args.probe_only:
            for candidate in report["archive_review_candidates"]:
                run = candidate["run_id"]
                archive = Path(tmp) / (run + ".tar.gz")
                result = export_archive(root, run, archive)
                if result["source_head"] != report["head"]:
                    raise ValueError("committed repository changed during archive export")
                print(json.dumps(backup(api, "audit-archive-" + run, archive, report["head"], run=run)), flush=True)
                archive.unlink()
    print("AUDIT_RELEASE_STORAGE_OK — no original files deleted")


if __name__ == "__main__":
    main()
