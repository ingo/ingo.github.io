"""Fail the build on problems that are easy to introduce in a recipe edit."""

import json
import re
import sys
from pathlib import Path

import yaml

SITE = Path("_site")
problems = []
warnings = []

for recipe in sorted(Path("_recipes").glob("*.md")):
    text = recipe.read_text(encoding="utf-8")
    front = re.match(r"---\n(.*?)\n---", text, re.DOTALL)
    if not front:
        problems.append(f"{recipe.name}: missing front matter")
        continue
    data = yaml.safe_load(front[1]) or {}
    image = data.get("image")
    if image and not (recipe.parent / image).is_file():
        warnings.append(f"warning: {recipe.name}: image {image} not found (placeholder is used)")
    page = SITE / recipe.with_suffix(".html").name
    html = page.read_text(encoding="utf-8") if page.exists() else ""
    if not html:
        problems.append(f"{recipe.name}: no built page")
        continue
    block = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    try:
        json.loads(block[1])
    except (TypeError, ValueError):
        problems.append(f"{recipe.name}: missing or invalid Recipe structured data")
    # A group label glued to its list shows up as a paragraph that ends in a colon and then a literal asterisk.
    if re.search(r"<p>[^<]{0,80}:\s*\*\s", html):
        problems.append(f"{recipe.name}: list glued to its label (needs a blank line)")

for name in ("404.html", "index.html", "index_all.html", "search.json"):
    if not (SITE / name).exists():
        problems.append(f"{name} was not built")

print("\n".join(warnings))
print("\n".join(problems) or "Site checks passed.")
sys.exit(1 if problems else 0)
