"""Extract recipe fields and resize photos. The site builder caches them separately."""

import re
import subprocess
import sys
import os
from datetime import datetime, timezone
from pathlib import Path

import html2text
import markdown
import yaml
from bs4 import BeautifulSoup
from PIL import Image


def updated_date(source):
    if os.environ.get("GITHUB_ACTIONS") == "true":
        # Empty for a file git doesn't know (the tests build sample recipes in a temporary folder): use the file's own date.
        committed = subprocess.run(
            ["git", "log", "-1", "--date=short", "--pretty=format:%cd", str(source)],
            capture_output=True,
            text=True,
        ).stdout.strip()
        if committed:
            return committed
    return datetime.fromtimestamp(source.stat().st_mtime, timezone.utc).date().isoformat()


def photo_path(source, data):
    image = data.get("image")
    if image and (source.parent / image).is_file():
        return source.parent / image
    category = data.get("category")
    return source.parent / (f"placeholder_{category.lower()}.jpg" if category else "placeholder.jpg")


def resize_photo(source, output):
    with Image.open(source) as image:
        image.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
        image.save(output, "webp")


def extract(source):
    text = source.read_text(encoding="utf-8")
    front = re.match(r"---\n(.*?)\n---", text, re.DOTALL)
    if not front:
        raise ValueError(f"Missing YAML front matter in {source}")
    data = yaml.safe_load(front[1])
    data["updated"] = updated_date(source)
    photo = photo_path(source, data)
    data["image_validated"] = photo.name
    data["image_validated_webp"] = photo.with_suffix(".webp").name
    with Image.open(photo) as image:
        if image.width > image.height:
            data["landscape"] = "true"

    # Pandoc gives explicit Markdown front matter precedence over these defaults.
    if not data.get("difficulty"):
        data.update(difficulty="medium", size="TBD", time="TBD")

    soup = BeautifulSoup(markdown.markdown(text[front.end():]), "html.parser")
    # The headnote is every paragraph before the first section heading. A line
    # that starts "You'll need" lists equipment and gets its own callout.
    first_section = soup.find("h3")
    headnote = [
        p for p in soup.find_all("p")
        if first_section is None or p in first_section.find_all_previous("p")
    ]
    for paragraph in headnote:
        key = "equipment" if re.match(r"You(?:'|\u2019)ll need\b", paragraph.get_text().strip()) else "backstory"
        converted = html2text.HTML2Text().handle(paragraph.prettify()).strip()
        data[key] = f"{data[key]}\n\n{converted}" if data.get(key) else converted

    for header in soup.find_all("h3"):
        groups = []
        for node in header.find_next_siblings():
            if node.name == "h3":
                break
            group = {"title": "", "list": []}
            if node.name in ("ul", "ol"):
                group["list"] = [
                    re.sub(r"<code>(.*?)</code>", r"<b>\1</b>", li.decode_contents())
                    for li in node.find_all("li")
                ]
            elif node.name in ("p", "h4"):
                group["title"] = node.text
            groups.append(group)
        if groups:
            data[header.text.lower()] = groups
    return data


def write_metadata(source, output):
    data = extract(source)
    output.write_text(yaml.dump(data), encoding="utf-8")
    return data


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python scripts/add_metadata.py RECIPE OUTPUT_DIRECTORY")
    recipe, directory = map(Path, sys.argv[1:])
    metadata = write_metadata(recipe, directory / recipe.with_suffix(".yml").name)
    resize_photo(photo_path(recipe, metadata), directory / metadata["image_validated_webp"])
