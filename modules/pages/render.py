"""Offline Hugo rendering, with optional native evidence validation."""
import argparse
import os
from pathlib import Path
import subprocess


def render(source, destination, repository):
    owner, name = repository.split("/")
    subprocess.run(["hugo", "--source", str(source.resolve()), "--destination",
                    str(destination.resolve()), "--baseURL",
                    f"https://{owner}.github.io/{name}/"], check=True)
    if not (destination / "index.html").is_file():
        raise ValueError("Missing rendered site")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("destination", type=Path)
    p.add_argument("--repository", default=os.environ.get("GITHUB_REPOSITORY"))
    p.add_argument("--verify", action="store_true")
    a = p.parse_args()
    if not a.repository:
        p.error("--repository required outside GitHub Actions")
    render(a.source, a.destination, a.repository)
    if a.verify:
        from verify import verify
        verify(a.destination, Path(__file__).resolve().parents[2])


if __name__ == "__main__":
    main()
