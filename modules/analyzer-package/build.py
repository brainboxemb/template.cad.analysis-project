"""Materialize the exact analyzer candidate as a wheel; no source imports."""
import os
from pathlib import Path
import re
import subprocess
import sys
import zipfile
from email.parser import BytesParser
import yaml

root = Path(os.environ["CAD_CI_BUILDER_PATH"])
pin = yaml.safe_load((root / "dependency.yml").read_text())
assert pin["repository"] == "brainboxemb/tool.cad.analyzer"
assert re.fullmatch(r"[a-f0-9]{40}", pin["commit"])
assert pin["subdirectory"] in (".", "cadlib")
out = Path(os.environ["CAD_CI_OUTPUT"]) / "dist"
out.mkdir()
url = f"git+https://github.com/{pin['repository']}.git@{pin['commit']}"
if pin["subdirectory"] != ".":
    url += f"#subdirectory={pin['subdirectory']}"
env = dict(os.environ, SOURCE_DATE_EPOCH="1795900000")
subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-deps", "--wheel-dir", str(out), url], env=env, check=True)
wheel, = out.glob("cad_analyzer-*.whl")
with zipfile.ZipFile(wheel) as archive:
    name, = [n for n in archive.namelist() if n.endswith(".dist-info/METADATA")]
    meta = BytesParser().parsebytes(archive.read(name))
    assert meta["Name"] == "cad-analyzer" and meta["Version"] == pin["version"]
print("ANALYZER_WHEEL", wheel.name, pin["commit"], flush=True)
