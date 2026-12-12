#!/usr/bin/env python3
"""Build Table M incrementally, or render individual pages on local preview requests."""

import argparse
import hashlib
import http.server
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from functools import partial
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml

from scripts.add_metadata import photo_path, resize_photo, write_metadata
from scripts.filter_index import homepage
from scripts.seo import recipe_head

SITE = Path("_site")
TEMP = Path("_temp")
CACHE = TEMP / "build-state.json"
TEMPLATES = Path("_templates")
EMPTY = TEMPLATES / "technical/empty.md"
CONFIG = Path("config.yaml")
FEATURED = Path("featured.yaml")
METADATA = Path("scripts/add_metadata.py")
SEO = Path("scripts/seo.py")
REDIRECTS = Path("redirects.yaml")
WORKERS = min(12, (os.cpu_count() or 4) * 2)
# Keep the large recipe body out of Pandoc's listing pages. Search still gets
# the complete metadata. These are the fields used by recipe_list_item.partial.
CARD_FIELDS = ("title", "category", "description", "updated", "htmlfile",
               "image_validated", "image_validated_webp")


def files(directory):
    return sorted(p for p in directory.rglob("*") if p.is_file() and p.name != ".DS_Store")


def write_if_changed(path, text):
    if not path.exists() or path.read_text(encoding="utf-8") != text:
        # Keep the previous index or cache intact if the build is interrupted.
        temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
        temporary.write_text(text, encoding="utf-8")
        temporary.replace(path)


def slug(category):
    return category.lower().replace(" ", "_").replace("/", "_")


def pandoc(source, target, template, metadata, head=None, **values):
    command = ["pandoc", str(source), "-t", "html", "--template", str(template)]
    if head:
        header = target.with_name(f".{target.name}.{os.getpid()}.head.html")
        header.write_text(head(), encoding="utf-8")
        command.extend(["--include-in-header", str(header)])
    for path in metadata:
        command.extend(["--metadata-file", str(path)])
    for key, value in values.items():
        command.extend(["--metadata", f"{key}={value}"])
    temporary = target.with_name(f".{target.name}.{os.getpid()}.tmp")
    try:
        subprocess.run([*command, "-o", str(temporary)], check=True)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
        if head:
            header.unlink(missing_ok=True)


