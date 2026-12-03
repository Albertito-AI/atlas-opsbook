import hashlib
from pathlib import Path
import subprocess
import tempfile
import unittest

from publish_assets import ARCHIVE, CHECKSUMS, publish


class ReleaseAssetTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        bundle = b"sample verified bundle"
        digest = hashlib.sha256(bundle).hexdigest()
        self.local = {ARCHIVE: bundle, CHECKSUMS: f"{digest}  {ARCHIVE}\n".encode()}
        for name, payload in self.local.items():
            (self.root / name).write_bytes(payload)
        self.remote = {}
        self.uploads = []
        self.race = {}

    def gh(self, args, *, cwd, check, **options):
        prefix, family, command, tag, flag, repo, *subargs = args
        self.assertEqual((prefix, family, tag, flag, repo), ("gh", "release", "v1", "--repo", "owner/repo"))
        self.assertNotIn("--clobber", subargs)
        if command == "view":
            return subprocess.CompletedProcess(args, 0, "\n".join(self.remote))
        if command == "upload":
            name, = subargs
            self.uploads.append(name)
            if name in self.race:
                self.remote[name] = self.race[name]
                return subprocess.CompletedProcess(args, 1)
            self.assertNotIn(name, self.remote)
            self.remote[name] = (cwd / name).read_bytes()
        elif command == "download":
            pattern, name, flag, target = subargs
            self.assertEqual((pattern, flag), ("--pattern", "--dir"))
            (Path(target) / name).write_bytes(self.remote[name])
        else:
            self.fail(f"Unexpected command {command}")
        return subprocess.CompletedProcess(args, 0)

    def run_publish(self):
        publish("owner/repo", "v1", self.root, self.gh)

    def test_new_release_and_identical_retry(self):
        self.run_publish()
        self.assertEqual(self.remote, self.local)
        self.run_publish()
        self.assertEqual(self.uploads, [ARCHIVE, CHECKSUMS])

    def test_recover_partial_release(self):
        self.remote[ARCHIVE] = self.local[ARCHIVE]
        self.run_publish()
        self.assertEqual(self.remote, self.local)
        self.assertEqual(self.uploads, [CHECKSUMS])

    def test_conflicting_existing_checksum_blocks_even_missing_bundle(self):
        self.remote[CHECKSUMS] = b"previous release"
        with self.assertRaisesRegex(ValueError, "new release tag"):
            self.run_publish()
        self.assertEqual(self.uploads, [])
        self.assertEqual(self.remote, {CHECKSUMS: b"previous release"})

    def test_concurrent_uploads_accept_only_matching_bytes(self):
        self.race[ARCHIVE] = self.local[ARCHIVE]
        self.race[CHECKSUMS] = b"different"
        with self.assertRaisesRegex(ValueError, "new release tag"):
            self.run_publish()
        self.assertEqual(self.remote, self.race)

    def test_invalid_local_checksum_prevents_any_upload(self):
        (self.root / CHECKSUMS).write_bytes(b"wrong")
        with self.assertRaisesRegex(ValueError, "local checksum"):
            self.run_publish()
        self.assertEqual(self.remote, {})
