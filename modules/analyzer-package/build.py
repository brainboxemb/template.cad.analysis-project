"""Build the pinned public analyzer dependency, not a local source import."""
import argparse
from email.parser import BytesParser
from pathlib import Path
import re
import subprocess
import sys
import zipfile
import yaml

p = argparse.ArgumentParser()
p.add_argument("--out", type=Path, required=True)
a = p.parse_args()
pin = yaml.safe_load(Path(__file__).with_name("dependency.yml").read_text())
if pin["repository"] != "brainboxemb/tool.cad.analyzer" or not re.fullmatch(r"[a-f0-9]{40}", pin["commit"]) or pin["subdirectory"] not in (".", "cadlib"):
    raise ValueError("Invalid analyzer pin")
a.out.mkdir(parents=True, exist_ok=False)
url = f"git+https://github.com/{pin['repository']}.git@{pin['commit']}"
if pin["subdirectory"] != ".":
    url += f"#subdirectory={pin['subdirectory']}"
subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-deps", "--wheel-dir", str(a.out), url], check=True)
wheel, = a.out.glob("cad_analyzer-*.whl")
with zipfile.ZipFile(wheel) as archive:
    name, = [n for n in archive.namelist() if n.endswith(".dist-info/METADATA")]
    meta = BytesParser().parsebytes(archive.read(name))
    if meta["Name"] != "cad-analyzer" or meta["Version"] != pin["version"]:
        raise ValueError("Analyzer wheel metadata mismatch")
print("ANALYZER_WHEEL", wheel.name, pin["commit"], flush=True)
