"""Small consumer-owned presentation settings; missing file uses defaults."""
from pathlib import Path
import yaml


def settings(folder: Path) -> dict:
    file = folder / "analysis.yml"
    data = yaml.safe_load(file.read_text(encoding="utf-8")) if file.exists() else {}
    if not isinstance(data, dict) or set(data) - {"schema", "title", "description", "preview"}:
        raise ValueError(f"Unknown analysis settings: {file}")
    if data.get("schema", 1) != 1:
        raise ValueError(f"Unsupported analysis schema: {file}")
    for key in ("title", "description"):
        if key in data and not isinstance(data[key], str):
            raise ValueError(f"Expected text for {key}")
    preview = data.get("preview", {})
    if not isinstance(preview, dict) or set(preview) - {"enabled"} or type(preview.get("enabled", True)) is not bool:
        raise ValueError(f"Invalid preview configuration: {file}")
    return {"title": data.get("title", folder.name.replace("-", " ").capitalize()),
            "description": data.get("description", ""), "preview": preview.get("enabled", True)}
