"""Container-side dependency installation and native project build."""
import os
import json
from pathlib import Path
import subprocess
import sys


def main():
    wheel, = Path("/output/wheel").glob("*.whl")
    target = "/tmp/analyzer"
    subprocess.run([sys.executable, "-m", "pip", "install", "--no-index",
                    "--no-deps", "--target", target, str(wheel)], check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "--target",
                    target, "PyYAML==6.0.2"], check=True)
    optional_wheels = sorted(Path("/output/reproduction-wheels").glob("*.whl"))
    if optional_wheels:
        subprocess.run([sys.executable, "-m", "pip", "install", "--target",
                        target, *map(str, optional_wheels)], check=True)
    sys.path.insert(0, target)
    from runtime import load_runtime, verify_engine
    from cad_analyzer.adapters.solidcraft import VERSION, check_version
    config = load_runtime(Path("/project"))
    observed = verify_engine(config, VERSION, check_version)
    print(f"RUNTIME_VERIFIED {config['image']} {observed}", flush=True)
    env = {**os.environ, "PYTHONPATH": target}
    subprocess.run([sys.executable, "/project/modules/analyzer/build.py",
                    "/project", "--out", "/output/site-source",
                    "--source-ref", os.environ["SOURCE_REF"]], env=env, check=True)
    manifest_path = Path("/output/site-source/static/data/project.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["runtime"] = {"solidcraft": {**config, "observed": observed}}
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
