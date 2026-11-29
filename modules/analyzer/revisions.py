"""Validate and publish the owner-maintained revision register.

The register records human intent; the analyzer independently measures changes.
No revision date or purpose is inferred from a native file.
"""
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import yaml

REVISION = re.compile(r"[0-9]{3}-[a-z0-9]+(?:-[a-z0-9]+)*")
SHA = re.compile(r"[0-9a-f]{40}")


def load_register(owner: Path):
    path = owner / "revision.yml"
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"Missing regular revision.yml: {owner}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or set(data) != {"revisions"} or not isinstance(data["revisions"], list) or not data["revisions"]:
        raise ValueError(f"Expected nonempty revisions list: {path}")
    rows = []
    previous = None
    numbers = set()
    for entry in data["revisions"]:
        required = {"id", "parent", "date", "summary"}
        if not isinstance(entry, dict) or not required <= set(entry) or set(entry) - required - {"source"}:
            raise ValueError(f"Invalid revision fields: {path}")
        row = dict(entry)
        rid = row["id"]
        if not isinstance(rid, str) or not REVISION.fullmatch(rid) or rid[:3] in numbers or rid[:3] == "000":
            raise ValueError(f"Invalid or duplicate revision ID: {rid}")
        numbers.add(rid[:3])
        if row["parent"] != (previous["id"] if previous else None) or (previous and rid <= previous["id"]):
            raise ValueError(f"Revision parent/order mismatch: {rid}")
        recorded = row["date"]
        if type(recorded) is date:
            recorded = recorded.isoformat()
        if not isinstance(recorded, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", recorded):
            raise ValueError(f"Expected ISO recording date: {rid}")
        date.fromisoformat(recorded)
        row["date"] = recorded
        if previous and recorded < previous["date"]:
            raise ValueError(f"Revision recording date precedes parent: {rid}")
        if not isinstance(row["summary"], str) or not row["summary"].strip():
            raise ValueError(f"Missing revision summary: {rid}")
        if "source" in row:
            source = row["source"]
            if not isinstance(source, dict) or set(source) != {"repository", "commit", "path", "blob"} or not all(isinstance(v, str) and v.strip() for v in source.values()):
                raise ValueError(f"Invalid source provenance: {rid}")
            if not SHA.fullmatch(source["commit"]) or not SHA.fullmatch(source["blob"]):
                raise ValueError(f"Invalid source commit/blob: {rid}")
        native = owner / "revisions" / (rid + ".sc")
        if native.is_symlink() or not native.is_file():
            raise ValueError(f"Registered native revision missing: {native}")
        if "source" in row:
            raw = native.read_bytes()
            actual = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
            if actual != row["source"]["blob"]:
                raise ValueError(f"Native source blob mismatch: {rid}")
        rows.append(row)
        previous = row
    if (owner / "revisions").is_symlink():
        raise ValueError(f"Symlink revisions: {owner}")
    actual = {p.stem for p in (owner / "revisions").iterdir() if p.suffix.lower() == ".sc"}
    expected = {r["id"] for r in rows}
    if actual != expected:
        raise ValueError(f"Unregistered or missing revision files: {owner}: {actual ^ expected}")
    return rows


def cell(value):
    return str(value).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace("|","&#124;").replace("\r"," ").replace("\n"," ")


def history_table(rows):
    lines = ["## Revision history", "",
             "Recorded dates and summaries are maintained by the designer, not inferred by CAD inspection.", "",
             "| Revision | Recorded | Parent | Change / purpose |",
             "| --- | --- | --- | --- |"]
    for row in rows:
        lines.append(f"| [{row['id']}]({row['id']}/) | {row['date']} | {row['parent'] or '—'} | {cell(row['summary'])} |")
    return "\n".join(lines) + "\n\n"


def revision_block(row):
    lines = ["## Recorded revision information", "",
             "Designer-maintained metadata (not a measured geometry difference).", "",
             "| Property | Value |", "| --- | --- |",
             f"| Revision | {row['id']} |", f"| Recorded date | {row['date']} |",
             f"| Parent | {row['parent'] or 'None (baseline)'} |",
             f"| Change / purpose | {cell(row['summary'])} |"]
    if "source" in row:
        source = row["source"]
        lines += [f"| Source repository | {cell(source['repository'])} |",
                  f"| Source commit | {source['commit']} |",
                  f"| Source path | {cell(source['path'])} |",
                  f"| Native Git blob | {source['blob']} |"]
    return "\n".join(lines) + "\n\n"


def insert_block(path, block):
    text = path.read_text(encoding="utf-8")
    marker = "## Design overview"
    if marker not in text:
        raise ValueError(f"Missing design overview in generated report: {path}")
    path.write_text(text.replace(marker, block + marker, 1), encoding="utf-8")


def publish_register(out, owner, rows):
    """Attach metadata to the generated evidence, pages and portable reports."""
    data = out / "static/data" / owner
    pages = out / "content/analysis" / owner
    (data / "revision.yml").write_text(yaml.safe_dump({"revisions": rows}, sort_keys=False), encoding="utf-8")
    for row in rows:
        rid = row["id"]
        block = revision_block(row)
        for name in ("report.md", "design-context.md"):
            insert_block(data / rid / "report" / name, block)
        url = f"../../../data/{owner}/revision.yml"
        for name in (rid, rid + "-context"):
            insert_block(pages / name / "index.md", block + f"[Download complete revision register]({url})\n\n")


def attach_manifest(out, registers):
    path = out / "static/data/project.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    for entry in manifest["analyses"]:
        entry["revision_metadata"] = next(r for r in registers[entry["analysis"]] if r["id"] == entry["revision"])
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
