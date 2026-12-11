#!/usr/bin/env python3
"""Build a deterministic HashBurst Mining Accelerator source archive."""
from pathlib import Path
import gzip
import hashlib
import json
import tarfile
import sys

VERSION = "0.1.4"
ROOT = Path(__file__).resolve().parents[1]
FILES = [
    "accelerator.py",
    "policy.example.json",
    "legacy-policy-v0.1.2.example.json",
    "README.md",
    "CHANGELOG-0.1.3.md",
    "CHANGELOG-0.1.4.md",
    "docs/ARCHITECTURE-BOUNDARY.md",
    "docs/SOURCE-PROVENANCE-0.1.3.md",
    "docs/SOURCE-PROVENANCE-0.1.4.md",
    "telemetry/telemetry-v2.py",
    "telemetry/compare-telemetry-v2.py",
    "tests/test_market_v013.py",
    "tests/test_telemetry_v2.py",
]

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: build-release.py OUTPUT_DIRECTORY")
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    for rel in FILES:
        if not (ROOT / rel).is_file():
            raise SystemExit("missing release source: " + rel)
    manifest = {
        "schema": "hashburst-mining-accelerator-release-manifest-v1",
        "version": VERSION,
        "release_status": "candidate",
        "mode": "shadow",
        "apply_supported": False,
        "files": {rel: sha256(ROOT / rel) for rel in sorted(FILES)},
    }
    manifest_path = out / f"HashBurst-Mining-Accelerator-{VERSION}.manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    archive = out / f"HashBurst-Mining-Accelerator-{VERSION}.tar.gz"
    with archive.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
            with tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as tf:
                for rel in sorted(FILES):
                    src = ROOT / rel
                    info = tf.gettarinfo(str(src), arcname=f"HashBurst-Mining-Accelerator-{VERSION}/{rel}")
                    info.uid = info.gid = 0
                    info.uname = info.gname = ""
                    info.mtime = 0
                    with src.open("rb") as f:
                        tf.addfile(info, f)
    result = {
        "schema": "hashburst-mining-accelerator-package-v1",
        "version": VERSION,
        "archive": archive.name,
        "archive_sha256": sha256(archive),
        "manifest": manifest_path.name,
        "manifest_sha256": sha256(manifest_path),
    }
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))

if __name__ == "__main__":
    main()
