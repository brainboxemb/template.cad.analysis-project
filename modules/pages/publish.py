"""Render Pages from the accepted build-branch commit, without running CAD."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
from guard import main as guard
from render import render


def main():
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("destination", type=Path)
    a = p.parse_args()
    guard()
    commit = subprocess.check_output(["git", "ls-remote", "origin", "refs/heads/build"], text=True).split()[0]
    repo = os.environ["GITHUB_REPOSITORY"]
    prepared = a.destination.with_name("pages-source")
    subprocess.run([sys.executable, str(Path(__file__).with_name("prepare.py")),
                    str(a.source), "--out", str(prepared),
                    "--repository", repo, "--build-commit", commit], check=True)
    render(prepared, a.destination, repo)


if __name__ == "__main__":
    main()
