"""Reject a publication from an obsolete main commit."""
import os
import subprocess


def main():
    current = subprocess.check_output(["git", "ls-remote", "origin", "refs/heads/main"], text=True).split()[0]
    if current != os.environ["GITHUB_SHA"]:
        raise RuntimeError(f"Stale publication source: {current}")


if __name__ == "__main__":
    main()
