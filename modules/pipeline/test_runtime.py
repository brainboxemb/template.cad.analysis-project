"""Offline runtime selection and compatibility tests."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock
import yaml
from runtime import load_runtime, verify_engine


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.config = {"image": "ghcr.io/brainboxemb/cad-solidcraft:v0.3.8",
                       "version": "0.50.0"}

    def write(self):
        (self.root / "runtime.yml").write_text(
            yaml.safe_dump({"solidcraft": self.config}), encoding="utf-8")

    def test_exact_runtime(self):
        self.write()
        self.assertEqual(load_runtime(self.root), self.config)

    def test_moving_image_refused(self):
        self.config["image"] = "ghcr.io/brainboxemb/cad-solidcraft:edge"
        self.write()
        with self.assertRaisesRegex(ValueError, "exact released"):
            load_runtime(self.root)

    def test_version_required(self):
        self.config.pop("version")
        self.write()
        with self.assertRaisesRegex(ValueError, "image and version"):
            load_runtime(self.root)

    def test_analyzer_mismatch(self):
        check = Mock()
        with self.assertRaisesRegex(ValueError, "installed analyzer supports"):
            verify_engine(self.config, "0.49.0", check)
        check.assert_not_called()

    def test_native_version_check(self):
        check = Mock(return_value="solidcraft-cli 0.50.0")
        self.assertEqual(verify_engine(self.config, "0.50.0", check), check.return_value)
        check.assert_called_once_with("solidcraft-cli")

    def test_native_version_mismatch_propagates(self):
        check = Mock(side_effect=ValueError("Wrong native version"))
        with self.assertRaisesRegex(ValueError, "Wrong native version"):
            verify_engine(self.config, "0.50.0", check)
