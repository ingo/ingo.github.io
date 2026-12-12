// Decorate the existing recipe text. Keep amounts, optional notes and serving
// suggestions neutral, and only identify prep that the ingredient line names.
(function () {
  const toggle = document.querySelector('.prep-toggle');
  const rows = document.querySelectorAll('.ingredient > span');
  if (!toggle || !rows.length) return;

  // "Minced garlic" and "garlic, minced" both occur. Some words only signal
  // prep after a comma: ground beef and toasted sesame oil are shopping items.
  const action = '(?:(?:very|finely|roughly|coarsely|freshly|thinly|thickly|lightly|loosely|well|partially)\\s+)*' +
    '(?:chopped|minced|grated|sliced|diced|shredded|peeled|trimmed|julienned|halved|quartered|' +
    'seeded|crushed|smashed|cubed|melted|softened|beaten|torn|zested|juiced|rinsed|drained|' +
    'chilled|thawed|crumbled|sifted|pitted|cored|deveined|washed|cut|divided|squeezed|deseeded|hulled|stemmed)';
  const prefix = new RegExp('^' + action + '(?:\\s+(?:(?:and|or)\\s+)?' + action + ')*\\s+(?=\\w)', 'i');
  const suffix = new RegExp('(?:[,;(]|\\s[-–—])\\s*(?=' + action + '\\b|' +
    '(?:ground|toasted|roasted|separated|scrubbed|soaked|cleaned|split|warmed|cooled|blanched|' +
    'shelled|shucked|broken|ribs? removed|core removed|seeds? removed|ends trimmed|' +
    'white and (?:light|pale) green parts|(?:at )?room temperature)\\b)', 'i');
  const unpunctuated = new RegExp('\\s+(?=(?:ends trimmed|' + action + ')(?:$|,|\\s+(?:and|into|in|lengthwise|to)\\b))', 'i');
  const note = /[,;]?\s+(?:to taste|to cover|for (?:garnish|serving|the )|as needed|as desired|if needed|plus more)\b|[,;]\s*(?:optional|such as|preferably|more |about |see )/i;
  const quantity = /[\d¼-¾⅐-⅞]|to taste|as needed|pinch|dash|handful|tablespoons?|tbsp|lots|sufficient|varies|optional|to serve|garnish with|juice|one recipe/i;
  const measure = /^(?:(?:cups?|tbsps?|tbs|tsps?|tablespoons?|teaspoons?|ounces?|oz|lbs?|pounds?|grams?|kg|ml|pinch)\.?\s+)?(?:of\s+)?/i;

  function parts(row) {
    // Pandoc inserts line breaks. Preserve character offsets for the DOM ranges.
    const text = row.textContent.replace(/\s/g, ' ');
    const first = row.firstChild;
    let rest = text;
    if (first?.matches?.('b, strong') && first.nextSibling && quantity.test(text.slice(0, first.textContent.length))) {
      rest = rest.slice(first.textContent.length);
    }
    rest = rest.trimStart().replace(/^\([^)]+\)\s+/, '').replace(measure, '');
    const leading = rest.match(prefix);
    const ranges = [];
    if (leading) {
      const start = text.length - rest.length;
      ranges.push([start, start + leading[0].trimEnd().length, 'prep']);
      rest = rest.slice(leading[0].length);
    }

    const start = text.length - rest.length;
    const trailing = rest.match(suffix) || rest.match(unpunctuated);
    const food = rest.slice(0, trailing?.index).split(note, 1)[0].replace(/\s*\([^()]*\)\s*$/, '').trimEnd();
    if (food) ranges.push([start, start + food.length, 'food']);
    if (trailing) {
      const prepStart = trailing.index + trailing[0].length;
      const prep = rest.slice(prepStart).split(note, 1)[0].split(/[,;]\s+(?:or|plus|for)\b|[()]|\.\s/i, 1)[0].trimEnd();
      ranges.push([start + prepStart, start + prepStart + prep.length, 'prep']);
    }
    return ranges;
  }

  // Split text nodes from right to left so links and emphasis stay intact.
  function mark(row) {
    // A few older recipes store group headings inside the list.
    if (/^For the [\w ]+:?$/i.test(row.textContent.replace(/\s/g, ' '))) {
      row.parentElement.replaceWith(row);
      return;
    }
    const ranges = parts(row).reverse();
    const walker = document.createTreeWalker(row, NodeFilter.SHOW_TEXT);
    let offset = 0;
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    for (const node of nodes) {
      const length = node.length;
      for (const [start, end, type] of ranges) {
        const left = Math.max(0, start - offset);
        const right = Math.min(length, end - offset);
        if (left >= right) continue;
        const range = document.createRange();
        range.setStart(node, left);
        range.setEnd(node, right);
        const span = document.createElement('span');
        span.className = 'ingredient-' + type;
        range.surroundContents(span);
      }
      offset += length;
    }
  }

  // Only ingredients with a highlighted prep instruction need a middle state.
  const buyOnly = ['Not bought. Mark bought', 'Bought. Reset'];
  const buyAndPrep = ['Not bought. Mark bought', 'Bought. Mark prepped', 'Prepped. Reset'];
  let guideOn = false;
  function track(input) {
    const label = input.labels[0];
    const name = label.textContent.replace(/\s+/g, ' ').trim();
    const stages = label.querySelector('.ingredient-prep') ? buyAndPrep : buyOnly;
    const last = stages.length - 1;
    let used = input.checked;
    let stage = 0;

    function render() {
      input.indeterminate = guideOn && stage > 0 && stage < last;
      input.checked = guideOn ? stage === last : used;
      if (guideOn) {
        input.setAttribute('aria-label', name + '. ' + stages[stage]);
      } else {
        input.removeAttribute('aria-label');
      }
    }

    input.addEventListener('change', () => {
      if (guideOn) {
        stage = (stage + 1) % stages.length;
        render();
      } else {
        used = input.checked;
      }
    });
    return render;
  }

  // From "how to read a recipe": words in the ingredient list that change how
  // an ingredient is used, and the "until ..." cues that say when a step is done.
  function wrap(root, pattern, className) {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    for (const node of nodes) {
      const matches = [...node.data.matchAll(pattern)].reverse();
      for (const match of matches) {
        const range = document.createRange();
        range.setStart(node, match.index);
        // Drop a closing parenthesis whose opener sits outside the match.
        let text = match[0].trimEnd();
        if ((text.match(/\)/g) || []).length > (text.match(/\(/g) || []).length) {
          text = text.slice(0, text.lastIndexOf(')')).trimEnd();
        }
        if (!text) continue;
        range.setEnd(node, match.index + text.length);
        const span = document.createElement('span');
        span.className = className;
        range.surroundContents(span);
      }
    }
  }
  // "plus more for garnish" is only an optional extra, so skip it. A decimal
  // point does not end a cue ("about 1.5 inches thick").
  const ingredientWatch = /\b(?:[Dd]ivided|plus(?!\s+(?:more|extra))|[Rr]eserved|[Dd]iscarded|[Rr]oom temperature)\b/g;
  const stepWatch = /\b(?:remaining|the rest|reserved)\b/gi;
  const clause = '(?:[^.;:!?,]|\\.(?=\\d))*';
  const stepCue = new RegExp(
    '\\b(?:until|till)\\b(?!\\s+then\\b)' + clause +
    '|\\bwhen\\b' + clause + '?\\b(?:golden|brown(?:ed)?|bubbl\\w+|tender|fragrant|translucent|thick(?:ened)?|' +
    'soft(?:ened)?|firm|crisp\\w*|foamy|frothy|dark(?:ened)?|opaque|jiggl\\w+)\\b' + clause +
    '|\\b(?:you (?:should|will|\u2019ll|\'ll) see|(?:is|are) done when)\\b' + clause, 'gi');

  rows.forEach(mark);
  rows.forEach(row => wrap(row, ingredientWatch, 'ingredient-watch'));
  document.querySelectorAll('.recipe-card__directions li').forEach(step => {
    wrap(step, stepCue, 'step-cue');
    wrap(step, stepWatch, 'step-watch');
  });
  const renderers = Array.from(document.querySelectorAll('.ingredient input'), track);
  if (!document.querySelector('.ingredient .ingredient-prep')) {
    document.querySelector('.prep-key .ingredient-prep').remove();
    const link = document.createElement('a');
    link.href = '#directions';
    link.textContent = 'See directions';
    document.querySelector('.prep-key').append(link);
  }
  toggle.hidden = false;
  toggle.addEventListener('click', () => {
    guideOn = !guideOn;
    toggle.setAttribute('aria-checked', guideOn);
    document.body.classList.toggle('guide-on', guideOn);
    renderers.forEach(render => render());
  });
})();
