"""Small offline test for manual owner selection; no build engine."""
from pathlib import Path
import tempfile
import unittest
from build import select

class SelectionTest(unittest.TestCase):
    def test_select_and_disable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("active", "disabled"):
                owner = root / "analysis" / name
                owner.mkdir(parents=True)
                (owner / "model.sc").write_bytes(b"fixture")
            (root / "analysis/disabled/analysis.yml").write_text("enabled: false\n")
            result = select(root, root / "selected")
            self.assertEqual(list(result), ["active"])
            self.assertTrue((root / "selected/analysis/active/model.sc").is_file())
            self.assertFalse((root / "selected/analysis/disabled").exists())

    def test_flat_revision_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            revisions = root / "analysis/plate/revisions"
            revisions.mkdir(parents=True)
            for name in ("001-base.sc", "002-cut.sc"):
                (revisions / name).write_bytes(b"fixture")
            select(root, root / "selected")
            self.assertEqual(len(list((root / "selected/analysis/plate/revisions").glob("*.sc"))), 2)
