"""Select enabled owners and call the installed analyzer's public build API."""
import argparse
import json
from pathlib import Path
import shutil

import yaml
from cad_analyzer.project import build_project, page
from cad_analyzer.downloads import package_analysis
from revisions import load_register, history_table, publish_register, attach_manifest

def select(project, target):
    root = project / "models"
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
        if not isinstance(data, dict) or set(data) - {"enabled", "title", "description", "step_previews", "forge_reproduction"}:
            raise ValueError(f"Invalid analysis settings: {config}")
        for flag, default in (("enabled", True), ("step_previews", False), ("forge_reproduction", False)):
            if type(data.get(flag, default)) is not bool:
                raise ValueError(f"{flag} must be true or false: {config}")
        if any(not isinstance(data[k], str) for k in ("title", "description") if k in data):
            raise ValueError(f"Expected text metadata: {config}")
        register = load_register(owner)
        if not data.get("enabled", True):
            print("SKIP", owner.name, flush=True)
            continue
        destination = target / "analysis" / owner.name
        destination.mkdir()
        model = owner / "model.sc"
        revisions = owner / "revisions"
        if model.exists():
            raise ValueError(f"Use explicit numbered revisions/ instead of model.sc: {owner}")
        sources = sorted(revisions.glob("*.sc"))
        if not sources or revisions.is_symlink():
            raise ValueError(f"No native inputs: {owner}")
        for source in sources:
            if source.is_symlink() or not source.is_file():
                raise ValueError(f"Expected regular native file: {source}")
            out = destination / source.relative_to(owner)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, out)
        metadata[owner.name] = {**data, "revisions": register}
    return metadata


def run(project, out, ref):
    stage = out.parent / "selected"
    metadata = select(project, stage)
    if metadata:
        build_project(stage, out, source_ref=ref,
                      step_previews=[owner for owner, config in metadata.items()
                                     if config.get("step_previews", False)],
                      forge_reproduction=[owner for owner, config in metadata.items()
                                          if config.get("forge_reproduction", False)])
        registers = {owner: config["revisions"] for owner, config in metadata.items()}
        for owner, config in metadata.items():
            index = out / "content" / "analysis" / owner / "_index.md"
            body = index.read_text(encoding="utf-8").split("---", 2)[2].strip()
            title = config.get("title", owner.replace("-", " ").capitalize())
            description = config.get("description", "")
            page(index, title, description + "\n\n" + history_table(config["revisions"]) + body)
            publish_register(out, owner, config["revisions"])
            for row in config["revisions"]:
                package_analysis(out / "static/data" / owner / row["id"])
        attach_manifest(out, registers)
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
