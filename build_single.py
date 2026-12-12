#!/usr/bin/env python3
"""Compatibility entry point for previewing a single recipe."""

import argparse
from pathlib import Path

from build import build

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("recipe", help="Recipe filename without the .md extension")
parser.add_argument("-q", "--quiet", action="store_true")
args = parser.parse_args()
if not (Path("_recipes") / f"{args.recipe}.md").is_file():
    parser.error(f"Recipe not found: {args.recipe}")
build(f"{args.recipe}.html", quiet=args.quiet)
