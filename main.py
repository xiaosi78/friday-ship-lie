#!/usr/bin/env python3
"""Write the Friday ship lie to a text file.

The entry for make.fun's "The Friday Ship Lie-Off": a single line of
140 characters or fewer, the most convincing lie a developer tells
themselves right before shipping on a Friday. The script validates the
line against the competition gate (1 to 140 characters, not only
whitespace, no newlines) before writing, then verifies the file
afterwards so the bytes on disk are identical to the line in this
source.
"""

import argparse
import hashlib
import sys
from pathlib import Path

LINE = "Friday 4:47pm: the tests pass, the flag is my rollback plan, and I'm the only one who knows where the flag lives. My train leaves at five."

MAX_CHARS = 140

DEFAULT_OUT = Path("/output/entry.txt")


def validate(line: str) -> None:
    """Check the line against the competition gate before writing."""
    if not 1 <= len(line) <= MAX_CHARS:
        raise SystemExit(
            f"line is {len(line)} characters, gate requires 1 to "
            f"{MAX_CHARS}"
        )
    if line != line.strip():
        raise SystemExit("line has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        raise SystemExit("line must not contain a newline")


def write_entry(out_path: Path) -> tuple[int, str]:
    """Write LINE (no trailing newline) and verify the result."""
    validate(LINE)
    data = LINE.encode("utf-8")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)

    written = out_path.read_bytes()
    if written != data:
        raise SystemExit(
            f"verification failed: {out_path} does not match the lie "
            f"(wrote {len(data)} bytes, found {len(written)} bytes)"
        )
    return len(data), hashlib.sha256(data).hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Write the Friday ship lie to a file."
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_OUT,
        help="destination file (default: /output/entry.txt)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="only verify an existing file against the lie, without writing",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="suppress the success messages; still exit non-zero on any failure",
    )
    args = parser.parse_args(argv)

    if args.check:
        validate(LINE)
        data = LINE.encode("utf-8")
        try:
            existing = args.out.read_bytes()
        except FileNotFoundError:
            print(f"missing: {args.out} does not exist", file=sys.stderr)
            return 1
        if existing != data:
            print(
                f"mismatch: {args.out} is {len(existing)} bytes, "
                f"expected {len(data)} bytes",
                file=sys.stderr,
            )
            return 1
        if not args.quiet:
            print(f"ok: {args.out} matches ({len(data)} bytes, "
                  f"sha256 {hashlib.sha256(data).hexdigest()})")
        return 0

    size, digest = write_entry(args.out)
    if not args.quiet:
        print(f"wrote {size} bytes to {args.out}")
        print(f"sha256: {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
