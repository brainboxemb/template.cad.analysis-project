"""Thin consumer adapter. CAD-CI owns ordering, signatures, cache and outputs."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from settings import settings

item = Path(os.environ["CAD_CI_ITEM_PATH"]).resolve()
out = Path(os.environ["CAD_CI_OUTPUT"]).resolve()
dependency = json.loads(os.environ["CAD_CI_DEPENDENCIES_JSON"])["analyzer-package"]
wheel, = (Path(dependency["output_root"]) / "dist").glob("cad_analyzer-*.whl")
image = os.environ["SOLIDCRAFT_IMAGE"]


def native(code, mounts):
    args = ["docker", "run", "--rm", "--user", f"{os.getuid()}:{os.getgid()}",
            "-e", "HOME=/tmp", "-e", "PYTHONDONTWRITEBYTECODE=1", "-v", f"{wheel.parent}:/wheel:ro"]
    for source, target, mode in mounts:
        args += ["-v", f"{source}:{target}:{mode}"]
    bootstrap = (
        "import pathlib,subprocess,sys;"
        "subprocess.run([sys.executable,'-m','pip','install','--no-index','--no-deps','--target','/tmp/analyzer',str(next(pathlib.Path('/wheel').glob('*.whl')))],check=True);"
        "sys.path.insert(0,'/tmp/analyzer');"
    )
    subprocess.run([*args, image, "python", "-c", bootstrap + code], check=True)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


stage = sys.argv[1]
if stage == "capture":
    source = item / "model.sc"
    if not source.is_file() or source.is_symlink():
        raise ValueError("Expected regular item-local model.sc")
    folder = out / "source"
    folder.mkdir()
    native_file = folder / "model.sc"
    shutil.copyfile(source, native_file)
    before = digest(source)
    if digest(native_file) != before:
        raise RuntimeError("Source changed during copy")
    native("from cad_analyzer.adapters.solidcraft import capture;from pathlib import Path;capture(Path('/input/model.sc'),Path('/output/capture'))",
           [(folder, "/input", "ro"), (out, "/output", "rw")])
    if digest(source) != before or digest(native_file) != before:
        raise RuntimeError("Source changed during capture")
    print("NATIVE_CAPTURE", item.name, flush=True)
elif stage == "preview":
    target = out / "preview"
    target.mkdir()
    if settings(item)["preview"]:
        native("from cad_analyzer.project import preview;from pathlib import Path;preview(Path('/input/model.sc'),Path('/preview/model.png'),'solidcraft-cli')",
               [(out / "source", "/input", "ro"), (target, "/preview", "rw")])
        print("NATIVE_PREVIEW", item.name, flush=True)
    else:
        (target / "disabled.json").write_text('{"enabled":false}\n')
elif stage == "report":
    with tempfile.TemporaryDirectory() as temp:
        subprocess.run([sys.executable, "-m", "pip", "install", "--no-index", "--no-deps", "--target", temp, str(wheel)], check=True)
        env = dict(os.environ, PYTHONPATH=temp, PYTHONDONTWRITEBYTECODE="1")
        subprocess.run([sys.executable, "-m", "cad_analyzer.cli", "report", str(out / "capture"), "--out", str(out / "report")], env=env, check=True)
    snap = json.loads((out / "report/snapshot.json").read_text())
    assert snap["source"]["sha256"] == digest(out / "source/model.sc")
    print("OFFLINE_REPORT", item.name, len(snap["features"]), "features", flush=True)
else:
    raise ValueError(stage)