class Build:
    def __init__(self, page=None):
        self.page = page
        self.previous = json.loads(CACHE.read_text()) if CACHE.exists() else {}
        self.outputs = {}
        self.pages = []
        self.card = TEMPLATES / "recipe_list_item.partial.html"
        self.partials = sorted(p for p in TEMPLATES.glob("*.partial.html") if p != self.card)

    def stale(self, target, sources):
        # Remember each output's own inputs. Previewing one changed template
        # must not mark the other pages that use it as up to date.
        key = str(target)
        signature = hashlib.sha256()
        for source in sources:
            info = source.stat()
            signature.update(f"{source}:{info.st_mtime_ns}:{info.st_size}\n".encode())
        self.outputs[key] = signature.hexdigest()
        return self.previous.get(key) != self.outputs[key] or not target.is_file()

    def copy(self, source, target):
        if self.stale(target, [source]):
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)

    def assets(self):
        for source in files(Path("_assets")):
            self.copy(source, SITE / "assets" / source.relative_to("_assets"))
        for source in Path("_recipes").iterdir():
            if source.is_file() and source.suffix != ".md" and source.name != ".DS_Store":
                self.copy(source, SITE / source.name)

        data = Path("salt-calculator/src/data")
        meat, salt = data / "meatData.json", data / "saltData.json"
        bundle = SITE / "assets/brine-data.js"
        if meat.exists() and self.stale(bundle, [p for p in (meat, salt) if p.exists()]):
            text = f"window.__BRINE_DATA__ = {meat.read_text().strip()};\n"
            if salt.exists():
                text += f"window.__SALT_DATA__ = {salt.read_text().strip()};\n"
            bundle.write_text(text, encoding="utf-8")

        for name in ("salt-calculator", "grill-calculator"):
            app = Path(name)
            if not (app / "package.json").exists():
                continue
            sources = sorted(p for p in app.iterdir() if p.is_file() and not p.name.startswith("."))
            sources += files(app / "src") + files(app / "public")
            dist = app / "dist"
            stamp = TEMP / (name + ".built")
            if self.stale(stamp, sources) or not (dist / "index.html").exists():
                if not (app / "node_modules/.bin/vite").exists():
                    subprocess.run(["npm", "install", "--no-audit", "--no-fund"], cwd=app, check=True)
                subprocess.run(["npm", "run", "build"], cwd=app, check=True)
                stamp.touch()
            for source in files(dist):
                self.copy(source, SITE / name / source.relative_to(dist))

    def metadata(self, recipe):
        fields = TEMP / recipe.with_suffix(".yml").name
        output = TEMP / recipe.with_suffix(".metadata.json").name
        previous = json.loads(output.read_text()) if output.exists() else {}
        # Resolve the fallback again in case the original photo was added or removed.
        photo = photo_path(recipe, previous)
        if not previous or not photo.exists() or self.stale(fields, [recipe, METADATA, photo]):
            data = write_metadata(recipe, fields)
            self.stale(fields, [recipe, METADATA, photo_path(recipe, data)])

        template = TEMPLATES / "technical/metadata.template.json"
        if self.stale(output, [fields, recipe, template]):
            pandoc(recipe, output, template, [fields], htmlfile=recipe.with_suffix(".html").name)
            return json.loads(output.read_text())
        return previous

    def photo(self, source):
        target = SITE / source.with_suffix(".webp").name
        if self.stale(target, [source, METADATA]):
            resize_photo(source, target)

    def html(self, name, template_name, source=EMPTY, data=None, head=None, **values):
        target = SITE / f"{name}.html"
        if self.page is not None and self.page != target.name:
            if str(target) in self.previous:
                self.outputs[str(target)] = self.previous[str(target)]
            return
        template = TEMPLATES / template_name
        metadata = [CONFIG] + ([data] if data else [])
        deps = [source, template, *metadata, *self.partials]
        if head:
            deps.append(SEO)
        if "search" in values:
            deps.append(self.card)
        if self.stale(target, deps):
            self.pages.append(partial(pandoc, source, target, template, metadata, head, **values))

    def listings(self, recipes, categories):
        featured = (yaml.safe_load(FEATURED.read_text()) or {}) if FEATURED.exists() else {}
        index = {"categories": []}
        for category, items in sorted(categories.items()):
            name = slug(category)
            order = featured.get("categories", {}).get(name, [])
            group = {
                "category": category,
                "category_faux_urlencoded": name,
                "featured_recipes": [items[key] for key in order if key in items],
                "recipes": [item for key, item in items.items() if key not in order],
            }
            index["categories"].append(group)
            self.listing(name, "category.template.html", group)

        self.listing("index_all", "index.template.all.html", index)
        self.listing("index", "index.template.html", homepage(index, featured.get("homepage", []), 28))
        self.html("about", "about.template.html", title="dummy")
        self.html("404", "404.template.html", title="dummy")
        self.redirects()
        self.json(SITE / "search.json", recipes)

    def redirects(self):
        """Stub pages for recipes that were renamed or removed, listed in redirects.yaml."""
        for old, new in sorted((yaml.safe_load(REDIRECTS.read_text()) or {}).items()) if REDIRECTS.exists() else []:
            target = SITE / f"{old}.html"
            stub = (f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
                    f'<title>Moved - Table M</title><meta name="robots" content="noindex">'
                    f'<link rel="canonical" href="https://muschenetz.com/{new}.html">'
                    f'<meta http-equiv="refresh" content="0; url={new}.html"></head>'
                    f'<body><p>This recipe moved to <a href="{new}.html">{new}.html</a>.</p></body></html>\n')
            self.outputs[str(target)] = hashlib.sha256(stub.encode()).hexdigest()
            if self.outputs[str(target)] != self.previous.get(str(target)) or not target.exists():
                write_if_changed(target, stub)

    def json(self, target, data):
        text = json.dumps(data, ensure_ascii=False, indent=2)
        self.outputs[str(target)] = hashlib.sha256(text.encode()).hexdigest()
        if self.outputs[str(target)] != self.previous.get(str(target)) or not target.exists():
            write_if_changed(target, text)

    def listing(self, name, template, data):
        metadata = TEMP / (name + ".listing.json")
        self.json(metadata, data)
        self.html(name, template, data=metadata, title="dummy", search="true", updatedtime=date.today())

    def run(self):
        SITE.mkdir(exist_ok=True)
        TEMP.mkdir(exist_ok=True)
        self.assets()
        sources = sorted(Path("_recipes").glob("*.md"))
        config = yaml.safe_load(CONFIG.read_text())
        categories = {}
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            recipes = list(pool.map(self.metadata, sources))
            photos = {Path("_recipes") / r["image_validated"] for r in recipes}
            list(pool.map(self.photo, photos))
            for source, recipe in zip(sources, recipes):
                category = recipe.get("category") or config["strings"]["uncategorized_label"]
                card = {key: recipe[key] for key in CARD_FIELDS if key in recipe}
                categories.setdefault(category, {})[source.stem] = card
                fields = TEMP / source.with_suffix(".yml").name
                self.html(source.stem, "recipe.template.html", source, fields,
                          head=partial(recipe_head, fields, source.stem, source), basename=source.stem, category_faux_urlencoded=slug(category), updatedtime=recipe["updated"])
            self.listings(recipes, categories)
            jobs = [pool.submit(render) for render in self.pages]
            for job in jobs:
                job.result()

        # Only prune files created by this builder, after a successful run.
        for old in self.previous.keys() - self.outputs.keys():
            path = Path(old)
            if ".." not in path.parts and (SITE in path.parents or TEMP in path.parents):
                path.unlink(missing_ok=True)
        write_if_changed(CACHE, json.dumps(self.outputs, sort_keys=True))
        return len(self.pages)


