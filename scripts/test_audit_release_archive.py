"""Release storage regression tests with a fake remote, and real exact export."""
from pathlib import Path
import unittest

from audit_release_archive import backup, archive_signature, PROBE, PROBE_TAG
from audit_storage_report import export_archive
import test_audit_storage_report as fixtures


class FakeReleases:
    def __init__(self):
        self.releases = {}
        self.bodies = {}
        self.uploads = 0
        self.publishes = 0
        self.corrupt = False

    def find(self, tag):
        return self.releases.get(tag)

    def create(self, tag, head, probe):
        self.releases[tag] = {"id": len(self.releases) + 1, "draft": True,
                              "html_url": "https://example.invalid/" + tag}
        return self.find(tag)

    def assets(self, release):
        return [a for a, _ in self.bodies.values() if a["release_id"] == release["id"]]

    def upload(self, tag, path):
        self.uploads += 1
        release = self.find(tag)
        asset = {"id": self.uploads, "name": path.name, "size": path.stat().st_size,
                 "state": "uploaded", "release_id": release["id"]}
        self.bodies[asset["id"]] = (asset, path.read_bytes())

    def download(self, asset, path):
        body = self.bodies[asset["id"]][1]
        path.write_bytes(body[:-1] if self.corrupt else body)

    def publish(self, tag, notes):
        self.publishes += 1
        self.releases[tag]["draft"] = False


class ReleaseStorageTests(fixtures.ArchiveInventoryTests):
    def test_real_archive_remote_readback_and_idempotence(self):
        run = self.run.name
        file = self.root.parent / (run + ".tar.gz")
        report = export_archive(self.root, run, file, now=self.now)
        self.assertEqual(archive_signature(file, run)[1], report["source_head"])
        api = FakeReleases()
        result = backup(api, "audit-archive-" + run, file, report["source_head"], run=run)
        self.assertEqual(result["readback"], "PASS")
        self.assertFalse(result["draft"])
        self.assertFalse(result["main_files_removed"])
        self.assertEqual(api.publishes, 1)
        # An unrelated commit changes export's source head, but not any archived bytes.
        self.write(self.root / "unrelated.json", {"new": True})
        self.commit()
        other = self.root.parent / "retry"
        other.mkdir()
        second = other / file.name
        changed = export_archive(self.root, run, second, now=self.now)
        again = backup(api, "audit-archive-" + run, second, changed["source_head"], run=run)
        self.assertEqual(again, result)
        self.assertEqual(api.uploads, 1)
        self.assertEqual(api.publishes, 1)

    def test_remote_corruption_does_not_publish_or_overwrite(self):
        run = self.run.name
        path = self.root.parent / (run + ".tar.gz")
        result = export_archive(self.root, run, path, now=self.now)
        api = FakeReleases()
        api.corrupt = True
        tag = "audit-archive-" + run
        with self.assertRaisesRegex(ValueError, "truncated"):
            backup(api, tag, path, result["source_head"], run=run)
        self.assertTrue(api.find(tag)["draft"])
        self.assertEqual(api.publishes, 0)
        self.assertEqual(api.uploads, 1)
        api.corrupt = False
        self.assertEqual(backup(api, tag, path, result["source_head"], run=run)["readback"], "PASS")
        self.assertEqual(api.uploads, 1)

    def test_probe_remains_draft_and_is_idempotent(self):
        api = FakeReleases()
        p = self.root.parent / "storage-probe.json"
        p.write_bytes(PROBE)
        head = self.git("rev-parse", "HEAD").stdout.decode().strip()
        result = backup(api, PROBE_TAG, p, head)
        self.assertTrue(result["draft"])
        self.assertEqual(backup(api, PROBE_TAG, p, head), result)
        self.assertEqual(api.uploads, 1)
        self.assertEqual(api.publishes, 0)
        p.write_bytes(b"different")
        with self.assertRaisesRegex(ValueError, "differs"):
            backup(api, PROBE_TAG, p, head)
        self.assertEqual(api.uploads, 1)

    def test_no_overwrite_of_unexpected_assets(self):
        api = FakeReleases()
        p = self.root.parent / "storage-probe.json"
        p.write_bytes(PROBE)
        wrong = self.root.parent / "other.json"
        wrong.write_bytes(PROBE)
        head = self.git("rev-parse", "HEAD").stdout.decode().strip()
        api.create(PROBE_TAG, head, True)
        api.upload(PROBE_TAG, wrong)
        with self.assertRaisesRegex(ValueError, "unexpected release assets"):
            backup(api, PROBE_TAG, p, head)
        self.assertEqual(api.uploads, 1)


if __name__ == "__main__":
    unittest.main()
