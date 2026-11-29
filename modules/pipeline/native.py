"""Container-side dependency installation and native project build."""
import os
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
    env = {**os.environ, "PYTHONPATH": target}
    subprocess.run([sys.executable, "/project/modules/analyzer/build.py",
                    "/project", "--out", "/output/site-source",
                    "--source-ref", os.environ["SOURCE_REF"]], env=env, check=True)


if __name__ == "__main__":
    main()