def build(page=None, quiet=False):
    start = time.perf_counter()
    count = Build(page).run()
    if not quiet:
        print(f"Rendered {count} HTML page(s) in {time.perf_counter() - start:.2f}s", flush=True)


def serve(port, quiet):
    # Recheck sources on page reload. CSS/JS, photos and search are plain static requests.
    lock = threading.Lock()

    class Preview(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(SITE), **kwargs)

        def do_GET(self):
            # HTTP timestamps only have second precision. Honor rapid edits too.
            del self.headers["If-Modified-Since"]
            path = unquote(urlsplit(self.path).path)
            if path.endswith(("/", ".html")):
                try:
                    with lock:
                        build(Path(path).name or "index.html", quiet)
                except Exception as error:
                    print(error, file=sys.stderr)
                    self.send_error(500, "Build failed. See the terminal for details.")
                    return
            super().do_GET()

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

    with http.server.ThreadingHTTPServer(("127.0.0.1", port), Preview) as server:
        print(f"Preview at http://127.0.0.1:{server.server_port}/ — refresh after editing. Ctrl-C to stop.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-q", "--quiet", action="store_true")
    parser.add_argument("-c", "--clean", action="store_true", help="Clear _site and _temp and exit")
    parser.add_argument("--rebuild", action="store_true", help="Clear generated files and rebuild from scratch")
    parser.add_argument("-s", "--serve", action="store_true", help="Preview locally and rebuild on refresh")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    if args.clean or args.rebuild:
        for folder in (SITE, TEMP):
            if folder.is_dir():
                shutil.rmtree(folder)
    if args.clean:
        return
    if args.serve:
        serve(args.port, args.quiet)
    else:
        build(quiet=args.quiet)


if __name__ == "__main__":
    main()
