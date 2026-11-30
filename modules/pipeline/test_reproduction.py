"""Check selection of optional reproduction dependencies without native CAD."""
from pathlib import Path
import tempfile
import unittest

from reproduction import selected


class ReproductionSelectionTests(unittest.TestCase):
    def test_default_and_disabled_do_not_select(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "models/example/analysis.yml"
            path.parent.mkdir(parents=True)
            self.assertFalse(selected(root))
            path.write_text("enabled: true\n", encoding="utf-8")
            self.assertFalse(selected(root))
            path.write_text("enabled: false\nforge_reproduction: true\n", encoding="utf-8")
            self.assertFalse(selected(root))
            path.write_text("enabled: true\nforge_reproduction: true\n", encoding="utf-8")
            self.assertTrue(selected(root))
