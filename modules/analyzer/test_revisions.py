"""Offline contract tests for explicit model revision administration."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import yaml
from revisions import load_register, history_table, publish_register, attach_manifest


class RegisterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.owner = self.root / "example"
        (self.owner / "revisions").mkdir(parents=True)
        self.rows = [
            {"id":"001-base","parent":None,"date":"2026-11-29","summary":"Imported baseline"},
            {"id":"002-cut","parent":"001-base","date":"2026-11-29","summary":"Add through hole"},
        ]
        for row in self.rows:
            (self.owner / "revisions" / (row["id"]+".sc")).write_bytes(row["id"].encode())
        self.save()

    def save(self):
        (self.owner / "revision.yml").write_text(yaml.safe_dump({"revisions":self.rows}))

    def test_validate_and_render(self):
        self.assertEqual(load_register(self.owner),self.rows)
        self.assertIn("[002-cut](002-cut/)",history_table(self.rows))
        self.assertIn("Add through hole",history_table(self.rows))

    def test_missing_register(self):
        (self.owner / "revision.yml").unlink()
        with self.assertRaisesRegex(ValueError,"revision.yml"):
            load_register(self.owner)

    def test_unregistered_file(self):
        (self.owner / "revisions/003-extra.sc").write_bytes(b"unregistered")
        with self.assertRaisesRegex(ValueError,"Unregistered"):
            load_register(self.owner)

    def test_missing_file(self):
        (self.owner / "revisions/002-cut.sc").unlink()
        with self.assertRaisesRegex(ValueError,"missing"):
            load_register(self.owner)

    def test_invalid_parent(self):
        self.rows[1]["parent"] = None
        self.save()
        with self.assertRaisesRegex(ValueError,"parent/order"):
            load_register(self.owner)

    def test_summary_required(self):
        self.rows[1]["summary"] = " "
        self.save()
        with self.assertRaisesRegex(ValueError,"summary"):
            load_register(self.owner)

    def test_source_identity(self):
        raw = b"001-base"
        self.rows[0]["source"] = {"repository":"owner/repo","commit":"a"*40,"path":"model.sc",
                                  "blob":hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()}
        self.save()
        self.assertEqual(load_register(self.owner),self.rows)
        (self.owner / "revisions/001-base.sc").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError,"blob mismatch"):
            load_register(self.owner)

    def test_publication_and_manifest(self):
        out = self.root / "site"
        data = out / "static/data/example"
        pages = out / "content/analysis/example"
        for row in self.rows:
            rid = row["id"]
            report = data / rid / "report"
            report.mkdir(parents=True)
            for name in ("report.md","design-context.md"):
                (report/name).write_text("# Title\n\n## Design overview\n")
            for name in (rid,rid+"-context"):
                path = pages / name / "index.md"
                path.parent.mkdir(parents=True)
                path.write_text("---\ntitle: example\n---\n\n## Design overview\n")
        manifest = data.parent / "project.json"
        manifest.write_text(json.dumps({"analyses":[{"analysis":"example","revision":r["id"]} for r in self.rows]}))
        publish_register(out,"example",self.rows)
        attach_manifest(out,{"example":self.rows})
        self.assertEqual(yaml.safe_load((data/"revision.yml").read_text()),{"revisions":self.rows})
        self.assertIn("Add through hole",(data/"002-cut/report/design-context.md").read_text())
        self.assertIn("../../../data/example/revision.yml",(pages/"002-cut/index.md").read_text())
        self.assertEqual(json.loads(manifest.read_text())["analyses"][1]["revision_metadata"],self.rows[1])
