#!/usr/bin/env python3
"""Download and verify the frozen Homework 9 reference assets."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parent
MANIFEST_PATH = ROOT / "asset_manifest.json"
ASSETS = {
    "model": "hair_classifier_v1.onnx",
    "external_data": "hair_classifier_v1.onnx.data",
    "sample_image": "sample.jpeg",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as asset:
        for chunk in iter(lambda: asset.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with urlopen(url, timeout=60) as response, tempfile.NamedTemporaryFile(
        dir=destination.parent, delete=False
    ) as temporary:
        temporary_path = Path(temporary.name)
        try:
            while chunk := response.read(1024 * 1024):
                temporary.write(chunk)
        except BaseException:
            temporary_path.unlink(missing_ok=True)
            raise
    os.replace(temporary_path, destination)


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    for key, filename in ASSETS.items():
        entry = manifest[key]
        destination = ROOT / filename
        if destination.exists() and sha256(destination) == entry["sha256"]:
            print(f"verified existing {filename}: {entry['sha256']}")
            continue
        if destination.exists():
            print(f"checksum mismatch; downloading clean copy of {filename}")
        download(entry["url"], destination)
        actual = sha256(destination)
        if actual != entry["sha256"]:
            destination.unlink(missing_ok=True)
            raise SystemExit(
                f"SHA-256 mismatch for {filename}: expected {entry['sha256']}, got {actual}"
            )
        print(f"downloaded and verified {filename}: {actual}")


if __name__ == "__main__":
    main()
