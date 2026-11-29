"""Execute the installed analyzer in the pinned native runtime."""
import os
from pathlib import Path
import subprocess

from runtime import load_runtime


def main():
    root = Path(__file__).resolve().parents[2]
    build = root / "build"
    config = load_runtime(root)
    image = config["image"]
    print(f"RUNTIME_IMAGE {image}; expected SolidCraft {config['version']}", flush=True)
    ref = os.environ.get("GITHUB_SHA") or subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    subprocess.run(["docker", "pull", image], check=True)
    args = ["docker", "run", "--rm"]
    if hasattr(os, "getuid"):
        args += ["--user", f"{os.getuid()}:{os.getgid()}"]
    args += ["-e", "HOME=/tmp", "-e", f"SOURCE_REF={ref}",
             "-v", f"{root}:/project:ro", "-v", f"{build}:/output",
             "-w", "/tmp", image, "python", "/project/modules/pipeline/native.py"]
    subprocess.run(args, check=True)


if __name__ == "__main__":
    main()
