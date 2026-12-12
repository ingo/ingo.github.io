---
name: recipe-shorthand
description: Turn a recipe written in personal shorthand (a title, a terse ingredient list, a line or two of method) into a starter recipe in this site's format, with a better title, a plain-spoken headnote, tidy ingredients and steps, and an explicit list of what still needs the cook's input and a photo. Use when the user pastes quick notes like "Blend that all together. Whip in some oil", or asks to expand, flesh out or starter-ize a recipe. Trigger - /recipe-shorthand
---

# Recipe shorthand to starter recipe

The user keeps recipes as quick notes. This skill makes each one a **starter recipe**: complete enough to cook
from and to refine later, honest about what is missing. It never makes things up.

## Steps

1. **Parse** each pasted recipe: title, ingredient lines, method lines. Keep the user's amounts exactly.
2. **Title**: propose a clearer, plain title (what it is plus the defining ingredients, e.g. "Roasted Yellow Pepper
   Horseradish Whip"). Keep the user's original name in `original_title`.
3. **Headnote** (1 to 3 plain-spoken sentences): what it is, how it tastes and feels, what it is good for. Only describe
   what the ingredients and method make obvious. Do NOT invent a family story, origin, author or occasion. Serving
   suggestions are allowed but must be listed in the summary as additions the user can strike.
4. **Ingredients**: Table M format, amounts in backticks, prep as commas ("1 garlic clove", "3 oz cream cheese,
   softened"). Move prep that is hiding in the method into the list. Fix obvious typos ("creme" -> "cream") and say so.
   Where the notes give no amount ("some oil"), write "Oil, as needed" and ask.
5. **Directions**: one action per numbered step, in order, using only the actions the notes imply. Add equipment as
   its own "You'll need ..." paragraph after the headnote. Add a cue ("until smooth") only when it is plainly implied,
   and list every such addition in the summary.
6. **Front matter**: `title`, `original_title`, `category` (an existing category, e.g. Sauces, Sides, Desserts,
   Beverages, Breads, Entrees), `description` (one line), `starter: true`. Include `size`/`time` only if the notes or
   arithmetic give them; otherwise leave them out and ask. No `author`/`source` unless given. No `image` yet.
   Add `todo:` a YAML list of what is still open ("photo", "yield", "time", "origin story", "oil amount").
7. **Write** the file to `_recipes_untested/<slug>.md` (never `_recipes/`: that folder is the published catalog).
8. **Photo**: starters have no photo. Tell the user to send one through the recipes app photo inbox (or drop
   `<slug>.jpg` next to the file and add `image: <slug>.jpg`). Remove "photo" from `todo` when done.
9. **Report** per recipe: the title chosen, what was added beyond the notes (so it can be reverted), and numbered
   questions for the user (amount, prep, yield, time, where it came from).

## Refining later

When the user answers, update the file, drop the answered items from `todo`, and when `todo` is empty remove
`starter: true`. To publish, move it to `_recipes/` and run `/recipe-review <slug>` first.
