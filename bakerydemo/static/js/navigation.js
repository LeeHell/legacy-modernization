/*
 * Mobile menu (☰) collapse and submenu dropdowns, without jQuery.
 * Replaces jquery-1.12.4.min.js + bootstrap.min.js (3.3.7) for the two behaviours this site used:
 *   - [data-toggle="collapse"][data-target]: Bootstrap 3 "collapse" (classes collapse / collapsing / in,
 *     0.35s height transition from bootstrap.min.css)
 *   - [data-toggle="dropdown"]: Bootstrap 3 "dropdown" (class open on the parent element)
 * The markup and CSS classes are unchanged, so the bootstrap.min.css styles still apply.
 */
(function () {
  'use strict';

  var TRANSITION_MS = 350;

  function afterTransition(element, done) {
    var finished = false;
    function finish() {
      if (finished) {
        return;
      }
      finished = true;
      element.removeEventListener('transitionend', finish);
      done();
    }
    element.addEventListener('transitionend', finish);
    window.setTimeout(finish, TRANSITION_MS + 50);
  }

  function setExpanded(target, expanded) {
    var selector = '[data-toggle="collapse"][data-target="#' + target.id + '"]';
    document.querySelectorAll(selector).forEach(function (toggle) {
      toggle.classList.toggle('collapsed', !expanded);
      toggle.setAttribute('aria-expanded', expanded ? 'true' : 'false');
    });
    target.setAttribute('aria-expanded', expanded ? 'true' : 'false');
  }

  function show(target) {
    if (target.classList.contains('in') || target.classList.contains('collapsing')) {
      return;
    }
    target.classList.remove('collapse');
    target.classList.add('collapsing');
    target.style.height = '0px';
    setExpanded(target, true);
    target.offsetHeight; // reflow so the transition starts from 0
    target.style.height = target.scrollHeight + 'px';
    afterTransition(target, function () {
      target.classList.remove('collapsing');
      target.classList.add('collapse', 'in');
      target.style.height = '';
    });
  }

  function hide(target) {
    if (!target.classList.contains('in') || target.classList.contains('collapsing')) {
      return;
    }
    target.style.height = target.getBoundingClientRect().height + 'px';
    target.offsetHeight; // reflow
    target.classList.add('collapsing');
    target.classList.remove('collapse', 'in');
    setExpanded(target, false);
    target.style.height = '0px';
    afterTransition(target, function () {
      target.classList.remove('collapsing');
      target.classList.add('collapse');
      target.style.height = '';
    });
  }

  function closeDropdowns(except) {
    document.querySelectorAll('[data-toggle="dropdown"]').forEach(function (toggle) {
      var parent = toggle.parentElement;
      if (parent && parent !== except && parent.classList.contains('open')) {
        parent.classList.remove('open');
        toggle.setAttribute('aria-expanded', 'false');
      }
    });
  }

  document.addEventListener('click', function (event) {
    var collapseToggle = event.target.closest('[data-toggle="collapse"]');
    if (collapseToggle) {
      event.preventDefault();
      var target = document.querySelector(collapseToggle.getAttribute('data-target'));
      if (target) {
        if (target.classList.contains('in')) {
          hide(target);
        } else {
          show(target);
        }
      }
      return;
    }

    var dropdownToggle = event.target.closest('[data-toggle="dropdown"]');
    if (dropdownToggle) {
      event.preventDefault();
      var parent = dropdownToggle.parentElement;
      closeDropdowns(parent);
      var open = parent.classList.toggle('open');
      dropdownToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      return;
    }

    closeDropdowns(null);
  });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape') {
      closeDropdowns(null);
    }
  });
})();
