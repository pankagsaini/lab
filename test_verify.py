"""Publication decisions against isolated synthetic delivery responses."""
import unittest
from hashlib import sha256
from pathlib import Path

from verify import decision


class Delivery(unittest.TestCase):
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
