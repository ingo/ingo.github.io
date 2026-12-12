"""Select featured recipes, then fill the homepage with the most recent additions."""

import json
import sys
from pathlib import Path

import yaml


def homepage(index, featured, size):
    recipes = []
    for category in index["categories"]:
        if category["category"] == "Untested":
            continue
        for item in category.get("featured_recipes", []) + category["recipes"]:
            recipes.append(dict(item, basename=Path(item["htmlfile"]).stem))

    chosen = [r for r in recipes if r["basename"] in featured]
    chosen.sort(key=lambda r: featured.index(r["basename"]))
    recent = [r for r in recipes if r["basename"] not in featured]
    recent.sort(key=lambda r: r["updated"], reverse=True)
    return {"categories": [{
        "category": "Recent Additions",
        "featured_recipes": chosen,
        "recipes": recent[:max(0, size - len(chosen))],
    }]}


if __name__ == "__main__":
    source, output, count = sys.argv[1:]
    config = Path("featured.yaml")
    featured = (yaml.safe_load(config.read_text()) or {}) if config.exists() else {}
    result = homepage(json.loads(Path(source).read_text()), featured.get("homepage", []), int(count))
    Path(output).write_text(json.dumps(result, indent=4, ensure_ascii=False), encoding="utf-8")
