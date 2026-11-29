#!/usr/bin/env python3
"""News 28 (2026-11-28) R1 entrypoint.

Copies the pre-rendered entry.png shipped in this repository to the output
directory and validates the result. Standard library only.
"""

import os
import shutil
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576


def main() -> int:
    here = Path(__file__).resolve().parent
    src = here / "entry.png"
    if not src.is_file():
        print(f"error: {src} is missing", file=sys.stderr)
        return 1
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(src, dest)
    data = dest.read_bytes()
    if not data.startswith(PNG_MAGIC):
        print("error: output is not a PNG file", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"error: output is {len(data)} bytes, over the 1 MiB limit",
              file=sys.stderr)
        return 1
    print(f"wrote {dest} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
