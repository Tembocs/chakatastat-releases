#!/usr/bin/env python3
"""Publish a ChakataStat Windows release to GitHub via the GitHub CLI.

Run from a clone of the ``chakatastat-releases`` repository (or pass --repo):

    python publish_release.py chakatastat-0.5.0-windows-x64.zip
    python publish_release.py dist/chakatastat-0.5.0-windows-x64.zip --notes-file NOTES.md
    python publish_release.py chakatastat-1.0.0-windows-x64.zip --stable

What it does, in order:
  1. checks `gh` is installed and authenticated;
  2. derives the version from the zip file name (chakatastat-<version>-windows-x64.zip);
  3. computes the zip's SHA-256 and writes/updates SHA256SUMS.txt next to it;
  4. creates the GitHub Release (tag v<version>, marked Pre-release unless
     --stable) and uploads the zip + SHA256SUMS.txt.

The release tag is created on GitHub by `gh release create`; no local git
commit or push is required.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_REPO = "Tembocs/chakatastat-releases"
ZIP_NAME_RE = re.compile(r"^chakatastat-(\d+\.\d+\.\d+)-windows-x64\.zip$")


def die(message: str) -> "NoReturn":  # noqa: F821 - py3.9 compat
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def run(args: list[str], **kwargs) -> subprocess.CompletedProcess:
    print(f"$ {' '.join(args)}")
    return subprocess.run(args, **kwargs)


def check_gh() -> None:
    """Fail fast if gh is missing or unauthenticated."""
    try:
        status = subprocess.run(
            ["gh", "auth", "status"], capture_output=True, text=True
        )
    except FileNotFoundError:
        die("GitHub CLI (gh) not found on PATH. Install it from https://cli.github.com/")
    if status.returncode != 0:
        die(
            "gh is not authenticated. Run: gh auth refresh -h github.com\n"
            + (status.stderr or status.stdout).strip()
        )


def derive_version(zip_path: Path) -> str:
    match = ZIP_NAME_RE.match(zip_path.name)
    if not match:
        die(
            f"zip name {zip_path.name!r} does not match "
            "chakatastat-<major>.<minor>.<patch>-windows-x64.zip"
        )
    return match.group(1)


def write_checksums(zip_path: Path) -> Path:
    """Write SHA256SUMS.txt beside the zip (sha256sum-compatible format)."""
    digest = hashlib.sha256()
    with zip_path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    sums_path = zip_path.parent / "SHA256SUMS.txt"
    line = f"{digest.hexdigest()}  {zip_path.name}\n"
    sums_path.write_text(line, encoding="ascii", newline="\n")
    print(f"wrote {sums_path}:\n  {line.strip()}")
    return sums_path


def release_exists(repo: str, tag: str) -> bool:
    result = subprocess.run(
        ["gh", "release", "view", tag, "--repo", repo],
        capture_output=True,
        text=True,
    )
    return result.returncode == 0


def default_notes(version: str) -> str:
    return (
        f"ChakataStat {version} for Windows (x64).\n\n"
        "Early-access build - see the README for install steps, the\n"
        "SmartScreen notice, and how to verify the download against\n"
        "SHA256SUMS.txt.\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Publish a ChakataStat Windows zip as a GitHub Release."
    )
    parser.add_argument("zip", type=Path, help="path to chakatastat-<version>-windows-x64.zip")
    parser.add_argument(
        "--repo",
        default=DEFAULT_REPO,
        help=f"target GitHub repository (default: {DEFAULT_REPO})",
    )
    parser.add_argument("--notes-file", type=Path, help="Markdown file with release notes")
    parser.add_argument("--notes", help="release notes as an inline string")
    parser.add_argument(
        "--stable",
        action="store_true",
        help="publish as a normal release instead of a pre-release",
    )
    parser.add_argument(
        "--clobber",
        action="store_true",
        help="if the release already exists, replace its assets instead of failing",
    )
    args = parser.parse_args()

    zip_path = args.zip.resolve()
    if not zip_path.is_file():
        die(f"zip not found: {zip_path}")
    if args.notes and args.notes_file:
        die("pass --notes or --notes-file, not both")
    if args.notes_file and not args.notes_file.is_file():
        die(f"notes file not found: {args.notes_file}")

    check_gh()
    version = derive_version(zip_path)
    tag = f"v{version}"
    sums_path = write_checksums(zip_path)
    assets = [str(zip_path), str(sums_path)]

    if release_exists(args.repo, tag):
        if not args.clobber:
            die(
                f"release {tag} already exists on {args.repo}. "
                "Bump the version, or pass --clobber to replace its assets."
            )
        result = run(
            ["gh", "release", "upload", tag, *assets, "--repo", args.repo, "--clobber"]
        )
        if result.returncode != 0:
            die("asset upload failed")
        print(f"replaced assets on existing release {tag}")
    else:
        cmd = [
            "gh", "release", "create", tag, *assets,
            "--repo", args.repo,
            "--title", f"ChakataStat {version} (Windows)",
        ]
        if not args.stable:
            cmd.append("--prerelease")
        if args.notes_file:
            cmd += ["--notes-file", str(args.notes_file)]
        else:
            cmd += ["--notes", args.notes or default_notes(version)]
        result = run(cmd)
        if result.returncode != 0:
            die("gh release create failed")

    view = subprocess.run(
        ["gh", "release", "view", tag, "--repo", args.repo, "--json", "url",
         "--jq", ".url"],
        capture_output=True,
        text=True,
    )
    url = view.stdout.strip() or f"https://github.com/{args.repo}/releases/tag/{tag}"
    print(f"\ndone: {url}")


if __name__ == "__main__":
    main()
