#!/usr/bin/env python3
"""Recalculate saved homework answers and verify local asset checksums."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    answers = json.loads((ROOT / "answers.json").read_text(encoding="utf-8"))["answers"]
    results = json.loads((ROOT / "inference_results.json").read_text(encoding="utf-8"))

    recalculated = {
        "Q3": round(results["local_inference"]["q3_first_normalized_r_raw"], 3),
        "Q4": round(results["local_inference"]["q4_probability_raw"], 3),
        "Q6": round(results["docker"]["q6_probability_raw_as_returned"], 3),
    }
    for question, value in recalculated.items():
        if answers[question]["answer"] != value:
            raise SystemExit(f"{question} mismatch: answers.json={answers[question]['answer']}, recalculated={value}")
        print(f"{question}: saved raw={answers[question]['raw']} → recalculated={value:.3f}")

    local = results["local_inference"]["q4_probability_raw"]
    container = results["docker"]["q6_probability_raw_as_returned"]
    difference = abs(local - container)
    if difference > 0.02:
        raise SystemExit(f"Q4/Q6 differ beyond homework tolerance: {difference}")
    print(f"Q4/Q6 absolute difference: {difference:.12f} (within 0.02)")

    manifest = json.loads((ROOT / "asset_manifest.json").read_text(encoding="utf-8"))
    filenames = {
        "model": "hair_classifier_v1.onnx",
        "external_data": "hair_classifier_v1.onnx.data",
        "sample_image": "sample.jpeg",
    }
    for key, filename in filenames.items():
        expected = manifest[key]["sha256"]
        actual = sha256(ROOT / filename)
        if actual != expected:
            raise SystemExit(f"{filename} checksum mismatch: expected {expected}, got {actual}")
        print(f"SHA-256 verified: {filename} {actual}")


if __name__ == "__main__":
    main()
