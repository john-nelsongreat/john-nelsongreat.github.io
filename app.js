/* Progressive enhancement only. Everything below is optional; the page reads completely
   without it, and nothing here reaches the network. */
(function () {
  'use strict';

  var button = document.querySelector('.menu-btn');
  var nav = document.getElementById('nav');

  function setMenu(open) {
    button.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (open) { nav.setAttribute('data-open', ''); } else { nav.removeAttribute('data-open'); }
  }

  if (button && nav) {
    button.addEventListener('click', function () {
      setMenu(button.getAttribute('aria-expanded') !== 'true');
    });

    nav.addEventListener('click', function (event) {
      if (event.target.closest('a')) { setMenu(false); }
    });

    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape') { setMenu(false); }
    });

    // The button is display:none above 720px, so a stale open state must not survive a resize.
    var wide = window.matchMedia('(min-width: 720px)');
    var onWide = function () { if (wide.matches) { setMenu(false); } };
    if (wide.addEventListener) { wide.addEventListener('change', onWide); } else if (wide.addListener) { wide.addListener(onWide); }
  }

  var revealables = document.querySelectorAll('.feature, .card, .skill-group, .job, .ledger');
  // Full-page CI captures do not scroll through the page, so reveal every section
  // immediately in capture mode. Normal visitor behaviour keeps the scroll observer.
  var captureMode = /(?:^|[?&])capture=1(?:&|$)/.test(window.location.search);
  if (captureMode) {
    revealables.forEach(function (el) { el.classList.add('in'); el.classList.remove('reveal'); });
  } else if (!('IntersectionObserver' in window) || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    revealables.forEach(function (el) { el.classList.add('in'); });
  } else {
    var seen = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) { return; }
        entry.target.classList.add('in');
        seen.unobserve(entry.target);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    revealables.forEach(function (el) { el.classList.add('reveal'); seen.observe(el); });
  }

  var year = document.getElementById('year');
  if (year) { year.textContent = String(new Date().getFullYear()); }
}());
