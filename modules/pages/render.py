"""Render accepted reports without invoking SolidCraft or rebuilding CAD."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from urllib.parse import quote
from urllib.request import urlretrieve

import yaml

repo = Path(os.environ["CAD_CI_REPO"])
scope = Path(os.environ["CAD_CI_COMPLETE_SCOPE"])
out = Path(os.environ["CAD_CI_OUTPUT"]) / "site"
build_commit = os.environ["CAD_CI_BUILD_COMMIT"]
source_sha = os.environ["CAD_CI_SOURCE_SHA"]
build_scope = os.environ["CAD_CI_BUILD_SCOPE"]
repository = os.environ["GITHUB_REPOSITORY"]
assert re.fullmatch(r"[a-f0-9]{40}", build_commit)
owner, name = repository.split("/")
raw = f"https://raw.githubusercontent.com/{repository}/{build_commit}/{build_scope}/"
base = f"https://{owner}.github.io/{name}/"
sys.path.insert(0, str(repo / "modules/analyzer"))
from settings import settings

HUGO_URL = "https://github.com/gohugoio/hugo/releases/download/v0.169.0/hugo_extended_0.169.0_linux-amd64.tar.gz"
HUGO_SHA = "c41672a0725d307758a132bc94a962e59760eb33f9ba08c991b81f9881d6fa7d"


def page(path, title, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\ntitle: {json.dumps(title, ensure_ascii=False)}\n---\n\n{body.rstrip()}\n", encoding="utf-8")


def group(path):
    parts = path.parts
    if len(parts) == 2 and parts[0] == "analysis":
        return parts[1], "model"
    if len(parts) == 4 and parts[0] == "analysis" and parts[2] == "revisions" and re.fullmatch(r"\d{3}-[a-z0-9-]+", parts[3]):
        return parts[1], parts[3]
    raise ValueError(f"Unexpected analysis owner path: {path}")


with tempfile.TemporaryDirectory(prefix="analysis-pages-") as work:
    work = Path(work)
    wheel, = (scope / "modules/analyzer-package/dist").glob("cad_analyzer-*.whl")
    package = work / "package"
    subprocess.run([sys.executable, "-m", "pip", "install", "--no-index", "--no-deps", "--target", str(package), str(wheel)], check=True)
    sys.path.insert(0, str(package))
    from cad_analyzer.analysis import compare
    from cad_analyzer import __file__ as package_file

    site = work / "hugo"
    shutil.copytree(Path(package_file).parent / "site", site)
    content = site / "content"
    groups = {}
    for config in sorted((repo / "analysis").glob("**/ci.yml")):
        ci = yaml.safe_load(config.read_text())
        if ci.get("process", True) is False:
            continue
        rel = config.parent.relative_to(repo)
        group_id, revision = group(rel)
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", group_id):
            raise ValueError(f"Invalid analysis owner: {group_id}")
        result = scope / rel
        snap = json.loads((result / "report/snapshot.json").read_text())
        meta = settings(config.parent)
        groups.setdefault(group_id, []).append((revision, rel, result, snap, meta))

    home = ["# Saved-design analyses", "", f"Source: {source_sha}", f"Build: {build_commit}", "",
            "| Design | Checkpoints | Latest feature count |", "| --- | ---: | ---: |"]
    for group_id, rows in sorted(groups.items()):
        rows.sort(key=lambda x: x[0])
        if len(rows) > 1 and any(x[0] == "model" for x in rows):
            raise ValueError(f"Cannot mix model and revisions: {group_id}")
        if len({r[0][:3] for r in rows}) != len(rows):
            raise ValueError(f"Duplicate checkpoint order: {group_id}")
        group_meta = settings(repo / "analysis" / group_id)
        summary = [group_meta["description"], "", "| Checkpoint | Features |", "| --- | ---: |"]
        previous = None
        for revision, rel, result, snap, meta in rows:
            prefix = raw + quote(rel.as_posix(), safe="/") + "/"
            links = [f"[Native .sc]({prefix}source/model.sc)", f"[Capture]({prefix}capture/capture.json)"]
            for filename in ("snapshot.json", "assembly.json", "patterns.json", "hints.json", "report.md"):
                links.append(f"[{filename}]({prefix}report/{filename})")
            capture = json.loads((result / "capture/capture.json").read_text())
            for batch in capture["batches"]:
                for key in ("requests", "responses"):
                    filename = batch[key]
                    links.append(f"[{filename}]({prefix}capture/{filename})")
            body = [meta["description"], "", " · ".join(links), ""]
            if (result / "preview/model.png").is_file():
                body += [f"![Native preview]({prefix}preview/model.png)", ""]
            body += [(result / "report/report.md").read_text().removeprefix("# CAD design analysis\n")]
            if previous is not None:
                delta = compare(previous, snap)
                asset = site / "static" / "diffs" / group_id / (revision + ".json")
                asset.parent.mkdir(parents=True, exist_ok=True)
                asset.write_text(json.dumps(delta, indent=2) + "\n")
                body += ["", "## Changes from previous checkpoint", "",
                         f"[Download complete revision diff](../../../diffs/{group_id}/{revision}.json)", "",
                         f"Features added: {len(delta['features']['added'])}; removed: {len(delta['features']['removed'])}; modified: {len(delta['features']['modified'])}."]
            page(content / "analysis" / group_id / revision / "index.md", meta["title"] if revision == "model" else revision, "\n".join(body))
            summary.append(f"| [{revision}]({revision}/) | {len(snap['features'])} |")
            previous = snap
        page(content / "analysis" / group_id / "_index.md", group_meta["title"], "\n".join(summary))
        home.append(f"| [{group_meta['title']}](analysis/{group_id}/) | {len(rows)} | {len(rows[-1][3]['features'])} |")
    page(content / "analysis/_index.md", "Analysis catalog", "\n".join(f"- [{key}]({key}/)" for key in sorted(groups)))
    page(content / "_index.md", "CAD Analysis", "\n".join(home))
    archive = work / "hugo.tar.gz"
    urlretrieve(HUGO_URL, archive)
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == HUGO_SHA
    executable = work / "hugo-bin"
    with tarfile.open(archive) as tar:
        member = tar.getmember("hugo")
        with tar.extractfile(member) as src, executable.open("wb") as dst:
            shutil.copyfileobj(src, dst)
    executable.chmod(0o755)
    subprocess.run([str(executable), "--source", str(site), "--destination", str(out), "--baseURL", base], check=True)
    (out / ".nojekyll").touch()
    for group_id, rows in groups.items():
        for revision, rel, result, snap, meta in rows:
            rendered = (out / "analysis" / group_id / revision / "index.html").read_text()
            assert "Feature history" in rendered and "Modeling hints" in rendered
            assert build_commit in rendered
    print("OFFLINE_PAGES", len(groups), "owners", sum(len(r) for r in groups.values()), "reports", flush=True)
