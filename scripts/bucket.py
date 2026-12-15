#!/usr/bin/env python3
"""Check a Fission release's Scoop manifest and write it into bucket/.

    scripts/bucket.py <tag> <fission-cli.scoop.json> <SHA256SUMS>

Fission's release builds fission-cli.scoop.json (and smoke-installs it); this
bucket only carries it. Before it does, the manifest must name the tag's
version, download that tag's Windows zip, and carry the hash SHA256SUMS lists
for it; the bucket never moves to an older version.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "bucket" / "fission-cli.json"
ZIP = "fission-x86_64-pc-windows-msvc.zip"


def semver(v: str) -> tuple:
    core, _, pre = v.partition("-")
    nums = tuple(int(x) for x in core.split("."))
    return nums + ((1,) if not pre else (0, pre))


def check(tag: str, manifest: dict, sums: str) -> None:
    m = re.fullmatch(r"v(\d+\.\d+\.\d+)", tag)
    if not m:
        raise SystemExit(f"{tag!r} is not a final release tag")
    version = m.group(1)
    if manifest.get("version") != version:
        raise SystemExit(f"manifest version {manifest.get('version')!r} is not {version}")
    arch = manifest["architecture"]["64bit"]
    url = f"https://github.com/fission-systems/Fission/releases/download/{tag}/{ZIP}"
    if arch.get("url") != url:
        raise SystemExit(f"manifest url {arch.get('url')!r} is not {url}")
    listed = {name.lstrip("*"): digest for digest, name in
              (line.split(None, 1) for line in sums.splitlines() if line.strip())}
    want = listed.get(ZIP)
    if not want:
        raise SystemExit(f"SHA256SUMS does not list {ZIP}")
    if arch.get("hash", "").lower() != want.lower():
        raise SystemExit(f"manifest hash {arch.get('hash')!r} is not SHA256SUMS's {want}")
    if manifest.get("bin") != "bin\\fission_cli.exe":
        raise SystemExit(f"unexpected bin {manifest.get('bin')!r}")
    if TARGET.exists():
        current = json.loads(TARGET.read_text())["version"]
        if semver(version) < semver(current):
            raise SystemExit(f"bucket has {current}; refusing to move back to {version}")


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print(__doc__, file=sys.stderr)
        return 2
    tag, manifest_path, sums_path = argv[1:]
    manifest = json.loads(Path(manifest_path).read_text())
    check(tag, manifest, Path(sums_path).read_text())
    TARGET.parent.mkdir(exist_ok=True)
    TARGET.write_text(json.dumps(manifest, indent=4) + "\n")
    print(f"bucket/fission-cli.json: {manifest['version']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
