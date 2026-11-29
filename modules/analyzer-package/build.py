"""Build the public analyzer wheel from the pinned external checkout."""
import argparse
from email.parser import BytesParser
from pathlib import Path
import re
import subprocess
import sys
import zipfile
import yaml

root = Path(__file__).resolve().parents[2]
p = argparse.ArgumentParser()
p.add_argument("--out", type=Path, required=True)
a = p.parse_args()
pin = yaml.safe_load((root / "dependencies.repos").read_text())["repositories"]["analyzer"]
packaging = yaml.safe_load(Path(__file__).with_name("dependency.yml").read_text())
if pin["type"] != "git" or pin["url"] != "https://github.com/brainboxemb/tool.cad.analyzer.git" or not re.fullmatch(r"[a-f0-9]{40}", pin["version"]) or packaging["subdirectory"] not in (".", "cadlib"):
    raise ValueError("Invalid analyzer pin")
checkout = root / "ext/analyzer"
head = subprocess.check_output(["git", "-C", str(checkout), "rev-parse", "HEAD"], text=True).strip()
if head != pin["version"]:
    raise ValueError(f"External analyzer checkout mismatch: {head}")
if subprocess.check_output(["git", "-C", str(checkout), "status", "--porcelain", "--untracked-files=no"], text=True).strip():
    raise ValueError("External analyzer has tracked local changes")
a.out.mkdir(parents=True, exist_ok=False)
subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-deps", "--wheel-dir", str(a.out), str(checkout / packaging["subdirectory"])], check=True)
wheel, = a.out.glob("cad_analyzer-*.whl")
with zipfile.ZipFile(wheel) as archive:
    name, = [n for n in archive.namelist() if n.endswith(".dist-info/METADATA")]
    meta = BytesParser().parsebytes(archive.read(name))
    if meta["Name"] != "cad-analyzer" or meta["Version"] != packaging["version"]:
        raise ValueError("Analyzer wheel metadata mismatch")
print("ANALYZER_WHEEL", wheel.name, head, flush=True)
