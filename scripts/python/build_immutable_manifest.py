#!/usr/bin/env python3
"""Write a recursive SHA256 manifest without replacing an existing manifest."""

from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.root.is_dir():
        parser.error(f"missing root: {args.root}")
    if args.output.exists():
        parser.error(f"refusing existing output: {args.output}")
    files = sorted(p for p in args.root.rglob("*") if p.is_file() and p != args.output)
    with args.output.open("x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(["sha256", "bytes", "relative_path"])
        for path in files:
            writer.writerow([digest(path), path.stat().st_size, path.relative_to(args.root).as_posix()])
    print(f"manifested={len(files)} root={args.root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
