"""Publication decisions against isolated synthetic delivery responses."""
import unittest
from hashlib import sha256
from pathlib import Path

from tempfile import TemporaryDirectory

from verify import decision, FILES, stage


class Delivery(unittest.TestCase):
    def test_replay_requires_matching_release_and_checksum(self):
        with TemporaryDirectory() as tmp:
            src = Path(tmp) / "build"
            manifest = []
            for file in sorted(FILES):
                path = src / file
                path.parent.mkdir(parents=True, exist_ok=True)
                data = b'href="https://pankagsaini.github.io/lab/" /github/v1/'
                path.write_bytes(data)
                manifest.append(f"{sha256(data).hexdigest()}  {file}\n")
            sealed = src / "release.sha256"
            sealed.write_text("".join(manifest))
            stage(src, Path(tmp) / "old", "a"*40)
            name = "scripts/expiry-chain.js"
            content = b"expiry-replay.json"
            (src / name).write_bytes(content)
            manifest = [line for line in manifest if not line.endswith("  "+name+"\n")]
            manifest.append(f"{sha256(content).hexdigest()}  {name}\n")
            sealed.write_text("".join(manifest))
            with self.assertRaises(ValueError):
                stage(src, Path(tmp) / "missing", "a"*40)
            payload = src / "expiry-replay.json"
            payload.write_bytes(b"{}")
            manifest.append(f"{sha256(b'{}').hexdigest()}  {payload.name}\n")
            sealed.write_text("".join(manifest))
            stage(src, Path(tmp) / "new", "a"*40)
            payload.write_bytes(b"[]")
            with self.assertRaises(ValueError):
                stage(src, Path(tmp) / "changed", "a"*40)

    def test_exact_files(self):
        rev = "a" * 40
        manifest = b"synthetic release"
        digest = sha256(manifest).hexdigest()
        head = (rev + "\n").encode()
        receipt = head + digest.encode() + b"\n987654\n"
        for build, data in ((head, b"obsolete"), (b"stale", manifest), (b"", b"")):
            self.assertEqual(decision(rev, digest, build, data, receipt), "publish")
        for wrong in (b"", receipt[:-1], receipt + b"noise", receipt.replace(b"987654", b"0"),
                      receipt.replace(digest.encode(), b"f"*64), b"b"*40 + receipt[40:]):
            self.assertEqual(decision(rev, digest, head, manifest, wrong), "repair")
        self.assertEqual(decision(rev, digest, head, manifest, receipt), "current")
        with self.assertRaises(ValueError):
            decision("bad", digest, head, manifest, receipt)

    def test_rerun_guards(self):
        workflow = Path(".github/workflows/sync.yml").read_text()
        self.assertEqual(workflow.count("refs/heads/main |"), 3)
        self.assertEqual(workflow.count("refs/heads/public-site |"), 3)
        self.assertIn("github.event_name != 'pull_request'", workflow)
        self.assertIn("needs.check.outputs.changed == 'repair'", workflow)
        self.assertIn("cmp ", workflow)
        self.assertNotIn("secrets.", workflow)
