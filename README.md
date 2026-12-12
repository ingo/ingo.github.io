# nyum

*A simple, beautiful recipe website generator.*

<img src="_assets/favicon.png" align="right" width="96">

**nyum** takes your favorite recipes (written in simple Markdown) and turns them into a **fast, searchable, responsive website**. It's perfect for keeping your personal recipe collection organized, or for sharing recipes with family and friends.

It's *not* a cooking blog framework – there's no ads, no clutter, and no fuss. Just your recipes, beautifully presented.

Think of it as a **cookbook for nerds**.

## Quick start

1. **[Get started](#getting-started)** – Install the tools you need
2. **[Add a recipe](#adding-a-recipe)** – Create your first recipe file
3. **[Build your site](#building-your-website)** – Generate the website
4. **[Deploy](#deployment)** – Share it with the world

## Screenshots

See it in action! [Check out the live demo on GitHub Pages](https://muschenetz.com/) to explore a full working site.

## Getting started

### What you need

The site uses Python 3, Pandoc, and Node.js with npm for the two calculators. The simplest setup on macOS uses uv to manage Python packages.

```bash
brew install uv pandoc node
```

If you already have a Python environment and prefer pip, install the build packages once with `python3 -m pip install -r requirements-build.txt`. You can then use `python3 build.py` with the same options as `./build.sh`. The optional image and text generation tools use the larger `requirements.txt` file.

### Setup

1. Get the code:
   ```bash
   git clone https://github.com/ingo/ingo.github.io.git
   cd ingo.github.io
   ```

2. Remove demo recipes (optional):
   ```bash
   rm _recipes/*.md
   rm _site/*.html
   ```

3. Edit `config.yaml` to customize your site:
   - Site title, description, and language
   - Enable/disable images on the index page
   - Deployment settings (if deploying to a server)

You're ready to go!

## Adding a recipe

### Create a new recipe file

Create a new `.md` file in the `_recipes/` folder. For example: `my_awesome_pasta.md`. Each recipe has two parts: **metadata** (at the top) and **instructions** (below).

### Metadata (the recipe card)

Start your file with a YAML block that describes your recipe. Only the `title` is required; everything else is optional:

```yaml
---
title: My Awesome Pasta
category: Pasta
description: A simple, delicious pasta that takes 20 minutes.
size: 2 servings
time: 20 minutes
author: Your Name
image: my_awesome_pasta.jpg
favorite: ✓
spicy: ✓
---
```

**Available fields:**

| Field | Purpose | Example |
|-------|---------|---------|
| `title` | Recipe name (required) | `Cheese Pasta` |
| `category` | Group recipes by type | `Pasta`, `Desserts` |
| `description` | Short summary (shown on index) | `A quick weeknight meal` |
| `image` | Photo filename | `pasta.jpg` |
| `size` | Servings or yield | `2 servings`, `12 cupcakes` |
| `time` | Cooking time | `30 minutes` |
| `author` | Creator's name | `Grandma` |
| `source` | Link to original recipe | `https://example.com` |
| `favorite` | Mark as favorite | `✓` |
| `veggie` / `vegan` | Dietary info | `✓` |
| `spicy` / `sweet` / `salty` | Flavor notes | `✓` |
| `original_title` | Name in original language | `日本のパスタ` |
| `nutrition` | Nutrition info | See example below |

**Nutrition example:**
```yaml
nutrition:
  - 300 calories
  - 10g protein
  - 45g carbs
```

### Instructions (the recipe)

After the `---`, write your recipe using Markdown. The key idea is to **list ingredients next to the steps that use them**. Use horizontal rules (`---`) to separate steps:

```markdown
---
title: Simple Pasta
---

* `400g` pasta
* `2 cloves` garlic, minced
* `3 tbsp` olive oil
* Salt and pepper to taste

> Bring a large pot of salted water to boil.

---

* `200g` spinach
* `100g` cream

> While water heats, sauté garlic in olive oil until fragrant.
> Add spinach and cook until wilted.
> Pour in cream and simmer for 2 minutes.

---

> Add pasta to boiling water and cook until al dente.
> Drain and toss with the spinach sauce.
> Season with salt and pepper. Serve immediately!
```

**Formatting tips:**

- **Ingredients**: Use backticks around amounts for proper columns: `` `2 tbsp` ``
- **Instructions**: Precede with `>` (blockquote)
- **Full Markdown**: Use bold, italic, links, lists, emojis – whatever you want!
- **Photos**: Include `![](photo.jpg)` in steps to show cooking progress
- **See an example**: Check out [kkaennipjeon.md](https://github.com/doersino/nyum/blob/main/_recipes/kkaennipjeon.md) in the repo

## Photos (recipe images)

### Adding a photo to your recipe

1. **Take a photo** of your finished dish and save it as a JPG or PNG
2. **Place it in `_recipes/`** alongside your recipe file
3. **Add the filename** to your recipe's metadata:
   ```yaml
   image: my_awesome_pasta.jpg
   ```

That's it! The photo will appear at the top of your recipe page.

### Photo tips for best results

- **Size**: Aim for 800×600 pixels or larger
- **Format**: JPG works great (smaller file size)
- **Aspect ratio**: Landscape photos (wider than tall) work best
- **Lighting**: Good natural light makes a big difference
- **Styling**: A few nice food styling touches go a long way

### Photo attribution

If you used someone else's photo, give them credit:

```yaml
image: photo.jpg
image_attribution: Photo by Jane Smith
image_source: https://example.com/photo
```

The attribution appears in the bottom corner of the photo, and clicking it links to the source.

## Building your website

### Preview while editing

From the repository root, start the preview server once.

```bash
./build.sh --serve
```

Open [the local preview](http://127.0.0.1:8000/), save an edit, then refresh the page. The first visit builds the recipe data, photos and calculators. Later visits reuse that work. Editing a shared template renders just the page you visit. Changes to CSS and JavaScript show up on refresh without rendering any HTML.

Use `--port 4782` to choose a different port. Press Ctrl-C to stop the server. Restart it after editing the Python build scripts.

### Generate the full site

```bash
./build.sh
```

Run this before a manual deployment to bring every page in `_site/` up to date. It reuses unchanged files and removes obsolete generated pages. A fresh checkout builds everything. GitHub Actions runs the full build on pushes to `main`.

```bash
./build.sh --rebuild  # Clear generated files and rebuild from scratch
./build.sh --clean    # Clear _site/ and _temp/ and stop
./build.sh --help
```

### Deployment

After building, your entire website is in the `_site/` folder. You can:

- **Upload to any web host** – Copy `_site/` contents to your server
- **Use rsync** – Automated deployment with `deploy.py`
- **Deploy to GitHub Pages** – Automatically build and deploy on every push

#### Option 1: Manual upload

Upload the contents of `_site/` to your web host using FTP, SFTP, or whatever method your host supports.

#### Option 2: Rsync deployment

For servers you have SSH access to:

1. **Set your deployment target** in `config.yaml`:
   ```yaml
   deploy_target: "username@example.com:/var/www/recipes"
   ```

2. **Deploy with one command:**
   ```bash
   python3 deploy.py
   ```

**Deployment options:**

```bash
# Preview what will be uploaded (dry-run)
python3 deploy.py --dry-run

# Deploy quietly
python3 deploy.py --quiet

# See all options
python3 deploy.py --help
```

⚠️ **Important:** `rsync` deletes old files on the server, so double-check your target path before deploying the first time!

#### Option 3: GitHub Pages (automated)

The repo includes a GitHub Actions workflow that automatically:
- Builds your site on every push to `main`
- Deploys to the `gh-pages` branch
- Makes your site available at `username.github.io/nyum`

This works automatically if you fork the repo. You may need to enable GitHub Pages in your repository settings.


## How the build process works

The Python builder records each generated file’s inputs in `_temp/build-state.json`. It checks source paths, sizes and modification times on the next run. Use `--rebuild` after restoring files with preserved timestamps or changing tool versions.

- A recipe edit updates that page and the search data. The homepage, category and all-recipes pages only need rendering when their card data changes.
- Each photo is resized once, even when several recipes use the same placeholder.
- A calculator rebuilds when its sources change. The brine widget also tracks the calculator’s data files.
- When you add a new recipe field to `recipe_list_item.partial.html`, include it in `CARD_FIELDS` in `build.py`.

Run the build tests with `uv run --with-requirements requirements-build.txt python -m unittest discover -s tests`.

## Tips and gotchas

- **Filenames**: Avoid special characters in recipe filenames
- **No `index.md`**: Don't create a recipe named `index.md` – it will be overwritten
- **Images**: Must be in the same `_recipes/` folder as the recipe file
- **Empty categories**: The script assumes at least one recipe exists
- **YAML special characters**: If using quotes in titles, escape them properly

## License

You may use this repository's contents under the terms of the *MIT License*, see `LICENSE`.

However, the subdirectories `_assets/fonts/` and `_assets/tabler-icons` contain **third-party software with its own licenses**:

* The sans-serif typeface [**Barlow**](https://github.com/jpt/barlow) is licensed under the *SIL Open Font License Version 1.1*, see `_assets/fonts/barlow/OFL.txt`.
* [**Lora**](https://github.com/cyrealtype/Lora-Cyrillic), the serif typeface used in places where Barlow isn't, is also licensed under the *SIL Open Font License Version 1.1*, see `_assets/fonts/lora/OFL.txt`.
* The icons (despite having been modified slightly) are part of [**Tabler Icons**](https://tabler-icons.io), they're licensed under the *MIT License*, see `_assets/tabler-icons/LICENSE.txt`. The placeholder image shown on the index page for recipes that don't have their own image if the `show_images_on_index` option is enabled also makes use of these icons.
