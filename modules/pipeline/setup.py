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
    # Ordinary analysis needs only the analyzer checkout.
    import yaml
    from reproduction import build_wheels, selected
    pins = yaml.safe_load((root / "dependencies.repos").read_text())
    if not selected(root):
        pins["repositories"] = {"analyzer": pins["repositories"]["analyzer"]}
    subprocess.run(["vcs", "import", "ext"], cwd=root,
                   input=yaml.safe_dump(pins), text=True, check=True)
    run(sys.executable, "modules/analyzer-package/build.py", "--out", "build/wheel")
    wheel, = (root / "build/wheel").glob("*.whl")
    run(sys.executable, "-m", "pip", "install", "--no-deps", str(wheel))
    build_wheels(root)
    for suite in ("modules/analyzer", "modules/pipeline", "modules/pages"):
        run(sys.executable, "-m", "unittest", "discover", "-s", suite, "-p", "test_*.py", "-v")


if __name__ == "__main__":
    main()
