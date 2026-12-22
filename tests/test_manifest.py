import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from biaslens.manifest import build, check, main, sha256_file


class TestManifest(unittest.TestCase):
    def test_build_and_check_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "results").mkdir()
            (root / "results" / "audit.json").write_text('{"x": 1}\n', encoding="utf-8")
            m = build(root, files=("results/audit.json", "nope.txt"))
            self.assertEqual(m["files"]["results/audit.json"]["sha256"], sha256_file(root / "results/audit.json"))
            self.assertEqual(m["missing_optional"], ["nope.txt"])
            self.assertTrue(check(m, root)["ok"])

    def test_check_detects_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "a.txt").write_text("one", encoding="utf-8")
            m = build(root, files=("a.txt",))
            self.assertTrue(check(m, root)["ok"])
            (root / "a.txt").write_text("two", encoding="utf-8")
            rep = check(m, root)
            self.assertFalse(rep["ok"])
            self.assertEqual(rep["issues"][0]["kind"], "hash_mismatch")

    def test_cli_write_then_check(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "REPORT.md").write_text("# r\n", encoding="utf-8")
            out = root / "results" / "manifest.json"
            self.assertEqual(main(["--root", d, "--out", str(out)]), 0)
            data = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(data["schema"], "biaslens.manifest.v1")
            self.assertEqual(main(["--root", d, "--check", str(out)]), 0)
            (root / "REPORT.md").write_text("# changed\n", encoding="utf-8")
            self.assertEqual(main(["--root", d, "--check", str(out)]), 1)


if __name__ == "__main__":
    unittest.main()
