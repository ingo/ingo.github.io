// Navigation behaviour: the mobile menu toggle and sub-menus.
(function () {
  var toggle = document.getElementById('menu-toggle');
  var parents = document.querySelectorAll('.menu--primary .menu-item-has-children');
  var isDesktop = function () { return window.matchMedia('(min-width: 62.5em)').matches; };

  // Mobile: while the menu is open the page behind it is dimmed and doesn't scroll.
  if (toggle) {
    toggle.addEventListener('change', function () {
      document.body.classList.toggle('nav--is-open', toggle.checked);
      if (!toggle.checked) {
        setTimeout(function () {
          parents.forEach(function (li) { li.classList.remove('hover'); });
        }, 300);
      }
    });
  }

  parents.forEach(function (li) {
    // Desktop: show the sub-menu while the pointer or keyboard focus is inside the item.
    function show() { if (isDesktop()) li.classList.add('hover'); }
    function hide() { if (isDesktop()) li.classList.remove('hover'); }
    li.addEventListener('mouseenter', show);
    li.addEventListener('mouseleave', hide);
    li.addEventListener('focusin', show);
    li.addEventListener('focusout', hide);
  });

  // Mobile: tapping a parent link that points nowhere ("#") opens or closes its sub-menu.
  document.addEventListener('click', function (e) {
    var link = e.target.closest('.menu--primary .menu-item-has-children > a');
    if (!link || isDesktop()) return;
    var href = link.getAttribute('href');
    if (href !== '' && href !== '#') return;
    e.preventDefault();
    link.parentElement.classList.toggle('hover');
  });
})();
