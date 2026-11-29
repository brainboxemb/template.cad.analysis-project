"""Small offline test for manual owner selection; no build engine."""
from pathlib import Path
import tempfile
import unittest
from build import select
import yaml


def register(owner, ids):
    rows = []
    for rid in ids:
        rows.append({'id': rid, 'parent': rows[-1]['id'] if rows else None,
                     'date': '2026-11-29', 'summary': 'Test checkpoint'})
    (owner / 'revision.yml').write_text(yaml.safe_dump({'revisions': rows}))

class SelectionTest(unittest.TestCase):
    def test_select_and_disable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("active", "disabled"):
                owner = root / "models" / name
                (owner / "revisions").mkdir(parents=True)
                (owner / "revisions/001-baseline.sc").write_bytes(b"fixture")
                register(owner, ["001-baseline"])
            (root / "models/disabled/analysis.yml").write_text("enabled: false\n")
            result = select(root, root / "selected")
            self.assertEqual(list(result), ["active"])
            self.assertTrue((root / "selected/analysis/active/revisions/001-baseline.sc").is_file())
            self.assertFalse((root / "selected/analysis/disabled").exists())

    def test_flat_revision_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            revisions = root / "models/plate/revisions"
            revisions.mkdir(parents=True)
            for name in ("001-base.sc", "002-cut.sc"):
                (revisions / name).write_bytes(b"fixture")
            register(revisions.parent, ["001-base", "002-cut"])
            select(root, root / "selected")
            self.assertEqual(len(list((root / "selected/analysis/plate/revisions").glob("*.sc"))), 2)


    def test_step_previews_are_opt_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            owner = root / "models/plate"
            (owner / "revisions").mkdir(parents=True)
            (owner / "revisions/001-base.sc").write_bytes(b"fixture")
            register(owner, ["001-base"])
            result = select(root, root / "selected-default")
            self.assertFalse(result["plate"].get("step_previews", False))
            (owner / "analysis.yml").write_text("step_previews: true\n")
            result = select(root, root / "selected-enabled")
            self.assertTrue(result["plate"]["step_previews"])
            (owner / "analysis.yml").write_text("step_previews: maybe\n")
            with self.assertRaisesRegex(ValueError, "step_previews"):
                select(root, root / "selected-invalid")
