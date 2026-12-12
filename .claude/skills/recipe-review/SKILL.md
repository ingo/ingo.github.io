---
name: recipe-review
description: Review and fix recipes in this site's _recipes/ folder so a cook can follow them without surprises. Checks the headnote, ingredient list (shopping + prep), and steps against a "how to read a recipe" rubric (commas, "divided", temperatures, equipment, visual cues, doneness). Use when asked to review, audit, lint, improve or fix a recipe, or to find weak recipes across the collection. Trigger - /recipe-review [recipe-name | --audit]
---

# Recipe review

Based on America's Test Kitchen guidance on reading recipes. A good recipe is
three things: a **headnote** that sets expectations, an **ingredient list** that
is both a shopping list and a prep list, and **steps** that give order, equipment
and cues. Review each recipe against all three, then fix what is fixable.

## Modes

- **Single recipe** (`/recipe-review aebleskivers`): read `_recipes/<name>.md`, report, then fix.
- **Audit** (`/recipe-review --audit`): scan every `_recipes/*.md` with the cheap
  heuristics below (grep/script, do not read 1,000 files by eye), rank recipes by
  number of problems, show the worst 20, and ask which to fix. Never mass-edit.

## Rubric

### 1. Headnote (the text before `### Ingredients`, plus `description`, `time`, `size`)
- States the **vibe and effort**: weeknight, party dessert, weekend project, make-ahead.
- Gives **origin** or why it is worth making, in a sentence or two.
- Mentions **serving suggestions** and **special equipment** when they matter.
- `time` and `size` are present and plausible. Unattended time (rest, chill, rise)
  should be visible, not hidden inside the steps.

### 2. Ingredients (shopping list AND prep list)
- **Comma placement carries meaning.** "1 tsp peppercorns, ground" means measure,
  then grind. "1 tsp ground peppercorns" means grind, then measure. Check every
  line says what the author meant, and do not rewrite one into the other.
- **Prep belongs in the list** (chopped, minced, seeded, melted, room temperature,
  drained, "white parts only"). Prep buried in step 1 that could be a comma in the
  list is a finding. Sizes of cuts ("1/2-inch cubes") belong here too.
- **"Divided"** must be followed by the amounts for each use, e.g.
  "3 tbsp soy sauce, divided (1 tbsp for marinade, 2 tbsp for sauce)". If the
  steps later say "remaining" or use the same ingredient twice, the list must say it is divided.
- **Temperature and state words** are present where they matter: room temperature
  butter and eggs, chilled dough, thawed, cold water.
- **Plus / reserved / drained / discarded** keywords are accurate and match the steps.
- **Ambiguous units**: garlic cloves, onions, bunches, "a can". If the amount
  changes the flavor, prefer a volume or weight ("1 tbsp minced garlic"). If it
  does not matter, a count is fine ("3 garlic cloves, minced"). Flag unsized
  "1 onion" or "1 can" when it matters.
- **Every ingredient is used** in the steps, and every ingredient used in the
  steps is listed.
- Existing format: amounts go in backticks (`` `2 tbsp` ``); see README.md "Adding a recipe".
  The site's prep guide (`_assets/ingredient-guide.js`) reads commas and prep words,
  so consistent comma-prep phrasing also improves what readers see on the page.

### 3. Steps
- **Order is correct** and a cook could do it top to bottom without re-reading.
- **Equipment is findable up front**: pan size, lid, plate for toasted nuts, ice
  bath, thermometer, rimmed sheet. Add it as its own paragraph after the headnote,
  starting exactly "You'll need ..." (the site renders that paragraph as an equipment callout).
- **Busy moments** (stir-fries, anything with 3+ additions in a few minutes) say to
  have ingredients lined up in order before heat goes on.
- **"Remaining" / "the rest" / "reserved"** in a step must trace back to an earlier
  division or reservation.
- **Visual cues beat times.** Every cooking step should give a cue to look, smell,
  listen or taste for ("until just beginning to darken", "thick and glossy, clinging to
  the chicken") **and** a time range as a guide. Time alone ("cook 3 minutes") is a
  finding. Heat level should be named (medium-low, not "low-ish").
- **Doneness**: where it matters, give a temperature (oven temp plus internal temp
  for roasts, burgers, bread, custards). Where a thermometer will mislead (tough
  cuts like brisket) or is unnecessary (thin cutlets), give a tactile cue ("fork-tender") instead.
- **Oven/pan temps and positions** are stated, including preheating.
- **Make-ahead / storage / substitutions** live in Notes, not lost in the headnote.

## Audit heuristics (use grep or a short script)

Flag a recipe when any hold:
- No `description`, `time`, or `size` in front matter.
- Steps contain `minutes` but none of: `until`, `golden`, `darken`, `tender`,
  `fragrant`, `thick`, `bubbl`, `set`, `soft`, `translucent`.
- The word `divided` appears in ingredients with no parenthetical split.
- `remaining`, `the rest` or `reserved` in steps but no `divided`/`reserved` in ingredients.
- Ingredient lines with prep words only in steps (e.g. step 1 says "mince the garlic").
- Oven used (`bake`, `roast`, `°`) but no temperature, or no preheating mention.
- Meat/bread/custard recipes with no internal-temperature or doneness cue.
- Ingredients with a bare count and no size cue: `1 onion`, `1 can`, `1 bunch`.

## What the site already does with a good recipe

The recipe page's "Show cooking guide" switch underlines `divided`, `plus <amount>`,
`reserved`, `discarded`, `room temperature` in ingredients, and `remaining`/`the rest`/
`reserved` in steps, and highlights cues that start with `until`, `till`, `when ... golden/tender/...`
or `you should see ...`. Writing cues in those forms makes them show up for readers.
Across the collection about 1 in 12 recipes gives a time with no `until` cue at all.

## Fixing: rules

1. **Never invent facts.** Do not make up temperatures, times, quantities, or cues
   the author did not give. If a fix needs information you do not have (what "done"
   looks like, how many cloves equals the tablespoon), list it as a **question for
   the user** instead of guessing. Cues that are standard cooking knowledge and
   obviously implied by the recipe (garlic is "fragrant", onions "soft and translucent") may be added, and
   must be listed in your summary so they can be reverted.
2. **Preserve voice and structure.** Keep the file's existing format (flat
   Ingredients/Directions headings, or ingredient-next-to-step with `---` and `>`). Make
   minimal edits; no wholesale rewrites. Keep front matter keys and the image filename.
3. **Show before writing.** For a single recipe, present findings and the proposed
   diff, then apply on approval. Group findings by Headnote / Ingredients / Steps and mark
   each **fix** (safe edit) or **question** (needs the user).
4. **Verify the page builds** after edits: `python3 build_single.py <recipe-name>`
   (or `./build.sh --serve` and open the page). Do not run the full build for a one-recipe fix.
5. Do not commit unless asked.

## Output format

```
## <Recipe title>  (score: N issues)

Headnote:     ✓ / findings
Ingredients:  ✓ / findings
Steps:        ✓ / findings

Fixes I'll make:    1. ...
Questions for you:  1. ...
```
