#!/usr/bin/env python3
"""tupah: Finds keys that are set twice in .env files, plus lines that are not KEY=value.

Usage: python3 main.py [--json] [--quiet] [--max N] FILE [FILE ...]
Exit status: 0 nothing found, 1 findings, 2 a file could not be read.
MIT License. See LICENSE.
"""
import argparse
import json
import os
import sys

import re

KEY = re.compile(r"^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=")


def check(text, base="."):
    """Return (line, message) for repeated keys and malformed lines."""
    seen, out = {}, []
    for n, raw in enumerate(text.splitlines(), 1):
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        m = KEY.match(raw)
        if not m:
            out.append((n, "line is not KEY=value"))
            continue
        key = m.group(1)
        if key in seen:
            out.append((n, f"duplicate key {key} (first set on line {seen[key]})"))
        else:
            seen[key] = n
    return out



def main(argv=None):
    ap = argparse.ArgumentParser(prog="tupah", description="Finds keys that are set twice in .env files, plus lines that are not KEY=value.")
    ap.add_argument("files", nargs="+", help="files to check ('-' reads standard input)")
    ap.add_argument("--json", action="store_true", help="print one JSON object per finding")
    ap.add_argument("--quiet", action="store_true", help="print nothing; only set the exit status")
    ap.add_argument("--max", type=int, default=0, metavar="N", help="stop after N findings (0 = no limit)")
    args = ap.parse_args(argv)
    total = 0
    for path in args.files:
        try:
            text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError) as e:
            print(f"tupah: {path}: {e}", file=sys.stderr)
            return 2
        base = "." if path == "-" else os.path.dirname(path) or "."
        for line, message in sorted(check(text, base)):
            total += 1
            if not args.quiet:
                if args.json:
                    print(json.dumps({"file": path, "line": line, "message": message}))
                else:
                    print(f"{path}:{line}: {message}")
            if args.max and total >= args.max:
                return 1
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
