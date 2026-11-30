#!/usr/bin/env python3
"""Update the image tag in a GitOps overlay without requiring yq."""

import argparse
import re
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("tag")
    args = parser.parse_args()
    text = args.file.read_text()
    updated, count = re.subn(r"(?m)^(\s*newTag:\s*).+$", rf"\g<1>{args.tag}", text)
    if count != 1:
        raise SystemExit(f"expected one newTag in {args.file}, found {count}")
    args.file.write_text(updated)


if __name__ == "__main__":
    main()
