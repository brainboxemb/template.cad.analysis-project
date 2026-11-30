"""Build the optional reproduction toolchain from exact external pins."""
from pathlib import Path
import subprocess
import sys

import yaml


def selected(project: Path) -> bool:
    """Return whether any enabled model explicitly requests reproduction."""
    for config in (project / "models").glob("*/analysis.yml"):
        data = yaml.safe_load(config.read_text(encoding="utf-8"))
        if isinstance(data, dict) and data.get("enabled", True) is True:
            if data.get("forge_reproduction", False) is True:
                return True
    return False


def build_wheels(root: Path) -> None:
    """Build optional dependencies only for selected reproduction owners."""
    if not selected(root):
        return
    pins = yaml.safe_load((root / "dependencies.repos").read_text())["repositories"]
    out = root / "build/reproduction-wheels"
    out.mkdir(parents=True, exist_ok=False)
    for name, subdirectory in (("forge", "cadlib"), ("verification", ".")):
        checkout = root / "ext" / name
        actual = subprocess.check_output(
            ["git", "-C", str(checkout), "rev-parse", "HEAD"], text=True
        ).strip()
        if actual != pins[name]["version"]:
            raise ValueError(f"Unexpected optional dependency revision: {name}")
        subprocess.run(
            [sys.executable, "-m", "pip", "wheel", "--no-deps",
             "--wheel-dir", str(out), str(checkout / subdirectory)], check=True
        )
