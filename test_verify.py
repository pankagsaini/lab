"""Publication decisions against isolated synthetic delivery responses."""
import unittest
from hashlib import sha256
from pathlib import Path

from tempfile import TemporaryDirectory

from verify import decision, FILES, stage


class Delivery(unittest.TestCase):
    def test_only_current_assets_with_matching_checksums(self):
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
            stage(src, Path(tmp) / "current", "a"*40)
            script = src / "scripts/expiry-chain.js"
            original = script.read_bytes()
            script.unlink()
            with self.assertRaises(ValueError):
                stage(src, Path(tmp) / "missing", "a"*40)
            script.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                stage(src, Path(tmp) / "changed", "a"*40)
            script.write_bytes(original)
            for retired in ("expiry-replay.json", "expiry-volatility-models.json", "scripts/remaining-volatility.js"):
                self.assertNotIn(retired, FILES)
                extra = src / retired
                extra.write_bytes(b"{}")
                sealed.write_text("".join(manifest) + f"{sha256(b'{}').hexdigest()}  {retired}\n")
                with self.assertRaises(ValueError):
                    stage(src, Path(tmp) / "retired", "a"*40)
                extra.unlink()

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
