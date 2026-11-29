"""Select enabled owners and call the installed analyzer's public build API."""
import argparse
import json
from pathlib import Path
import shutil

import yaml
from cad_analyzer.project import build_project, page

def select(project, target):
    root = project / "analysis"
    target.mkdir(parents=True, exist_ok=False)
    (target / "analysis").mkdir()
    metadata = {}
    for owner in sorted(root.iterdir()):
        if not owner.is_dir():
            if owner.suffix == ".sc":
                raise ValueError(f"Place {owner.name} in its own owner directory")
            continue
        if owner.is_symlink():
            raise ValueError(f"Symlink owner: {owner}")
        config = owner / "analysis.yml"
        data = yaml.safe_load(config.read_text(encoding="utf-8")) if config.exists() else {}
        if not isinstance(data, dict) or set(data) - {"enabled", "title", "description"}:
            raise ValueError(f"Invalid analysis settings: {config}")
        if type(data.get("enabled", True)) is not bool:
            raise ValueError(f"enabled must be true or false: {config}")
        if any(not isinstance(data[k], str) for k in ("title", "description") if k in data):
            raise ValueError(f"Expected text metadata: {config}")
        if not data.get("enabled", True):
            print("SKIP", owner.name, flush=True)
            continue
        destination = target / "analysis" / owner.name
        destination.mkdir()
        model = owner / "model.sc"
        revisions = owner / "revisions"
        if model.exists() and revisions.exists():
            raise ValueError(f"Choose model.sc OR revisions/: {owner}")
        sources = [model] if model.exists() else sorted(revisions.glob("*.sc"))
        if not sources or revisions.is_symlink():
            raise ValueError(f"No native inputs: {owner}")
        for source in sources:
            if source.is_symlink() or not source.is_file():
                raise ValueError(f"Expected regular native file: {source}")
            out = destination / source.relative_to(owner)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, out)
        metadata[owner.name] = data
    return metadata


def run(project, out, ref):
    stage = out.parent / "selected"
    metadata = select(project, stage)
    if metadata:
        build_project(stage, out, source_ref=ref)
        for owner, config in metadata.items():
            index = out / "content" / "analysis" / owner / "_index.md"
            body = index.read_text(encoding="utf-8").split("---", 2)[2].strip()
            title = config.get("title", owner.replace("-", " ").capitalize())
            description = config.get("description", "")
            page(index, title, description + "\n\n" + body)
    else:
        import cad_analyzer
        shutil.copytree(Path(cad_analyzer.__file__).parent / "site", out)
        page(out / "content/_index.md", "CAD Analysis", "No enabled analysis owners.")
        page(out / "content/analysis/_index.md", "Analysis catalog", "No enabled analysis owners.")
        data = out / "static/data"
        data.mkdir(parents=True)
        (data / "project.json").write_text(json.dumps({"schema":"project/0.1","source_ref":ref,"analyses":[]}) + "\n")
    print("ANALYSIS_COMPLETE", len(metadata), "enabled owners", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("project", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--source-ref", required=True)
    a = p.parse_args()
    run(a.project, a.out, a.source_ref)
