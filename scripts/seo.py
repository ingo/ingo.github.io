"""Per-recipe <head> extras: description, Open Graph tags and Recipe structured data."""

import html
import json
import re

import yaml

SITE_URL = "https://muschenetz.com"
SITE_NAME = "Table M"


def plain(text):
    text = re.sub(r"<[^>]+>", "", str(text))
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def duration(text):
    """ISO 8601 duration for simple values like '1 hour 30 minutes'; None when it is not a plain figure."""
    text = str(text or "").lower()
    if any(word in text for word in ("plus", "overnight", "day", "varies", "tbd", "-", "to ")):
        return None
    hours = re.search(r"(\d+)\s*(?:hours?|hrs?)", text)
    minutes = re.search(r"(\d+)\s*(?:minutes?|mins?)", text)
    if not (hours or minutes):
        return None
    return "PT" + (f"{hours[1]}H" if hours else "") + (f"{minutes[1]}M" if minutes else "")


def items(groups):
    return [plain(item) for group in groups or [] for item in group.get("list", [])]


def recipe_head(fields_path, stem, source):
    data = yaml.safe_load(open(fields_path, encoding="utf-8")) or {}
    # The extracted fields hold defaults (size/time "TBD"); the recipe's own front matter wins.
    front = re.match(r"---\n(.*?)\n---", open(source, encoding="utf-8").read(), re.DOTALL)
    data.update(yaml.safe_load(front[1]) or {})
    title = plain(data.get("title", stem))
    summary = plain(data.get("description") or data.get("backstory") or "")
    url = f"{SITE_URL}/{stem}.html"
    image = f"{SITE_URL}/{data['image_validated']}" if data.get("image_validated") else None

    recipe = {"@context": "https://schema.org", "@type": "Recipe", "name": title, "url": url}
    if summary:
        recipe["description"] = summary
    if image:
        recipe["image"] = [image]
    if data.get("author"):
        recipe["author"] = {"@type": "Person", "name": plain(data["author"])}
    if data.get("category"):
        recipe["recipeCategory"] = plain(data["category"])
    if data.get("size") and plain(data["size"]).upper() != "TBD":
        recipe["recipeYield"] = plain(data["size"])
    total = duration(data.get("time"))
    if total:
        recipe["totalTime"] = total
    if data.get("updated"):
        recipe["dateModified"] = str(data["updated"])
    ingredients = items(data.get("ingredients"))
    if ingredients:
        recipe["recipeIngredient"] = ingredients
    steps = items(data.get("directions"))
    if steps:
        recipe["recipeInstructions"] = [{"@type": "HowToStep", "text": step} for step in steps]

    meta = [("og:type", "article"), ("og:site_name", SITE_NAME), ("og:title", title), ("og:url", url)]
    if summary:
        meta.append(("og:description", summary))
    if image:
        meta.append(("og:image", image))

    lines = [f'<link rel="canonical" href="{html.escape(url)}">']
    if summary:
        lines.append(f'<meta name="description" content="{html.escape(summary)}">')
    lines += [f'<meta property="{k}" content="{html.escape(v)}">' for k, v in meta]
    lines.append('<meta name="twitter:card" content="summary_large_image">')
    # "</" inside a script block would end it early.
    payload = json.dumps(recipe, ensure_ascii=False).replace("</", "<\\/")
    lines.append(f'<script type="application/ld+json">{payload}</script>')
    return "\n".join(lines) + "\n"
