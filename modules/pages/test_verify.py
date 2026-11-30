"""Check portable review evidence without starting native CAD."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from verify import _verify_parameter_review


class ParameterReviewEvidenceTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.site = Path(temporary.name)
        self.row = {"analysis": "fixture", "revision": "001-design", "sha256": "source",
                    "forge_reproduction": "pass", "forge_parameter_review": "pass"}
        self.data = self.site / "data/fixture/001-design"
        self.root = self.data / "reproduction/parametric"
        (self.root / "default").mkdir(parents=True)
        self.detail = self.site / "analysis/fixture/001-design-reproduction/index.html"
        self.detail.parent.mkdir(parents=True)
        self.detail.write_text("Parametric review candidate parametric/review.json "
                               "Mirrored profile reuse parametric/default/model.py "
                               "parametric/default/model.sc parametric/default/preview.png")
        (self.root / "default/model.sc").write_bytes(b"native")
        (self.root / "default/model.py").write_text("candidate")
        (self.root / "default/preview.png").write_bytes(b"preview")
        self.result = {
            "schema": "forge-parameter-review/1", "source_sha256": "source",
            "source_unchanged": True, "status": "pass", "proposals": [],
            "selected_families": [], "edit_trials": [], "profile_series": [],
            "profile_default_geometry": "pass", "profile_edit_qualification": "not_tested",
            "candidate_lines": 40, "baseline_lines": 70,
            "default_reproduction": {
                "status": "pass", "surface_status": "pass", "source_sha256": "source",
                "candidate_sha256": hashlib.sha256(b"native").hexdigest(),
            },
            "mirrored_profiles": [{
                "count": 3, "sketch_ids": [2, 4, 6], "extrude_ids": [3, 5, 7],
                "sign_transforms": [[1, 1], [-1, 1], [-1, -1]],
                "maximum_match_residual_mm": 1e-14, "match_tolerance_mm": 1e-10,
                "source_lines_before": 70, "source_lines_after": 40,
            }],
        }

    def test_profile_only_candidate_needs_no_diameter_trial(self):
        self._write(self.result)
        _verify_parameter_review(self.site, self.data, self.row, True)

    def test_invalid_reflections_are_rejected(self):
        for key, value in (
            ("sign_transforms", [[1, 1], [1, 1], [-1, -1]]),
            ("sign_transforms", [[1, 1], [0, 1], [-1, -1]]),
            ("maximum_match_residual_mm", 0.1),
            ("sketch_ids", [2, 2, 6]),
            ("source_lines_after", 70),
        ):
            with self.subTest(key=key, value=value):
                result = deepcopy(self.result)
                result["mirrored_profiles"][0][key] = value
                self._write(result)
                with self.assertRaises(ValueError):
                    _verify_parameter_review(self.site, self.data, self.row, True)

    def test_missing_native_identity_is_rejected(self):
        self._write(self.result)
        (self.root / "default/model.sc").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            _verify_parameter_review(self.site, self.data, self.row, True)

    def test_missing_mirror_presentation_is_rejected(self):
        self._write(self.result)
        self.detail.write_text(self.detail.read_text().replace("Mirrored profile reuse", ""))
        with self.assertRaises(ValueError):
            _verify_parameter_review(self.site, self.data, self.row, True)

    def _write(self, result):
        (self.root / "review.json").write_text(json.dumps(result))
        with ZipFile(self.data / "analysis.zip", "w") as archive:
            for path in ("review.json", "default/model.py", "default/preview.png"):
                archive.write(self.root / path, "reproduction/parametric/" + path)
