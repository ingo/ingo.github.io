---
name: recipe-publish
description: Prepare a recipe from the recipes app (recipes.muschenetz.com) for publishing on Table M by rewriting its copied steps in the cook's own words, adding the equipment line, divided amounts and cues, then publishing via `tm publish --steps-from`. Use when the user says "publish <recipe>", "rewrite this for the site", or tm publish refuses because the steps are copied. Trigger - /recipe-publish
---

# Rewrite and publish a recipe

Ingredient lists are facts and can be published. Step text written by someone else is copyrighted, so copied steps
must be rewritten before anything goes on Table M. `tm publish` refuses recipes whose steps are marked copied.

Run `tm` from the `table-m-polls` checkout (`node bin/tm.mjs ...`).

## Steps

1. **Fetch** the stored recipe (open `/r/<id>` in the browser, or read it from `node bin/tm.mjs list`; there is no `tm show`): title, ingredients, steps, notes,
   times tried, the cook's own notes from cooking it.
2. **Rewrite the steps** into a file `steps.txt` (one step per line), in a plain, spoken voice:
   - Keep every fact: temperatures, times, quantities, doneness cues, order of operations, safety points.
   - Change the wording and sentence structure completely; do not paraphrase line by line. Combine or split steps where
     it reads better. Never copy a distinctive sentence or an author's turn of phrase.
   - Fold in what the cook learned when cooking it (their notes) as steps or cues.
   - Never invent a temperature, time or amount. List unknowns as questions for the user.
3. **Apply the recipe-review rules** while rewriting: equipment line ("You'll need ..."), divided amounts, a cue
   beside every time, prep moved into the ingredient list, units and size/time filled in.
4. **Show the user the draft** (ingredients as they will appear plus the new steps, a list of anything added or
   questioned) and wait for approval or edits. Do not publish before they approve.
5. **Publish** with the approved file: `node bin/tm.mjs publish <id> --steps-from steps.txt --equipment "..." [--category X] --dry-run`
   first, show what it would do, then run it without `--dry-run`. It opens a PR on the site repo; report the PR link.
6. If the recipe has a photo in the inbox, the primary photo is used automatically.

## Report

The recipe, the PR link, the list of additions beyond the source, and any open questions.
