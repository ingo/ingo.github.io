// On recipes with a portrait photo, keep a long title from running underneath it:
// if the title overlaps the photo, move its last word onto a new line.
(function () {
  var title = document.querySelector('.entry-image--portrait .entry-title');
  var photo = document.querySelector('.entry-image--portrait .entry-thumbnail');
  if (!title || !photo) return;

  var words = title.textContent.trim().split(' ');
  title.textContent = '';
  var spans = words.map(function (word) {
    var span = document.createElement('span');
    span.textContent = ' ' + word + ' ';
    title.append(span, ' ');
    return span;
  });

  var photoBox = photo.getBoundingClientRect();
  for (var i = spans.length - 1; i >= 0; i--) {
    var box = spans[i].getBoundingClientRect();
    if (box.bottom > photoBox.top && box.right > photoBox.left) {
      title.insertBefore(document.createElement('br'), spans[i]);
      break;
    }
  }
})();
