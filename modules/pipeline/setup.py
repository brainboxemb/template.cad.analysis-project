"""Import the exact external checkout, build/install its wheel and run local tests."""
from pathlib import Path
import subprocess
import sys


def main():
    root = Path(__file__).resolve().parents[2]
    def run(*args):
        subprocess.run(args, cwd=root, check=True)
    run(sys.executable, "-m", "pip", "install", "PyYAML==6.0.2", "vcs2l==1.1.7")
    (root / "ext").mkdir(exist_ok=True)
    run("vcs", "import", "--input", "dependencies.repos", "ext")
    run(sys.executable, "modules/analyzer-package/build.py", "--out", "build/wheel")
    wheel, = (root / "build/wheel").glob("*.whl")
    run(sys.executable, "-m", "pip", "install", "--no-deps", str(wheel))
    for suite in ("modules/analyzer", "modules/pipeline"):
        run(sys.executable, "-m", "unittest", "discover", "-s", suite, "-p", "test_*.py", "-v")


if __name__ == "__main__":
    main()
