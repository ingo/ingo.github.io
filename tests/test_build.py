"""Exercise the actual Pandoc build in a disposable two-recipe site."""

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from build import Build, SITE

ROOT = Path(__file__).resolve().parents[1]


class IncrementalBuild(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(directory.name)
        shutil.copytree(ROOT / "_templates", "_templates")
        shutil.copy(ROOT / "config.yaml", ".")
        Path("scripts").mkdir()
        shutil.copy(ROOT / "scripts/add_metadata.py", "scripts")
        shutil.copy(ROOT / "scripts/seo.py", "scripts")
        Path("_assets").mkdir()
        self.style = Path("_assets/site.css")
        self.style.write_text("body {}")
        Path("_recipes").mkdir()
        self.photo = Path("_recipes/fruit.jpg")
        Image.new("RGB", (10, 8)).save(self.photo)
        self.recipe = Path("_recipes/apple.md")
        self.recipe.write_text("---\ntitle: Apple\ncategory: Fruit\nimage: fruit.jpg\n---\n")
        Path("_recipes/pear.md").write_text(self.recipe.read_text().replace("Apple", "Pear"))
        self.assertEqual(Build().run(), 7)

    def test_asset_and_recipe_edits(self):
        self.assertEqual(Build().run(), 0)
        self.style.write_text("body { color: black }")
        self.assertEqual(Build().run(), 0)
        self.assertEqual(self.style.read_text(), (SITE / "assets/site.css").read_text())
        photo = (SITE / "fruit.webp").stat().st_mtime_ns
        self.recipe.write_text(self.recipe.read_text().replace("Apple", "Green apple"))
        self.assertEqual(Build().run(), 4)  # Recipe, category and both indexes
        self.assertEqual((SITE / "fruit.webp").stat().st_mtime_ns, photo)
        self.assertEqual(json.loads((SITE / "search.json").read_text())[0]["title"], "Green apple")
        Image.new("RGB", (8, 12)).save(self.photo)
        self.assertEqual(Build().run(), 2)
        with Image.open(SITE / "fruit.webp") as image:
            self.assertEqual(image.size, (8, 12))

    def test_preview_keeps_other_pages_pending(self):
        with Path("_templates/header.partial.html").open("a") as header:
            header.write("<!-- preview -->")
        self.assertEqual(Build("apple.html").run(), 1)
        self.assertIn("<!-- preview -->", (SITE / "apple.html").read_text())
        self.assertNotIn("<!-- preview -->", (SITE / "pear.html").read_text())
        self.assertEqual(Build("apple.html").run(), 0)
        self.assertEqual(Build().run(), 6)

    def test_category_move_and_deletion(self):
        self.recipe.write_text(self.recipe.read_text().replace("Fruit", "Snacks"))
        Build().run()
        self.assertTrue((SITE / "snacks.html").exists())
        self.assertNotIn("apple.html", (SITE / "fruit.html").read_text())
        self.recipe.unlink()
        Build().run()
        self.assertFalse((SITE / "apple.html").exists())
        self.assertFalse((SITE / "snacks.html").exists())
        self.assertNotIn("apple.html", (SITE / "search.json").read_text())
        self.assertTrue((SITE / "fruit.webp").exists())

    def test_recipe_head_and_404(self):
        page = (SITE / "apple.html").read_text()
        self.assertIn('<script type="application/ld+json">', page)
        self.assertIn('"@type": "Recipe"', page)
        self.assertIn('rel="canonical" href="https://muschenetz.com/apple.html"', page)
        self.assertIn("Page not found", (SITE / "404.html").read_text())
