"""Renderable Markdown source with links to immutable durable data (no CAD)."""
import argparse
from pathlib import Path
import re
import shutil

p = argparse.ArgumentParser()
p.add_argument("source", type=Path)
p.add_argument("--out", type=Path, required=True)
p.add_argument("--repository", required=True)
p.add_argument("--build-commit", required=True)
a = p.parse_args()
if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", a.repository) or not re.fullmatch(r"[a-f0-9]{40}", a.build_commit):
    raise ValueError("Invalid publication identity")
shutil.copytree(a.source, a.out)
prefix = f"https://raw.githubusercontent.com/{a.repository}/{a.build_commit}/main/"
for file in (a.out / "content").rglob("*.md"):
    text = file.read_text(encoding="utf-8")
    file.write_text(text.replace("](../../../data/", "](" + prefix), encoding="utf-8")
shutil.rmtree(a.out / "static/data")
